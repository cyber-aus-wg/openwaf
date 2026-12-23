using Microsoft.Playwright;
using Xunit;
using static Microsoft.Playwright.Assertions;

namespace CyberAus.OpenWAF.BrowserTests;

/// <summary>FR-003-01..05; IDENTITY-01, UI-01, the permitted and denied parts of PORT-02..04.</summary>
public sealed partial class PortalTests(Portal portal) : IClassFixture<Portal>
{
    private static BrowserNewContextOptions Size(int width, int height = 900) =>
        new() { ViewportSize = new() { Width = width, Height = height } };

    [Fact]
    public async Task AnApprovedAdministratorSeesEveryComponentOnce()
    {
        var visit = await portal.SignIn("admin-a");
        var cards = visit.Page.Locator(".component");
        await Expect(cards).ToHaveCountAsync(4);
        var ids = new List<string?>();
        foreach (var card in await cards.AllAsync())
        {
            ids.Add(await card.GetAttributeAsync("data-component"));
            await Expect(card.GetByRole(AriaRole.Link)).ToHaveCountAsync(5);
        }
        Assert.Equal(["extension", "identity", "management", "portal"], ids.Order());
        await visit.Context.CloseAsync();
    }

    [Fact]
    public async Task AnAuthenticatorWithoutUserVerificationIsRefused()
    {
        var visit = await portal.Open(userVerified: false);
        await portal.UseCredentials(visit, "admin-a");
        await portal.EnterPassword(visit.Page, "admin-a");
        await visit.Page.WaitForTimeoutAsync(5000);
        Assert.Contains("/auth/", visit.Page.Url);
        await visit.Page.GotoAsync(portal.Url + "/data/portal.json");
        Assert.StartsWith(portal.Url + "/auth/", visit.Page.Url);
        await visit.Context.CloseAsync();
    }

    [Fact]
    public async Task AnOrdinaryUserWithAnAuthenticatorIsRefused()
    {
        var visit = await portal.Open();
        await portal.UseCredentials(visit, "user-a");
        await portal.PasswordAndSettle(visit.Page, "user-a");
        await portal.SecondFactor(visit.Page);
        await portal.Keep(visit, "user-a");
        var reply = await visit.Page.GotoAsync(portal.Url + "/data/portal.json");
        Assert.Equal(403, reply!.Status);
        await visit.Context.CloseAsync();
    }

    [Theory]
    [InlineData(320, 1)]
    [InlineData(390, 1)]
    [InlineData(599, 1)]
    [InlineData(600, 2)]
    [InlineData(959, 2)]
    [InlineData(960, 2)]
    [InlineData(1279, 2)]
    [InlineData(1280, 3)]
    [InlineData(1920, 3)]
    public async Task LayoutFollowsTheWidth(int width, int columns)
    {
        var visit = await portal.SignIn("admin-a", Size(width));
        var page = visit.Page;
        await Expect(page.Locator(".component")).ToHaveCountAsync(4);
        var lefts = await page.Locator(".component").EvaluateAllAsync<int[]>(
            "cards => cards.map(card => Math.round(card.getBoundingClientRect().left))");
        Assert.Equal(columns, lefts.Distinct().Count());
        Assert.True(await page.EvaluateAsync<bool>("document.documentElement.scrollWidth <= window.innerWidth"), "page scrolls sideways");
        var menu = page.GetByRole(AriaRole.Button, new() { Name = "Open menu" });
        var recovery = page.GetByRole(AriaRole.Navigation, new() { Name = "Main" }).GetByRole(AriaRole.Link, new() { Name = "Recovery" });
        if (width < 960)
        {
            await Expect(menu).ToBeVisibleAsync();
            await menu.ClickAsync();
        }
        else
        {
            await Expect(menu).ToBeHiddenAsync();
        }
        await Expect(recovery).ToBeInViewportAsync();
        await visit.Context.CloseAsync();
    }

