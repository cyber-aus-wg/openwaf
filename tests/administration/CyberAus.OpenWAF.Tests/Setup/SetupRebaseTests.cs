using Xunit;

namespace CyberAus.OpenWAF.Tests;

// R2: a stale draft moves only by an explicit rebase, which forgets earlier checks and shows the differences.
// R3: only settings the gateway enforces are accepted; certificate mode and profile stay in the draft.
public sealed class SetupRebaseTests : IDisposable
{
    private static readonly SetupContext Context = SetupFixtures.Context();
    private static readonly SetupPrincipal Owner = new("admin-a", "fixture-a", true, Context.Now.AddHours(1));
    private static readonly SetupInputs Inputs =
        SetupRules.ReadDraft(SetupFixtures.Draft("valid/site-a.json")).Value!.Inputs;

    private readonly string folder = Directory.CreateTempSubdirectory("openwaf-rebase-").FullName;

    public void Dispose() => Directory.Delete(folder, recursive: true);

    private SetupDraftStore Store => new(folder, () => Context.Now);

    private SetupDraft NewDraft(string siteId = "site-a") => Store.Create(Owner, siteId, "revision-a", Inputs).Draft!;

    private string Stored(SetupDraft draft) => File.ReadAllText(Path.Combine(folder, draft.DraftId + ".json"));

    /// <summary>Someone else has since changed site-a and added another site.</summary>
    private static ActiveSnapshot Moved()
    {
        var site = SetupContractTests.Active()!.Sites[0];
        var changed = site with
        {
            CertificateRef = "secret:tls/site-a-new",
            Origin = site.Origin with { Port = 9443, TrustRef = "secret:trust/origin-a2" },
            Limits = site.Limits with { BodyBytes = 2097152 },
        };
        var other = site with { Id = "site-z", Hostname = "z.example.test" };
        return new("revision-c", new("1.0.0", "revision-c", "revision-a", [changed, other]));
    }

    [Fact]
    public void RebaseMovesTheDraftAndDiscardsTheEarlierPass()
    {
        var draft = NewDraft();
        var pass = new ValidationResult("1.0.0", draft.DraftId, draft.DraftVersion, draft.ContentDigest, "revision-a",
            "1", "1", Context.Now, Context.Now.AddMinutes(10), [new("configuration", CheckStatus.Passed, [])]);

        var response = Store.Rebase(Owner, draft.DraftId, 1, Moved());

        Assert.Equal(DraftOutcome.Ok, response.Outcome);
        var rebased = Store.Read(Owner, draft.DraftId).Draft!;
        Assert.Equal(("revision-c", 2), (rebased.ExpectedActiveRevision, rebased.DraftVersion));
        Assert.Equal(SetupJson.Write(draft.Inputs), SetupJson.Write(rebased.Inputs));
        Assert.NotEqual(draft.ContentDigest, rebased.ContentDigest);
        Assert.False(pass.IsCurrentPass(rebased, "revision-c", "1", "1", Context.Now));
        Assert.False(pass.IsCurrentPass(rebased, "revision-a", "1", "1", Context.Now));
        Assert.Empty(response.Report!.EvidenceTimes);
        Assert.NotEmpty(response.Report.OutstandingActions);
    }

    [Fact]
    public void RebaseReportsDifferencesWithoutShowingReferences()
    {
        var draft = NewDraft();

        var report = Store.Rebase(Owner, draft.DraftId, 1, Moved()).Report!;

        Assert.Equal(
        [
            new("expectedActiveRevision", "revision-a", "revision-c", false),
            new("website.originPort", "9443", "8443", false),
            new("website.trustReference", null, null, true),
            new("certificate.reference", null, null, true),
            // Null "after" means the draft leaves the limit to the policy default.
            new("protection.bodyBytes", "2097152", null, false),
            new("protection.connectSeconds", "5", null, false),
            new SetupChange("protection.readSeconds", "30", null, false),
        ], report.Changes);
        Assert.DoesNotContain("secret:", SetupJson.Write(report));
        Assert.Empty(SetupRules.Read<SetupSummary>(SetupJson.Write(report)).Issues);
    }

    [Fact]
    public void RebaseOfANewSiteReportsItsValuesAsAdditions()
    {
        var draft = NewDraft("site-new");

        var report = Store.Rebase(Owner, draft.DraftId, 1, Moved()).Report!;

        Assert.Contains(new SetupChange("website.publicHostname", null, "a.example.test", false), report.Changes);
        Assert.Contains(new SetupChange("certificate.reference", null, null, true), report.Changes);
    }

