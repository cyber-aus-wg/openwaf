using CyberAus.OpenWAF;

namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

/// <summary>
/// FR-006-12 (WIZ-12). Sequences the eight cards over one authorised draft. The draft on the server decides which
/// steps are complete; a card opens only when every earlier step is. Card models are kept while the operator moves
/// about, so typed values survive Back, the timeline and an edit from Review.
/// </summary>
public sealed class SetupWizardViewModel
{
    private static readonly (SetupCard Card, string Slug)[] Slugs =
    [
        (SetupCard.Welcome, "welcome"), (SetupCard.Administrator, "secure"), (SetupCard.Website, "website"),
        (SetupCard.Certificate, "certificates"), (SetupCard.Protection, "protection"), (SetupCard.Review, "review"),
        (SetupCard.Verification, "activate"), (SetupCard.Completion, "complete"),
    ];

    private readonly ISetupServer server;
    private readonly Func<DateTimeOffset> clock;
    private readonly Func<string> newOperationId;
    private SetupViewModel sequence = new("none");
    private SetupSnapshot snapshot = SetupSnapshot.Lost(SetupAvailability.Unavailable);
    private ActivationOperation? operation;
    private readonly List<string> configured = [];

    public SetupWizardViewModel(ISetupServer server, Func<DateTimeOffset> clock, Func<string> newOperationId)
    {
        this.server = server;
        this.clock = clock;
        this.newOperationId = newOperationId;
        server.Lost += state => Availability = state;
    }

    public static string Slug(SetupCard card) => Slugs.First(item => item.Card == card).Slug;

    public static SetupCard? FromSlug(string? slug) =>
        Slugs.Where(item => item.Slug == slug).Select(item => (SetupCard?)item.Card).FirstOrDefault();

    public bool Loaded { get; private set; }

    public SetupAvailability Availability { get; private set; } = SetupAvailability.Ready;

    public SetupCard Card { get; private set; }

    public SetupDraft? Draft { get; private set; }

    /// <summary>Why the last request did not move on. Plain words; cleared by the next request.</summary>
    public string? Notice { get; private set; }

    public string? OperationId { get; private set; }

    /// <summary>Raised before an activation is sent, so that the page address can carry its identifier.</summary>
    public event Action<string>? ActivationStarting;

    public bool ReturnsToReview { get; private set; }

    /// <summary>Public names already served or applied in this visit. Setting up another site leaves them alone.</summary>
    public IReadOnlyList<string> ConfiguredHostnames => configured;

    public WelcomeViewModel? Welcome { get; private set; }

    public AdministratorViewModel? Administrator { get; private set; }

    public WebsiteViewModel? Website { get; private set; }

    public CertificateViewModel? Certificate { get; private set; }

    public ProtectionViewModel? Protection { get; private set; }

    public ReviewViewModel? Review { get; private set; }

    public VerificationViewModel? Verification { get; private set; }

    public CompletionViewModel? Completion { get; private set; }

    public bool ShowsContinue => Card is SetupCard.Website or SetupCard.Certificate
        || (Card == SetupCard.Verification && IsGreen(SetupCard.Verification));

    public bool IsGreen(SetupCard card) => sequence.IsGreen(card);

    public bool CanOpen(SetupCard card) => sequence.CanOpen(card);

    public async Task LoadAsync(string? operationId)
    {
        snapshot = await server.LoadAsync(operationId, CancellationToken.None);
        Availability = snapshot.Availability;
        Draft = snapshot.Draft;
        operation = snapshot.Operation;
        OperationId = operation?.OperationId;
        sequence = new(snapshot.Environment.ActiveRevision ?? "none");
        configured.Clear();
        configured.AddRange(snapshot.Environment.ConfiguredHostnames);
        Loaded = true;
        Judge();
    }

    /// <summary>Shows the requested card, or the earliest incomplete one when a step before it is not done.</summary>
    public Task<SetupCard> OpenAsync(SetupCard requested)
    {
        Judge();
        Card = sequence.CanOpen(requested) ? requested
            : SetupViewModel.Order.First(card => !sequence.IsGreen(card));
        if (Card == SetupCard.Review)
        {
            ReturnsToReview = false;
        }
        Notice = null;
        Build(Card);
        return Task.FromResult(Card);
    }

