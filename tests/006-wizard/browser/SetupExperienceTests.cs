using Microsoft.Playwright;
using Xunit;
using static Microsoft.Playwright.Assertions;

namespace CyberAus.OpenWAF.Setup.BrowserTests;

// WIZ-13 (FR-006-13), RED: the responsive, accessible setup page with offline help does not exist yet.
// Expected to fail until T048 mounts /setup and T050 adds the timeline, drawer, themes and fallbacks.
//
// Not covered here, and not claimed: "Protection continues" as an observed fact. These cases check only what
// the page says and offers when its API, its runtime or the session is lost. That an allowed request still
// reaches the origin while the setup API is stopped needs the gateway rig (WIZ-14 and the 007 Core proof).
//
// The seeded state (?state=review-long-labels) follows the SetupSequenceTests seam and is a test-host
// input, not a product contract.
public sealed class SetupExperienceTests(CardBrowser browser) : IClassFixture<CardBrowser>
{
    private const float FirstRender = 60_000;

    // A hostname label at the DNS limit of 63 characters, twice, so no layout can rely on a short value.
    private const string LongHostname =
        "an-unusually-long-public-hostname-label-that-reaches-the-dns-max.another-unusually-long-label-for-the-same-website-used-in-tests.example.com.au";

    private async Task<IPage> OpenAsync(int width, int height, string path = "/setup", ColorScheme? scheme = null,
        Func<IPage, Task>? before = null)
    {
        var context = await browser.Browser.NewContextAsync(new()
        {
            ViewportSize = new() { Width = width, Height = height },
            ColorScheme = scheme,
        });
        var page = await context.NewPageAsync();
        if (before is not null)
        {
            await before(page);
        }
        await page.GotoAsync($"{browser.Url}{path}");
        return page;
    }

    private static ILocator Timeline(IPage page) => page.GetByRole(AriaRole.Navigation, new() { Name = "Setup progress" });

    private static Task<double> BackgroundLuminance(IPage page) => page.EvaluateAsync<double>(
        "() => { const c = getComputedStyle(document.body).backgroundColor.match(/[\\d.]+/g).map(Number); "
        + "const f = v => { v /= 255; return v <= 0.03928 ? v / 12.92 : Math.pow((v + 0.055) / 1.055, 2.4); }; "
        + "return 0.2126 * f(c[0]) + 0.7152 * f(c[1]) + 0.0722 * f(c[2]); }");

    private static Task<bool> FocusIsOrphaned(IPage page) => page.EvaluateAsync<bool>(
        "() => { const e = document.activeElement; return !e || e === document.body || e === document.documentElement; }");

    [Fact]
    public async Task PhoneDrawerOpensKeepsFocusInsideAndReturnsItOnEscape()
    {
        var page = await OpenAsync(390, 844);

        var open = page.GetByRole(AriaRole.Button, new() { Name = "Open setup progress" });
        await Expect(open).ToBeVisibleAsync(new() { Timeout = FirstRender });
        await Expect(Timeline(page)).ToBeHiddenAsync();
        await CardPage.AssertNoSidewaysScroll(page);
        await CardPage.AssertTouchTarget(open);

        await open.ClickAsync();
        await Expect(Timeline(page)).ToBeVisibleAsync();
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Close" })).ToBeVisibleAsync();
        for (var i = 0; i < 16; i++)
        {
            await page.Keyboard.PressAsync("Tab");
            Assert.False(await page.EvaluateAsync<bool>("() => !!document.activeElement.closest('main')"),
                "focus left the open drawer for the card behind it");
            Assert.False(await FocusIsOrphaned(page), "focus was lost while the drawer was open");
        }

        await page.Keyboard.PressAsync("Escape");
        await Expect(Timeline(page)).ToBeHiddenAsync();
        await Expect(open).ToBeFocusedAsync();
        await CardPage.AssertNoSidewaysScroll(page);
    }

