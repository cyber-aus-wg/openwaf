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
        Directory.CreateDirectory(folder);
        var path = Path.Combine(folder, operationId + ".json");

        // Atomic claim: try to create the file exclusively. If it already exists, another caller claimed it.
        // This closes the race that a semaphore cannot, because GetOrAdd can create multiple semaphores
        // and even one semaphore does not prevent two tasks from both seeing "file doesn't exist".
        try
        {
            var claimRecord = new JsonObject
            {
                ["state"] = "unresolved",
                ["outcome"] = "interrupted",
                ["requestDigest"] = requestDigest,
            };

            // FileMode.CreateNew throws if the file exists — this is the atomic test-and-set.
            // FileShare.Read allows other callers to read the claim while we write it.
            using (var stream = new FileStream(path, FileMode.CreateNew, FileAccess.Write, FileShare.Read))
            {
                await using var writer = new StreamWriter(stream);
                var json = claimRecord.ToJsonString();
                await writer.WriteAsync(json.AsMemory(), ct);
            }

            // We won the race — this is a new operation.
            return new LedgerEntry(LedgerState.New, null);
        }
        catch (IOException) when (File.Exists(path))
        {
            // Another caller claimed it first — read their claim.
            var node = JsonNode.Parse(await File.ReadAllTextAsync(path, ct))!;
            var storedDigest = node["requestDigest"]?.GetValue<string>();

            // If a digest was stored and it doesn't match the current request, treat as new operation
            if (storedDigest != null && storedDigest != requestDigest)
            {
                return new LedgerEntry(LedgerState.New, null);
            }

            if (node["state"]!.GetValue<string>() == "unresolved")
            {
                return new LedgerEntry(LedgerState.Unresolved, null);
            }

            return new LedgerEntry(LedgerState.Completed,
                Enum.Parse<OperationOutcome>(node["outcome"]!.GetValue<string>(), ignoreCase: true));
        }
    }

    public async Task CompleteAsync(string operationId, OperationOutcome outcome, CancellationToken ct)
    {
        Directory.CreateDirectory(folder);
        var path = Path.Combine(folder, operationId + ".json");

        // Read the existing record to preserve the request digest if present
        string? requestDigest = null;
        if (File.Exists(path))
        {
            var existingNode = JsonNode.Parse(await File.ReadAllTextAsync(path, ct));
            requestDigest = existingNode?["requestDigest"]?.GetValue<string>();
        }

        var record = new JsonObject
        {
            ["state"] = outcome == OperationOutcome.Interrupted ? "unresolved" : "completed",
            ["outcome"] = outcome.ToString().ToLowerInvariant(),
        };

        if (requestDigest != null)
        {
            record["requestDigest"] = requestDigest;
        }

        // Use a unique temp filename per call to avoid races between concurrent CompleteAsync calls.
        var temporary = path + "." + Guid.NewGuid().ToString("N") + ".tmp";
        await File.WriteAllTextAsync(temporary, record.ToJsonString(), ct);
        try
        {
            File.Move(temporary, path, overwrite: true);
        }
        catch
        {
            // Clean up the temp file if the move failed (e.g. another caller already moved it).
            try { File.Delete(temporary); } catch { }
            throw;
        }
    }

    /// <summary>Records a new operation with its request digest. Called before dispatch.</summary>
    public async Task RecordAsync(string operationId, string requestDigest, CancellationToken ct)
    {
        Directory.CreateDirectory(folder);
        var path = Path.Combine(folder, operationId + ".json");
        var record = new JsonObject
        {
            ["state"] = "unresolved",
            ["outcome"] = "interrupted",
            ["requestDigest"] = requestDigest,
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
