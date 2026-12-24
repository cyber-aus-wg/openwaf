using System.Diagnostics;
using System.Text.Json.Nodes;
using Microsoft.Playwright;
using Xunit;
using static Microsoft.Playwright.Assertions;

namespace CyberAus.OpenWAF.BrowserTests;

// WIZ-04, WIZ-11 and WIZ-12 against running services: the shipped proxy, identity and setup API images with
// synthetic identities and a virtual authenticator. The activation status is written by the rig; nothing is applied.
public sealed class SetupLiveTests(Portal portal) : IClassFixture<Portal>
{
    private const float FirstRender = 60_000;

    private static string Project => Environment.GetEnvironmentVariable("OPENWAF_E2E_PROJECT")!;

    private static string Docker(params string[] arguments)
    {
        var start = new ProcessStartInfo("docker", arguments) { RedirectStandardOutput = true, RedirectStandardError = true };
        using var process = Process.Start(start)!;
        var error = process.StandardError.ReadToEndAsync();
        var output = process.StandardOutput.ReadToEnd();
        process.WaitForExit();
        return output + error.Result;
    }

    private static async Task<(int Status, string Body)> Fetch(IPage page, string method, string path,
        string? token = null, bool forged = false)
    {
        var reply = await page.EvaluateAsync<string[]>(
            """
            async ([method, path, token, forged]) => {
                const headers = { 'Content-Type': 'application/json' };
                if (token) headers['X-Anti-Forgery'] = token;
                if (forged) { headers['Remote-User'] = 'admin-a'; headers['Remote-Groups'] = 'openwaf-admins'; }
                const response = await fetch(path, { method, headers, redirect: 'manual',
                    body: method === 'GET' ? undefined : '{"inputs":{}}' });
                return [String(response.status), await response.text()];
            }
            """, new[] { method, path, token, forged ? "yes" : null });
        return (int.Parse(reply[0]), reply[1]);
    }

    private static ILocator Button(IPage page, string name) =>
        page.GetByRole(AriaRole.Button, new() { Name = name, Exact = true });

    private static ILocator Heading(IPage page, string name) => page.GetByRole(AriaRole.Heading, new() { Name = name });

    [Fact]
    public async Task ASignedInAdministratorSavesOneDraftAndResumesItAfterAReload()
    {
        var visit = await portal.SignIn("admin-a");
        var page = visit.Page;
        await page.GotoAsync(portal.Url + "/setup");
        await Button(page, "Get started →").ClickAsync(new() { Timeout = FirstRender });
        await Button(page, "Continue").ClickAsync();
        await Expect(Heading(page, "Your website")).ToBeVisibleAsync();
        await page.GetByLabel("Public hostname").FillAsync("shop.example.com.au");
        await page.GetByLabel("Internal server").FillAsync("web01.example.com.au");
        await page.GetByLabel("HTTPS port").FillAsync("443");

        await Button(page, "Save and exit").ClickAsync();
        await Expect(page.GetByText("Draft saved")).ToBeVisibleAsync();
        await page.ReloadAsync();

        await Button(page, "Resume setup").ClickAsync(new() { Timeout = FirstRender });
        await Expect(Heading(page, "How should visitors connect?")).ToBeVisibleAsync();
        var (status, body) = await Fetch(page, "GET", "/api/setup/drafts");
        Assert.Equal(200, status);
        var draft = JsonNode.Parse(body)!;
        Assert.Equal("admin-a", draft["ownerScope"]!.GetValue<string>());
        Assert.Equal("shop.example.com.au", draft["inputs"]!["website"]!["publicHostname"]!.GetValue<string>());
        Assert.Equal(1, draft["draftVersion"]!.GetValue<int>());
        await visit.Context.CloseAsync();
    }

    [Fact]
    public async Task RequestsWithoutAuthorityOrAntiForgeryAreRefused()
    {
        var anonymous = await portal.Open();
        await anonymous.Page.GotoAsync(portal.Url + "/auth/");
        Assert.Equal(401, (await Fetch(anonymous.Page, "GET", "/api/setup/capabilities")).Status);
        Assert.Equal(401, (await Fetch(anonymous.Page, "GET", "/api/setup/capabilities", forged: true)).Status);

        var ordinary = await portal.Open();
        await portal.UseCredentials(ordinary, "user-a");
        await portal.PasswordAndSettle(ordinary.Page, "user-a");
        await portal.SecondFactor(ordinary.Page);
        Assert.Equal(403, (await Fetch(ordinary.Page, "GET", "/api/setup/capabilities")).Status);
        await portal.Keep(ordinary, "user-a");

        var admin = await portal.SignIn("admin-a");
        var (status, body) = await Fetch(admin.Page, "POST", "/api/setup/drafts");
        Assert.Equal(403, status);
        Assert.Contains("ANTI_FORGERY_MISSING", body);
        Assert.Contains("ANTI_FORGERY_MISSING", (await Fetch(admin.Page, "POST", "/api/setup/drafts", "bm90LWl0")).Body);

        // Flow F2: a caller that reaches the API directly, with identity headers and no session, gets nothing.
        var direct = Docker("exec", $"{Project}-management-1", "wget", "-S", "-q", "-O", "-",
            "--header", "Remote-User: admin-a", "--header", "Remote-Groups: openwaf-admins",
            "http://setup-api:8060/api/setup/capabilities");
        Assert.Contains("401", direct);
        Assert.DoesNotContain("antiForgery", direct);

        foreach (var visit in new[] { anonymous, ordinary, admin })
        {
            await visit.Context.CloseAsync();
        }
    }

    [Fact]
    public async Task AStoppedSetupApiLeavesThePortalAndAPlainMessage()
    {
        var visit = await portal.SignIn("admin-a");
        Docker("stop", $"{Project}-setup-api-1");
        try
        {
            await visit.Page.GotoAsync(portal.Url + "/setup");
            await Expect(Heading(visit.Page, "Setup is unavailable")).ToBeVisibleAsync(new() { Timeout = FirstRender });
            await visit.Page.GetByRole(AriaRole.Link, new() { Name = "Recovery guide" }).First.ClickAsync();
            await Expect(visit.Page).ToHaveURLAsync(portal.Url + "/docs/recovery/");
            await Expect(visit.Page.Locator("h1")).ToContainTextAsync("Recover", new() { IgnoreCase = true });
        }
        finally
        {
            Docker("start", $"{Project}-setup-api-1");
            await visit.Context.CloseAsync();
        }
    }
}
