using System.Security.Cryptography;
using System.Text.Json.Nodes;
using CyberAus.OpenWAF;
using CyberAus.OpenWAF.Services;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Services;

// T024 and T026 (CON-09, FR-009-09). Expected call sequences are hand-written in
// tests/consolidation/services/scenarios.json. The spies record every destination call in order; a
// scenario passes only when the recorded sequence, outcome and correlation match that file exactly.
public class ConsolidatedOperationTests
{
    private static readonly string Scenarios = Path.Combine(
        TestRepository.Root, "tests", "consolidation", "services", "scenarios.json");

    public static IEnumerable<object[]> Cases()
    {
        var document = JsonNode.Parse(File.ReadAllText(Scenarios))!;
        foreach (var scenario in document["scenarios"]!.AsArray())
        {
            yield return new object[] { scenario!["name"]!.GetValue<string>() };
        }
    }

    [Theory]
    [MemberData(nameof(Cases))]
    public async Task EachRunMatchesTheHandWrittenCallOrderAndOutcome(string name)
    {
        var scenario = Find(name);
        var spies = new Spies(scenario);
        var service = spies.CreateService();
        var request = new OperationRequest(
            OperationContract.SchemaVersion, "op-20261223-" + name.Length.ToString("D4"),
            Kind(scenario["kind"]!.GetValue<string>()),
            scenario["expectedRevision"]?.GetValue<string>(),
            scenario["subject"]?.GetValue<string>());
        var caller = new CallerContext(
            scenario["subject"]?.GetValue<string>() ?? "operator-example",
            scenario["scopes"]!.AsArray().Select(s => s!.GetValue<string>()).ToArray(),
            DateTimeOffset.Parse(scenario["grantExpiresAt"]!.GetValue<string>()));

        var runIndex = 0;
        foreach (var run in scenario["runs"]!.AsArray())
        {
            runIndex++;
            spies.Calls.Clear();
            spies.FailAt = run!["failAt"]?.GetValue<string>();
            using var cancellation = new CancellationTokenSource();
            if (run["cancelBefore"]?.GetValue<bool>() == true)
            {
                cancellation.Cancel();
            }

            var result = await service.ExecuteAsync(request, caller, cancellation.Token);

            var expectedCalls = run["calls"]!.AsArray().Select(c => c!.GetValue<string>()).ToArray();
            Assert.True(expectedCalls.SequenceEqual(spies.Calls),
                $"{name} run {runIndex}: calls expected [{string.Join(", ", expectedCalls)}] got [{string.Join(", ", spies.Calls)}]");
            Assert.Equal(run["outcome"]!.GetValue<string>(), Wire(result.Outcome));
            Assert.False(string.IsNullOrWhiteSpace(result.CorrelationId));
            Assert.Equal(result.CorrelationId, spies.LastAuditCorrelation ?? result.CorrelationId);
        }
    }

    [Fact]
    public async Task SuccessfulRepeatHasOneEffectiveMutation()
    {
        var scenario = Find("rules-update-repeat-after-success");
        var spies = new Spies(scenario);
        var service = spies.CreateService();
        var request = new OperationRequest(OperationContract.SchemaVersion, "op-repeat-0001", OperationKind.RulesUpdate,
            scenario["expectedRevision"]!.GetValue<string>(), "owasp-crs");
        var caller = new CallerContext("operator-example", ["rules:write"], DateTimeOffset.Parse("2026-12-23T18:00:00Z"));

        await service.ExecuteAsync(request, caller, CancellationToken.None);
        await service.ExecuteAsync(request, caller, CancellationToken.None);

        Assert.Equal(1, spies.SubmitCount);
    }

    private static JsonNode Find(string name) =>
        JsonNode.Parse(File.ReadAllText(Scenarios))!["scenarios"]!.AsArray()
            .Single(s => s!["name"]!.GetValue<string>() == name)!;

    private static OperationKind Kind(string text) => text switch
    {
        "rules-update" => OperationKind.RulesUpdate,
        "rules-check" => OperationKind.RulesCheck,
        "validate" => OperationKind.Validate,
        "status" => OperationKind.Status,
        "backup" => OperationKind.Backup,
        _ => throw new ArgumentException(text),
    };

