using Xunit;

namespace CyberAus.OpenWAF.Tests;

// WIZ-02: drafts are kept apart from active state, and only their owner can touch them.
public sealed class SetupDraftStoreTests : IDisposable
{
    private static readonly DateTimeOffset Now = new(2026, 12, 23, 0, 0, 0, TimeSpan.Zero);
    private static readonly SetupPrincipal Owner = new("admin-a", "fixture-a", true, Now.AddHours(1));

    private readonly string root = Directory.CreateTempSubdirectory("openwaf-drafts-").FullName;

    private string Drafts => Path.Combine(root, "drafts");

    private string ActiveSite => Path.Combine(root, "active", "site.json");

    public SetupDraftStoreTests()
    {
        Directory.CreateDirectory(Path.GetDirectoryName(ActiveSite)!);
        File.WriteAllText(ActiveSite, "active revision-a");
    }

    public void Dispose()
    {
        // Every case ends by showing that nothing outside the draft folder changed.
        Assert.Equal("active revision-a", File.ReadAllText(ActiveSite));
        Assert.All(Directory.EnumerateFiles(root, "*", SearchOption.AllDirectories),
            path => Assert.True(path == ActiveSite || Path.GetDirectoryName(path) == Drafts, path));
        Directory.Delete(root, recursive: true);
    }

    private SetupDraftStore Open(Action? beforeCommit = null) => new(Drafts, () => Now, beforeCommit);

    private static SetupInputs Website(int port) => new()
    {
        Website = new() { PublicHostname = "a.example.test", OriginAddress = "192.0.2.10", OriginPort = port },
    };

    private SetupDraft NewDraft() => Open().Create(Owner, "site-a", "revision-a", Website(8443)).Draft!;

    [Fact]
    public void CreateDerivesIdentityAndContentOnTheServer()
    {
        var draft = NewDraft();

        Assert.Equal(("admin-a", "fixture-a", "site-a", "revision-a", 1),
            (draft.OwnerScope, draft.InstallationId, draft.SiteId, draft.ExpectedActiveRevision, draft.DraftVersion));
        Assert.Equal(SetupStep.Secure, draft.LastValidStep);
        Assert.Matches("^sha256:[0-9a-f]{64}$", draft.ContentDigest);
        Assert.Equal(SetupJson.Write(draft), SetupJson.Write(Open().Read(Owner, draft.DraftId).Draft!));
    }

    [Fact]
    public void SecondEditorGetsAConflictAndTheNewestDraft()
    {
        var draft = NewDraft();
        Assert.Equal(DraftOutcome.Ok, Open().Save(Owner, draft.DraftId, 1, Website(9001)).Outcome);

        var late = Open().Save(Owner, draft.DraftId, 1, Website(9002));

        Assert.Equal(DraftOutcome.Conflict, late.Outcome);
        Assert.Equal((2, 9001), (late.Draft!.DraftVersion, late.Draft.Inputs.Website!.OriginPort));
        Assert.Equal(9001, Open().Read(Owner, draft.DraftId).Draft!.Inputs.Website!.OriginPort);
    }

    [Fact]
    public void LateRetransmissionDoesNotReplaceNewerWork()
    {
        var draft = NewDraft();
        Open().Save(Owner, draft.DraftId, 1, Website(9001));
        Open().Save(Owner, draft.DraftId, 2, Website(9002));

        var retransmitted = Open().Save(Owner, draft.DraftId, 1, Website(9001));

        Assert.Equal(DraftOutcome.Conflict, retransmitted.Outcome);
        var stored = Open().Read(Owner, draft.DraftId).Draft!;
        Assert.Equal((3, 9002), (stored.DraftVersion, stored.Inputs.Website!.OriginPort));
    }

    [Fact]
    public async Task SimultaneousWritersCommitExactlyOnce()
    {
        var draft = NewDraft();
        using var gate = new Barrier(8);

        var outcomes = await Task.WhenAll(Enumerable.Range(9000, 8).Select(port => Task.Factory.StartNew(() =>
        {
            var store = Open(() => Thread.Sleep(20));
            gate.SignalAndWait();
            return (port, store.Save(Owner, draft.DraftId, 1, Website(port)).Outcome);
        }, TaskCreationOptions.LongRunning)));

        var winner = Assert.Single(outcomes, item => item.Outcome == DraftOutcome.Ok);
        Assert.Equal(7, outcomes.Count(item => item.Outcome == DraftOutcome.Conflict));
        var stored = Open().Read(Owner, draft.DraftId).Draft!;
        Assert.Equal((2, winner.port), (stored.DraftVersion, stored.Inputs.Website!.OriginPort));
    }

