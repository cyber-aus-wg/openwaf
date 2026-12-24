using Microsoft.Playwright;
using Xunit;
using static Microsoft.Playwright.Assertions;

namespace CyberAus.OpenWAF.Setup.BrowserTests;

// WIZ-12 (FR-006-12): the sequence driven through one draft, against the product wizard with a test-host server.
// "?state=fresh" seeds a signed-in administrator with no draft.
public sealed class SetupFlowTests(CardBrowser browser) : IClassFixture<CardBrowser>
{
    private const float FirstRender = 60_000;

    // The same rule as CardPage.OpenAsync: an attempt whose fetches Chromium aborted with ERR_NETWORK_CHANGED (a
    // network change on this shared machine) never boots and is retried. Anything else fails with what was seen.
    private async Task<IPage> OpenAsync(string path)
    {
        for (var attempt = 1; ; attempt++)
        {
            var context = await browser.Browser.NewContextAsync(new() { ViewportSize = new() { Width = 1280, Height = 900 } });
            var page = await context.NewPageAsync();
            var seen = new List<string>();
            page.Console += (_, message) => seen.Add($"console.{message.Type}: {message.Text}");
            page.PageError += (_, error) => seen.Add($"pageerror: {error}");
            page.RequestFailed += (_, request) => seen.Add($"requestfailed: {request.Url} {request.Failure}");
            await page.GotoAsync($"{browser.Url}{path}");
            try
            {
                await Expect(page.Locator("[data-card]")).ToBeVisibleAsync(new() { Timeout = FirstRender });
                return page;
            }
            catch (PlaywrightException) when (attempt < 3 && seen.Any(line => line.Contains("ERR_NETWORK_CHANGED")))
            {
                Console.WriteLine($"Attempt {attempt} of {path} aborted by ERR_NETWORK_CHANGED");
                await context.CloseAsync();
            }
            catch (PlaywrightException error)
            {
                throw new Xunit.Sdk.XunitException($"No card at {path}: {error.Message}\n" + string.Join("\n", seen.Take(50)));
            }
        }
    }

    private static ILocator Heading(IPage page, string name) => page.GetByRole(AriaRole.Heading, new() { Name = name });

    private static ILocator Button(IPage page, string name) =>
        page.GetByRole(AriaRole.Button, new() { Name = name, Exact = true });

    private static async Task ToWebsite(IPage page)
    {
        await Button(page, "Get started →").ClickAsync();
        await Button(page, "Continue").ClickAsync();
        await Expect(Heading(page, "Your website")).ToBeVisibleAsync();
    }

    private static async Task FillWebsite(IPage page)
    {
        await page.GetByLabel("Public hostname").FillAsync("shop.example.com.au");
        await page.GetByLabel("Internal server").FillAsync("web01.example.com.au");
        await page.GetByLabel("HTTPS port").FillAsync("443");
    }

    private static async Task ToReview(IPage page)
    {
        await ToWebsite(page);
        await FillWebsite(page);
        await Button(page, "Test connection").ClickAsync();
        await Expect(Button(page, "Test again")).ToBeVisibleAsync();
        await Button(page, "Continue →").ClickAsync();
        await Expect(Heading(page, "How should visitors connect?")).ToBeVisibleAsync();
        await page.GetByLabel("Automatic · Let’s Encrypt").CheckAsync();
        await page.GetByLabel("Contact e-mail").FillAsync("ops@example.com.au");
        await Button(page, "Request certificate").ClickAsync();
        await Button(page, "Continue →").ClickAsync();
        await Expect(Heading(page, "Choose protection")).ToBeVisibleAsync();
        await Button(page, "Continue →").ClickAsync();
        await Expect(Heading(page, "Review your website")).ToBeVisibleAsync();
    }

    [Fact]
    public async Task OneDraftRunsFromWelcomeToCompletionAndAnotherWebsite()
    {
        var page = await OpenAsync("/setup?state=fresh");
        await ToReview(page);
        await Expect(page.GetByText("shop.example.com.au")).ToBeVisibleAsync();
        await Button(page, "Verify configuration →").ClickAsync();
        await Button(page, "Run checks").ClickAsync();
        await Button(page, "Activate protection").ClickAsync();
        await Expect(page).ToHaveURLAsync(new System.Text.RegularExpressions.Regex("/setup/activate\\?operation=op-"));
        await Button(page, "Continue →").ClickAsync();
        await Expect(Heading(page, "Configuration applied")).ToBeVisibleAsync();
        await page.GetByRole(AriaRole.Link, new() { Name = "Add another website" }).ClickAsync();
        await Expect(Heading(page, "Your website")).ToBeVisibleAsync();
        await Expect(page.GetByText("shop.example.com.au")).ToBeVisibleAsync();
        await Expect(page.GetByLabel("Public hostname")).ToHaveValueAsync("");
    }

    [Fact]
    public async Task ADeepLinkPastAnIncompleteStepOpensTheEarliestOpenCard()
    {
        var page = await OpenAsync("/setup/review?state=fresh");

        await Expect(Heading(page, "Your website")).ToBeVisibleAsync(new() { Timeout = FirstRender });
        await Expect(page).ToHaveURLAsync(new System.Text.RegularExpressions.Regex("/setup/website"));
    }

    [Fact]
    public async Task SaveAndExitKeepsTheDraftAndWelcomeOffersResume()
    {
        var page = await OpenAsync("/setup?state=fresh");
        await ToWebsite(page);
        await FillWebsite(page);

        await Button(page, "Save and exit").ClickAsync();

        await Expect(Heading(page, "Welcome to OpenWAF")).ToBeVisibleAsync();
        await Expect(page.GetByText("Draft saved")).ToBeVisibleAsync();
        await Button(page, "Resume setup").ClickAsync();
        await Expect(Heading(page, "How should visitors connect?")).ToBeVisibleAsync();
    }

    [Fact]
    public async Task EditingFromReviewReturnsToReviewWithTheOtherValuesKept()
    {
        var page = await OpenAsync("/setup?state=fresh");
        await ToReview(page);

        await Button(page, "Edit protection").ClickAsync();
        await Button(page, "Open this card").ClickAsync();
        await Expect(Heading(page, "Choose protection")).ToBeVisibleAsync();
        await Button(page, "Return to review").ClickAsync();

        await Expect(Heading(page, "Review your website")).ToBeVisibleAsync();
        await Expect(page.GetByText("shop.example.com.au")).ToBeVisibleAsync();
    }

    [Fact]
    public async Task BackFromALaterCardKeepsTheTypedValues()
    {
        var page = await OpenAsync("/setup?state=fresh");
        await ToWebsite(page);
        await FillWebsite(page);
        await Button(page, "← Back").ClickAsync();
        await Expect(Heading(page, "Secure OpenWAF")).ToBeVisibleAsync();

        await page.GoBackAsync();

        await Expect(page.GetByLabel("Public hostname")).ToHaveValueAsync("shop.example.com.au");
    }
}
