using CyberAus.OpenWAF;
using CyberAus.OpenWAF.Web.ViewModels.Setup;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Setup;

// WIZ-07 (FR-006-07): standard blocking by default, only signed limits within bounds, and no unsupported options.
public sealed class ProtectionViewModelTests
{
    private static readonly DateTimeOffset Now = new(2026, 12, 23, 10, 0, 0, TimeSpan.Zero);

    private static readonly SiteLimits Defaults = new(10_485_760, 5, 30);
    private static readonly SiteLimits Maximums = new(52_428_800, 10, 60);

    private static ProtectionContext Signed() => new(
        [
            new("standard", "1.0.0", Defaults, Maximums),
            new("enhanced", "1.0.0", Defaults, Maximums),
        ], Now);

    private static ProtectionInput Profile(string profile, ProtectionSettings? settings = null) =>
        new(profile, settings ?? new());

    private static string[] Enabled(ProtectionViewModel model) =>
        [.. model.Actions.Where(action => action.Enabled).Select(action => action.Id).Order(StringComparer.Ordinal)];

    [Fact]
    public void StandardBlockingIsTheDefaultWithTheSignedLimitsAndNoErrors()
    {
        var model = new ProtectionViewModel(Signed(), Profile("standard"));

        Assert.Equal("standard", model.SelectedProfile);
        Assert.Equal(("standard", "1.0.0"), (model.Settings.PolicyId, model.Settings.PolicyVersion));
        Assert.Equal(Defaults.BodyBytes, model.EffectiveBodyBytes);
        Assert.Empty(model.Errors);
        Assert.Contains("restoreDefaults", Enabled(model));
    }

    [Fact]
    public void AdvancedBoundsRefuseValuesOutsideTheApprovedMaximum()
    {
        var model = new ProtectionViewModel(Signed(), Profile("standard"));

        model.SetBodyBytes(Maximums.BodyBytes + 1);
        var issue = Assert.Single(model.Errors);
        Assert.Equal(("protection.bodyBytes", "OUT_OF_POLICY"), (issue.Field, issue.Code));
        Assert.DoesNotContain("continue", Enabled(model));

        model.SetBodyBytes(0);
        Assert.Equal("OUT_OF_POLICY", Assert.Single(model.Errors).Code);

        model.SetBodyBytes(Maximums.BodyBytes);
        Assert.Empty(model.Errors);
        Assert.Equal(Maximums.BodyBytes, model.EffectiveBodyBytes);
    }

    [Fact]
    public void UnsupportedProfilesAndUnsignedLimitsAreNotOffered()
    {
        var onlyStandard = new ProtectionViewModel(
            new([new("standard", "1.0.0", Defaults, Maximums)], Now), Profile("enhanced"));
        Assert.Equal(["standard"], onlyStandard.OfferedProfiles);
        Assert.Equal("PROFILE_NOT_OFFERED", Assert.Single(onlyStandard.Errors).Code);

        var unsigned = new ProtectionViewModel(new([new("standard", "1.0.0", null, null)], Now), Profile("standard"));
        Assert.Empty(unsigned.OfferedProfiles);
        Assert.Equal("LIMITS_NOT_SIGNED", Assert.Single(unsigned.Errors).Code);
        Assert.Null(unsigned.EffectiveBodyBytes);
        Assert.DoesNotContain("continue", Enabled(unsigned));
    }

    [Fact]
    public void OnlyTheSignedLimitsAreAdjustableAndNoRateOrExceptionControlIsOffered()
    {
        var model = new ProtectionViewModel(Signed(), Profile("standard"));

        Assert.Equal(["bodyBytes", "connectSeconds", "readSeconds"], model.AdjustableSettings);
        Assert.False(model.CanOfferRateOrExceptions);
        Assert.DoesNotContain("requestsPerSecond", model.AdjustableSettings);
        Assert.DoesNotContain("burst", model.AdjustableSettings);
        Assert.DoesNotContain("exceptions", model.AdjustableSettings);
    }

    [Fact]
    public void AnExpiredExceptionIsReportedAndNotAppliedWhileAnyExceptionBlocksTheStep()
    {
        var expired = new PolicyException("ops-a", "Legacy upload path", "/upload", 920100, Now.AddDays(-1));
        var model = new ProtectionViewModel(Signed(), Profile("standard", new() { Exceptions = [expired] }));

        var codes = model.Errors.Select(issue => issue.Code).Order(StringComparer.Ordinal).ToArray();
        Assert.Equal(["EXCEPTION_EXPIRED", "EXCEPTION_NOT_OFFERED"], codes);
        Assert.DoesNotContain("continue", Enabled(model));
        Assert.Contains("removeExceptions", Enabled(model));
    }

    [Fact]
    public void RemovingExceptionsLeavesTheSignedOverridesAlone()
    {
        var expired = new PolicyException("ops-a", "Legacy upload path", "/upload", 920100, Now.AddDays(-1));
        var model = new ProtectionViewModel(Signed(), Profile("standard",
            new() { BodyBytes = 2_000_000, Exceptions = [expired] }));

        model.RemoveExceptions();

        Assert.Empty(model.Errors);
        Assert.Empty(model.Input.Settings.Exceptions);
        Assert.Equal(2_000_000, model.EffectiveBodyBytes);
        Assert.Contains("continue", Enabled(model));
    }
}