    public static IEnumerable<object[]> Intruders() =>
    [
        [Owner with { Subject = "admin-b" }],
        [Owner with { InstallationId = "fixture-b" }],
        [Owner with { IsAdministrator = false }],
        [Owner with { GrantExpiresAt = Now }],
    ];

    [Theory]
    [MemberData(nameof(Intruders))]
    public void AnotherPrincipalIsDeniedAndLearnsNothing(SetupPrincipal intruder)
    {
        var draft = NewDraft();
        var file = Path.Combine(Drafts, draft.DraftId + ".json");
        var before = File.ReadAllText(file);

        foreach (var response in new[]
                 {
                     Open().Read(intruder, draft.DraftId), Open().Save(intruder, draft.DraftId, 1, Website(9001)),
                     Open().Save(intruder, draft.DraftId, 7, Website(9001)),
                 })
        {
            Assert.Equal(DraftOutcome.Denied, response.Outcome);
            Assert.Null(response.Draft);
        }
        Assert.Equal(before, File.ReadAllText(file));
    }

    [Theory]
    [InlineData(false, 1)]
    [InlineData(true, 0)]
    public void CreateRequiresACurrentAdministratorGrant(bool administrator, int hours)
    {
        var principal = Owner with { IsAdministrator = administrator, GrantExpiresAt = Now.AddHours(hours) };

        var response = Open().Create(principal, "site-a", "revision-a", Website(8443));

        Assert.Equal(DraftOutcome.Denied, response.Outcome);
        Assert.False(Directory.Exists(Drafts) && Directory.EnumerateFiles(Drafts, "*.json").Any());
    }

    [Fact]
    public void InterruptedSaveLeavesThePreviousDraftAfterRestart()
    {
        var draft = NewDraft();

        Assert.Throws<InvalidOperationException>(() =>
            Open(() => throw new InvalidOperationException("stopped")).Save(Owner, draft.DraftId, 1, Website(9001)));
        File.WriteAllText(Path.Combine(Drafts, $".{draft.DraftId}.partial.tmp"), "{\"schemaVer");

        var restarted = Open().Read(Owner, draft.DraftId);
        Assert.Equal((DraftOutcome.Ok, 1, 8443),
            (restarted.Outcome, restarted.Draft!.DraftVersion, restarted.Draft.Inputs.Website!.OriginPort!.Value));
        Assert.Equal(DraftOutcome.Ok, Open().Save(Owner, draft.DraftId, 1, Website(9001)).Outcome);
    }

    [Fact]
    public void DamagedDraftIsReportedAndKeptForInspection()
    {
        var draft = NewDraft();
        var file = Path.Combine(Drafts, draft.DraftId + ".json");
        File.WriteAllText(file, "{\"schemaVer");

        Assert.Equal(DraftOutcome.Unavailable, Open().Read(Owner, draft.DraftId).Outcome);
        Assert.Equal(DraftOutcome.Unavailable, Open().Save(Owner, draft.DraftId, 1, Website(9001)).Outcome);
        Assert.Equal("{\"schemaVer", File.ReadAllText(file));
    }

    [Fact]
    public void RefusedInputsLeaveNoTrace()
    {
        var draft = NewDraft();
        var secret = new SetupInputs
        {
            Certificate = new() { Reference = "-----BEGIN PRIVATE KEY-----synthetic-canary" },
        };

        var saved = Open().Save(Owner, draft.DraftId, 1, secret);
        var created = Open().Create(Owner, "site-b", "revision-a", secret);

        Assert.Equal((DraftOutcome.Invalid, DraftOutcome.Invalid), (saved.Outcome, created.Outcome));
        Assert.Contains(saved.Issues, issue => issue.Code == "SECRET_BEARING");
        Assert.All(Directory.EnumerateFiles(Drafts),
            path => Assert.DoesNotContain("synthetic-canary", File.ReadAllText(path)));
        Assert.Equal(1, Open().Read(Owner, draft.DraftId).Draft!.DraftVersion);
    }

    [Theory]
    [InlineData("../active/site")]
    [InlineData("draft-ffffffffffffffffffffffffffffffff")]
    public void UnknownOrPathLikeIdentifiersFindNothing(string draftId)
    {
        Assert.Equal(DraftOutcome.NotFound, Open().Read(Owner, draftId).Outcome);
        Assert.Equal(DraftOutcome.NotFound, Open().Save(Owner, draftId, 1, Website(9001)).Outcome);
    }
}
