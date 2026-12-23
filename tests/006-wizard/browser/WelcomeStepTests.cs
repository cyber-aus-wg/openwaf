using Microsoft.Playwright;
using Xunit;
using static Microsoft.Playwright.Assertions;

namespace CyberAus.OpenWAF.Setup.BrowserTests;

// WIZ-03 (FR-006-03): the welcome card alone, with a deterministic client.
public sealed class WelcomeStepTests(CardBrowser browser) : IClassFixture<CardBrowser>
{
    [Fact]
    public async Task NewInstallationShowsGetStartedAndGuideInKeyboardOrder()
    {
        var page = await CardPage.OpenAsync(browser, "welcome", "new", 1280);

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Welcome to OpenWAF" })).ToBeVisibleAsync();
        await Expect(page.GetByText("Protect your first website.")).ToBeVisibleAsync();
        await Expect(page.GetByText("Have the public name and internal server address ready.")).ToBeVisibleAsync();
        Assert.Equal(["Get started →", "Setup guide"], await CardPage.TabOrder(page, 2));
        await Expect(page.GetByText("Resume setup")).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task ReturningUserSeesTheWebsiteAndASafeStartAgain()
    {
        var page = await CardPage.OpenAsync(browser, "welcome", "resume", 1280);

        await Expect(page.GetByText("www.example.com.au · saved 2026-12-23 10:00 UTC")).ToBeVisibleAsync();
        Assert.Equal(["Resume setup", "Start again…", "Setup guide"], await CardPage.TabOrder(page, 3));
        await Expect(page.GetByText("Get started →")).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task ExpiredEnrolmentExplainsLocalReissueInAnAlert()
    {
        var page = await CardPage.OpenAsync(browser, "welcome", "expired", 1280);

        var alert = page.GetByRole(AriaRole.Alert);
        await Expect(alert).ToContainTextAsync("reissue");
        await Expect(alert).ToContainTextAsync("appliance");
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Get started →" })).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task StartAgainStatesThatOnlyTheDraftIsDiscarded()
    {
        var page = await CardPage.OpenAsync(browser, "welcome", "resume", 1280);

        await page.GetByRole(AriaRole.Button, new() { Name = "Start again…" }).ClickAsync();

        await Expect(page.GetByText("discards only the unsaved draft")).ToBeVisibleAsync();
        await Expect(page.GetByText("It cannot reset an active site, regenerate keys or reopen enrolment.")).ToBeVisibleAsync();
    }

    [Theory]
    [InlineData(320)]
    [InlineData(390)]
    public async Task PhoneLayoutHasNoSidewaysScrollAndLargeTargets(int width)
    {
        var page = await CardPage.OpenAsync(browser, "welcome", "new", width);

        await CardPage.AssertNoSidewaysScroll(page);
        await CardPage.AssertTouchTarget(page.GetByRole(AriaRole.Button, new() { Name = "Get started →" }));
    }
}
