using Microsoft.Playwright;
using Xunit;

namespace CyberAus.OpenWAF.Setup.BrowserTests;

/// <summary>One Chromium for the feature 006 card tests. The card host is served by run-browser.sh.</summary>
public sealed class CardBrowser : IAsyncLifetime
{
    private IPlaywright _playwright = null!;

    public IBrowser Browser { get; private set; } = null!;

    public string Url { get; } = Environment.GetEnvironmentVariable("OPENWAF_SETUP_URL")
        ?? throw new InvalidOperationException("OPENWAF_SETUP_URL is not set: run through tests/006-wizard/run-browser.sh");

    public async Task InitializeAsync()
    {
        _playwright = await Playwright.CreateAsync();
        Browser = await _playwright.Chromium.LaunchAsync(new() { Headless = true });
    }

    public async Task DisposeAsync()
    {
        await Browser.DisposeAsync();
        _playwright.Dispose();
    }
}

/// <summary>Helpers that mount one card alone and read what a person can see and reach.</summary>
public static class CardPage
{
    /// <summary>
    /// Opens one card in a fresh context. Chromium aborts in-flight loopback fetches with ERR_NETWORK_CHANGED when
    /// the host's network routes change (other containers starting or stopping on the shared machine). Such an
    /// aborted attempt never renders, so it is retried in a new context. Any other failure is not retried.
    /// The 60-second render wait and every assertion stay as they are.
    /// </summary>
    public static async Task<IPage> OpenAsync(CardBrowser browser, string card, string scenario, int width, int height = 900)
    {
        const int attempts = 3;
        for (var attempt = 1; ; attempt++)
        {
            var result = await TryOpenAsync(browser, card, scenario, width, height, attempt);
            if (result.Page is not null)
            {
                return result.Page;
            }
            if (!result.NetworkAborted || attempt >= attempts)
            {
                throw new Xunit.Sdk.XunitException(result.Message);
            }
            await result.Context!.CloseAsync();
        }
    }

    private sealed record Attempt(IPage? Page, IBrowserContext? Context, bool NetworkAborted, string Message);

    private static async Task<Attempt> TryOpenAsync(CardBrowser browser, string card, string scenario, int width, int height, int attempt)
    {
        var context = await browser.Browser.NewContextAsync(new() { ViewportSize = new() { Width = width, Height = height } });
        var page = await context.NewPageAsync();
        var diagnostics = new List<string>();
        var networkAborted = false;
        page.Console += (_, message) => diagnostics.Add($"console.{message.Type}: {message.Text}");
        page.PageError += (_, error) => diagnostics.Add($"pageerror: {error}");
        page.RequestFailed += (_, request) =>
        {
            diagnostics.Add($"requestfailed: {request.Url} {request.Failure}");
            if (request.Failure is not null && request.Failure.Contains("ERR_NETWORK_CHANGED"))
            {
                networkAborted = true;
            }
        };
        page.Response += (_, response) => { if (response.Status >= 400) diagnostics.Add($"http {response.Status}: {response.Url}"); };
        await page.GotoAsync($"{browser.Url}/mount/{card}/{scenario}");
        // Wait for the card or for the host's placeholder, so a missing card fails with its stated reason.
        var deadline = DateTime.UtcNow.AddSeconds(60);
        while (DateTime.UtcNow < deadline)
        {
            if (await page.Locator($"[data-card='{card}']").CountAsync() > 0)
            {
                return new Attempt(page, context, false, string.Empty);
            }
            if (await page.Locator("[data-card-missing]").CountAsync() > 0)
            {
                throw new Xunit.Sdk.XunitException($"Card not built: {card} (the host shows its placeholder)");
            }
            if (networkAborted)
            {
                var message = $"Attempt {attempt} aborted by ERR_NETWORK_CHANGED: {card}/{scenario}\n"
                    + $"Diagnostics ({diagnostics.Count}):\n  " + string.Join("\n  ", diagnostics.Take(50));
                return new Attempt(null, context, true, message);
            }
            await Task.Delay(100);
        }
        var html = await page.ContentAsync();
        var failure = $"Card did not render within 60 seconds: {card}/{scenario} (attempt {attempt})\n"
            + $"Diagnostics ({diagnostics.Count}):\n  " + string.Join("\n  ", diagnostics.Take(50))
            + $"\nDOM (first 1500 chars):\n{html[..Math.Min(1500, html.Length)]}";
        return new Attempt(null, context, false, failure);
    }

    /// <summary>The accessible label of each element reached by pressing Tab from the start of the card.</summary>
    public static async Task<string[]> TabOrder(IPage page, int presses)
    {
        await page.EvaluateAsync("() => { document.activeElement?.blur(); window.scrollTo(0, 0); }");
        var order = new List<string>();
        for (var i = 0; i < presses; i++)
        {
            await page.Keyboard.PressAsync("Tab");
            order.Add(await page.EvaluateAsync<string>(
                "() => { const e = document.activeElement; if (!e || e === document.body) return ''; "
                + "const label = e.labels && e.labels.length ? e.labels[0].innerText : ''; "
                + "return (e.getAttribute('aria-label') || label || e.innerText || e.value || e.tagName).trim(); }"));
        }
        return [.. order];
    }

    public static async Task AssertNoSidewaysScroll(IPage page)
    {
        var overflow = await page.EvaluateAsync<bool>(
            "() => document.documentElement.scrollWidth > document.documentElement.clientWidth");
        Assert.False(overflow, "the page scrolls sideways");
    }

    public static async Task AssertTouchTarget(ILocator locator, double minimum = 44)
    {
        var box = await locator.BoundingBoxAsync();
        Assert.NotNull(box);
        Assert.True(box!.Height >= minimum, $"touch target is {box.Height:0.#} px high, below {minimum}");
    }
}
