using CyberAus.OpenWAF.Web.ViewModels.Setup;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Setup;

// WIZ-04 (FR-006-04): administrator identity is confirmed before any credential or management step.
public sealed class AdministratorViewModelTests
{
    private static readonly DateTimeOffset Now = new(2026, 12, 23, 10, 0, 0, TimeSpan.Zero);

    private static AdministratorContext Verified() =>
        new(TrustConfirmed: true, Enrolled: true, PasskeyRegistered: true, RecoveryConfirmed: true,
            ProofExpiresAt: Now.AddMinutes(5), Now: Now);

    private static string[] Enabled(AdministratorViewModel model) =>
        [.. model.Actions.Where(action => action.Enabled).Select(action => action.Id).Order(StringComparer.Ordinal)];

    private static string[] Offered(AdministratorViewModel model) =>
        [.. model.Actions.Select(action => action.Id).Order(StringComparer.Ordinal)];

    private static void AssertSafeState(AdministratorViewModel model)
    {
        Assert.False(model.CanAcceptTokenInUrl);
        Assert.False(model.CanStoreCredentials);
    }

    [Fact]
    public void TrustUnconfirmedBlocksCredentialsUntilTheFingerprintIsCompared()
    {
        var model = new AdministratorViewModel(new(false, false, false, false, null, Now));

        Assert.Equal(AdministratorState.TrustUnconfirmed, model.State);
        var issue = Assert.Single(model.Errors);
        Assert.Equal(("trust", "TRUST_UNCONFIRMED"), (issue.Field, issue.Code));
        Assert.Contains("independent channel", issue.Message);
        Assert.Equal(["confirmTrust", "howToCheck"], Enabled(model));
        Assert.False(model.IsEnabled("enrolmentToken"));
        Assert.False(model.IsEnabled("continue"));
        Assert.Equal("trust", model.Steps.Single(step => step.Current).Id);
        AssertSafeState(model);
    }

    [Fact]
    public void ExpiredProofRequiresAFreshSignIn()
    {
        var model = new AdministratorViewModel(Verified() with { ProofExpiresAt = Now.AddSeconds(-1) });

        Assert.Equal(AdministratorState.SignInExpired, model.State);
        Assert.Equal("SIGN_IN_EXPIRED", Assert.Single(model.Errors).Code);
        Assert.Equal(["signIn"], Enabled(model));
        Assert.False(model.IsEnabled("continue"));
        AssertSafeState(model);
    }

    [Fact]
    public void RecoveryMustBeConfirmedBeforeSignInIsOffered()
    {
        var model = new AdministratorViewModel(Verified() with { RecoveryConfirmed = false });

        Assert.Equal(AdministratorState.RecoveryRequired, model.State);
        Assert.Equal("RECOVERY_NOT_CONFIRMED", Assert.Single(model.Errors).Code);
        Assert.Equal(["checkRecovery"], Enabled(model));
        Assert.False(model.IsEnabled("signIn"));
        AssertSafeState(model);
    }

    [Fact]
    public void VerifiedFreshSignInContinuesWithEveryStepDone()
    {
        var model = new AdministratorViewModel(Verified());

        Assert.Equal(AdministratorState.Verified, model.State);
        Assert.Empty(model.Errors);
        Assert.Equal(["continue"], Enabled(model));
        Assert.All(model.Steps, step => Assert.True(step.Done));
        Assert.DoesNotContain(model.Steps, step => step.Current);
        AssertSafeState(model);
    }

    [Fact]
    public void ReturningAdministratorIsNotOfferedAFreshClaim()
    {
        var model = new AdministratorViewModel(Verified());

        Assert.DoesNotContain("enrolmentToken", Offered(model));
        Assert.DoesNotContain("enrolmentToken", Enabled(model));
    }
}