    [Fact]
    public async Task DesktopShowsTheTimelineOnceBesideOneCard()
    {
        var page = await OpenAsync(1280, 900);

        await Expect(Timeline(page)).ToBeVisibleAsync(new() { Timeout = FirstRender });
        await Expect(Timeline(page)).ToHaveCountAsync(1);
        await Expect(page.Locator("[data-card]")).ToHaveCountAsync(1);
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Open setup progress" })).ToHaveCountAsync(0);
        await CardPage.AssertNoSidewaysScroll(page);
    }

    [Fact]
    public async Task KeyboardStartsAtTheSkipLinkAndAStepChangeFocusesTheNewHeading()
    {
        var page = await OpenAsync(1280, 900);
        await Expect(Timeline(page)).ToBeVisibleAsync(new() { Timeout = FirstRender });

        Assert.Equal("Skip to content", (await CardPage.TabOrder(page, 1))[0]);

        var start = page.GetByRole(AriaRole.Button, new() { Name = "Get started →" });
        await start.FocusAsync();
        await page.Keyboard.PressAsync("Enter");

        var heading = page.GetByRole(AriaRole.Heading, new() { Name = "Secure OpenWAF" });
        await Expect(heading).ToBeVisibleAsync();
        await Expect(heading).ToBeFocusedAsync();
        Assert.False(await FocusIsOrphaned(page), "focus was lost when the card changed");
    }

    [Fact]
    public async Task ZoomTo200PercentKeepsOneCardAndNoSidewaysScroll()
    {
        // 200% zoom of a 1280 by 900 window, emulated by halving the CSS viewport (as the 003 suite does).
        var page = await OpenAsync(640, 450);

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Welcome to OpenWAF" }))
            .ToBeVisibleAsync(new() { Timeout = FirstRender });
        await Expect(page.Locator("[data-card]")).ToHaveCountAsync(1);
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Get started →" })).ToBeVisibleAsync();
        await CardPage.AssertNoSidewaysScroll(page);
    }

    [Theory]
    [InlineData(320)]
    [InlineData(600)]
    [InlineData(1280)]
    public async Task LongLabelsWrapInsideTheCardAndTheTimeline(int width)
    {
        var page = await OpenAsync(width, 900, "/setup?state=review-long-labels");

        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Review your website" }))
            .ToBeVisibleAsync(new() { Timeout = FirstRender });
        await Expect(page.GetByText(LongHostname).First).ToBeVisibleAsync();
        await CardPage.AssertNoSidewaysScroll(page);
    }

    [Theory]
    [InlineData(ColorScheme.Dark, true)]
    [InlineData(ColorScheme.Light, false)]
    public async Task TheSystemThemeIsFollowedInBothModes(ColorScheme scheme, bool dark)
    {
        var page = await OpenAsync(1280, 900, scheme: scheme);

        await Expect(Timeline(page)).ToBeVisibleAsync(new() { Timeout = FirstRender });
        var luminance = await BackgroundLuminance(page);
        Assert.True(dark ? luminance < 0.2 : luminance > 0.7, $"page background luminance is {luminance:0.###} in {scheme}");
        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Welcome to OpenWAF" })).ToBeVisibleAsync();
        await CardPage.AssertNoSidewaysScroll(page);
    }

    [Fact]
    public async Task TheThemeControlSwitchesToDarkAndBackWithoutLosingTheCard()
    {
        var page = await OpenAsync(1280, 900, scheme: ColorScheme.Light);
        await Expect(Timeline(page)).ToBeVisibleAsync(new() { Timeout = FirstRender });

        await page.GetByRole(AriaRole.Button, new() { Name = "Theme" }).ClickAsync();
        await page.GetByRole(AriaRole.Menuitem, new() { Name = "Dark" }).ClickAsync();
        Assert.True(await BackgroundLuminance(page) < 0.2, "the dark theme was not applied");
        await Expect(page.GetByRole(AriaRole.Heading, new() { Name = "Welcome to OpenWAF" })).ToBeVisibleAsync();

        await page.GetByRole(AriaRole.Button, new() { Name = "Theme" }).ClickAsync();
        await page.GetByRole(AriaRole.Menuitem, new() { Name = "Light" }).ClickAsync();
        Assert.True(await BackgroundLuminance(page) > 0.7, "the light theme was not restored");
        Assert.False(await FocusIsOrphaned(page), "focus was lost when the theme changed");
    }

