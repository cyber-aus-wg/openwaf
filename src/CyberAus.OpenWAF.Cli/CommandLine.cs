using System.Text.Json;
using System.Text.Json.Nodes;
using CyberAus.OpenWAF;
using CyberAus.OpenWAF.Services;

namespace CyberAus.OpenWAF.Cli;

/// <summary>
/// Parses one command, builds the typed request, validates it with the shared contract and runs the shared
/// service. Exit status and output come from the shared outcome table; no command has its own decision logic.
/// </summary>
public static class CommandLine
{
    private static readonly Dictionary<string, OperationKind> Commands = new(StringComparer.Ordinal)
    {
        ["configure"] = OperationKind.Configure,
        ["validate"] = OperationKind.Validate,
        ["rules check"] = OperationKind.RulesCheck,
        ["rules update"] = OperationKind.RulesUpdate,
        ["certificates renew"] = OperationKind.CertificatesRenew,
        ["backup"] = OperationKind.Backup,
        ["restore"] = OperationKind.Restore,
        ["diagnostics"] = OperationKind.Diagnostics,
        ["status"] = OperationKind.Status,
    };

    public static async Task<int> RunAsync(
        string[] args, Func<string, string?> environment, TextWriter output, TextWriter error)
    {
        var ct = CancellationToken.None;
        var (command, options) = Parse(args);
        var correlation = "cor-" + Guid.NewGuid().ToString("N")[..12];

        var typed = new JsonObject { ["schemaVersion"] = OperationContract.SchemaVersion };
        if (options.TryGetValue("--operation-id", out var id))
        {
            typed["operationId"] = id;
        }
        if (command is null || !Commands.TryGetValue(command, out var kind))
        {
            return Refuse(output, error, correlation, id, OperationKind.Status, OperationOutcome.Invalid,
                new FieldIssue("command", "unknown"));
        }
        typed["kind"] = OperationContract.KindText(kind);
        if (options.TryGetValue("--subject", out var subject))
        {
            typed["subject"] = subject;
        }
        if (options.TryGetValue("--expected-revision", out var revision))
        {
            typed["expectedRevision"] = revision;
        }

        var read = OperationContract.Read(typed.ToJsonString());
        if (read.Value is null)
        {
            return Refuse(output, error, correlation, id, kind, OperationOutcome.Invalid, read.Issues.ToArray());
        }
        var request = read.Value;

        var caller = LoadCaller(options.GetValueOrDefault("--grant"), DateTimeOffset.UtcNow);
        OperationResult result;
        try
        {
            result = await Compose(environment).ExecuteAsync(request, caller, ct);
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException or InvalidDataException
                                       or InvalidOperationException or JsonException or NotSupportedException
                                       or FormatException)
        {
            // A destination failed. Nothing is reported as done; the caller sees Unavailable and may retry.
            return Refuse(output, error, correlation, request.OperationId, kind, OperationOutcome.Unavailable,
                new FieldIssue("destination", "unavailable"));
        }
        output.WriteLine(OperationContract.WriteResult(result));
        return OperationExit.Code(result.Outcome);
    }

    private static ConsolidatedOperationService Compose(Func<string, string?> environment)
    {
        var state = environment("OPENWAF_STATE_DIR") ?? "/var/lib/openwaf/operations";
        var revisionFile = environment("OPENWAF_CURRENT_REVISION_FILE") ?? "/etc/openwaf/current/revision";
        var auditFile = environment("OPENWAF_AUDIT_FILE") ?? throw new InvalidOperationException("audit not configured");
        var connected = new NotConnected();
        return new ConsolidatedOperationService(
            new FileRevisionSource(revisionFile),
            new NoRecoveryEvidence(),
            new FileLedger(Path.Combine(state, "ledger")),
            connected,
            connected,
            connected,
            new FileAudit(auditFile),
            () => DateTimeOffset.UtcNow,
            () => "cor-" + Guid.NewGuid().ToString("N")[..12]);
    }

    /// <summary>A missing or unreadable grant is an empty grant: the service refuses it and audits the refusal.</summary>
    private static CallerContext LoadCaller(string? grantFile, DateTimeOffset now)
    {
        if (grantFile is null)
        {
            return new CallerContext("unidentified", [], DateTimeOffset.MinValue);
        }
        try
        {
            var grant = JsonNode.Parse(File.ReadAllText(grantFile))!;
            var scopes = grant["scopes"]!.AsArray().Select(s => s!.GetValue<string>()).ToArray();
            var expires = DateTimeOffset.Parse(grant["expiresAt"]!.GetValue<string>());
            return new CallerContext(grant["subject"]!.GetValue<string>(), scopes,
                expires > now ? expires : now.AddTicks(-1));
        }
        catch (Exception ex) when (ex is IOException or UnauthorizedAccessException or JsonException
                                       or FormatException or InvalidOperationException or NullReferenceException)
        {
            return new CallerContext("unidentified", [], DateTimeOffset.MinValue);
        }
    }

    private static (string? Command, Dictionary<string, string> Options) Parse(string[] args)
    {
        var words = new List<string>();
        var options = new Dictionary<string, string>(StringComparer.Ordinal);
        for (var i = 0; i < args.Length; i++)
        {
            if (args[i].StartsWith("--", StringComparison.Ordinal) && i + 1 < args.Length)
            {
                options[args[i]] = args[++i];
            }
            else if (!args[i].StartsWith("--", StringComparison.Ordinal))
            {
                words.Add(args[i]);
            }
        }
        return (words.Count == 0 ? null : string.Join(' ', words), options);
    }

    private static int Refuse(TextWriter output, TextWriter error, string correlation, string? id,
        OperationKind kind, OperationOutcome outcome, params FieldIssue[] issues)
    {
        var result = new OperationResult(OperationContract.SchemaVersion, id ?? "unset", correlation, kind,
            outcome, issues, null);
        output.WriteLine(OperationContract.WriteResult(result));
        error.WriteLine("openwaf: request refused; see the result");
        return OperationExit.Code(outcome);
    }
}
