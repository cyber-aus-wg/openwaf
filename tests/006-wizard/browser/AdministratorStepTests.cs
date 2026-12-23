using Microsoft.Playwright;
using Xunit;
using static Microsoft.Playwright.Assertions;

namespace CyberAus.OpenWAF.Setup.BrowserTests;

// WIZ-04 (FR-006-04): the administrator card alone, with a deterministic client.
public sealed class AdministratorStepTests(CardBrowser browser) : IClassFixture<CardBrowser>
{
    [Fact]
    public async Task TrustUnconfirmedAsksForTheFingerprintBeforeAnyCredential()
    {
        var page = await CardPage.OpenAsync(browser, "administrator", "trust", 1280);

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Secure OpenWAF" })).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("independent channel");
        await Expect(page.Locator("[aria-current='step']")).ToContainTextAsync("Verify this appliance");
        Assert.Equal(["How to check", "Fingerprint matches"], await CardPage.TabOrder(page, 2));
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Sign in & continue" })).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task ExpiredProofAsksForASignInAgain()
    {
        var page = await CardPage.OpenAsync(browser, "administrator", "expired", 1280);

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("Sign in again to continue.");
        Assert.Equal(["Sign in & continue"], await CardPage.TabOrder(page, 1));
    }

    [Fact]
    public async Task RecoveryIsConfirmedBeforeSignIn()
    {
        var page = await CardPage.OpenAsync(browser, "administrator", "recovery", 1280);

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("Confirm a recovery method");
        await Expect(page.Locator("[aria-current='step']")).ToContainTextAsync("Confirm recovery method");
        Assert.Equal(["Check recovery"], await CardPage.TabOrder(page, 1));
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Sign in & continue" })).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task VerifiedFreshSignInShowsContinueWithoutErrors()
    {
        var page = await CardPage.OpenAsync(browser, "administrator", "verified", 1280);

        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Continue" })).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Alert)).ToHaveCountAsync(0);
        await Expect(page.GetByText("Verify this appliance")).ToBeVisibleAsync();
    }

    [Theory]
    [InlineData(320)]
    [InlineData(390)]
    public async Task PhoneLayoutHasNoSidewaysScrollAndLargeTargets(int width)
    {
        var page = await CardPage.OpenAsync(browser, "administrator", "trust", width);

        await CardPage.AssertNoSidewaysScroll(page);
        await CardPage.AssertTouchTarget(page.GetByRole(AriaRole.Button, new() { Name = "How to check" }));
    }
}
