using System.Text.Json.Serialization;

namespace CyberAus.OpenWAF;

/// <summary>A stable field identifier and reason code. Never carries the submitted value.</summary>
public sealed record FieldIssue(string Field, string Code);

/// <summary>A parsed value, or why it was refused.</summary>
public sealed record SetupReadResult<T>(T? Value, IReadOnlyList<FieldIssue> Issues) where T : class
{
    public IReadOnlyList<string> Codes => [.. Issues.Select(issue => issue.Code).Distinct().Order(StringComparer.Ordinal)];
}

public enum SetupStep { Welcome, Secure, Website, Certificates, Protection, Review, Activate }

public enum CertificateMode { Acme, Stored, Import, Private }

public enum CertificateRenewal { Automatic, Manual }

public enum PrivateIssuer { InternalCa, SelfSigned }

/// <summary>Card values. A draft may hold some of them; publication needs all.</summary>
public sealed record WebsiteSettings
{
    public string? PublicHostname { get; init; }
    public string? OriginAddress { get; init; }
    public int? OriginPort { get; init; }
    public string? ExpectedName { get; init; }
    public string? TrustReference { get; init; }
    public string? ApplicationProfile { get; init; }
    public IReadOnlyList<string> TrustedProxies { get; init; } = [];
}

/// <summary>A choice and a scoped handle. There is no member that could hold key bytes.</summary>
public sealed record CertificateSettings
{
    public CertificateMode? Mode { get; init; }
    public string? Reference { get; init; }
    public string? Challenge { get; init; }
    public CertificateRenewal? Renewal { get; init; }
    public PrivateIssuer? PrivateIssuer { get; init; }
}

/// <summary>A request for a scoped exception. It grants nothing: approval is a signed policy.</summary>
public sealed record PolicyException(
    [property: JsonRequired] string Owner,
    [property: JsonRequired] string Reason,
    [property: JsonRequired] string Route,
    [property: JsonRequired] int RuleId,
    [property: JsonRequired] DateTimeOffset ExpiresAt);

public sealed record ProtectionSettings
{
    public string? PolicyId { get; init; }
    public string? PolicyVersion { get; init; }
    public int? BodyBytes { get; init; }
    public int? ConnectSeconds { get; init; }
    public int? ReadSeconds { get; init; }
    public int? RequestsPerSecond { get; init; }
    public int? Burst { get; init; }
    public IReadOnlyList<PolicyException> Exceptions { get; init; } = [];
}

/// <summary>Everything an operator may submit. Identity and permissions are derived on the server.</summary>
public sealed record SetupInputs
{
    public WebsiteSettings? Website { get; init; }
    public CertificateSettings? Certificate { get; init; }
    public ProtectionSettings? Protection { get; init; }
}

/// <summary>A saved draft. It conveys no authority to publish.</summary>
public sealed record SetupDraft(
    [property: JsonRequired] string SchemaVersion,
    [property: JsonRequired] string DraftId,
    [property: JsonRequired] string InstallationId,
    [property: JsonRequired] string SiteId,
    [property: JsonRequired] string OwnerScope,
    [property: JsonRequired] string ExpectedActiveRevision,
    [property: JsonRequired] int DraftVersion,
    [property: JsonRequired] SetupStep LastValidStep,
    [property: JsonRequired] string ContentDigest,
    [property: JsonRequired] SetupInputs Inputs);

public enum CheckStatus { Pending, Running, Passed, Failed, Inconclusive, Unavailable }

public sealed record ValidationCheck(
    [property: JsonRequired] string Id,
    [property: JsonRequired] CheckStatus Status,
    [property: JsonRequired] IReadOnlyList<FieldIssue> Issues);

/// <summary>The server's judgement of one draft version. A browser copy never authorises Apply.</summary>
public sealed record ValidationResult(
    [property: JsonRequired] string SchemaVersion,
    [property: JsonRequired] string DraftId,
    [property: JsonRequired] int DraftVersion,
    [property: JsonRequired] string CandidateDigest,
    [property: JsonRequired] string BaseRevision,
    [property: JsonRequired] string PolicyVersion,
    [property: JsonRequired] string TrustVersion,
    [property: JsonRequired] DateTimeOffset CheckedAt,
    [property: JsonRequired] DateTimeOffset ExpiresAt,
    [property: JsonRequired] IReadOnlyList<ValidationCheck> Checks)
{
    /// <summary>True only when every check passed, for exactly these inputs, and the result is current.</summary>
    public bool IsCurrentPass(SetupDraft draft, string activeRevision, string policyVersion, string trustVersion,
        DateTimeOffset now) =>
        draft.DraftId == DraftId && draft.DraftVersion == DraftVersion
        && draft.ExpectedActiveRevision == BaseRevision && activeRevision == BaseRevision
        && policyVersion == PolicyVersion && trustVersion == TrustVersion
        && now >= CheckedAt && now < ExpiresAt
        && Checks.Count > 0 && Checks.All(check => check.Status == CheckStatus.Passed);
}

public enum ActivationPhase { Recorded, Requested, Applied, Verified, Refused, Isolated, Indeterminate }

public enum RecoveryOutcome { None, Restored, Isolated, Unknown }

public sealed record ActivationOperation(
    [property: JsonRequired] string SchemaVersion,
    [property: JsonRequired] string OperationId,
    [property: JsonRequired] string DraftId,
    [property: JsonRequired] string RequestDigest,
    [property: JsonRequired] string CallerScope,
    [property: JsonRequired] string PreviousRevision,
    [property: JsonRequired] string CandidateRevision,
    [property: JsonRequired] ActivationPhase Phase,
    [property: JsonRequired] RecoveryOutcome Recovery)
{
    public string? ObservedRevision { get; init; }
    public string? ErrorCode { get; init; }

    /// <summary>sha256 of the candidate bytes handed to 001. Reconciliation compares against it.</summary>
    public string? CandidateDigest { get; init; }
}

/// <summary>A changed field. References are reported as changed without their values.</summary>
public sealed record SetupChange(
    [property: JsonRequired] string Field, string? Before, string? After, [property: JsonRequired] bool Masked);

public sealed record EvidenceTime(
    [property: JsonRequired] string Check, [property: JsonRequired] DateTimeOffset ObservedAt);

public sealed record SetupSummary(
    [property: JsonRequired] string SchemaVersion,
    [property: JsonRequired] string DraftId,
    [property: JsonRequired] int DraftVersion,
    [property: JsonRequired] IReadOnlyList<SetupChange> Changes,
    [property: JsonRequired] IReadOnlyList<string> ManagementLinks,
    [property: JsonRequired] IReadOnlyList<EvidenceTime> EvidenceTimes,
    [property: JsonRequired] IReadOnlyList<string> OutstandingActions);
