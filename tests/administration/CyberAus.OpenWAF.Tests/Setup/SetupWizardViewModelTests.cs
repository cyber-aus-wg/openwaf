using CyberAus.OpenWAF;
using CyberAus.OpenWAF.Web.ViewModels.Setup;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Setup;

// FR-006-12 (WIZ-12): the sequence over one authorised draft, with a server double.
public sealed class SetupWizardViewModelTests
{
    private static readonly DateTimeOffset Now = new(2026, 12, 23, 10, 0, 0, TimeSpan.Zero);

    private static async Task<SetupWizardViewModel> Loaded(FakeServer server, string? operationId = null)
    {
        var model = new SetupWizardViewModel(server, () => Now, () => "op-0123456789abcdef");
        await model.LoadAsync(operationId);
        return model;
    }

    private static async Task<SetupWizardViewModel> OnTestedWebsite(FakeServer server)
    {
        var model = await Loaded(server);
        await model.OpenAsync(SetupCard.Website);
        model.Website!.Edit(new("shop.example.com.au", "web01.example.com.au", "443", ""));
        await model.Website.TestConnectionAsync();
        return model;
    }

    [Fact]
    public async Task ACardBehindAnIncompleteStepOpensTheEarliestOne()
    {
        var model = await Loaded(new FakeServer());

        Assert.Equal(SetupCard.Website, await model.OpenAsync(SetupCard.Review));
    }

    [Fact]
    public async Task ContinueSavesOneDraftAndRepeatingItSavesNothingMore()
    {
        var server = new FakeServer();
        var model = await OnTestedWebsite(server);

        Assert.Equal(SetupCard.Certificate, await model.ActAsync("continue"));
        await model.OpenAsync(SetupCard.Website);
        await model.ActAsync("continue");

        Assert.Equal(1, server.Creates);
        Assert.Equal(0, server.Saves);
    }

    [Fact]
    public async Task AnUntestedChangeDoesNotContinue()
    {
        var server = new FakeServer();
        var model = await Loaded(server);
        await model.OpenAsync(SetupCard.Website);
        model.Website!.Edit(new("shop.example.com.au", "web01.example.com.au", "443", ""));

        Assert.Null(await model.ActAsync("continue"));
        Assert.NotNull(model.Notice);
        Assert.Equal(0, server.Creates);
    }

    [Fact]
    public async Task SaveAndExitKeepsAnUntestedButCompleteWebsite()
    {
        var server = new FakeServer();
        var model = await Loaded(server);
        await model.OpenAsync(SetupCard.Website);
        model.Website!.Edit(new("shop.example.com.au", "web01.example.com.au", "443", ""));

        Assert.Equal(SetupCard.Welcome, await model.ActAsync("save-exit"));
        Assert.Equal(1, server.Creates);
    }

    [Fact]
    public async Task SaveAndExitKeepsTheOperatorOnTheCardWhenTheInputCannotBeSaved()
    {
        var server = new FakeServer();
        var model = await Loaded(server);
        await model.OpenAsync(SetupCard.Website);
        model.Website!.Edit(new("shop.example.com.au", "", "443", ""));

        Assert.Null(await model.ActAsync("save-exit"));
        Assert.NotNull(model.Notice);
    }

    [Fact]
    public async Task AFailedSaveDoesNotAdvance()
    {
        var server = new FakeServer { Outcome = DraftOutcome.Unavailable };
        var model = await OnTestedWebsite(server);

        Assert.Null(await model.ActAsync("continue"));
        Assert.NotNull(model.Notice);
    }

    [Fact]
    public async Task ALostSessionDropsTheDraftFromView()
    {
        var model = await Loaded(new FakeServer { Availability = SetupAvailability.SessionEnded });

        Assert.Equal(SetupAvailability.SessionEnded, model.Availability);
        Assert.Null(model.Draft);
    }

    [Fact]
    public async Task ReviewOfACompleteDraftOffersVerificationAndAnOperationReadOnLoadIsNotOfferedAgain()
    {
        var server = new FakeServer { Draft = Complete(), Operation = Operation(ActivationPhase.Requested) };
        var model = await Loaded(server, "op-0123456789abcdef");

        Assert.Equal(SetupCard.Verification, await model.OpenAsync(SetupCard.Verification));
        Assert.DoesNotContain(model.Verification!.Actions, action => action.Id == "activate");
    }

