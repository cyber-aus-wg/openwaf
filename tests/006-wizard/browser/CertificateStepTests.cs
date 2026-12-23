using Microsoft.Playwright;
using Xunit;
using static Microsoft.Playwright.Assertions;

namespace CyberAus.OpenWAF.Setup.BrowserTests;

// WIZ-06 (FR-006-06): the certificate card alone, with a deterministic issuance client.
public sealed class CertificateStepTests(CardBrowser browser) : IClassFixture<CardBrowser>
{
    [Fact]
    public async Task OnlyTheSelectedMethodIsExpanded()
    {
        var page = await CardPage.OpenAsync(browser, "certificate", "acme", 1280);

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "How should visitors connect?" })).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Radio, new() { Name = "Automatic · Let’s Encrypt" })).ToBeCheckedAsync();
        await Expect(page.GetByLabel("Contact e-mail")).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Search by hostname" })).ToHaveCountAsync(0);
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Choose chain" })).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task TheHttpChallengeIsShownButCannotBeChosen()
    {
        var page = await CardPage.OpenAsync(browser, "certificate", "acme", 1280);

        var option = page.Locator("option", new() { HasTextRegex = new("HTTP challenge") });
        Assert.NotNull(await option.GetAttributeAsync("disabled"));
        await Expect(page.GetByText("HTTP challenge is not offered: port 80 stays closed in this release.")).ToBeVisibleAsync();
    }

    [Fact]
    public async Task AutomaticIssuanceKeysInOrder()
    {
        var page = await CardPage.OpenAsync(browser, "certificate", "acme", 1280);

        Assert.Equal(
            ["Automatic · Let’s Encrypt", "Challenge", "Contact e-mail", "Check prerequisites", "Request certificate"],
            await CardPage.TabOrder(page, 5));
    }

    [Fact]
    public async Task AMismatchedImportIsExplainedAndNotOffered()
    {
        var page = await CardPage.OpenAsync(browser, "certificate", "mismatch", 1280);

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("does not cover the public name");
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Use certificate" })).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task AnExpiringCertificateWarnsBeforeItExpires()
    {
        var page = await CardPage.OpenAsync(browser, "certificate", "expiring", 1280);

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("expires within 30 days");
    }

    [Fact]
    public async Task AFailedIssuanceExplainsTheRecordAndOffersRetry()
    {
        var page = await CardPage.OpenAsync(browser, "certificate", "retry", 1280);

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("The DNS record is not in place yet.");
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Retry" })).ToBeEnabledAsync();
    }

    [Theory]
    [InlineData(320)]
    [InlineData(390)]
    public async Task PhoneLayoutHasNoSidewaysScrollAndLargeTargets(int width)
    {
        var page = await CardPage.OpenAsync(browser, "certificate", "acme", width);

        await CardPage.AssertNoSidewaysScroll(page);
        await CardPage.AssertTouchTarget(page.GetByRole(AriaRole.Button, new() { Name = "Check prerequisites" }));
    }
}
