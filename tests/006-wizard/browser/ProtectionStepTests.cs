using Microsoft.Playwright;
using Xunit;
using static Microsoft.Playwright.Assertions;

namespace CyberAus.OpenWAF.Setup.BrowserTests;

// WIZ-07 (FR-006-07): the protection card alone. It shows no rate or exception controls (R3).
public sealed class ProtectionStepTests(CardBrowser browser) : IClassFixture<CardBrowser>
{
    [Fact]
    public async Task StandardBlockingIsCheckedAndNoRateOrExceptionControlAppears()
    {
        var page = await CardPage.OpenAsync(browser, "protection", "defaults", 1280);

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Choose protection" })).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Radio, new() { Name = "Standard" })).ToBeCheckedAsync();
        await Expect(page.GetByText("Recommended for most websites")).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Continue →" })).ToBeEnabledAsync();
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Restore profile defaults" })).ToBeVisibleAsync();
        await Expect(page.GetByText("Request rate")).ToHaveCountAsync(0);
        await Expect(page.GetByText("Burst")).ToHaveCountAsync(0);
        await Expect(page.GetByText("Request exception")).ToHaveCountAsync(0);
        await Expect(page.GetByText("Exceptions")).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task AValueAboveTheApprovedMaximumIsExplainedAndBlocksContinue()
    {
        var page = await CardPage.OpenAsync(browser, "protection", "bounds", 1280);

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("the approved maximum");
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Continue →" })).ToBeDisabledAsync();
    }

    [Fact]
    public async Task AnUnofferedProfileCannotBeChosen()
    {
        var page = await CardPage.OpenAsync(browser, "protection", "unsupported", 1280);

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("This protection profile is not available.");
        await Expect(page.GetByRole(AriaRole.Radio, new() { Name = "Enhanced" })).ToBeDisabledAsync();
    }

    [Fact]
    public async Task AnExpiredExceptionIsReportedAndCanOnlyBeRemoved()
    {
        var page = await CardPage.OpenAsync(browser, "protection", "expired", 1280);

        await Expect(page.GetByRole(AriaRole.Alert).Filter(new() { HasText = "expired on 2026-12-22" })).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Remove exceptions" })).ToBeEnabledAsync();
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Request exception" })).ToHaveCountAsync(0);
    }

    [Theory]
    [InlineData(320)]
    [InlineData(390)]
    public async Task PhoneLayoutHasNoSidewaysScrollAndLargeTargets(int width)
    {
        var page = await CardPage.OpenAsync(browser, "protection", "defaults", width);

        await CardPage.AssertNoSidewaysScroll(page);
        await CardPage.AssertTouchTarget(page.GetByRole(AriaRole.Button, new() { Name = "Continue →" }));
    }
}
