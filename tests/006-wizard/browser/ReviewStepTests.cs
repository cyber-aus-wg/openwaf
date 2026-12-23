using Microsoft.Playwright;
using Xunit;
using static Microsoft.Playwright.Assertions;

namespace CyberAus.OpenWAF.Setup.BrowserTests;

// FR-006-08 (WIZ-08): the review card alone, with a deterministic draft client.
public sealed class ReviewStepTests(CardBrowser browser) : IClassFixture<CardBrowser>
{
    [Fact]
    public async Task ReviewShowsSavedValuesWithDistinctEditButtonsAndNoSecrets()
    {
        var page = await CardPage.OpenAsync(browser, "review", "review", 1280);

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Review your website" })).ToBeVisibleAsync();
        await Expect(page.GetByText("www.example.com.au")).ToBeVisibleAsync();
        foreach (var name in new[] { "Edit public address", "Edit internal server", "Edit certificate", "Edit protection" })
        {
            await Expect(page.GetByRole(AriaRole.Button, new() { Name = name, Exact = true })).ToBeVisibleAsync();
        }
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Verify configuration →" })).ToBeEnabledAsync();
        Assert.DoesNotContain("secret:", await page.ContentAsync());
    }

    [Fact]
    public async Task ReviewSaysThatOriginsOutsideTheApprovedMatrixAreRefused()
    {
        var page = await CardPage.OpenAsync(browser, "review", "review", 1280);

        await Expect(page.GetByText("Origins outside the approved network matrix are refused.")).ToBeVisibleAsync();
    }

    [Fact]
    public async Task CancelRestoresTheSavedHostnameExactly()
    {
        var page = await CardPage.OpenAsync(browser, "review", "edit", 1280);

        await page.GetByRole(AriaRole.Button, new() { Name = "Edit public address", Exact = true }).ClickAsync();
        await page.GetByLabel("Public hostname").FillAsync("shop.example.com.au");
        await page.GetByRole(AriaRole.Button, new() { Name = "Cancel", Exact = true }).ClickAsync();

        await Expect(page.GetByLabel("Public hostname")).ToHaveCountAsync(0);
        await Expect(page.GetByText("www.example.com.au")).ToBeVisibleAsync();
        await Expect(page.GetByText("shop.example.com.au")).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task SaveUpdatesTheSummaryAndAskForTheChecksToRunAgain()
    {
        var page = await CardPage.OpenAsync(browser, "review", "edit", 1280);

        await page.GetByRole(AriaRole.Button, new() { Name = "Edit public address", Exact = true }).ClickAsync();
        await page.GetByLabel("Public hostname").FillAsync("shop.example.com.au");
        await page.GetByRole(AriaRole.Button, new() { Name = "Save changes", Exact = true }).ClickAsync();

        await Expect(page.GetByText("shop.example.com.au")).ToBeVisibleAsync();
        await Expect(page.GetByText("Checks need to run again")).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Verify configuration →" })).ToBeDisabledAsync();
    }

    [Fact]
    public async Task AConflictKeepsTheEditsForComparison()
    {
        var page = await CardPage.OpenAsync(browser, "review", "conflict", 1280);

        await page.GetByRole(AriaRole.Button, new() { Name = "Edit public address", Exact = true }).ClickAsync();
        await page.GetByLabel("Public hostname").FillAsync("shop.example.com.au");
        await page.GetByRole(AriaRole.Button, new() { Name = "Save changes", Exact = true }).ClickAsync();

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("changed in another window");
        await Expect(page.GetByLabel("Public hostname")).ToHaveValueAsync("shop.example.com.au");
    }

    [Fact]
    public async Task ChangesFromTheActiveVersionHideMaskedValues()
    {
        var page = await CardPage.OpenAsync(browser, "review", "changes", 1280);

        await page.GetByText("Show changes from the active version").ClickAsync();

        await Expect(page.GetByText("Trust reference changed (value hidden)")).ToBeVisibleAsync();
        Assert.DoesNotContain("secret:", await page.ContentAsync());
    }

    [Fact]
    public async Task UnresolvedItemsNameTheirStepAndBlockVerification()
    {
        var page = await CardPage.OpenAsync(browser, "review", "incomplete", 1280);

        await Expect(page.GetByRole(AriaRole.Alert)).ToContainTextAsync("Choose how visitors connect.");
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Open certificates" })).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Verify configuration →" })).ToBeDisabledAsync();
    }

    [Theory]
    [InlineData(320)]
    [InlineData(390)]
    public async Task PhoneLayoutHasNoSidewaysScrollAndLargeTargets(int width)
    {
        var page = await CardPage.OpenAsync(browser, "review", "review", width);

        await CardPage.AssertNoSidewaysScroll(page);
        await CardPage.AssertTouchTarget(page.GetByRole(AriaRole.Button, new() { Name = "Edit public address", Exact = true }));
    }
}