    [Fact]
    public void ARebasedDraftBuildsOnTheNewerConfiguration()
    {
        var draft = NewDraft();
        var active = Moved();

        var rebased = Store.Rebase(Owner, draft.DraftId, 1, active).Draft!;
        var built = SetupProjection.ToSiteConfiguration(
            rebased, active.Configuration, "revision-d", Context with { ActiveRevision = "revision-c" });

        Assert.Empty(built.Issues);
        Assert.Equal(["site-a", "site-z"], built.Value!.Sites.Select(site => site.Id));
    }

    [Fact]
    public void SaveNeverRebases()
    {
        var draft = NewDraft();
        var saved = Store.Save(Owner, draft.DraftId, 1, Inputs).Draft!;
        Assert.Equal("revision-a", saved.ExpectedActiveRevision);
    }

    public static IEnumerable<object[]> Refusals() =>
    [
        ["editor behind", DraftOutcome.Conflict],
        ["not stale", DraftOutcome.Invalid],
        ["another owner", DraftOutcome.Denied],
        ["expired grant", DraftOutcome.Denied],
        ["active configuration missing", DraftOutcome.Unavailable],
        ["active configuration disagrees", DraftOutcome.Unavailable],
    ];

    [Theory]
    [MemberData(nameof(Refusals))]
    public void ARefusedRebaseChangesNothing(string fault, DraftOutcome expected)
    {
        var draft = NewDraft();
        var before = Stored(draft);
        var moved = Moved();

        var response = fault switch
        {
            "editor behind" => Store.Rebase(Owner, draft.DraftId, 2, moved),
            "not stale" => Store.Rebase(Owner, draft.DraftId, 1, new("revision-a", SetupContractTests.Active())),
            "another owner" => Store.Rebase(Owner with { Subject = "admin-b" }, draft.DraftId, 1, moved),
            "expired grant" => Store.Rebase(Owner with { GrantExpiresAt = Context.Now }, draft.DraftId, 1, moved),
            "active configuration missing" => Store.Rebase(Owner, draft.DraftId, 1, moved with { Configuration = null }),
            _ => Store.Rebase(Owner, draft.DraftId, 1, moved with { Revision = "revision-e" }),
        };

        Assert.Equal(expected, response.Outcome);
        Assert.Null(response.Report);
        if (expected == DraftOutcome.Denied)
        {
            Assert.Null(response.Draft);
        }
        Assert.Equal(before, Stored(draft));
    }

    public static IEnumerable<object[]> NotOffered() =>
    [
        [Inputs.Protection! with { RequestsPerSecond = 10 }],
        [Inputs.Protection! with { Burst = 20 }],
        [Inputs.Protection! with { Exceptions = [new("owner-a", "upload form", "/upload", 942100, Context.Now.AddDays(1))] }],
    ];

    [Theory]
    [MemberData(nameof(NotOffered))]
    public void SettingsTheGatewayCannotApplyPerSiteAreNotStored(ProtectionSettings protection)
    {
        var draft = NewDraft();
        var before = Stored(draft);
        var inputs = Inputs with { Protection = protection };

        var saved = Store.Save(Owner, draft.DraftId, 1, inputs);
        var created = Store.Create(Owner, "site-b", "revision-a", inputs);

        Assert.Equal((DraftOutcome.Invalid, DraftOutcome.Invalid), (saved.Outcome, created.Outcome));
        Assert.Equal(["NOT_OFFERED"], saved.Issues.Select(issue => issue.Code).Distinct());
        Assert.Equal(before, Stored(draft));
        Assert.Single(Directory.EnumerateFiles(folder, "*.json"));
    }

    [Fact]
    public void CertificateModeAndProfileStayInTheDraftOnly()
    {
        var draft = Store.Read(Owner, NewDraft().DraftId).Draft!;

        var candidate = SetupProjection.ToSiteConfiguration(
            draft, SetupContractTests.Active(), "revision-b", Context).Value!;

        Assert.Equal(CertificateMode.Stored, draft.Inputs.Certificate!.Mode);
        Assert.Equal("generic-https", draft.Inputs.Website!.ApplicationProfile);
        var written = SetupJson.Write(candidate);
        Assert.DoesNotContain("generic-https", written);
        Assert.DoesNotContain("\"mode\"", written);
    }
}