    [Fact]
    public async Task ZoomedToTwoHundredPercentNothingScrollsSideways()
    {
        // 200% zoom of a 1280 px window leaves 640 CSS pixels at twice the density.
        var options = Size(640, 450);
        options.DeviceScaleFactor = 2;
        var visit = await portal.SignIn("admin-a", options);
        await Expect(visit.Page.Locator(".component")).ToHaveCountAsync(4);
        Assert.True(await visit.Page.EvaluateAsync<bool>("document.documentElement.scrollWidth <= window.innerWidth"));
        await visit.Context.CloseAsync();
    }

    [Fact]
    public async Task TheMenuLoadsAndNavigatesWithOnlyTheApplianceReachable()
    {
        var visit = await portal.SignIn("admin-a");
        var page = visit.Page;
        var outside = new List<string>();
        var errors = new List<string>();
        await visit.Context.RouteAsync("**/*", route =>
        {
            if (route.Request.Url.StartsWith(portal.Url + "/", StringComparison.Ordinal))
            {
                return route.ContinueAsync();
            }
            outside.Add(route.Request.Url);
            return route.AbortAsync();
        });
        page.Console += (_, message) => { if (message.Type == "error") { errors.Add(message.Text); } };
        await page.ReloadAsync();
        await Expect(page.Locator(".component")).ToHaveCountAsync(4);
        var guides = await page.Locator(".component a[href^='/docs/']").EvaluateAllAsync<string[]>(
            "links => [...new Set(links.map(link => link.getAttribute('href')))]");
        Assert.True(guides.Length >= 12);
        foreach (var path in guides.Concat(["/docs/getting-started/", "/docs/configuration/", "/docs/implementation/", "/docs/recovery/"]))
        {
            var reply = await page.GotoAsync(portal.Url + path);
            Assert.True(reply!.Status == 200, path);
            await Expect(page.Locator("main h1")).ToBeVisibleAsync();
        }
        Assert.Empty(outside);
        Assert.Empty(errors);
        await visit.Context.CloseAsync();
    }

    [Fact]
    public async Task KeyboardReachesContentAndSchemeCanBeChosen()
    {
        var visit = await portal.SignIn("admin-a");
        var page = visit.Page;
        await Expect(page.Locator(".component")).ToHaveCountAsync(4);
        await page.ReloadAsync();
        await Expect(page.Locator(".component")).ToHaveCountAsync(4);
        await page.Keyboard.PressAsync("Tab");
        await Expect(page.Locator(".skip")).ToBeFocusedAsync();
        const string background = "getComputedStyle(document.body).backgroundColor";
        var scheme = page.GetByRole(AriaRole.Button, new() { NameRegex = new("Colour scheme") });
        await scheme.ClickAsync();
        await Expect(scheme).ToHaveTextAsync("Light");
        Assert.Equal("rgb(250, 248, 243)", await page.EvaluateAsync<string>(background));
        await scheme.ClickAsync();
        await Expect(scheme).ToHaveTextAsync("Dark");
        await Expect(page.Locator("body")).ToHaveCSSAsync("background-color", "rgb(3, 20, 43)");
        await visit.Context.CloseAsync();
    }

    [Fact]
    public async Task GuidesStayReadableWhenWebAssemblyCannotRun()
    {
        var options = new BrowserNewContextOptions { JavaScriptEnabled = false };
        var signedIn = await portal.SignIn("admin-a");
        options.StorageState = await signedIn.Context.StorageStateAsync();
        var context = await portal.Browser.NewContextAsync(options);
        var page = await context.NewPageAsync();
        await page.GotoAsync(portal.Url + "/");
        await page.GetByRole(AriaRole.Link, new() { Name = "recovery guide" }).ClickAsync();
        await Expect(page.Locator("main h1")).ToHaveTextAsync("Recovery");
        await context.CloseAsync();
        await signedIn.Context.CloseAsync();
    }

