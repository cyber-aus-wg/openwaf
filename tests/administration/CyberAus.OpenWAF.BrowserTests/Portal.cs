using System.Diagnostics;
using System.Text.Json;
using System.Text.Json.Nodes;
using Microsoft.Playwright;
using Xunit;

namespace CyberAus.OpenWAF.BrowserTests;

/// <summary>
/// One browser against the disposable stack: enrols a synthetic administrator and
/// an ordinary user with a virtual authenticator, then hands out sessions.
/// </summary>
public sealed class Portal : IAsyncLifetime
{
    private IPlaywright _playwright = null!;
    private readonly Dictionary<string, JsonElement[]> _credentials = [];

    public IBrowser Browser { get; private set; } = null!;
    public string Url { get; } = Required("OPENWAF_E2E_URL");
    private string Password { get; } = Required("OPENWAF_E2E_PASSWORD");
    private string Site { get; } = Required("OPENWAF_E2E_SITE");
    private string Project { get; } = Required("OPENWAF_E2E_PROJECT");

    private static string Required(string name) => Environment.GetEnvironmentVariable(name)
        ?? throw new InvalidOperationException($"{name} is not set: run through tests/administration/access/rig.py");

    public async Task InitializeAsync()
    {
        _playwright = await Playwright.CreateAsync();
        Browser = await _playwright.Chromium.LaunchAsync(new()
        {
            Args =
            [
                "--host-resolver-rules=MAP portal.openwaf.test 127.0.0.1",
                // Trust only this run's synthetic key; WebAuthn refuses untrusted TLS.
                $"--ignore-certificate-errors-spki-list={Required("OPENWAF_E2E_SPKI")}",
                "--no-proxy-server",
            ],
        });
        await Enrol("admin-a");
        await Enrol("user-a");
    }

    public async Task DisposeAsync()
    {
        await Browser.DisposeAsync();
        _playwright.Dispose();
    }

    public sealed record Visit(IBrowserContext Context, IPage Page, ICDPSession Devtools, string Authenticator);

    public async Task<Visit> Open(BrowserNewContextOptions? options = null, bool userVerified = true)
    {
        var context = await Browser.NewContextAsync(options ?? new());
        var page = await context.NewPageAsync();
        var devtools = await context.NewCDPSessionAsync(page);
        await devtools.SendAsync("WebAuthn.enable");
        var added = await devtools.SendAsync("WebAuthn.addVirtualAuthenticator", new()
        {
            ["options"] = new Dictionary<string, object>
            {
                ["protocol"] = "ctap2",
                ["transport"] = "internal",
                ["hasResidentKey"] = true,
                ["hasUserVerification"] = true,
                ["isUserVerified"] = userVerified,
                ["automaticPresenceSimulation"] = true,
            },
        });
        return new(context, page, devtools, added!.Value.GetProperty("authenticatorId").GetString()!);
    }

    /// <summary>Carry the signature counter forward; a stale copy looks like a cloned key and is refused.</summary>
    public async Task Keep(Visit visit, string actor)
    {
        var stored = await visit.Devtools.SendAsync("WebAuthn.getCredentials", new() { ["authenticatorId"] = visit.Authenticator });
        _credentials[actor] = [.. stored!.Value.GetProperty("credentials").EnumerateArray().Select(item => item.Clone())];
    }

    public async Task UseCredentials(Visit visit, string actor)
    {
        foreach (var credential in _credentials[actor])
        {
            await visit.Devtools.SendAsync("WebAuthn.addCredential", new()
            {
                ["authenticatorId"] = visit.Authenticator,
                ["credential"] = credential,
            });
        }
    }

    /// <summary>Wait for Authelia's own redirect after the password, so ours does not race it.</summary>
    public async Task PasswordAndSettle(IPage page, string actor)
    {
        await EnterPassword(page, actor);
        await page.WaitForURLAsync(url => url == Url + "/" || url.Contains("/auth/2fa", StringComparison.Ordinal),
            new() { Timeout = 30_000, WaitUntil = WaitUntilState.Commit });
        // Asked of the document: WaitForLoadStateAsync can miss a load that arrives
        // with the commit and then never return.
        await page.WaitForFunctionAsync("() => document.readyState === 'complete'");
    }

    public async Task EnterPassword(IPage page, string actor)
    {
        await page.GotoAsync(Url + "/");
        await page.Locator("#username-textfield").FillAsync(actor);
        await page.Locator("#password-textfield").FillAsync(Password);
        await page.Locator("#sign-in-button").ClickAsync();
    }

    /// <summary>Password then the enrolled authenticator, through Authelia's own pages.</summary>
    public async Task<Visit> SignIn(string actor, BrowserNewContextOptions? options = null)
    {
        var visit = await Open(options);
        await UseCredentials(visit, actor);
        var log = new List<string>();
        visit.Page.Console += (_, message) => log.Add($"{message.Type}: {message.Text}");
        visit.Page.RequestFailed += (_, request) => log.Add($"failed: {request.Url} {request.Failure}");
        visit.Page.Response += (_, response) => { if (response.Status >= 400) { log.Add($"{response.Status}: {response.Url}"); } };
        await EnterPassword(visit.Page, actor);
        try
        {
            await visit.Page.WaitForURLAsync(Url + "/", new() { Timeout = 30_000 });
        }
        catch (TimeoutException error)
        {
            throw new InvalidOperationException($"sign-in did not finish at {visit.Page.Url}\n{string.Join('\n', log)}", error);
        }
        await Keep(visit, actor);
        return visit;
    }

