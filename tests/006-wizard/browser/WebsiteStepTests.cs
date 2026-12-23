using Microsoft.Playwright;
using Xunit;
using static Microsoft.Playwright.Assertions;

namespace CyberAus.OpenWAF.Setup.BrowserTests;

// WIZ-05 (FR-006-05): the website card alone, with a deterministic connection checker.
public sealed class WebsiteStepTests(CardBrowser browser) : IClassFixture<CardBrowser>
{
    [Fact]
    public async Task PastedOriginIsParsedVisiblyAndTheMatrixNoticeIsShown()
    {
        var page = await CardPage.OpenAsync(browser, "website", "normalise", 1280);

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Your website" })).ToBeVisibleAsync();
        await Expect(page.GetByText("What visitors type")).ToBeVisibleAsync();
        await Expect(page.GetByText("Where your application runs")).ToBeVisibleAsync();
        await Expect(page.GetByText("Visitors reach www.example.com.au.")).ToBeVisibleAsync();
        await Expect(page.GetByText("Connects to web01.example.com.au on HTTPS port 443.")).ToBeVisibleAsync();
        await Expect(page.GetByText("Origins outside the approved network matrix are refused.")).ToBeVisibleAsync();
        Assert.Equal(
            ["Public hostname", "Internal server", "HTTPS port", "Test connection"],
            await CardPage.TabOrder(page, 4));
    }

    [Fact]
    public async Task IpServerWithoutAnExpectedNameCannotBeTested()
    {
        var page = await CardPage.OpenAsync(browser, "website", "ip", 1280);

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("enter the name on its server certificate");
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Test connection" })).ToBeDisabledAsync();
    }

    [Fact]
    public async Task CustomPortIsShownAndTheTestIsAvailable()
    {
        var page = await CardPage.OpenAsync(browser, "website", "port", 1280);

        await Expect(page.GetByLabel("HTTPS port")).ToHaveValueAsync("8443");
        await Expect(page.GetByText("Connects to web01.example.com.au on HTTPS port 8443.")).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Test connection" })).ToBeEnabledAsync();
    }

    [Fact]
    public async Task AFailedNameCheckOffersReviewAndRetestButNeverIgnoringErrors()
    {
        var page = await CardPage.OpenAsync(browser, "website", "retest", 1280);

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync(
            "The server answered, but its certificate does not match. Check the server certificate name.");
        Assert.Equal(
            ["Public hostname", "Internal server", "HTTPS port", "Review name", "Test again", "Technical details"],
            await CardPage.TabOrder(page, 6));
        await Expect(page.GetByText("Ignore certificate errors")).ToHaveCountAsync(0);
    }

    [Theory]
    [InlineData(320)]
    [InlineData(390)]
    public async Task PhoneLayoutHasNoSidewaysScrollAndLargeTargets(int width)
    {
        var page = await CardPage.OpenAsync(browser, "website", "normalise", width);

        await CardPage.AssertNoSidewaysScroll(page);
        await CardPage.AssertTouchTarget(page.GetByRole(AriaRole.Button, new() { Name = "Test connection" }));
        await CardPage.AssertTouchTarget(page.GetByLabel("Public hostname"));
    }
}