    [Fact]
    public async Task AStoppedApiOffersTheLocalGuideRecoveryAndCatalogueAndNoChange()
    {
        var page = await OpenAsync(1280, 900, before: p => p.RouteAsync("**/api/setup/**", route => route.AbortAsync()));

        var alert = page.GetByRole(AriaRole.Alert);
        await Expect(alert).ToContainTextAsync("Setup is unavailable", new() { Timeout = FirstRender });
        await Expect(alert).ToContainTextAsync("Protection continues with the active configuration");
        await AssertLocalLink(page, "Setup guide", "/docs/");
        await AssertLocalLink(page, "Recovery guide", "/docs/recovery/");
        await AssertLocalLink(page, "Open components", "/");
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Get started →" })).ToHaveCountAsync(0);
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Activate" })).ToHaveCountAsync(0);
        await CardPage.AssertNoSidewaysScroll(page);
    }

    [Fact]
    public async Task BlockedWebAssemblyLeavesAStaticPageWithTheLocalGuideAndRecovery()
    {
        var page = await OpenAsync(1280, 900, before: p => p.RouteAsync("**/*.wasm", route => route.AbortAsync()));

        await Expect(page.GetByText("OpenWAF setup could not start in this browser"))
            .ToBeVisibleAsync(new() { Timeout = FirstRender });
        await Expect(page.GetByText("Protection continues with the active configuration")).ToBeVisibleAsync();
        await AssertLocalLink(page, "Setup guide", "/docs/");
        await AssertLocalLink(page, "Recovery guide", "/docs/recovery/");
        Assert.False(await page.EvaluateAsync<bool>("() => document.getElementById('app').innerText.trim() === 'Loading'"),
            "the page still shows only its loading text");
        await CardPage.AssertNoSidewaysScroll(page);
    }

    [Fact]
    public async Task ALostIdentityAsksToSignInAgainAndShowsNoDraftValue()
    {
        var page = await OpenAsync(1280, 900, "/setup?state=review",
            before: p => p.RouteAsync("**/api/setup/**", route => route.FulfillAsync(new() { Status = 401 })));

        var alert = page.GetByRole(AriaRole.Alert);
        await Expect(alert).ToContainTextAsync("Your session has ended", new() { Timeout = FirstRender });
        await Expect(page.GetByRole(AriaRole.Link, new() { Name = "Sign in again" })).ToBeVisibleAsync();
        await Expect(page.GetByText("www.example.com.au")).ToHaveCountAsync(0);
        await Expect(page.GetByRole(AriaRole.Button, new() { Name = "Activate" })).ToHaveCountAsync(0);
        await AssertLocalLink(page, "Recovery guide", "/docs/recovery/");
    }

    [Fact]
    public async Task HelpAndRecoveryStayOnTheApplianceAndNoRequestLeavesIt()
    {
        var requests = new List<string>();
        var page = await OpenAsync(1280, 900, before: p =>
        {
            p.Request += (_, request) => requests.Add(request.Url);
            return Task.CompletedTask;
        });

        await Expect(Timeline(page)).ToBeVisibleAsync(new() { Timeout = FirstRender });
        await AssertLocalLink(page, "Local help", "/docs/");
        await AssertLocalLink(page, "Recovery guide", "/docs/recovery/");
        Assert.All(requests, url => Assert.StartsWith(browser.Url, url));
        Assert.Equal(0, await page.Locator("a[target='_blank']").CountAsync());
    }

    // A local link: same origin, under the stated path, and it never opens a new window.
    private async Task AssertLocalLink(IPage page, string name, string pathPrefix)
    {
        var link = page.GetByRole(AriaRole.Link, new() { Name = name }).First;
        await Expect(link).ToBeVisibleAsync();
        var href = await link.EvaluateAsync<string>("e => e.href");
        Assert.StartsWith($"{browser.Url}{pathPrefix}", href);
        Assert.NotEqual("_blank", await link.GetAttributeAsync("target"));
    }
}