    private static SetupDraft Complete()
    {
        var inputs = new SetupInputs
        {
            Website = new()
            {
                PublicHostname = "shop.example.com.au", OriginAddress = "web01.example.com.au", OriginPort = 443,
                ExpectedName = "web01.example.com.au", TrustReference = "system", ApplicationProfile = "generic-https",
            },
            Certificate = new() { Mode = CertificateMode.Import, Reference = "secret:tls/web01" },
            Protection = new() { PolicyId = "standard", PolicyVersion = "1" },
        };
        return Draft(inputs, 1);
    }

    private static SetupDraft Draft(SetupInputs inputs, int version) => new("1.0.0",
        "draft-0123456789abcdef0123456789abcdef", "fixture-a", "site-a", "admin-a", "revision-a", version,
        SetupRules.FindLastStep(inputs), SetupRules.ComputeContentDigest("site-a", "revision-a", inputs), inputs);

    private static ActivationOperation Operation(ActivationPhase phase) => new("1.0.0", "op-0123456789abcdef",
        "draft-0123456789abcdef0123456789abcdef", "", "admin-a", "revision-a", "revision-b", phase, RecoveryOutcome.None);

    private sealed class FakeServer : ISetupServer
    {
        public SetupAvailability Availability { get; init; } = SetupAvailability.Ready;
        public DraftOutcome Outcome { get; init; } = DraftOutcome.Ok;
        public SetupDraft? Draft { get; set; }
        public ActivationOperation? Operation { get; init; }
        public int Creates { get; private set; }
        public int Saves { get; private set; }

#pragma warning disable CS0067
        public event Action<SetupAvailability>? Lost;
#pragma warning restore CS0067

        public Task<SetupSnapshot> LoadAsync(string? operationId, CancellationToken cancellation) => Task.FromResult(
            Availability != SetupAvailability.Ready ? SetupSnapshot.Lost(Availability)
                : new SetupSnapshot(Availability, new(true, true, true, true, Now.AddHours(1), Now), Draft, Operation,
                    new("revision-a", [new("web01.example.com.au", 443)],
                        [new("standard", "1", new(1, 1, 1), new(2, 2, 2))], [])));

        public Task<DraftResponse> CreateAsync(SetupInputs inputs, CancellationToken cancellation)
        {
            if (Outcome != DraftOutcome.Ok) return Task.FromResult(new DraftResponse(Outcome, null, []));
            Creates++;
            Draft = SetupWizardViewModelTests.Draft(inputs, 1);
            return Task.FromResult(new DraftResponse(DraftOutcome.Ok, Draft, []));
        }

        public Task<DraftResponse> SaveAsync(string draftId, int expectedVersion, SetupInputs inputs, CancellationToken cancellation)
        {
            Saves++;
            Draft = SetupWizardViewModelTests.Draft(inputs, expectedVersion + 1);
            return Task.FromResult(new DraftResponse(DraftOutcome.Ok, Draft, []));
        }

        public Task<DraftResponse> DiscardAsync(string draftId, int expectedVersion, CancellationToken cancellation) =>
            Task.FromResult(new DraftResponse(DraftOutcome.Ok, null, []));

        public Task<ConnectionCheck> CheckAsync(WebsiteSettings settings, CancellationToken cancellation) =>
            Task.FromResult(new ConnectionCheck(true, null));

        public Task<IssuanceReply> RequestAsync(IssuanceRequest request, CancellationToken cancellation) =>
            Task.FromResult(new IssuanceReply(IssuanceStatus.Issued, "secret:tls/web01", null));

        public Task<IssuanceReply> StatusAsync(string handle, CancellationToken cancellation) =>
            Task.FromResult(new IssuanceReply(IssuanceStatus.Pending, handle, null));

        public Task<ValidationResult> ValidateAsync(string draftId, int draftVersion, CancellationToken cancellation) =>
            throw new SetupUnavailableException("CHECKS_UNAVAILABLE");

        public Task<ActivationOperation> ActivateAsync(string operationId, string draftId, string candidateDigest,
            string expectedRevision, CancellationToken cancellation) => throw new SetupUnavailableException("NOT_BUILT");

        public Task<ActivationOperation> OperationAsync(string operationId, CancellationToken cancellation) =>
            Task.FromResult(Operation!);
    }
}