    public async Task Enrol(string actor)
    {
        var visit = await Open();
        await PasswordAndSettle(visit.Page, actor);
        // An ordinary user is sent back to the refused portal, so go to the sign-in pages directly.
        await visit.Page.GotoAsync(Url + "/auth/settings");
        await Api(visit.Page, "POST", "/auth/api/user/session/elevation", null);
        await Api(visit.Page, "PUT", "/auth/api/user/session/elevation", new JsonObject { ["otc"] = OneTimeCode() });
        const string path = "/auth/api/secondfactor/webauthn/credential/register";
        var options = await Api(visit.Page, "PUT", path, new JsonObject { ["description"] = "virtual" });
        var credential = await visit.Page.EvaluateAsync<string>(
            """
            async options => JSON.stringify((await navigator.credentials.create(
                { publicKey: PublicKeyCredential.parseCreationOptionsFromJSON(JSON.parse(options)) })).toJSON())
            """, options.GetProperty("publicKey").GetRawText());
        await Api(visit.Page, "POST", path, JsonNode.Parse(credential)!.AsObject());
        await Keep(visit, actor);
        await visit.Context.CloseAsync();
    }

    /// <summary>
    /// Complete the second factor from the current page. Call it from the refused
    /// portal, which has no script, so Authelia's own prompt cannot race this one.
    /// </summary>
    public async Task SecondFactor(IPage page)
    {
        const string path = "/auth/api/secondfactor/webauthn";
        var options = await Api(page, "GET", path, null);
        var assertion = await page.EvaluateAsync<string>(
            """
            async options => JSON.stringify((await navigator.credentials.get(
                { publicKey: PublicKeyCredential.parseRequestOptionsFromJSON(JSON.parse(options)) })).toJSON())
            """, options.GetProperty("publicKey").GetRawText());
        await Api(page, "POST", path, new JsonObject { ["response"] = JsonNode.Parse(assertion) });
    }

    private static async Task<JsonElement> Api(IPage page, string method, string path, JsonObject? body)
    {
        var reply = await page.EvaluateAsync<string>(
            """
            async ([method, path, body]) => {
                const response = await fetch(path, { method, body,
                    headers: { 'Content-Type': 'application/json', Accept: 'application/json' } });
                return JSON.stringify({ status: response.status, body: await response.text() });
            }
            """, new[] { method, path, body?.ToJsonString() });
        using var outer = JsonDocument.Parse(reply);
        var status = outer.RootElement.GetProperty("status").GetInt32();
        var text = outer.RootElement.GetProperty("body").GetString()!;
        Assert.True(status is >= 200 and < 300, $"{method} {path}: {status} {text}");
        using var inner = JsonDocument.Parse(text);
        Assert.Equal("OK", inner.RootElement.GetProperty("status").GetString());
        return inner.RootElement.TryGetProperty("data", out var data) ? data.Clone() : default;
    }

    private string OneTimeCode()
    {
        using var process = Process.Start(new ProcessStartInfo("docker",
            ["exec", $"{Project}-identity-1", "cat", "/state/notification.txt"])
        { RedirectStandardOutput = true })!;
        var mail = process.StandardOutput.ReadToEnd();
        process.WaitForExit();
        var code = System.Text.RegularExpressions.Regex.Match(mail, @"(?m)^\s*([A-Z0-9]{6,10})\s*$");
        Assert.True(code.Success, "no one-time code in the enrolment message");
        return code.Groups[1].Value;
    }

    public string Container => $"{Project}-identity-1";

    public string SiteFile(string relative) => Path.Combine(Site, relative);

    public static void Docker(params string[] arguments)
    {
        using var process = Process.Start(new ProcessStartInfo("docker", arguments)
        { RedirectStandardOutput = true, RedirectStandardError = true })!;
        var error = process.StandardError.ReadToEndAsync();
        process.StandardOutput.ReadToEnd();
        process.WaitForExit();
        Assert.True(process.ExitCode == 0, error.Result);
    }

    public async Task RestartIdentity()
    {
        Docker("restart", Container);
        var visit = await Open();
        var status = 0;
        for (var attempt = 0; attempt < 60 && status != 200; attempt++)
        {
            await visit.Page.WaitForTimeoutAsync(500);
            status = (await visit.Page.GotoAsync(Url + "/auth/api/health"))!.Status;
        }
        await visit.Context.CloseAsync();
        Assert.Equal(200, status);
    }

    /// <summary>Change group membership the way an operator would: edit the user file.</summary>
    public void SetGroups(string actor, params string[] groups)
    {
        var path = Path.Combine(Site, "identity/users/users.yml");
        var users = JsonNode.Parse(File.ReadAllText(path))!;
        users["users"]![actor]!["groups"] = new JsonArray([.. groups.Select(group => (JsonNode)group)]);
        File.WriteAllText(path, users.ToJsonString());
    }
}
