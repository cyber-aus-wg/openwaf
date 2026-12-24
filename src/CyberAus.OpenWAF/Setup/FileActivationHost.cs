using System.Runtime.Versioning;
using System.Text.Json;
using System.Text.Json.Nodes;

namespace CyberAus.OpenWAF;

// FR-006-10: the file protocol of the 001 host service (deploy/appliance/activation/request_service.py).
// The setup API mounts requests and candidates read-write and results read-only. It never writes results.

/// <summary>
/// Hands a candidate to the host by digest, then the request by rename, so the host never sees a partial file.
/// Reads what the host publishes. Nothing here changes host state beyond those two files.
/// </summary>
[UnsupportedOSPlatform("browser")]
public sealed class FileActivationHost(string volume) : IActivationHost
{
    public string Volume { get; } = volume;

    public HostStatusReading? Status()
    {
        var path = Path.Combine(Volume, "results", "status.json");
        if (!File.Exists(path))
        {
            return null;
        }
        try
        {
            var document = JsonNode.Parse(File.ReadAllText(path)) as JsonObject;
            if (document is null || document["activeRevision"] is not { } revisionNode)
            {
                return null;
            }
            var revision = revisionNode.GetValue<string?>();
            SiteConfiguration? site = null;
            if (document["activeSite"] is { } siteNode)
            {
                site = SiteConfiguration.Read(siteNode.ToJsonString()).Value;
                if (site is null && siteNode.GetValueKind() != JsonValueKind.Null)
                {
                    return null;
                }
            }
            var origins = document["origins"]!.AsArray()
                .Select(item => new ApprovedOrigin(item!["address"]!.GetValue<string>(), item["port"]!.GetValue<int>()))
                .ToList();
            var trust = document["trustReferences"]!.AsArray().Select(item => item!.GetValue<string>()).ToList();
            // A policy without signed limits is not offered: its limits are null until 002 signs them.
            var policies = document["policies"]!.AsArray()
                .Where(item => item!["limits"] is JsonObject)
                .Select(item => new ApprovedPolicy(
                    item!["name"]!.GetValue<string>(),
                    item["revision"]!.GetValue<string>(),
                    ToLimits(item["limits"]!["defaults"]!),
                    ToLimits(item["limits"]!["maximums"]!)))
                .ToList();
            return new(revision, site, origins, trust, policies);
        }
        catch (Exception error) when (error is JsonException or InvalidOperationException or FormatException
                                          or NullReferenceException)
        {
            return null;
        }
    }

    public void Submit(ActivationSubmission submission)
    {
        var digest = submission.CandidateDigest["sha256:".Length..];
        var candidates = Path.Combine(Volume, "candidates");
        var candidate = Path.Combine(candidates, digest + ".json");
        if (!File.Exists(candidate))
        {
            WriteNew(candidates, candidate, submission.Candidate);
        }
        var request = new JsonObject
        {
            ["schemaVersion"] = SetupJson.SchemaVersion,
            ["operationId"] = submission.OperationId,
            ["expectedActiveRevision"] = submission.ExpectedActiveRevision,
            ["draftDigest"] = submission.CandidateDigest,
        };
        var requests = Path.Combine(Volume, "requests");
        // The name does not end in .json, so the host ignores it until the rename.
        WriteNew(requests, Path.Combine(requests, OperationFile(submission.OperationId)),
            System.Text.Encoding.UTF8.GetBytes(request.ToJsonString()));
    }

    public ActivationHostResult? Result(string operationId)
    {
        var path = Path.Combine(Volume, "results", OperationFile(operationId));
        if (!File.Exists(path))
        {
            return null;
        }
        try
        {
            var document = JsonNode.Parse(File.ReadAllText(path)) as JsonObject;
            if (document is null || document["operationId"]?.GetValue<string>() != operationId)
            {
                return null;
            }
            var revision = document["activeRevision"]?.GetValue<string?>();
            var codes = document["codes"]!.AsArray().Select(item => item!.GetValue<string>()).ToList();
            return new(operationId, revision, document["state"]!.GetValue<string>(), codes);
        }
        catch (Exception error) when (error is JsonException or InvalidOperationException or FormatException
                                          or NullReferenceException)
        {
            return null;
        }
    }

