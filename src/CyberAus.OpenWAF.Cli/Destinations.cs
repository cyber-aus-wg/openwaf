using System.Text.Json.Nodes;
using CyberAus.OpenWAF;
using CyberAus.OpenWAF.Services;

namespace CyberAus.OpenWAF.Cli;

/// <summary>The active revision read from the revision file the installation writes. Read-only.</summary>
internal sealed class FileRevisionSource(string path) : IActiveRevisionSource
{
    public async Task<string> ActiveRevisionAsync(CancellationToken ct)
    {
        var text = (await File.ReadAllTextAsync(path, ct)).Trim();
        if (!System.Text.RegularExpressions.Regex.IsMatch(text, "^sha256:[0-9a-f]{64}$"))
        {
            throw new InvalidDataException("active revision is not a digest");
        }
        return text;
    }
}

/// <summary>
/// No recovery evidence source is connected in this build. The answer is therefore "no eligible recovery", which
/// refuses every change that needs one. It is not a placeholder pass.
/// </summary>
internal sealed class NoRecoveryEvidence : IRecoveryDestination
{
    public Task<bool> HasEligibleRecoveryAsync(CancellationToken ct) => Task.FromResult(false);
}

/// <summary>Destinations that are not connected in this build. They return Unavailable and change nothing.</summary>
internal sealed class NotConnected : IRuleUpdateDestination, IConfigurationDestination, IHostOperations
{
    public Task<OperationOutcome> CheckAsync(CancellationToken ct) => Task.FromResult(OperationOutcome.Unavailable);

    public Task<OperationOutcome> SubmitAsync(string operationId, string expectedRevision, string subject, CancellationToken ct) =>
        Task.FromResult(OperationOutcome.Unavailable);

    public Task<OperationOutcome> ValidateAsync(OperationRequest request, CancellationToken ct) =>
        Task.FromResult(OperationOutcome.Unavailable);

    public Task<OperationOutcome> RunAsync(OperationRequest request, CancellationToken ct) =>
        Task.FromResult(OperationOutcome.Unavailable);
}

/// <summary>One file per operation identifier, replaced atomically. Unresolved after any interrupted dispatch.</summary>
internal sealed class FileLedger(string folder) : IOperationLedger
{
    public async Task<LedgerEntry> BeginAsync(string operationId, string requestDigest, CancellationToken ct)
    {
        var path = Path.Combine(folder, operationId + ".json");
        if (!File.Exists(path))
        {
            return new LedgerEntry(LedgerState.New, null);
        }
        var node = JsonNode.Parse(await File.ReadAllTextAsync(path, ct))!;
        if (node["state"]!.GetValue<string>() == "unresolved")
        {
            return new LedgerEntry(LedgerState.Unresolved, null);
        }
        return new LedgerEntry(LedgerState.Completed,
            Enum.Parse<OperationOutcome>(node["outcome"]!.GetValue<string>(), ignoreCase: true));
    }

    public async Task CompleteAsync(string operationId, OperationOutcome outcome, CancellationToken ct)
    {
        Directory.CreateDirectory(folder);
        var path = Path.Combine(folder, operationId + ".json");
        var record = new JsonObject
        {
            ["state"] = outcome == OperationOutcome.Interrupted ? "unresolved" : "completed",
            ["outcome"] = outcome.ToString().ToLowerInvariant(),
        };
        var temporary = path + ".tmp";
        await File.WriteAllTextAsync(temporary, record.ToJsonString(), ct);
        File.Move(temporary, path, overwrite: true);
    }
}

/// <summary>Appends one JSON line per decision. Without a configured file the audit is unavailable and nothing runs.</summary>
internal sealed class FileAudit(string path) : IAuditDestination
{
    public async Task RecordAsync(AuditRecord record, CancellationToken ct)
    {
        var line = new JsonObject
        {
            ["correlationId"] = record.CorrelationId,
            ["operationId"] = record.OperationId,
            ["kind"] = OperationContract.KindText(record.Kind),
            ["subject"] = record.Subject,
            ["outcome"] = record.Outcome.ToString().ToLowerInvariant(),
            ["at"] = record.At.ToString("O"),
        }.ToJsonString();
        await File.AppendAllTextAsync(path, line + "\n", ct);
    }
}
