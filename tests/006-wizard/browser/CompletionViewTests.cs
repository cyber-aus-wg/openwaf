using Microsoft.Playwright;
using Xunit;
using static Microsoft.Playwright.Assertions;

namespace CyberAus.OpenWAF.Setup.BrowserTests;

// FR-006-09 (WIZ-09): the outcome card alone. Verified protection needs independent evidence.
public sealed class CompletionViewTests(CardBrowser browser) : IClassFixture<CardBrowser>
{
    [Fact]
    public async Task AwaitingTrafficShowsAppliedButNotVerified()
    {
        var page = await CardPage.OpenAsync(browser, "completion", "awaiting", 1280);

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Configuration applied" })).ToBeVisibleAsync();
        await Expect(page.GetByText("www.example.com.au · revision-b")).ToBeVisibleAsync();
        await Expect(page.GetByText("Awaiting traffic")).ToBeVisibleAsync();
        await Expect(page.GetByText("Protection verified")).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task IndependentEvidenceShowsProtectionVerified()
    {
        var page = await CardPage.OpenAsync(browser, "completion", "verified", 1280);

        await Expect(page.GetByText("Protection verified")).ToBeVisibleAsync();
        await Expect(page.GetByText("Verified traffic")).ToBeVisibleAsync();
    }

    [Fact]
    public async Task NextStepsAreInKeyboardOrderAndOnlyLocalLinksAppear()
    {
        var page = await CardPage.OpenAsync(browser, "completion", "awaiting", 1280);

        Assert.Equal(
            ["Check DNS", "Check origin restrictions", "Verify traffic", "Add another website", "Open components"],
            await CardPage.TabOrder(page, 5));
        Assert.Equal("/", await page.GetByRole(AriaRole.Link, new() { Name = "Open components" }).GetAttributeAsync("href"));
        await Expect(page.Locator("a[href*='evil']")).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task TheRedactedExportHoldsNoSecret()
    {
        var page = await CardPage.OpenAsync(browser, "completion", "awaiting", 1280);

        await page.GetByRole(AriaRole.Button, new() { Name = "Copy redacted summary" }).ClickAsync();

        var export = await page.Locator("pre[data-export]").InnerTextAsync();
        Assert.Contains("draft-0123456789abcdef0123456789abcdef", export);
        Assert.DoesNotContain("secret:", export);
    }

    [Fact]
    public async Task AnUnconfirmedRevisionIsNotCalledApplied()
    {
        var page = await CardPage.OpenAsync(browser, "completion", "unconfirmed", 1280);

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Configuration not confirmed" })).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("not confirmed yet");
    }

    [Theory]
    [InlineData(320)]
    [InlineData(390)]
    public async Task PhoneLayoutHasNoSidewaysScrollAndLargeTargets(int width)
    {
        var page = await CardPage.OpenAsync(browser, "completion", "awaiting", width);

        await CardPage.AssertNoSidewaysScroll(page);
        await CardPage.AssertTouchTarget(page.GetByRole(AriaRole.Button, new() { Name = "Check DNS" }));
    }
}