    [Fact]
    public async Task ADirectVisitAfterRemovalFromTheGroupIsRefused()
    {
        var visit = await portal.SignIn("admin-a");
        var target = portal.Url + "/data/portal.json";
        Assert.Equal(200, (await visit.Page.GotoAsync(target))!.Status);
        try
        {
            portal.SetGroups("admin-a", "staff");
            var status = 200;
            for (var attempt = 0; attempt < 10 && status == 200; attempt++)
            {
                await visit.Page.WaitForTimeoutAsync(500);
                status = (await visit.Page.GotoAsync(target))!.Status;
            }
            Assert.Equal(403, status);
        }
        finally
        {
            portal.SetGroups("admin-a", "openwaf-admins");
            await visit.Context.CloseAsync();
        }
    }

    private async Task AssertSignInRequired(IPage page)
    {
        await page.GotoAsync(portal.Url + "/data/portal.json");
        Assert.StartsWith(portal.Url + "/auth/", page.Url);
    }

    [Fact]
    public async Task ARestartOfTheIdentityServiceRequiresAFreshSignIn()
    {
        var visit = await portal.SignIn("admin-a");
        await portal.RestartIdentity();
        await AssertSignInRequired(visit.Page);
        await visit.Context.CloseAsync();
    }

    [Fact]
    public async Task AnExpiredSessionIsRefused()
    {
        var file = portal.SiteFile("identity/configuration.yml");
        var original = await File.ReadAllTextAsync(file);
        try
        {
            var shortened = original.Replace("expiration: '1 hour'", "expiration: '5 seconds'");
            Assert.NotEqual(original, shortened);
            await File.WriteAllTextAsync(file, shortened);
            await portal.RestartIdentity();
            var visit = await portal.SignIn("admin-a");
            await visit.Page.WaitForTimeoutAsync(8000);
            await AssertSignInRequired(visit.Page);
            await visit.Context.CloseAsync();
        }
        finally
        {
            await File.WriteAllTextAsync(file, original);
            await portal.RestartIdentity();
        }
    }

    [Fact]
    public async Task ALostAuthenticatorIsRemovedAndReplaced()
    {
        var lost = await portal.Open();
        await portal.UseCredentials(lost, "admin-a");
        Portal.Docker("exec", portal.Container, "authelia", "storage", "user", "webauthn", "delete", "admin-a",
            "--all", "--config", "/config/configuration.yml", "--config", "/config/notifier.yml");
        await portal.PasswordAndSettle(lost.Page, "admin-a");
        await lost.Page.WaitForTimeoutAsync(3000);
        await AssertSignInRequired(lost.Page);
        await lost.Context.CloseAsync();

        await portal.Enrol("admin-a");
        var replaced = await portal.SignIn("admin-a");
        await Expect(replaced.Page.Locator(".component")).ToHaveCountAsync(4);
        await replaced.Context.CloseAsync();
    }

    [Fact]
    public async Task AStaleMenuSaysSo()
    {
        var file = portal.SiteFile("portal/current/data/status.json");
        var original = await File.ReadAllTextAsync(file);
        try
        {
            var fixture = Path.Combine(AppContext.BaseDirectory, "fixtures/status-stale.json");
            await File.WriteAllTextAsync(file, await File.ReadAllTextAsync(fixture));
            var visit = await portal.SignIn("admin-a");
            await Expect(visit.Page.GetByRole(AriaRole.Status)).ToContainTextAsync("Stale");
            await visit.Context.CloseAsync();
        }
        finally
        {
            await File.WriteAllTextAsync(file, original);
        }
    }

    [Fact]
    public async Task VeryLongNamesWrapOnTheNarrowestScreen()
    {
        var visit = await portal.SignIn("admin-a", Size(320));
        var name = new string('n', 300);
        // Served from the published file: route.FetchAsync ignores the browser's host mapping.
        var published = await File.ReadAllTextAsync(portal.SiteFile("portal/current/data/portal.json"));
        await visit.Context.RouteAsync("**/data/portal.json", route => route.FulfillAsync(new()
        {
            ContentType = "application/json",
            Body = published.Replace("Synthetic extension", name),
        }));
        await visit.Page.ReloadAsync();
        await Expect(visit.Page.GetByText(name)).ToBeVisibleAsync();
        Assert.True(await visit.Page.EvaluateAsync<bool>("document.documentElement.scrollWidth <= window.innerWidth"));
        await visit.Context.CloseAsync();
    }
}