    /// <summary>
    /// The host has no restore request on the volume. Only an activation request can change the gateway, so
    /// a failed switch is isolated by the service rather than restored through this adapter.
    /// </summary>
    public ActivationHostResult? Restore(string operationId, string revision) => null;

    private static string OperationFile(string operationId) => operationId + ".json";

    private static SiteLimits ToLimits(JsonNode node) => new(
        node["bodyBytes"]!.GetValue<int>(), node["connectSeconds"]!.GetValue<int>(), node["readSeconds"]!.GetValue<int>());

    /// <summary>Writes under a hidden temporary name, then renames without overwriting. An existing target is an error.</summary>
    private static void WriteNew(string folder, string target, byte[] bytes)
    {
        var temporary = Path.Combine(folder, "." + Guid.NewGuid().ToString("N") + ".tmp");
        try
        {
            using (var stream = new FileStream(temporary, FileMode.CreateNew, FileAccess.Write))
            {
                stream.Write(bytes);
                stream.Flush(flushToDisk: true);
            }
            File.Move(temporary, target, overwrite: false);
        }
        finally
        {
            File.Delete(temporary);
        }
    }
}

/// <summary>Durable operation records, one file each, under the setup API's own state folder.</summary>
[UnsupportedOSPlatform("browser")]
public sealed class FileActivationOperations(string folder) : IActivationOperations
{
    public string Folder { get; } = folder;

    public ActivationOperation? Find(string operationId)
    {
        var path = Path.Combine(Folder, operationId + ".json");
        return File.Exists(path) ? SetupRules.Read<ActivationOperation>(File.ReadAllText(path)).Value : null;
    }

    public void Save(ActivationOperation operation)
    {
        Directory.CreateDirectory(Folder);
        var target = Path.Combine(Folder, operation.OperationId + ".json");
        var temporary = Path.Combine(Folder, "." + Guid.NewGuid().ToString("N") + ".tmp");
        try
        {
            File.WriteAllText(temporary, SetupJson.Write(operation));
            File.Move(temporary, target, overwrite: true);
        }
        finally
        {
            File.Delete(temporary);
        }
    }
}

/// <summary>One deployment-wide lock file, held for the length of an operation.</summary>
[UnsupportedOSPlatform("browser")]
public sealed class FileDeploymentLock(string folder) : IDeploymentLock
{
    public string Folder { get; } = folder;

    public IDisposable? TryAcquire()
    {
        Directory.CreateDirectory(Folder);
        var path = Path.Combine(Folder, "deployment.lock");
        var deadline = Environment.TickCount64 + 5000;
        while (true)
        {
            try
            {
                return new FileStream(path, FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.None);
            }
            catch (IOException) when (Environment.TickCount64 < deadline)
            {
                Thread.Sleep(10);
            }
            catch (IOException)
            {
                return null;
            }
        }
    }
}

/// <summary>Audit lines for 004. Available only while the folder exists.</summary>
[UnsupportedOSPlatform("browser")]
public sealed class FileActivationAudit(string folder) : IActivationAudit
{
    public string Folder { get; } = folder;

    public bool Available => Directory.Exists(Folder);

    public void Record(string operationId, string step, string code) => Append(operationId, step, code, null);

    public void Correlate(string operationId, string correlationId) =>
        Append(operationId, "request", "ACCEPTED", correlationId);

    private void Append(string operationId, string step, string code, string? correlationId)
    {
        var line = new JsonObject
        {
            ["recordedAt"] = DateTimeOffset.UtcNow.ToString("yyyy-MM-ddTHH:mm:ssZ", System.Globalization.CultureInfo.InvariantCulture),
            ["operationId"] = operationId,
            ["step"] = step,
            ["code"] = code,
        };
        if (correlationId is not null)
        {
            line["correlationId"] = correlationId;
        }
        File.AppendAllText(Path.Combine(Folder, "activation-audit.jsonl"), line.ToJsonString() + "\n");
    }
}
