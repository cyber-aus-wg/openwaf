using Microsoft.Playwright;
using Xunit;
using static Microsoft.Playwright.Assertions;

namespace CyberAus.OpenWAF.Setup.BrowserTests;

// WIZ-12 (FR-006-12), RED: the sequenced setup page at /setup does not exist yet in the card host.
// Expected to fail until T048 mounts the independently tested cards in one sequence.
public sealed class SetupSequenceTests(CardBrowser browser) : IClassFixture<CardBrowser>
{
    private static readonly string[] Cards =
    [
        "Welcome",
        "Administrator",
        "Website",
        "Certificate",
        "Protection",
        "Review",
        "Verification",
        "Completion",
    ];

    [Fact]
    public async Task TimelineListsTheEightCardsInOrder()
    {
        var context = await browser.Browser.NewContextAsync(new() { ViewportSize = new() { Width = 1280, Height = 900 } });
        var page = await context.NewPageAsync();
        await page.GotoAsync($"{browser.Url}/setup");

        var timeline = page.GetByRole(AriaRole.Navigation, new() { Name = "Setup progress" });
        await Expect(timeline).ToBeVisibleAsync();
        var items = timeline.GetByRole(AriaRole.Listitem);
        await Expect(items).ToHaveCountAsync(Cards.Length);
        for (var i = 0; i < Cards.Length; i++)
        {
            await Expect(items.Nth(i)).ToContainTextAsync(Cards[i]);
        }
    }

    [Fact]
    public async Task BrowserBackReturnsToTheEarlierCardWithoutSkippingAPrerequisite()
    {
        var context = await browser.Browser.NewContextAsync(new() { ViewportSize = new() { Width = 1280, Height = 900 } });
        var page = await context.NewPageAsync();
        await page.GotoAsync($"{browser.Url}/setup");

        await page.GetByRole(AriaRole.Button, new() { Name = "Get started →" }).ClickAsync();
        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Administrator" })).ToBeVisibleAsync();

        await page.GoBackAsync();
        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Welcome to OpenWAF" })).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Administrator" })).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task ReloadingDuringAnInterruptedStepResumesTheSameCard()
    {
        var context = await browser.Browser.NewContextAsync(new() { ViewportSize = new() { Width = 1280, Height = 900 } });
        var page = await context.NewPageAsync();
        await page.GotoAsync($"{browser.Url}/setup");

        await page.GetByRole(AriaRole.Button, new() { Name = "Get started →" }).ClickAsync();
        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Administrator" })).ToBeVisibleAsync();

        await page.ReloadAsync();
        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Administrator" })).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Welcome to OpenWAF" })).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task ForwardAfterBackReturnsToTheSameEarliestValidCard()
    {
        var context = await browser.Browser.NewContextAsync(new() { ViewportSize = new() { Width = 1280, Height = 900 } });
        var page = await context.NewPageAsync();
        await page.GotoAsync($"{browser.Url}/setup");

        await page.GetByRole(AriaRole.Button, new() { Name = "Get started →" }).ClickAsync();
        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Administrator" })).ToBeVisibleAsync();
        await page.GoBackAsync();
        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Welcome to OpenWAF" })).ToBeVisibleAsync();

        await page.GoForwardAsync();
        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Administrator" })).ToBeVisibleAsync();
    }

    [Fact]
    public async Task ChangingTheHostnameAfterVerificationReturnsToTheWebsiteCard()
    {
        var context = await browser.Browser.NewContextAsync(new() { ViewportSize = new() { Width = 1280, Height = 900 } });
        var page = await context.NewPageAsync();
        await page.GotoAsync($"{browser.Url}/setup?state=verification");

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Verification" })).ToBeVisibleAsync();
        await page.GetByRole(AriaRole.Button, new() { Name = "Edit website" }).ClickAsync();

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Website" })).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Verification" })).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task ReopeningDuringActivationShowsTheRequestOnceAndDoesNotRepeatIt()
    {
        var context = await browser.Browser.NewContextAsync(new() { ViewportSize = new() { Width = 1280, Height = 900 } });
        var page = await context.NewPageAsync();
        await page.GotoAsync($"{browser.Url}/setup?state=activating");

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Verification" })).ToBeVisibleAsync();
        await page.ReloadAsync();
        await Expect(page.GetByText("Activation already requested")).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Activate" })).ToHaveCountAsync(0);
    }

    [Fact]
    public async Task AddingAnotherWebsitePreservesTheApprovedValuesOfTheFirstSite()
    {
        var context = await browser.Browser.NewContextAsync(new() { ViewportSize = new() { Width = 1280, Height = 900 } });
        var page = await context.NewPageAsync();
        await page.GotoAsync($"{browser.Url}/setup?state=completed");

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Configuration applied" })).ToBeVisibleAsync();
        await page.GetByRole(AriaRole.Link, new() { Name = "Add another website" }).ClickAsync();

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Website" })).ToBeVisibleAsync();
        await Expect(page.GetByText("www.example.com.au")).ToBeVisibleAsync();
    }
}
