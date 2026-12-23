using System.Security.Cryptography;
using System.Text;
using CyberAus.OpenWAF;

namespace CyberAus.OpenWAF.Services;

/// <summary>
/// The one implementation of the consolidated operations, called by the CLI and the private API. Order of
/// calls for every operation: scope and grant (local), idempotency ledger, live revision, recovery evidence,
/// dispatch, ledger completion, audit. A refusal before the ledger makes no destination call except audit.
/// </summary>
public sealed class ConsolidatedOperationService(
    IActiveRevisionSource revisions,
    IRecoveryDestination recovery,
    IOperationLedger ledger,
    IRuleUpdateDestination rules,
    IConfigurationDestination configuration,
    IHostOperations host,
    IAuditDestination audit,
    Func<DateTimeOffset> clock,
    Func<string> correlation)
{
    public async Task<OperationResult> ExecuteAsync(OperationRequest request, CallerContext caller, CancellationToken ct)
    {
        var correlationId = correlation();
        if (ct.IsCancellationRequested)
        {
            return Result(request, correlationId, OperationOutcome.Interrupted, null);
        }

        if (!caller.Scopes.Contains(RequiredScope(request.Kind), StringComparer.Ordinal)
            || caller.GrantExpiresAt <= clock())
        {
            return await FinishAsync(request, correlationId, OperationOutcome.Denied, null, ct);
        }

        return IsMutating(request.Kind)
            ? await MutateAsync(request, caller, correlationId, ct)
            : await ReadAsync(request, correlationId, ct);
    }

    private async Task<OperationResult> ReadAsync(OperationRequest request, string correlationId, CancellationToken ct)
    {
        switch (request.Kind)
        {
            case OperationKind.Status:
            {
                var revision = await revisions.ActiveRevisionAsync(ct);
                return await FinishAsync(request, correlationId, OperationOutcome.Succeeded, revision, ct);
            }
            case OperationKind.Validate:
            {
                var revision = await revisions.ActiveRevisionAsync(ct);
                var outcome = await configuration.ValidateAsync(request, ct);
                return await FinishAsync(request, correlationId, outcome, revision, ct);
            }
            case OperationKind.RulesCheck:
            {
                var outcome = await rules.CheckAsync(ct);
                return await FinishAsync(request, correlationId, outcome, null, ct);
            }
            default:
                return await FinishAsync(request, correlationId, OperationOutcome.Unavailable, null, ct);
        }
    }

    private async Task<OperationResult> MutateAsync(
        OperationRequest request, CallerContext caller, string correlationId, CancellationToken ct)
    {
        var requestDigest = Digest(request);
        var entry = await ledger.BeginAsync(request.OperationId, requestDigest, ct);
        if (entry.State == LedgerState.Completed)
        {
            return await FinishAsync(request, correlationId, entry.Outcome ?? OperationOutcome.Interrupted, null, ct);
        }
        if (entry.State == LedgerState.Unresolved)
        {
            return await FinishAsync(request, correlationId, OperationOutcome.Pending, null, ct);
        }

        // Record the operation as unresolved before dispatching, so concurrent calls see it
        await ledger.RecordAsync(request.OperationId, requestDigest, ct);

        OperationOutcome outcome;
        string? observed = null;
        try
        {
            observed = await revisions.ActiveRevisionAsync(ct);
            if (request.ExpectedRevision is not null && request.ExpectedRevision != observed)
            {
                outcome = OperationOutcome.Conflict;
            }
            else if (NeedsRecovery(request.Kind) && !await recovery.HasEligibleRecoveryAsync(ct))
            {
                outcome = OperationOutcome.Unavailable;
            }
            else
            {
                outcome = await DispatchAsync(request, ct);
            }
        }
        catch (Exception)
        {
            // The dispatch may have reached its destination; the ledger keeps the operation unresolved.
            outcome = OperationOutcome.Interrupted;
        }

        await ledger.CompleteAsync(request.OperationId, outcome, ct);
        return await FinishAsync(request, correlationId, outcome, observed, ct);
    }

    private Task<OperationOutcome> DispatchAsync(OperationRequest request, CancellationToken ct) => request.Kind switch
    {
        OperationKind.RulesUpdate => rules.SubmitAsync(request.OperationId, request.ExpectedRevision!, request.Subject ?? "", ct),
        OperationKind.Configure => configuration.ValidateAsync(request, ct),
        _ => host.RunAsync(request, ct),
    };

    private async Task<OperationResult> FinishAsync(
        OperationRequest request, string correlationId, OperationOutcome outcome, string? observed, CancellationToken ct)
    {
        await audit.RecordAsync(new AuditRecord(
            correlationId, request.OperationId, request.Kind, request.Subject ?? "", outcome, clock()), ct);
        return Result(request, correlationId, outcome, observed);
    }

    private static OperationResult Result(OperationRequest request, string correlationId, OperationOutcome outcome, string? observed) =>
        new(OperationContract.SchemaVersion, request.OperationId, correlationId, request.Kind, outcome, [], observed);

    private static bool IsMutating(OperationKind kind) => kind is OperationKind.Configure or OperationKind.RulesUpdate
        or OperationKind.CertificatesRenew or OperationKind.Backup or OperationKind.Restore;

    private static bool NeedsRecovery(OperationKind kind) => kind is OperationKind.RulesUpdate
        or OperationKind.CertificatesRenew or OperationKind.Backup or OperationKind.Restore;

    private static string RequiredScope(OperationKind kind) => kind switch
    {
        OperationKind.Status => "status:read",
        OperationKind.Validate => "configure:read",
        OperationKind.Configure => "configure:write",
        OperationKind.RulesCheck => "rules:read",
        OperationKind.RulesUpdate => "rules:write",
        OperationKind.CertificatesRenew => "certificates:write",
        OperationKind.Backup or OperationKind.Restore => "host:recovery",
        OperationKind.Diagnostics => "diagnostics:read",
        _ => throw new ArgumentOutOfRangeException(nameof(kind)),
    };

    private static string Digest(OperationRequest request) =>
        "sha256:" + Convert.ToHexString(SHA256.HashData(Encoding.UTF8.GetBytes(OperationContract.Write(request)))).ToLowerInvariant();
}
