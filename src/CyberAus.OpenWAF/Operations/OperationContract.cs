using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.Json.Serialization;
using System.Text.RegularExpressions;

namespace CyberAus.OpenWAF;

/// <summary>Operations that the CLI and the private API both expose. Each one maps to one shared service call.</summary>
public enum OperationKind
{
    [JsonStringEnumMemberName("configure")] Configure,
    [JsonStringEnumMemberName("validate")] Validate,
    [JsonStringEnumMemberName("rules-check")] RulesCheck,
    [JsonStringEnumMemberName("rules-update")] RulesUpdate,
    [JsonStringEnumMemberName("certificates-renew")] CertificatesRenew,
    [JsonStringEnumMemberName("backup")] Backup,
    [JsonStringEnumMemberName("restore")] Restore,
    [JsonStringEnumMemberName("diagnostics")] Diagnostics,
    [JsonStringEnumMemberName("status")] Status,
}

/// <summary>The safe outcome of one operation. Carries no secret, path or actor detail.</summary>
public enum OperationOutcome
{
    [JsonStringEnumMemberName("succeeded")] Succeeded,
    [JsonStringEnumMemberName("invalid")] Invalid,
    [JsonStringEnumMemberName("denied")] Denied,
    [JsonStringEnumMemberName("conflict")] Conflict,
    [JsonStringEnumMemberName("pending")] Pending,
    [JsonStringEnumMemberName("unavailable")] Unavailable,
    [JsonStringEnumMemberName("interrupted")] Interrupted,
}

/// <summary>
/// A request as typed input. The actor and grant are never part of it: each adapter derives them from its
/// own authenticated caller, and the destination checks them again.
/// </summary>
public sealed record OperationRequest(
    [property: JsonRequired] string SchemaVersion,
    [property: JsonRequired] string OperationId,
    [property: JsonRequired] OperationKind Kind,
    string? ExpectedRevision,
    string? Subject);

/// <summary>The result of one operation, with a correlation identifier and the revision observed afterwards.</summary>
public sealed record OperationResult(
    [property: JsonRequired] string SchemaVersion,
    [property: JsonRequired] string OperationId,
    [property: JsonRequired] string CorrelationId,
    [property: JsonRequired] OperationKind Kind,
    [property: JsonRequired] OperationOutcome Outcome,
    [property: JsonRequired] IReadOnlyList<FieldIssue> Issues,
    string? ObservedRevision);

public sealed record OperationReadResult(OperationRequest? Value, IReadOnlyList<FieldIssue> Issues);

/// <summary>
/// The one reading and writing of operation requests and results, shared by every adapter. Reading is strict:
/// unknown members, wrong types and malformed values are reported by field and code, never guessed.
/// </summary>
public static partial class OperationContract
{
    public const string SchemaVersion = "1.0.0";

    private static readonly string[] Members = ["schemaVersion", "operationId", "kind", "expectedRevision", "subject"];

    private static readonly OperationKind[] NeedsRevision =
        [OperationKind.Configure, OperationKind.Validate, OperationKind.RulesUpdate,
         OperationKind.CertificatesRenew, OperationKind.Restore];

    private static readonly JsonSerializerOptions WriteOptions = new(JsonSerializerDefaults.Web)
    {
        DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull,
        Converters = { new JsonStringEnumConverter() },
    };

    [GeneratedRegex("^[a-z0-9][a-z0-9-]{6,63}$", RegexOptions.CultureInvariant)]
    private static partial Regex OperationIdPattern();

    [GeneratedRegex("^sha256:[0-9a-f]{64}$", RegexOptions.CultureInvariant)]
    private static partial Regex DigestPattern();

    [GeneratedRegex("^[a-z0-9][a-z0-9-]{0,62}$", RegexOptions.CultureInvariant)]
    private static partial Regex SubjectPattern();

