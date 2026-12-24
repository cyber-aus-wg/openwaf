using Microsoft.Playwright;
using Xunit;
using static Microsoft.Playwright.Assertions;

namespace CyberAus.OpenWAF.Setup.BrowserTests;

// The released web app, not the test host. No setup API answers here (serve.py returns the page itself), and no
// management session exists, so these cases show the mount and its refusal only, not a working setup.
public sealed class SetupProductMountTests(CardBrowser browser) : IClassFixture<CardBrowser>
{
    private const float FirstRender = 60_000;

    private static string Product => Environment.GetEnvironmentVariable("OPENWAF_SETUP_PRODUCT_URL")
        ?? throw new InvalidOperationException("OPENWAF_SETUP_PRODUCT_URL is not set: run through run-browser.sh");

    [Theory]
    [InlineData("/setup")]
    [InlineData("/setup/activate?operation=op-0123456789abcdef")]
    [InlineData("/setup?state=completed")]
    public async Task WithoutTheApiTheSetupRouteSaysUnavailableAndOffersNoChange(string path)
    {
        var context = await browser.Browser.NewContextAsync();
        var page = await context.NewPageAsync();
        await page.GotoAsync(Product + path);

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("Setup is unavailable",
            new() { Timeout = FirstRender });
        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Configuration applied" })).ToHaveCountAsync(0);
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Get started →" })).ToHaveCountAsync(0);
        await Expect(page.GetByRole(AriaRole.Link, new() { Name = "Recovery guide" })).ToBeVisibleAsync();
    }
}
