using CyberAus.OpenWAF;
using CyberAus.OpenWAF.Web.ViewModels.Setup;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Setup;

// FR-006-08 (WIZ-08): review shows masked changes, edits restore exactly on cancel, and saves invalidate checks.
public sealed class ReviewViewModelTests
{
    private const string Canary = "secret:trust/canary-key-material";

    private static SetupInputs Inputs(string hostname = "www.example.com.au", string trust = "secret:trust/web01-ca",
        string certificate = "secret:trust/web01-cert") => new()
    {
        Website = new()
        {
            PublicHostname = hostname, OriginAddress = "web01.example.com.au", OriginPort = 443,
            ExpectedName = "web01.example.com.au", TrustReference = trust, ApplicationProfile = "generic-https",
        },
        Certificate = new() { Mode = CertificateMode.Import, Reference = certificate },
        Protection = new() { PolicyId = "standard", PolicyVersion = "1.0.0" },
    };

    private static IReadOnlyList<ValidationCheck> Passed() =>
    [
        new("origin-connection", CheckStatus.Passed, []),
        new("allowed-request", CheckStatus.Passed, []),
    ];

    private static ReviewContext Context(SetupInputs? committed = null, SetupInputs? active = null, int version = 2) =>
        new("draft-0123456789abcdef0123456789abcdef", version, committed ?? Inputs(), active, Passed());

    [Fact]
    public void ChangesAreMaskedAndNoReferenceValueIsShown()
    {
        var model = new ReviewViewModel(Context(committed: Inputs(trust: Canary), active: Inputs()), new FakeDrafts());

        var masked = model.Changes.Single(change => change.Field == "website.trustReference");
        Assert.True(masked.Masked);
        Assert.Null(masked.Before);
        Assert.Null(masked.After);
        Assert.DoesNotContain(model.Changes, change => (change.Before ?? "").Contains("secret:") || (change.After ?? "").Contains("secret:"));
        Assert.DoesNotContain(model.Rows, row => row.Value.Contains("secret:"));
        Assert.DoesNotContain(model.Changes, change => change.Field == "website.publicHostname" && change.Masked);
    }

    [Fact]
    public void CancelRestoresExactlyThePriorDraft()
    {
        var committed = Inputs();
        var model = new ReviewViewModel(Context(committed: committed), new FakeDrafts());
        var before = SetupJson.Write(model.Working);

        model.BeginEdit(SetupStep.Website);
        model.ChangeWorking(Inputs(hostname: "shop.example.com.au"));
        model.Cancel();

        Assert.Null(model.EditingStep);
        Assert.Equal(before, SetupJson.Write(model.Working));
        Assert.Equal(2, model.Version);
    }

    [Fact]
    public async Task SaveUpdatesTheSummaryAndInvalidatesEveryPassedCheck()
    {
        var drafts = new FakeDrafts(version: 3);
        var model = new ReviewViewModel(Context(), drafts);

        model.BeginEdit(SetupStep.Website);
        model.ChangeWorking(Inputs(hostname: "shop.example.com.au"));
        await model.SaveAsync();

        Assert.Equal(3, model.Version);
        Assert.Null(model.EditingStep);
        Assert.Contains(model.Rows, row => row.Label == "Public address" && row.Value == "shop.example.com.au");
        Assert.Equal(["allowed-request", "origin-connection"], model.StaleChecks.Order(StringComparer.Ordinal));
        Assert.False(model.CanVerify);
        Assert.Equal(2, drafts.ExpectedVersion);
    }

    [Fact]
    public async Task AnOptimisticConflictKeepsTheWorkingCopyAndTheCommittedDraft()
    {
        var model = new ReviewViewModel(Context(), new FakeDrafts(outcome: DraftOutcome.Conflict));
        var committed = SetupJson.Write(model.Working);

        model.BeginEdit(SetupStep.Website);
        model.ChangeWorking(Inputs(hostname: "shop.example.com.au"));
        await model.SaveAsync();

        Assert.Equal("CONFLICT", Assert.Single(model.Errors).Code);
        Assert.Equal("shop.example.com.au", model.Working.Website!.PublicHostname);
        Assert.Equal(committed, SetupJson.Write(model.Committed));
        Assert.Equal(2, model.Version);
        Assert.Equal(SetupStep.Website, model.EditingStep);
        Assert.Empty(model.StaleChecks);
    }

    [Fact]
    public void AnIncompleteDraftLinksEachUnresolvedItemToItsStep()
    {
        var incomplete = new SetupInputs { Website = Inputs().Website };
        var model = new ReviewViewModel(Context(committed: incomplete), new FakeDrafts());

        Assert.Contains(model.Errors, issue => issue.Field == "certificate" && issue.Code == "INCOMPLETE");
        Assert.Contains(model.Errors, issue => issue.Field == "protection" && issue.Code == "INCOMPLETE");
        Assert.False(model.CanVerify);
    }

    // Wireframe 6 then 7: in the sequence the checks run on the verification card, after Review.
    [Fact]
    public void ACompleteDraftCanGoToVerificationWhenTheChecksRunThere()
    {
        var context = Context() with { Checks = [], VerificationFollows = true };

        Assert.True(new ReviewViewModel(context, new FakeDrafts()).CanVerify);
        Assert.False(new ReviewViewModel(context with { Committed = new() }, new FakeDrafts()).CanVerify);
    }

    private sealed class FakeDrafts(int version = 2, DraftOutcome outcome = DraftOutcome.Ok) : IDraftClient
    {
        public int ExpectedVersion { get; private set; }

        public Task<DraftResponse> SaveAsync(string draftId, int expectedVersion, SetupInputs inputs, CancellationToken cancellation)
        {
            ExpectedVersion = expectedVersion;
            if (outcome == DraftOutcome.Conflict)
            {
                return Task.FromResult(new DraftResponse(DraftOutcome.Conflict, null, []));
            }
            var draft = new SetupDraft("1.0.0", draftId, "fixture-a", "site-a", "admin-a", "revision-a", version,
                SetupStep.Protection, SetupRules.ComputeContentDigest("site-a", "revision-a", inputs), inputs);
            return Task.FromResult(new DraftResponse(DraftOutcome.Ok, draft, []));
        }
    }
}
