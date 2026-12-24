using CyberAus.OpenWAF;

namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

/// <summary>Runs the validation checks for a draft version. The server holds the verdict; the card only shows it.</summary>
public interface IValidationClient
{
    Task<ValidationResult> ValidateAsync(string draftId, int draftVersion, CancellationToken cancellation);
}

/// <summary>Requests one controlled activation and reads an operation back. Nothing here is retried by the card.</summary>
public interface IActivationClient
{
    Task<ActivationOperation> ActivateAsync(string operationId, string draftId, string candidateDigest,
        string expectedRevision, CancellationToken cancellation);

    Task<ActivationOperation> OperationAsync(string operationId, CancellationToken cancellation);
}

/// <summary>The activation operation already known for this draft, read from the activation status when the card opens.</summary>
public sealed record VerificationContext(string DraftId, int DraftVersion, ActivationOperation? Operation = null);

/// <summary>
/// WIZ-09 (FR-006-09). Activation needs every check passed on the current result. Validation runs once per
/// click. A lost activation reply is reconciled by its operation ID and is never sent again. "Applied" and
/// "independently verified" are reported as different outcomes.
/// </summary>
public sealed class VerificationViewModel
{
    private static readonly (string Id, string Label)[] Order =
    [
        ("configuration", "Configuration and signatures"),
        ("connection", "Server connection and certificates"),
        ("allowed-request", "Allowed request reached the intended test origin"),
        ("denial", "Expected denial and independent receipt check"),
        ("audit", "Audit delivery"),
    ];

    private readonly VerificationContext context;
    private readonly IValidationClient validation;
    private readonly IActivationClient activation;
    private readonly Func<string> newOperationId;
    private ValidationResult? last;
    private bool validating;
    private bool validationUnknown;
    private bool validationUnavailable;
    private bool activating;
    private bool activationUnknown;
    private string? operationId;
    private ActivationOperation? operation;

    public VerificationViewModel(VerificationContext context, IValidationClient validation,
        IActivationClient activation, Func<string> newOperationId)
    {
        this.context = context;
        this.validation = validation;
        this.activation = activation;
        this.newOperationId = newOperationId;
        operation = context.Operation;
        Recompute();
    }

    public VerificationContext Context => context;

    /// <summary>The activation operation known for this draft, if any.</summary>
    public ActivationOperation? Operation => operation;

    public IValidationClient Validation => validation;

    public IActivationClient Activation => activation;

    public Func<string> NewOperationId => newOperationId;

    public IReadOnlyList<ValidationCheck> Checks { get; private set; } = [];

    public IReadOnlyList<CardIssue> Errors { get; private set; } = [];

    public IReadOnlyList<CardAction> Actions { get; private set; } = [];

    public bool CanActivate { get; private set; }

    public string? Outcome { get; private set; }

    public async Task RunValidationAsync()
    {
        if (validating)
        {
            return;
        }
        validating = true;
        Recompute();
        try
        {
            last = await validation.ValidateAsync(context.DraftId, context.DraftVersion, CancellationToken.None);
            validationUnknown = false;
        }
        catch (SetupUnavailableException)
        {
            validationUnavailable = true;
        }
        catch (Exception)
        {
            validationUnknown = true;
        }
        finally
        {
            validating = false;
            Recompute();
        }
    }

    public async Task ActivateAsync()
    {
        if (activating || !CanActivate || last is null)
        {
            return;
        }
        activating = true;
        operationId = newOperationId();
        Recompute();
        try
        {
            operation = await activation.ActivateAsync(operationId, context.DraftId, last.CandidateDigest,
                last.BaseRevision, CancellationToken.None);
            activationUnknown = false;
        }
        catch (Exception)
        {
            activationUnknown = true;
        }
        finally
        {
            activating = false;
            Recompute();
        }
    }

    public async Task ReconcileAsync()
    {
        if (!activationUnknown || operationId is null)
        {
            return;
        }
        try
        {
            operation = await activation.OperationAsync(operationId, CancellationToken.None);
            activationUnknown = false;
        }
        catch (Exception)
        {
            activationUnknown = true;
        }
        Recompute();
    }

    public bool IsEnabled(string id) => Actions.Any(action => action.Id == id && action.Enabled);

    private void Recompute()
    {
        var statuses = Order.Select(item => (item.Id, Status: validating ? CheckStatus.Running
            : validationUnknown ? CheckStatus.Inconclusive
            : last?.Checks.FirstOrDefault(check => check.Id == item.Id)?.Status ?? CheckStatus.Pending)).ToList();
        Checks = [.. statuses.Select(item => new ValidationCheck(item.Id, item.Status, []))];

        CanActivate = !validating && last is not null && !validationUnknown && operation is null && !activationUnknown
            && !activating && statuses.All(item => item.Status == CheckStatus.Passed);

        List<CardIssue> issues = [];
        if (validationUnavailable)
        {
            issues.Add(new("checks", "CHECKS_UNAVAILABLE",
                "The checks cannot run on this appliance yet, so activation is not offered."));
        }
        if (validationUnknown)
        {
            issues.Add(new("checks", "VALIDATION_UNKNOWN",
                "No reply arrived for the checks. Nothing is sent again automatically; run the checks again."));
        }
        foreach (var failed in statuses.Where(item => item.Status == CheckStatus.Failed))
        {
            issues.Add(new($"checks.{failed.Id}", "CHECK_FAILED",
                Order.First(item => item.Id == failed.Id).Label + " did not pass. Retry the failed check."));
        }
        if (activationUnknown)
        {
            issues.Add(new("activation", "INDETERMINATE",
                "The activation reply was lost. Check the operation status; the activation is not sent again."));
        }
        if (operation?.ErrorCode is { } errorCode)
        {
            issues.Add(errorCode == "ORIGIN_NOT_APPROVED"
                ? new("activation", errorCode,
                    "This server address and port are not in the approved network matrix, so the host refused the "
                    + "activation. An operator adds them to the matrix first; this wizard cannot add one.")
                : new("activation", errorCode, "The activation did not complete as planned."));
        }
        Errors = issues;

        // An activation that is already requested or recorded is shown once. Activate is not offered for it at all.
        var requested = operation is { Phase: ActivationPhase.Recorded or ActivationPhase.Requested };
        Outcome = requested
            ? "Activation already requested. Its result will appear here; it is not sent again."
            : operation is null ? null : OutcomeText(operation);

        List<CardAction> actions = [new("runChecks", last is null ? "Run checks" : "Retry failed check", !validating)];
        if (activationUnknown)
        {
            actions.Add(new("reconcile", "Check operation status", true));
        }
        if (!requested)
        {
            actions.Add(new("activate", "Activate protection", CanActivate));
        }
        Actions = actions;
    }

    private static string OutcomeText(ActivationOperation operation) => operation.Phase switch
    {
        ActivationPhase.Verified => $"Applied and independently verified: revision {operation.ObservedRevision ?? operation.CandidateRevision}.",
        ActivationPhase.Applied => "Applied, not yet independently verified.",
        ActivationPhase.Isolated or ActivationPhase.Refused when operation.Recovery == RecoveryOutcome.Restored =>
            $"Restored the previous revision {operation.ObservedRevision}. The new revision was not kept.",
        ActivationPhase.Isolated => "The route was isolated. Follow the recovery instructions shown here.",
        ActivationPhase.Refused => "Refused: the active revision is unchanged.",
        ActivationPhase.Indeterminate => "The outcome is unknown. Check the operation status.",
        _ => "Activation is in progress.",
    };
}