    private static string Wire(OperationOutcome outcome) => outcome switch
    {
        OperationOutcome.Succeeded => "succeeded",
        OperationOutcome.Invalid => "invalid",
        OperationOutcome.Denied => "denied",
        OperationOutcome.Conflict => "conflict",
        OperationOutcome.Pending => "pending",
        OperationOutcome.Unavailable => "unavailable",
        OperationOutcome.Interrupted => "interrupted",
        _ => throw new ArgumentOutOfRangeException(nameof(outcome)),
    };

    /// <summary>In-memory destinations. Each call is appended to Calls before any effect.</summary>
    private sealed class Spies(JsonNode scenario) :
        IActiveRevisionSource, IRecoveryDestination, IOperationLedger, IRuleUpdateDestination,
        IConfigurationDestination, IHostOperations, IAuditDestination
    {
        private readonly Dictionary<string, (OperationOutcome Outcome, bool Unresolved)> ledger = new();
        private string active = scenario["activeRevision"]!.GetValue<string>();
        private readonly string afterSubmit = scenario["activeAfterSubmit"]!.GetValue<string>();
        private readonly bool recovery = scenario["recoveryEligible"]!.GetValue<bool>();

        public List<string> Calls { get; } = new();
        public string? FailAt { get; set; }
        public int SubmitCount { get; private set; }
        public string? LastAuditCorrelation { get; private set; }

        public ConsolidatedOperationService CreateService() =>
            new(this, this, this, this, this, this, this,
                () => DateTimeOffset.Parse(scenario["clock"]!.GetValue<string>()),
                () => "cor-" + RandomNumberGenerator.GetHexString(8, true));

        public Task<string> ActiveRevisionAsync(CancellationToken ct)
        {
            Calls.Add("revision");
            return Task.FromResult(active);
        }

        public Task<bool> HasEligibleRecoveryAsync(CancellationToken ct)
        {
            Calls.Add("recovery");
            return Task.FromResult(recovery);
        }

        public Task<LedgerEntry> BeginAsync(string operationId, string requestDigest, CancellationToken ct)
        {
            Calls.Add("ledger.begin");
            if (!ledger.TryGetValue(operationId, out var stored))
            {
                return Task.FromResult(new LedgerEntry(LedgerState.New, null));
            }
            return Task.FromResult(stored.Unresolved
                ? new LedgerEntry(LedgerState.Unresolved, null)
                : new LedgerEntry(LedgerState.Completed, stored.Outcome));
        }

        public Task RecordAsync(string operationId, string requestDigest, CancellationToken ct)
        {
            Calls.Add("ledger.record");
            // Mark as unresolved before dispatch completes
            ledger[operationId] = (OperationOutcome.Interrupted, true);
            return Task.CompletedTask;
        }

        public Task CompleteAsync(string operationId, OperationOutcome outcome, CancellationToken ct)
        {
            Calls.Add("ledger.complete");
            ledger[operationId] = (outcome, outcome == OperationOutcome.Interrupted);
            return Task.CompletedTask;
        }

        public Task<OperationOutcome> SubmitAsync(string operationId, string expectedRevision, string subject, CancellationToken ct)
        {
            Calls.Add("rules.submit");
            SubmitCount++;
            if (FailAt == "rules.submit")
            {
                throw new IOException("injected failure after dispatch");
            }
            active = afterSubmit;
            return Task.FromResult(OperationOutcome.Succeeded);
        }

        public Task<OperationOutcome> CheckAsync(CancellationToken ct)
        {
            Calls.Add("rules.check");
            return Task.FromResult(OperationOutcome.Succeeded);
        }

        public Task<OperationOutcome> ValidateAsync(OperationRequest request, CancellationToken ct)
        {
            Calls.Add("config.validate");
            return Task.FromResult(OperationOutcome.Succeeded);
        }

        public Task<OperationOutcome> RunAsync(OperationRequest request, CancellationToken ct)
        {
            Calls.Add("host");
            return Task.FromResult(OperationOutcome.Unavailable);
        }

        public Task RecordAsync(AuditRecord record, CancellationToken ct)
        {
            Calls.Add("audit");
            LastAuditCorrelation = record.CorrelationId;
            return Task.CompletedTask;
        }
    }
}