    /// <summary>Carries out an action from a card or the page. Returns the card to move to, or none.</summary>
    public async Task<SetupCard?> ActAsync(string action)
    {
        Notice = null;
        Judge();
        switch (action)
        {
            case "start" when Card == SetupCard.Welcome:
                return SetupCard.Administrator;
            case "resume" when Card == SetupCard.Welcome:
                return SetupViewModel.Order.Skip(1).First(card => card == SetupCard.Completion || !sequence.IsGreen(card));
            case "startAgain" when Card == SetupCard.Welcome:
                return await StartAgain();
            case "continue" when Card == SetupCard.Administrator:
                return SetupCard.Website;
            case "continue" when Card is SetupCard.Website or SetupCard.Certificate or SetupCard.Protection:
                return await SaveCardAsync(requireEvidence: true) ? Next(Card) : null;
            case "continue" when Card == SetupCard.Verification && IsGreen(SetupCard.Verification):
                return SetupCard.Completion;
            case "back" when Card != SetupCard.Welcome:
                return SetupViewModel.Order[SetupViewModel.Order.ToList().IndexOf(Card) - 1];
            case "save-exit":
                return await SaveCardAsync(requireEvidence: false) ? SetupCard.Welcome : null;
            case "return-review":
                return await SaveCardAsync(requireEvidence: true) ? SetupCard.Review : null;
            case "verify" when Card == SetupCard.Review:
                return SetupCard.Verification;
            case "edit-website":
                return SetupCard.Website;
            case "open:website":
                return EditFromReview(SetupCard.Website);
            case "open:certificate":
                return EditFromReview(SetupCard.Certificate);
            case "open:protection":
                return EditFromReview(SetupCard.Protection);
            case "another" when Card == SetupCard.Completion:
                return Another();
            default:
                Judge();
                return null;
        }
    }

    private SetupCard EditFromReview(SetupCard card)
    {
        ReturnsToReview = Card == SetupCard.Review;
        return card;
    }

    private static SetupCard Next(SetupCard card) =>
        SetupViewModel.Order[SetupViewModel.Order.ToList().IndexOf(card) + 1];

    private async Task<SetupCard?> StartAgain()
    {
        if (Draft is { } draft)
        {
            var discarded = await server.DiscardAsync(draft.DraftId, draft.DraftVersion, CancellationToken.None);
            if (discarded.Outcome != DraftOutcome.Ok)
            {
                Notice = "The draft could not be discarded.";
                return null;
            }
        }
        ForgetDraft();
        Build(SetupCard.Welcome);
        return SetupCard.Welcome;
    }

    private SetupCard Another()
    {
        if (Draft?.Inputs.Website?.PublicHostname is { } hostname && !configured.Contains(hostname))
        {
            configured.Add(hostname);
        }
        ForgetDraft();
        return SetupCard.Website;
    }

    private void ForgetDraft()
    {
        Draft = null;
        operation = null;
        OperationId = null;
        ReturnsToReview = false;
        Welcome = null;
        Website = null;
        Certificate = null;
        Protection = null;
        Review = null;
        Verification = null;
        Completion = null;
        Judge();
    }

    /// <summary>
    /// Saves what the current card holds. Moving on needs a tested connection or a usable certificate for a changed
    /// value; Save and exit keeps any complete value. Input that cannot be saved is reported, never dropped.
    /// </summary>
    private async Task<bool> SaveCardAsync(bool requireEvidence)
    {
        var inputs = Draft?.Inputs ?? new SetupInputs();
        switch (Card)
        {
            case SetupCard.Website when Website is { } website:
            {
                var typed = website.Input;
                if (Draft?.Inputs.Website is null && typed.PublicHostname.Length + typed.OriginAddress.Length == 0
                    && !requireEvidence)
                {
                    return true;
                }
                if (website.PublicHostname is null || website.ExpectedName is null || website.Errors.Any(
                        issue => website.Connection != ConnectionState.Failed))
                {
                    Notice = "These website settings cannot be saved yet. Correct them first.";
                    return false;
                }
                var settings = new WebsiteSettings
                {
                    PublicHostname = website.PublicHostname, OriginAddress = website.OriginAddress,
                    OriginPort = website.OriginPort, ExpectedName = website.ExpectedName,
                    TrustReference = "system", ApplicationProfile = "generic-https",
                };
                if (SetupJson.Write(settings) == SetupJson.Write(inputs.Website))
                {
                    return true;
                }
                if (requireEvidence && website.Connection != ConnectionState.Verified)
                {
                    Notice = "Test the connection before you continue.";
                    return false;
                }
                if (inputs.Website?.PublicHostname != settings.PublicHostname)
                {
                    Certificate = null;
                }
                return await Store(inputs with { Website = settings });
            }
            case SetupCard.Certificate when Certificate is { } certificate:
            {
                var chosen = certificate.Input.Settings;
                if (certificate.IssuedReference is { } reference)
                {
                    chosen = chosen with { Reference = reference };
                }
                if (inputs.Certificate is { } saved && saved.Mode == chosen.Mode
                    && (chosen.Reference is null || saved.Reference == chosen.Reference))
                {
                    return true;
                }
                if (requireEvidence && !certificate.Usable)
                {
                    Notice = "Finish the certificate before you continue.";
                    return false;
                }
                return chosen.Mode is null || await Store(inputs with { Certificate = chosen });
            }
            case SetupCard.Protection when Protection is { } protection:
            {
                if (!protection.IsEnabled("continue"))
                {
                    if (!requireEvidence && inputs.Protection is null)
                    {
                        return true;
                    }
                    Notice = "These protection settings cannot be saved yet. Correct them first.";
                    return false;
                }
                return SetupJson.Write(protection.Settings) == SetupJson.Write(inputs.Protection)
                    || await Store(inputs with { Protection = protection.Settings });
            }
            default:
                return true;
        }
    }

