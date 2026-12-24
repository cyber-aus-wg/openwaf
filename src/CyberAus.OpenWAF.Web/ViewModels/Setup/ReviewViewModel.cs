using CyberAus.OpenWAF;

namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

/// <summary>Saves a working copy under the draft version the operator last saw. The server judges the copy.</summary>
public interface IDraftClient
{
    Task<DraftResponse> SaveAsync(string draftId, int expectedVersion, SetupInputs inputs, CancellationToken cancellation);
}

public sealed record ReviewRow(string Label, string Value, SetupStep Step);

/// <summary>The saved draft, the live site it would change, and the validation checks last seen for it.</summary>
public sealed record ReviewContext(
    string DraftId, int Version, SetupInputs Committed, SetupInputs? Active, IReadOnlyList<ValidationCheck> Checks, bool VerificationFollows = false);

/// <summary>
/// FR-006-08 (WIZ-08). Review shows the saved draft without secret values. Edit works on a copy; Cancel restores
/// the saved draft exactly; a save that changes anything invalidates every check it had passed.
/// </summary>
public sealed class ReviewViewModel
{
    private readonly string draftId;
    private readonly IDraftClient client;
    private readonly bool verificationFollows;
    private IReadOnlyList<ValidationCheck> checks;
    private string? conflictMessage;
    private string? stateCode;

    public ReviewViewModel(ReviewContext context, IDraftClient client)
    {
        draftId = context.DraftId;
        this.client = client;
        verificationFollows = context.VerificationFollows;
        Committed = context.Committed;
        Working = context.Committed;
        Version = context.Version;
        Active = context.Active;
        checks = context.Checks;
        Recompute();
    }

    public SetupInputs Committed { get; private set; }

    public SetupInputs Working { get; private set; }

    public SetupInputs? Active { get; }

    public int Version { get; private set; }

    public SetupStep? EditingStep { get; private set; }

    public IReadOnlyList<ReviewRow> Rows { get; private set; } = [];

    public IReadOnlyList<SetupChange> Changes { get; private set; } = [];

    public IReadOnlyList<CardIssue> Errors { get; private set; } = [];

    public IReadOnlyList<string> StaleChecks { get; private set; } = [];

    public bool CanVerify { get; private set; }

    public void BeginEdit(SetupStep step)
    {
        EditingStep = step;
        Working = Committed;
        Recompute();
    }

    public void ChangeWorking(SetupInputs inputs)
    {
        Working = inputs;
        Recompute();
    }

    public void Cancel()
    {
        Working = Committed;
        EditingStep = null;
        conflictMessage = null;
        Recompute();
    }

    public async Task SaveAsync()
    {
        if (SetupJson.Write(Working) == SetupJson.Write(Committed))
        {
            EditingStep = null;
            Recompute();
            return;
        }

        var response = await client.SaveAsync(draftId, Version, Working, CancellationToken.None);
        switch (response.Outcome)
        {
            case DraftOutcome.Ok when response.Draft is { } saved:
                Committed = saved.Inputs;
                Working = saved.Inputs;
                Version = saved.DraftVersion;
                EditingStep = null;
                conflictMessage = null;
                stateCode = null;
                checks = [.. checks.Select(check => check.Status == CheckStatus.Passed ? check with { Status = CheckStatus.Pending } : check)];
                StaleChecks = [.. checks.Where(check => check.Status == CheckStatus.Pending).Select(check => check.Id)
                    .Order(StringComparer.Ordinal)];
                break;
            case DraftOutcome.Conflict:
                conflictMessage = "CONFLICT";
                stateCode = "CONFLICT";
                break;
            default:
                stateCode = response.Outcome.ToString().ToUpperInvariant();
                break;
        }
        Recompute();
    }

    private void Recompute()
    {
        var committed = Committed;
        Rows =
        [
            new("Public address", committed.Website?.PublicHostname ?? "Not set", SetupStep.Website),
            new("Internal server", committed.Website?.OriginAddress is { } address
                ? $"{address} · HTTPS {committed.Website.OriginPort}" : "Not set", SetupStep.Website),
            new("Certificate", CertificateLabel(committed.Certificate), SetupStep.Certificates),
            new("Protection", committed.Protection?.PolicyId is { } policy
                ? (policy == "standard" ? "Standard · Blocking" : policy) : "Not set", SetupStep.Protection),
        ];

        List<CardIssue> issues = [];
        if (!SetupRules.IsComplete(committed.Website))
        {
            issues.Add(new("website", "INCOMPLETE", "Finish the website settings."));
        }
        if (!SetupRules.IsComplete(committed.Certificate))
        {
            issues.Add(new("certificate", "INCOMPLETE", "Choose how visitors connect."));
        }
        if (!SetupRules.IsComplete(committed.Protection))
        {
            issues.Add(new("protection", "INCOMPLETE", "Choose a protection profile."));
        }
        if (conflictMessage is not null)
        {
            issues.Add(new("draft", "CONFLICT",
                "This draft changed in another window. Reload to compare changes; your edits are kept here."));
        }
        else if (stateCode is not null)
        {
            issues.Add(new("draft", stateCode, "The draft could not be saved. Your edits are kept here."));
        }
        Errors = issues;

        Changes = ComputeChanges();
        // Where the checks run on the next card, a complete saved draft may go there; activation still needs them.
        CanVerify = issues.Count == 0 && EditingStep is null
            && (verificationFollows || (checks.Count > 0 && checks.All(check => check.Status == CheckStatus.Passed)));
    }

    private IReadOnlyList<SetupChange> ComputeChanges()
    {
        if (Active is not { } live)
        {
            return [];
        }
        List<SetupChange> changes = [];
        void Add(string field, string? before, string? after, bool masked)
        {
            if (before != after)
            {
                changes.Add(masked
                    ? new(field, null, null, true)
                    : new(field, before, after, false));
            }
        }

        var web = Committed.Website;
        var activeWeb = live.Website;
        Add("website.publicHostname", activeWeb?.PublicHostname, web?.PublicHostname, false);
        Add("website.originAddress", activeWeb?.OriginAddress, web?.OriginAddress, false);
        Add("website.originPort", activeWeb?.OriginPort?.ToString(), web?.OriginPort?.ToString(), false);
        Add("website.expectedName", activeWeb?.ExpectedName, web?.ExpectedName, false);
        Add("website.trustReference", activeWeb?.TrustReference, web?.TrustReference, true);
        Add("certificate.mode", live.Certificate?.Mode?.ToString(), Committed.Certificate?.Mode?.ToString(), false);
        Add("certificate.reference", live.Certificate?.Reference, Committed.Certificate?.Reference, true);
        Add("protection.policyId", live.Protection?.PolicyId, Committed.Protection?.PolicyId, false);
        Add("protection.policyVersion", live.Protection?.PolicyVersion, Committed.Protection?.PolicyVersion, false);
        return changes;
    }

    private static string CertificateLabel(CertificateSettings? certificate) => certificate?.Mode switch
    {
        CertificateMode.Acme => "Automatic · Let’s Encrypt",
        CertificateMode.Stored => "Existing certificate",
        CertificateMode.Import => "Imported certificate",
        CertificateMode.Private => "Private website",
        _ => "Not set",
    };
}
