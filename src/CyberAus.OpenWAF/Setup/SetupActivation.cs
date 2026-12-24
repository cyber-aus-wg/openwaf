namespace CyberAus.OpenWAF;

// FR-006-10 (WIZ-10). The orchestration service: authorise, lock, compare, record intent, ask 001 once, verify, recover.

/// <summary>Accepted: a new operation was submitted. Existing: the key was already used with the same request.</summary>
public enum ActivationOutcome { Accepted, Existing, Denied, NotFound, Conflict, Invalid, Unavailable }

/// <summary>What the caller sends. OperationId is the idempotency key; ExpectedActiveRevision is the revision the caller saw.</summary>
public sealed record ActivationRequest(string OperationId, string DraftId, int DraftVersion, string ExpectedActiveRevision)
{
    /// <summary>The caller's reference for this request, joined to the operation's audit trail.</summary>
    public string? CorrelationId { get; init; }
}

public sealed record ActivationResponse(ActivationOutcome Outcome, ActivationOperation? Operation, IReadOnlyList<FieldIssue> Issues);

/// <summary>What the 001 host publishes for one operation (results/&lt;operationId&gt;.json). State is one of applied, refused, isolated, indeterminate.</summary>
public sealed record ActivationHostResult(string OperationId, string? ActiveRevision, string State, IReadOnlyList<string> Codes);

/// <summary>The request the service asks 001 to carry out. Candidate bytes are the complete site document.</summary>
public sealed record ActivationSubmission(
    string OperationId, string ExpectedActiveRevision, string CandidateRevision, string CandidateDigest, byte[] Candidate);

/// <summary>What the host reports now. ApprovedPolicies lists only policies with signed limits.</summary>
public sealed record HostStatusReading(
    string? ActiveRevision,
    SiteConfiguration? ActiveSite,
    IReadOnlyList<ApprovedOrigin> Origins,
    IReadOnlyList<string> TrustReferences,
    IReadOnlyList<ApprovedPolicy> Policies);

/// <summary>The 001 host seam. Submit may throw after the host has taken the request: the caller cannot know.</summary>
public interface IActivationHost
{
    HostStatusReading? Status();

    void Submit(ActivationSubmission submission);

    ActivationHostResult? Result(string operationId);

    /// <summary>Null when the host offers no restore for this revision.</summary>
    ActivationHostResult? Restore(string operationId, string revision);
}

/// <summary>Durable operation records, written before any irreversible effect.</summary>
public interface IActivationOperations
{
    ActivationOperation? Find(string operationId);

    void Save(ActivationOperation operation);
}

/// <summary>Deployment-wide exclusion for compare-and-publish. Null means the lock could not be taken.</summary>
public interface IDeploymentLock
{
    IDisposable? TryAcquire();
}

/// <summary>Audit trail (004). Unavailable audit refuses activation before any intent is recorded.</summary>
public interface IActivationAudit
{
    bool Available { get; }

    void Record(string operationId, string step, string code);

    /// <summary>Joins the reference given to a caller to the operation it started.</summary>
    void Correlate(string operationId, string correlationId)
    {
    }
}

