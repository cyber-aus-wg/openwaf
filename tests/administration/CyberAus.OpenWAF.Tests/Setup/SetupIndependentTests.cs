using System.Diagnostics;
using Xunit;

namespace CyberAus.OpenWAF.Tests;

// US1 independent test (T007). The candidate is judged by tools/contracts.py, not by the code that built it.
public class SetupIndependentTests
{
    [Fact]
    public void TwoSitesWithDifferentTrustRoundTripAndStaleOrSecretInputIsRefused()
    {
        var folder = Directory.CreateTempSubdirectory("openwaf-us1-").FullName;
        try
        {
            var context = SetupFixtures.Context();
            var owner = new SetupPrincipal("admin-a", "fixture-a", true, context.Now.AddHours(1));
            var store = new SetupDraftStore(Path.Combine(folder, "drafts"), () => context.Now);
            SiteConfiguration? active = null;
            var drafts = new List<SetupDraft>();

            foreach (var file in new[] { "valid/site-a.json", "valid/site-b-system-trust.json" })
            {
                var example = SetupRules.ReadDraft(SetupFixtures.Draft(file)).Value!;
                var saved = store.Create(owner, example.SiteId, active?.Revision ?? "none", example.Inputs).Draft!;
                var read = store.Read(owner, saved.DraftId).Draft!;
                Assert.Equal(SetupJson.Write(saved), SetupJson.Write(read));
                Assert.Equal(example.ContentDigest == saved.ContentDigest, saved.ExpectedActiveRevision == "revision-a");
                drafts.Add(saved);

                var revision = "revision-" + example.SiteId;
                var built = SetupProjection.ToSiteConfiguration(
                    read, active, revision, context with { ActiveRevision = active?.Revision ?? "none" });
                Assert.Empty(built.Issues);
                active = built.Value!;
            }

            Assert.Equal(["site-a", "site-b"], active!.Sites.Select(site => site.Id));
            Assert.Equal(["secret:trust/origin-a", "system"], active.Sites.Select(site => site.Origin.TrustRef));
            Assert.Equal((0, "accepted"), Validate(folder, active, "revision-site-a"));
            Assert.Equal((1, "rejected: STALE_REVISION"), Validate(folder, active, "revision-moved"));

            var stale = SetupProjection.ToSiteConfiguration(
                drafts[0], active, "revision-next", context with { ActiveRevision = active.Revision });
            Assert.Equal(["STALE_REVISION"], stale.Codes);

            var secret = drafts[0].Inputs with
            {
                Website = drafts[0].Inputs.Website! with
                {
                    OriginAddress = "https://user:synthetic-canary@origin-a.example.test",
                },
            };
            var refused = store.Save(owner, drafts[0].DraftId, 1, secret);
            Assert.Equal(DraftOutcome.Invalid, refused.Outcome);
            Assert.Equal(["SECRET_BEARING"], refused.Issues.Select(issue => issue.Code));
            Assert.All(Directory.EnumerateFiles(folder, "*", SearchOption.AllDirectories),
                path => Assert.DoesNotContain("synthetic-canary", File.ReadAllText(path)));
        }
        finally
        {
            Directory.Delete(folder, recursive: true);
        }
    }

    private static (int, string) Validate(string folder, SiteConfiguration candidate, string activeRevision)
    {
        var document = Path.Combine(folder, "candidate.json");
        var context = Path.Combine(folder, "context.json");
        File.WriteAllText(document, SetupJson.Write(candidate));
        File.WriteAllText(context, $$"""{"activeRevision":"{{activeRevision}}"}""");
        var start = new ProcessStartInfo("python3") { RedirectStandardOutput = true };
        foreach (var argument in new[] { Path.Combine(TestRepository.Root, "tools/contracts.py"), "site", document, context })
        {
            start.ArgumentList.Add(argument);
        }
        start.Environment["PYTHONDONTWRITEBYTECODE"] = "1";
        using var process = Process.Start(start)!;
        var output = process.StandardOutput.ReadToEnd();
        process.WaitForExit();
        return (process.ExitCode, output.Trim());
    }
}
