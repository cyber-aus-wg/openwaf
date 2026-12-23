using Microsoft.Playwright;
using Xunit;
using static Microsoft.Playwright.Assertions;

namespace CyberAus.OpenWAF.Setup.BrowserTests;

// WIZ-09 (FR-006-09): the verification card alone, with deterministic validation and activation clients.
public sealed class VerificationStepTests(CardBrowser browser) : IClassFixture<CardBrowser>
{
    [Fact]
    public async Task PendingChecksShowTheirStatusAndBlockActivation()
    {
        var page = await CardPage.OpenAsync(browser, "verification", "pending", 1280);

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Verify and activate" })).ToBeVisibleAsync();
        await Expect(page.GetByText("Configuration and signatures")).ToBeVisibleAsync();
        await Expect(page.GetByText("Pending").First).ToBeVisibleAsync();
        // A disabled button cannot take focus, so only the enabled run control is in the keyboard order.
        Assert.Equal(["Run checks"], await CardPage.TabOrder(page, 1));
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Activate protection" })).ToBeDisabledAsync();
    }

    [Fact]
    public async Task VerificationSaysThatOriginsOutsideTheApprovedMatrixAreRefused()
    {
        var page = await CardPage.OpenAsync(browser, "verification", "pending", 1280);

        await Expect(page.GetByText("Origins outside the approved network matrix are refused.")).ToBeVisibleAsync();
    }

    [Fact]
    public async Task AnOriginOutsideTheMatrixIsRefusedInPlainWords()
    {
        var page = await CardPage.OpenAsync(browser, "verification", "refused", 1280);

        await page.GetByRole(AriaRole.Button, new() { Name = "Activate protection" }).ClickAsync();

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("not in the approved network matrix");
        await Expect(page.GetByRole(AriaRole.Status)).ToContainTextAsync("Refused: the active revision is unchanged.");
    }

    [Fact]
    public async Task AFailedCheckIsNamedAndTheRetryIsOffered()
    {
        var page = await CardPage.OpenAsync(browser, "verification", "failed", 1280);

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("Expected denial and independent receipt check did not pass.");
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Retry failed check" })).ToBeEnabledAsync();
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Activate protection" })).ToBeDisabledAsync();
    }

    [Fact]
    public async Task PassedChecksActivateOnceAndReportVerifiedOnlyWhenIndependentlyConfirmed()
    {
        var page = await CardPage.OpenAsync(browser, "verification", "passed", 1280);

        var activate = page.GetByRole(AriaRole.Button, new() { Name = "Activate protection" });
        await Expect(activate).ToBeEnabledAsync();
        await activate.ClickAsync();

        await Expect(page.GetByRole(AriaRole.Status)).ToContainTextAsync("Applied and independently verified: revision revision-b.");
        await Expect(activate).ToBeDisabledAsync();
    }

    [Fact]
    public async Task ALostActivationReplyIsReconciledAndNotSentAgain()
    {
        var page = await CardPage.OpenAsync(browser, "verification", "lost", 1280);

        await page.GetByRole(AriaRole.Button, new() { Name = "Activate protection" }).ClickAsync();

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("The activation reply was lost.");
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Activate protection" })).ToBeDisabledAsync();
        await page.GetByRole(AriaRole.Button, new() { Name = "Check operation status" }).ClickAsync();
        await Expect(page.GetByRole(AriaRole.Status)).ToContainTextAsync("Applied and independently verified");
    }

    [Fact]
    public async Task ARolledBackActivationReportsTheEffectiveRevision()
    {
        var page = await CardPage.OpenAsync(browser, "verification", "rollback", 1280);

        await page.GetByRole(AriaRole.Button, new() { Name = "Activate protection" }).ClickAsync();

        await Expect(page.GetByRole(AriaRole.Status)).ToContainTextAsync("Restored the previous revision revision-a.");
    }

    [Theory]
    [InlineData(320)]
    [InlineData(390)]
    public async Task PhoneLayoutHasNoSidewaysScrollAndLargeTargets(int width)
    {
        var page = await CardPage.OpenAsync(browser, "verification", "passed", width);

        await CardPage.AssertNoSidewaysScroll(page);
        await CardPage.AssertTouchTarget(page.GetByRole(AriaRole.Button, new() { Name = "Activate protection" }));
    }
}
