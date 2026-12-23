using System.Globalization;

namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

/// <summary>What the welcome card shows. A draft owned by someone else is treated as absent.</summary>
public enum WelcomeMode { New, Resume, EnrolmentExpired }

public sealed record WelcomeContext(
    bool HasDraft, bool DraftOwnedByCaller, string? WebsiteName, DateTimeOffset? SavedAt, bool EnrolmentExpired);

/// <summary>
/// WIZ-03. Offers only the actions valid for the state. Starting again discards the draft and nothing else:
/// it cannot reset an active site, regenerate keys or reopen enrolment.
/// </summary>
public sealed class WelcomeViewModel
{
    private readonly WelcomeContext context;
    private readonly bool draftVisible;

    public WelcomeViewModel(WelcomeContext context)
    {
        this.context = context;
        draftVisible = context.HasDraft && context.DraftOwnedByCaller;
        Mode = context.EnrolmentExpired ? WelcomeMode.EnrolmentExpired
            : draftVisible ? WelcomeMode.Resume
            : WelcomeMode.New;

        Errors = Mode == WelcomeMode.EnrolmentExpired
            ? [new("enrolment", "ENROLMENT_EXPIRED",
                "This enrolment has expired, so setup cannot start on this appliance. "
                + "Ask the operator to reissue the enrolment locally on the appliance, then reload this page.")]
            : [];

        List<CardAction> actions = [];
        switch (Mode)
        {
            case WelcomeMode.New:
                actions.Add(new("start", "Get started", true));
                break;
            case WelcomeMode.Resume:
                actions.Add(new("resume", "Resume setup", true));
                actions.Add(new("startAgain", "Start again…", true));
                break;
            case WelcomeMode.EnrolmentExpired when draftVisible:
                actions.Add(new("startAgain", "Start again…", true));
                break;
        }
        actions.Add(new("guide", "Setup guide", true));
        Actions = actions;
    }

    public WelcomeMode Mode { get; }

    public IReadOnlyList<CardIssue> Errors { get; }

    public IReadOnlyList<CardAction> Actions { get; }

    public string? ResumeSummary => Mode == WelcomeMode.Resume && context.SavedAt is { } saved
        ? $"{context.WebsiteName} · saved {saved.UtcDateTime.ToString("yyyy-MM-dd HH:mm", CultureInfo.InvariantCulture)} UTC"
        : null;

    public bool StartAgainConfirmationRequired => IsEnabled("startAgain");

    public bool CanResetActiveSite => false;

    public bool CanRegenerateKeys => false;

    public bool ReopensEnrolment => false;

    public bool IsEnabled(string id) => Actions.Any(action => action.Id == id && action.Enabled);
}
