using CyberAus.OpenWAF;
using CyberAus.OpenWAF.Web.ViewModels.Setup;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Setup;

// FR-006-09 (WIZ-09): the outcome names only confirmed revisions and claims protection only from independent evidence.
public sealed class CompletionViewModelTests
{
    private const string DraftId = "draft-0123456789abcdef0123456789abcdef";

    private static CompletionContext Context(string? revision = "revision-b", TrafficState traffic = TrafficState.AwaitingTraffic,
        bool evidence = false, IReadOnlyList<string>? links = null) =>
        new("www.example.com.au", revision, traffic, evidence, links ?? ["/docs/recovery/"], DraftId, 3);

    [Fact]
    public void AConfirmedLiveRevisionIsShownAsAppliedWhileTrafficIsStillAwaited()
    {
        var model = new CompletionViewModel(Context());

        Assert.Equal("Configuration applied", model.Heading);
        Assert.Equal("Awaiting traffic", model.TrafficText);
        Assert.False(model.ProtectionVerified);
        Assert.Empty(model.Errors);
    }

    [Fact]
    public void AnUnconfirmedRevisionIsNotCalledApplied()
    {
        var model = new CompletionViewModel(Context(revision: null));

        Assert.DoesNotContain("applied", model.Heading, StringComparison.OrdinalIgnoreCase);
        Assert.False(model.ProtectionVerified);
    }

    [Fact]
    public void ProtectionIsVerifiedOnlyWithIndependentEvidenceOfTraffic()
    {
        Assert.False(new CompletionViewModel(Context(traffic: TrafficState.Verified, evidence: false)).ProtectionVerified);
        Assert.False(new CompletionViewModel(Context(traffic: TrafficState.AwaitingTraffic, evidence: true)).ProtectionVerified);

        var verified = new CompletionViewModel(Context(traffic: TrafficState.Verified, evidence: true));
        Assert.True(verified.ProtectionVerified);
        Assert.Equal("Verified traffic", verified.TrafficText);
    }

    [Fact]
    public void AttentionRequiredIsSaidAndNeverVerified()
    {
        var model = new CompletionViewModel(Context(traffic: TrafficState.AttentionRequired, evidence: true));

        Assert.Equal("Attention required", model.TrafficText);
        Assert.False(model.ProtectionVerified);
    }

    [Fact]
    public void OnlyLocalManagementLinksAreKept()
    {
        var model = new CompletionViewModel(Context(links: ["/docs/recovery/", "https://evil.example.test/steal"]));

        Assert.Equal(["/docs/recovery/"], model.Links);
    }

    [Fact]
    public void TheRedactedExportHasNoSecretAndReadsBackAsASummary()
    {
        var export = new CompletionViewModel(Context()).RedactedExport();

        Assert.DoesNotContain("secret:", export);
        var read = SetupRules.Read<SetupSummary>(export);
        Assert.Empty(read.Issues);
        Assert.NotNull(read.Value);
        Assert.Equal(DraftId, read.Value!.DraftId);
    }
}