public sealed class SetupActivationService(
    SetupDraftStore drafts,
    IActivationHost host,
    IActivationOperations operations,
    IDeploymentLock deployment,
    IActivationAudit audit,
    IReadOnlyList<string> applicationProfiles,
    Func<DateTimeOffset> clock)
{
    private const string NoRevision = "none";
    private static readonly System.Text.RegularExpressions.Regex OperationIdentifier =
        new("^[a-z0-9][a-z0-9-]{7,63}$", System.Text.RegularExpressions.RegexOptions.CultureInvariant);

    public ActivationResponse Activate(SetupPrincipal principal, ActivationRequest request)
    {
        if (!principal.IsAdministrator || principal.GrantExpiresAt <= clock())
        {
            return new(ActivationOutcome.Denied, null, []);
        }
        if (!OperationIdentifier.IsMatch(request.OperationId))
        {
            return new(ActivationOutcome.Invalid, null, [new("operationId", "INVALID_IDENTIFIER")]);
        }
        var owned = drafts.Read(principal, request.DraftId);
        if (owned.Draft is null)
        {
            return new(Map(owned.Outcome), null, owned.Issues);
        }

        using var held = deployment.TryAcquire();
        if (held is null)
        {
            return new(ActivationOutcome.Unavailable, null, [new("deployment", "LOCKED")]);
        }

        var digest = RequestDigest(request.DraftId, request.DraftVersion, request.ExpectedActiveRevision);
        var existing = operations.Find(request.OperationId);
        if (existing is not null)
        {
            // The same key with the same payload is the same operation; anything else is a conflict.
            return existing.RequestDigest == digest
                ? new(ActivationOutcome.Existing, existing, [])
                : new(ActivationOutcome.Conflict, existing, [new("operationId", "KEY_REUSED")]);
        }

        var current = drafts.Read(principal, request.DraftId);
        if (current.Draft is not { } draft)
        {
            return new(Map(current.Outcome), null, current.Issues);
        }
        if (draft.DraftVersion != request.DraftVersion)
        {
            return new(ActivationOutcome.Conflict, null, [new("draftVersion", "DRAFT_MOVED")]);
        }

        var live = host.Status();
        if (live is null)
        {
            return new(ActivationOutcome.Unavailable, null, [new("host", "STATUS_UNAVAILABLE")]);
        }
        if (live.ActiveRevision is null
            || live.ActiveRevision != request.ExpectedActiveRevision
            || draft.ExpectedActiveRevision != live.ActiveRevision)
        {
            return new(ActivationOutcome.Conflict, null, [new("expectedActiveRevision", "REVISION_CONFLICT")]);
        }
        if (live.ActiveRevision != NoRevision && live.ActiveSite is null)
        {
            // Without the served document the previous revision cannot be verified as a recovery target.
            return new(ActivationOutcome.Unavailable, null, [new("host", "ACTIVE_UNCONFIRMED")]);
        }

        var candidateRevision = CandidateRevision(request, draft.DraftVersion);
        var context = new SetupContext(live.ActiveRevision, live.Origins, live.TrustReferences,
            applicationProfiles, live.Policies, clock());
        var projected = SetupProjection.ToSiteConfiguration(draft, live.ActiveSite, candidateRevision, context);
        if (projected.Value is not { } candidate)
        {
            return new(ActivationOutcome.Invalid, null, projected.Issues);
        }
        var bytes = System.Text.Encoding.UTF8.GetBytes(SetupJson.Write(candidate));
        var candidateDigest = Digest(bytes);

        if (!audit.Available)
        {
            return new(ActivationOutcome.Unavailable, null, [new("audit", "UNAVAILABLE")]);
        }

        var operation = new ActivationOperation(SetupJson.SchemaVersion, request.OperationId, request.DraftId, digest,
            principal.Subject, live.ActiveRevision, candidateRevision, ActivationPhase.Recorded, RecoveryOutcome.None)
        {
            CandidateDigest = candidateDigest,
        };
        // Intent is durable before anything irreversible happens.
        operations.Save(operation);
        audit.Record(operation.OperationId, "intent", "RECORDED");
        if (request.CorrelationId is { } correlation)
        {
            audit.Correlate(operation.OperationId, correlation);
        }

        var submission = new ActivationSubmission(operation.OperationId, live.ActiveRevision, candidateRevision,
            candidateDigest, bytes);
        try
        {
            host.Submit(submission);
        }
        catch (Exception)
        {
            // The host may have taken the request. It is not sent again: the next call reconciles.
            return new(ActivationOutcome.Accepted, Save(operation with
            {
                Phase = ActivationPhase.Indeterminate, ErrorCode = "SUBMIT_INTERRUPTED",
            }, "indeterminate", "SUBMIT_INTERRUPTED"), []);
        }

        return new(ActivationOutcome.Accepted, Finish(operation, submitted: true), []);
    }

    /// <summary>Reads the operation and reconciles it with what the host reports. Never submits again.</summary>
    public ActivationResponse Reconcile(SetupPrincipal principal, string operationId)
    {
        if (!principal.IsAdministrator || principal.GrantExpiresAt <= clock())
        {
            return new(ActivationOutcome.Denied, null, []);
        }
        if (!OperationIdentifier.IsMatch(operationId))
        {
            return new(ActivationOutcome.Invalid, null, [new("operationId", "INVALID_IDENTIFIER")]);
        }
        using var held = deployment.TryAcquire();
        if (held is null)
        {
            return new(ActivationOutcome.Unavailable, null, [new("deployment", "LOCKED")]);
        }
        var operation = operations.Find(operationId);
        if (operation is null)
        {
            return new(ActivationOutcome.NotFound, null, []);
        }
        if (operation.Phase is ActivationPhase.Recorded or ActivationPhase.Requested or ActivationPhase.Indeterminate)
        {
            return new(ActivationOutcome.Existing, Finish(operation, submitted: operation.Phase == ActivationPhase.Requested), []);
        }
        return new(ActivationOutcome.Existing, operation, []);
    }

    /// <summary>
    /// Takes the host's published result and verifies what the host actually serves. The host runs
    /// asynchronously: an unanswered request that was handed over is Requested, not failed. An operation whose
    /// hand-over is unknown stays Indeterminate until it is reconciled.
    /// </summary>
    private ActivationOperation Finish(ActivationOperation operation, bool submitted)
    {
        var result = host.Result(operation.OperationId);
        if (result is null)
        {
            if (operation.Phase == ActivationPhase.Indeterminate)
            {
                return operation;
            }
            return submitted || operation.Phase == ActivationPhase.Requested
                ? Save(operation with { Phase = ActivationPhase.Requested, ErrorCode = null }, "requested", "HOST_PENDING")
                : Save(operation with { Phase = ActivationPhase.Indeterminate, ErrorCode = "HOST_PENDING" }, "indeterminate", "HOST_PENDING");
        }
        return result.State switch
        {
            "applied" => VerifySwitch(operation, result),
            "refused" => Save(operation with
            {
                Phase = ActivationPhase.Refused, ErrorCode = FirstCode(result), ObservedRevision = result.ActiveRevision,
                // The host switched, failed admission and put the previous revision back itself.
                Recovery = result.Codes.Contains("RESTORED") ? RecoveryOutcome.Restored : operation.Recovery,
            }, "refused", FirstCode(result)),
            "isolated" => Save(operation with
            {
                Phase = ActivationPhase.Isolated, Recovery = RecoveryOutcome.Isolated,
                ErrorCode = FirstCode(result), ObservedRevision = result.ActiveRevision,
            }, "isolated", FirstCode(result)),
            _ => Save(operation with
            {
                Phase = ActivationPhase.Indeterminate, ErrorCode = "RESULT_UNKNOWN",
            }, "indeterminate", "RESULT_UNKNOWN"),
        };
    }

    private ActivationOperation VerifySwitch(ActivationOperation operation, ActivationHostResult result)
    {
        var observed = host.Status()?.ActiveRevision;
        if (observed == operation.CandidateRevision)
        {
            return Save(operation with
            {
                Phase = ActivationPhase.Applied, ObservedRevision = observed, Recovery = RecoveryOutcome.None,
            }, "applied", "APPLIED");
        }

        // The switch did not hold. Restore the previous revision only when it is a known, served revision.
        if (operation.PreviousRevision == NoRevision)
        {
            return Save(operation with
            {
                Phase = ActivationPhase.Isolated, Recovery = RecoveryOutcome.Isolated,
                ErrorCode = "POST_SWITCH_FAILED", ObservedRevision = observed,
            }, "isolated", "POST_SWITCH_FAILED");
        }
        var restored = host.Restore(operation.OperationId, operation.PreviousRevision);
        if (restored is { State: "applied" } && restored.ActiveRevision == operation.PreviousRevision)
        {
            return Save(operation with
            {
                Phase = ActivationPhase.Refused, Recovery = RecoveryOutcome.Restored,
                ErrorCode = "POST_SWITCH_FAILED", ObservedRevision = restored.ActiveRevision,
            }, "restored", "POST_SWITCH_FAILED");
        }
        return Save(operation with
        {
            Phase = ActivationPhase.Isolated, Recovery = RecoveryOutcome.Isolated,
            ErrorCode = "POST_SWITCH_FAILED", ObservedRevision = observed,
        }, "isolated", "POST_SWITCH_FAILED");
    }

    private ActivationOperation Save(ActivationOperation operation, string step, string code)
    {
        operations.Save(operation);
        audit.Record(operation.OperationId, step, code);
        return operation;
    }

    private static string FirstCode(ActivationHostResult result) => result.Codes.FirstOrDefault() ?? "HOST_REPORTED";

    private static ActivationOutcome Map(DraftOutcome outcome) => outcome switch
    {
        DraftOutcome.Denied => ActivationOutcome.Denied,
        DraftOutcome.NotFound => ActivationOutcome.NotFound,
        DraftOutcome.Conflict => ActivationOutcome.Conflict,
        DraftOutcome.Invalid => ActivationOutcome.Invalid,
        _ => ActivationOutcome.Unavailable,
    };

    private static string RequestDigest(string draftId, int draftVersion, string expectedRevision) =>
        Digest(System.Text.Encoding.UTF8.GetBytes($"{draftId}|{draftVersion}|{expectedRevision}"));

    private static string CandidateRevision(ActivationRequest request, int draftVersion)
    {
        var seed = System.Text.Encoding.UTF8.GetBytes(
            $"{request.OperationId}|{request.DraftId}|{draftVersion}|{request.ExpectedActiveRevision}");
        return "rev-" + Convert.ToHexStringLower(System.Security.Cryptography.SHA256.HashData(seed))[..24];
    }

    private static string Digest(byte[] bytes) =>
        "sha256:" + Convert.ToHexStringLower(System.Security.Cryptography.SHA256.HashData(bytes));
}
