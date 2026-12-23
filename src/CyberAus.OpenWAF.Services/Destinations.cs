using CyberAus.OpenWAF;

namespace CyberAus.OpenWAF.Services;

/// <summary>
/// The caller as an adapter established it. Scopes and expiry come from the adapter's own grant check, never
/// from request content. The service checks them again before any destination is called.
/// </summary>
public sealed record CallerContext(string Subject, IReadOnlyList<string> Scopes, DateTimeOffset GrantExpiresAt);

/// <summary>The active revision as the destination observes it. The caller never supplies it.</summary>
public interface IActiveRevisionSource
{
    Task<string> ActiveRevisionAsync(CancellationToken ct);
}

/// <summary>Whether an eligible recovery point exists for a change that would alter active state.</summary>
public interface IRecoveryDestination
{
    Task<bool> HasEligibleRecoveryAsync(CancellationToken ct);
}

public enum LedgerState { New, Completed, Unresolved }

/// <summary>
/// A durable record of an accepted mutating operation. Unresolved means a dispatch may have happened without a
/// known outcome: the operation must be reconciled before anything else is dispatched for it.
/// </summary>
public sealed record LedgerEntry(LedgerState State, OperationOutcome? Outcome);

public interface IOperationLedger
{
    Task<LedgerEntry> BeginAsync(string operationId, string requestDigest, CancellationToken ct);

    Task RecordAsync(string operationId, string requestDigest, CancellationToken ct);

    Task CompleteAsync(string operationId, OperationOutcome outcome, CancellationToken ct);
}

/// <summary>The 008 rule-update destination. Activation remains with 005; this only submits a candidate.</summary>
public interface IRuleUpdateDestination
{
    Task<OperationOutcome> CheckAsync(CancellationToken ct);

    Task<OperationOutcome> SubmitAsync(string operationId, string expectedRevision, string subject, CancellationToken ct);
}

/// <summary>The 006 configuration destination for validation of a draft or candidate.</summary>
public interface IConfigurationDestination
{
    Task<OperationOutcome> ValidateAsync(OperationRequest request, CancellationToken ct);
}

/// <summary>Host-only work (backup, restore, certificates, diagnostics). Available only through trusted host adapters.</summary>
public interface IHostOperations
{
    Task<OperationOutcome> RunAsync(OperationRequest request, CancellationToken ct);
}

public sealed record AuditRecord(
    string CorrelationId, string OperationId, OperationKind Kind, string Subject, OperationOutcome Outcome, DateTimeOffset At);

public interface IAuditDestination
{
    Task RecordAsync(AuditRecord record, CancellationToken ct);
}