    public static OperationReadResult Read(string text)
    {
        JsonNode? node;
        try
        {
            node = JsonNode.Parse(text);
        }
        catch (JsonException)
        {
            return Refused(new FieldIssue("document", "syntax"));
        }
        if (node is not JsonObject obj)
        {
            return Refused(new FieldIssue("document", "type"));
        }

        var issues = new List<FieldIssue>();
        foreach (var name in obj.Select(p => p.Key))
        {
            if (!Members.Contains(name, StringComparer.Ordinal))
            {
                issues.Add(new FieldIssue(name, "unknown-member"));
            }
        }

        var schema = Text(obj, "schemaVersion", issues);
        if (schema is not null && schema != SchemaVersion)
        {
            issues.Add(new FieldIssue("schemaVersion", "unsupported"));
        }

        var id = Text(obj, "operationId", issues);
        if (id is not null && !OperationIdPattern().IsMatch(id))
        {
            issues.Add(new FieldIssue("operationId", "format"));
        }

        OperationKind? kind = null;
        var kindText = Text(obj, "kind", issues);
        if (kindText is not null)
        {
            kind = ParseKind(kindText);
            if (kind is null)
            {
                issues.Add(new FieldIssue("kind", "unknown"));
            }
        }

        var revision = Text(obj, "expectedRevision", issues);
        if (revision is not null && !DigestPattern().IsMatch(revision))
        {
            issues.Add(new FieldIssue("expectedRevision", "format"));
            revision = null;
        }
        if (revision is null && kind is { } k && NeedsRevision.Contains(k) && !obj.ContainsKey("expectedRevision")
            && !issues.Any(i => i.Field == "expectedRevision"))
        {
            issues.Add(new FieldIssue("expectedRevision", "required"));
        }

        var subject = Text(obj, "subject", issues);
        if (subject is not null && !SubjectPattern().IsMatch(subject))
        {
            issues.Add(new FieldIssue("subject", "format"));
            subject = null;
        }

        if (!obj.ContainsKey("schemaVersion") && !issues.Any(i => i.Field == "schemaVersion"))
        {
            issues.Add(new FieldIssue("schemaVersion", "required"));
        }
        if (!obj.ContainsKey("operationId") && !issues.Any(i => i.Field == "operationId"))
        {
            issues.Add(new FieldIssue("operationId", "required"));
        }
        if (!obj.ContainsKey("kind") && !issues.Any(i => i.Field == "kind"))
        {
            issues.Add(new FieldIssue("kind", "required"));
        }

        if (issues.Count > 0 || kind is null || schema is null || id is null)
        {
            return new OperationReadResult(null, Order(issues));
        }
        return new OperationReadResult(
            new OperationRequest(schema, id, kind.Value, revision, subject), []);
    }

    public static string Write(OperationRequest request)
    {
        var obj = new JsonObject
        {
            ["schemaVersion"] = request.SchemaVersion,
            ["operationId"] = request.OperationId,
            ["kind"] = KindText(request.Kind),
        };
        if (request.ExpectedRevision is not null)
        {
            obj["expectedRevision"] = request.ExpectedRevision;
        }
        if (request.Subject is not null)
        {
            obj["subject"] = request.Subject;
        }
        return obj.ToJsonString(new JsonSerializerOptions { Encoder = System.Text.Encodings.Web.JavaScriptEncoder.UnsafeRelaxedJsonEscaping });
    }

    public static string WriteResult(OperationResult result) =>
        JsonSerializer.Serialize(result, WriteOptions);

    private static string? Text(JsonObject obj, string name, List<FieldIssue> issues)
    {
        if (!obj.TryGetPropertyValue(name, out var value))
        {
            return null;
        }
        if (value is JsonValue jv && jv.TryGetValue<string>(out var text))
        {
            return text;
        }
        issues.Add(new FieldIssue(name, "type"));
        return null;
    }

    private static OperationKind? ParseKind(string text)
    {
        foreach (var kind in Enum.GetValues<OperationKind>())
        {
            if (KindText(kind) == text)
            {
                return kind;
            }
        }
        return null;
    }

    /// <summary>The wire name of an operation kind. The only mapping used by every adapter and by the audit.</summary>
    public static string KindText(OperationKind kind) => kind switch
    {
        OperationKind.Configure => "configure",
        OperationKind.Validate => "validate",
        OperationKind.RulesCheck => "rules-check",
        OperationKind.RulesUpdate => "rules-update",
        OperationKind.CertificatesRenew => "certificates-renew",
        OperationKind.Backup => "backup",
        OperationKind.Restore => "restore",
        OperationKind.Diagnostics => "diagnostics",
        OperationKind.Status => "status",
        _ => throw new ArgumentOutOfRangeException(nameof(kind)),
    };

    private static OperationReadResult Refused(FieldIssue issue) => new(null, [issue]);

    private static IReadOnlyList<FieldIssue> Order(List<FieldIssue> issues) =>
        issues.OrderBy(i => i.Field, StringComparer.Ordinal).ThenBy(i => i.Code, StringComparer.Ordinal).ToArray();
}

/// <summary>Exit status and HTTP status for each outcome. Both adapters use this table, so they agree.</summary>
public static class OperationExit
{
    public static int Code(OperationOutcome outcome) => outcome switch
    {
        OperationOutcome.Succeeded => 0,
        OperationOutcome.Invalid => 2,
        OperationOutcome.Denied => 3,
        OperationOutcome.Conflict => 4,
        OperationOutcome.Pending => 5,
        OperationOutcome.Unavailable => 6,
        OperationOutcome.Interrupted => 7,
        _ => throw new ArgumentOutOfRangeException(nameof(outcome)),
    };

    public static int HttpStatus(OperationOutcome outcome) => outcome switch
    {
        OperationOutcome.Succeeded => 200,
        OperationOutcome.Invalid => 422,
        OperationOutcome.Denied => 403,
        OperationOutcome.Conflict => 409,
        OperationOutcome.Pending => 202,
        OperationOutcome.Unavailable => 503,
        OperationOutcome.Interrupted => 500,
        _ => throw new ArgumentOutOfRangeException(nameof(outcome)),
    };
}
