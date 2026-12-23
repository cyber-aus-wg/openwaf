using CyberAus.OpenWAF.Web.ViewModels.Setup;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Setup;

// WIZ-03 (FR-006-03): the welcome card offers only valid actions and never resets an active site.
public sealed class WelcomeViewModelTests
{
    private static readonly DateTimeOffset SavedAt = new(2026, 12, 23, 10, 0, 0, TimeSpan.Zero);

    private static string[] Enabled(WelcomeViewModel model) =>
        [.. model.Actions.Where(action => action.Enabled).Select(action => action.Id).Order(StringComparer.Ordinal)];

    private static string[] Offered(WelcomeViewModel model) =>
        [.. model.Actions.Select(action => action.Id).Order(StringComparer.Ordinal)];

    private static void AssertSafeState(WelcomeViewModel model)
    {
        Assert.False(model.CanResetActiveSite);
        Assert.False(model.CanRegenerateKeys);
        Assert.False(model.ReopensEnrolment);
    }

    [Fact]
    public void NoDraftOffersStartAndGuideOnly()
    {
        var model = new WelcomeViewModel(new(false, false, null, null, false));

        Assert.Equal(WelcomeMode.New, model.Mode);
        Assert.Empty(model.Errors);
        Assert.Equal(["guide", "start"], Offered(model));
        Assert.Equal(["guide", "start"], Enabled(model));
        AssertSafeState(model);
    }

    [Fact]
    public void ValidDraftResumesWithSafeStartAgainThatNeedsConfirmation()
    {
        var model = new WelcomeViewModel(new(true, true, "www.example.com.au", SavedAt, false));

        Assert.Equal(WelcomeMode.Resume, model.Mode);
        Assert.Empty(model.Errors);
        Assert.Equal("www.example.com.au · saved 2026-12-23 10:00 UTC", model.ResumeSummary);
        Assert.Equal(["guide", "resume", "startAgain"], Offered(model));
        Assert.Equal(["guide", "resume", "startAgain"], Enabled(model));
        Assert.True(model.StartAgainConfirmationRequired);
        AssertSafeState(model);
    }

    [Fact]
    public void ExpiredEnrolmentBlocksStartAndExplainsLocalReissue()
    {
        var model = new WelcomeViewModel(new(false, false, null, null, true));

        Assert.Equal(WelcomeMode.EnrolmentExpired, model.Mode);
        var issue = Assert.Single(model.Errors);
        Assert.Equal(("enrolment", "ENROLMENT_EXPIRED"), (issue.Field, issue.Code));
        Assert.Contains("reissue", issue.Message);
        Assert.Contains("appliance", issue.Message);
        Assert.DoesNotContain("start", Offered(model));
        Assert.Equal(["guide"], Enabled(model));
        AssertSafeState(model);
    }

    [Fact]
    public void ExpiredEnrolmentWithDraftStillAllowsStartAgainButNotResume()
    {
        var model = new WelcomeViewModel(new(true, true, "www.example.com.au", SavedAt, true));

        Assert.Equal(WelcomeMode.EnrolmentExpired, model.Mode);
        Assert.Equal("ENROLMENT_EXPIRED", Assert.Single(model.Errors).Code);
        Assert.Equal(["guide", "startAgain"], Enabled(model));
        Assert.False(model.IsEnabled("resume"));
        AssertSafeState(model);
    }

    [Fact]
    public void AnotherOwnersDraftIsNotRevealedOrResumed()
    {
        var model = new WelcomeViewModel(new(true, false, "other-site.example.test", SavedAt, false));

        Assert.Equal(WelcomeMode.New, model.Mode);
        Assert.Null(model.ResumeSummary);
        Assert.Empty(model.Errors);
        Assert.DoesNotContain("resume", Offered(model));
        Assert.Equal(["guide", "start"], Enabled(model));
        AssertSafeState(model);
    }
}