    private async Task<bool> Store(SetupInputs inputs)
    {
        var response = Draft is { } draft
            ? await server.SaveAsync(draft.DraftId, draft.DraftVersion, inputs, CancellationToken.None)
            : await server.CreateAsync(inputs, CancellationToken.None);
        if (response.Outcome != DraftOutcome.Ok || response.Draft is not { } stored)
        {
            Notice = response.Outcome == DraftOutcome.Conflict
                ? "This draft changed in another window. Reload to compare; your values are still here."
                : "The draft could not be saved. Your values are still here.";
            return false;
        }
        Accept(stored);
        return true;
    }

    /// <summary>A new draft version: earlier checks and operations no longer describe it.</summary>
    private void Accept(SetupDraft stored)
    {
        Draft = stored;
        operation = null;
        OperationId = null;
        Review = null;
        Verification = null;
        Completion = null;
        Judge();
    }

    private void Judge()
    {
        operation = Verification?.Operation ?? operation;
        var inputs = Draft?.Inputs;
        var website = SetupRules.IsComplete(inputs?.Website);
        var certificate = SetupRules.IsComplete(inputs?.Certificate);
        var protection = SetupRules.IsComplete(inputs?.Protection);
        var applied = Draft is not null && operation is { Phase: ActivationPhase.Applied or ActivationPhase.Verified };
        sequence.MarkGreen(SetupCard.Welcome, true);
        sequence.MarkGreen(SetupCard.Administrator, snapshot.Administrator is { } administrator
            && new AdministratorViewModel(administrator).State == AdministratorState.Verified);
        sequence.MarkGreen(SetupCard.Website, website);
        sequence.MarkGreen(SetupCard.Certificate, certificate);
        sequence.MarkGreen(SetupCard.Protection, protection);
        sequence.MarkGreen(SetupCard.Review, website && certificate && protection);
        sequence.MarkGreen(SetupCard.Verification, applied);
        sequence.MarkGreen(SetupCard.Completion, applied);
    }

    private void Build(SetupCard card)
    {
        var environment = snapshot.Environment;
        var inputs = Draft?.Inputs;
        switch (card)
        {
            case SetupCard.Welcome:
                Welcome = new(new(Draft is not null, Draft is not null, inputs?.Website?.PublicHostname, null, false));
                break;
            case SetupCard.Administrator:
                Administrator = new(snapshot.Administrator
                    ?? new AdministratorContext(false, false, false, false, null, clock()));
                break;
            case SetupCard.Website:
                Website ??= new(new(environment.Origins), server, new(
                    inputs?.Website?.PublicHostname ?? "", inputs?.Website?.OriginAddress ?? "",
                    inputs?.Website?.OriginPort?.ToString(System.Globalization.CultureInfo.InvariantCulture) ?? "",
                    inputs?.Website?.ExpectedName ?? ""));
                break;
            case SetupCard.Certificate:
                Certificate ??= new(new(inputs!.Website!.PublicHostname!, clock(), null), server, new(
                    inputs.Certificate ?? new() { Mode = CertificateMode.Acme, Challenge = "dns-01" }, ""));
                break;
            case SetupCard.Protection:
                Protection ??= new(new(environment.Policies, clock()), new(
                    inputs?.Protection?.PolicyId ?? ProtectionViewModel.DefaultProfile, inputs?.Protection ?? new()));
                break;
            case SetupCard.Review:
                Review = new(new(Draft!.DraftId, Draft.DraftVersion, Draft.Inputs, null, [], VerificationFollows: true),
                    new ReviewSaves(this));
                break;
            case SetupCard.Verification:
                Verification ??= new(new(Draft!.DraftId, Draft.DraftVersion, operation), server, server, () =>
                {
                    OperationId = newOperationId();
                    ActivationStarting?.Invoke(OperationId);
                    return OperationId;
                });
                break;
            case SetupCard.Completion:
                Completion = new(new(Draft!.Inputs.Website!.PublicHostname!, operation?.ObservedRevision,
                    TrafficState.AwaitingTraffic, false, ["/"], Draft.DraftId, Draft.DraftVersion));
                break;
        }
    }

    /// <summary>Saves made from the Review card become the wizard's draft.</summary>
    private sealed class ReviewSaves(SetupWizardViewModel wizard) : IDraftClient
    {
        public async Task<DraftResponse> SaveAsync(string draftId, int expectedVersion, SetupInputs inputs,
            CancellationToken cancellation)
        {
            var response = await wizard.server.SaveAsync(draftId, expectedVersion, inputs, cancellation);
            if (response.Outcome == DraftOutcome.Ok && response.Draft is { } stored)
            {
                wizard.Draft = stored;
                wizard.operation = null;
                wizard.Website = null;
                wizard.Certificate = null;
                wizard.Verification = null;
                wizard.Judge();
            }
            return response;
        }
    }
}
