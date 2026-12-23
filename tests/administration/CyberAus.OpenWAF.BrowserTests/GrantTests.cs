using System.Diagnostics;
using System.Text.Json.Nodes;
using Microsoft.Playwright;
using Xunit;

namespace CyberAus.OpenWAF.BrowserTests;

/// <summary>
/// FR-003-03, SC-003-01: a signed-in administrator loses access when the grant
/// ends, and neither a restart, a direct address nor restored files return it.
/// </summary>
public sealed partial class PortalTests
{
    [Fact]
    public async Task ARevokedGrantEndsTheRunningSessionAndStaysRevoked()
    {
        using var grants = new GrantStore(portal, expiresIn: TimeSpan.FromDays(30));
        grants.Run("reconcile");
        var visit = await portal.SignIn("admin-a");
        Assert.Equal(200, (await visit.Page.GotoAsync(portal.Url + "/data/portal.json"))!.Status);
        var restored = File.ReadAllText(portal.SiteFile("identity/users/users.yml"));

        grants.Run("revoke", "--approver", "test-approver", "grant-a");
        await AssertRefused(visit.Page);

        // A restored user file, then the reconciliation that follows any restore.
        File.WriteAllText(portal.SiteFile("identity/users/users.yml"), restored);
        grants.Run("reconcile");
        await portal.RestartIdentity();
        await AssertRefused(visit.Page);
        await visit.Context.CloseAsync();
    }

    [Fact]
    public async Task AnExpiringGrantEndsTheRunningSessionAtItsExpiry()
    {
        using var grants = new GrantStore(portal, expiresIn: TimeSpan.FromSeconds(30));
        grants.Run("reconcile");
        using var watch = grants.Start("watch");
        try
        {
            var visit = await portal.SignIn("admin-a");
            Assert.Equal(200, (await visit.Page.GotoAsync(portal.Url + "/data/portal.json"))!.Status);
            var wait = grants.Expires - DateTimeOffset.UtcNow + TimeSpan.FromSeconds(4);
            await Task.Delay(wait > TimeSpan.Zero ? wait : TimeSpan.Zero);
            await AssertRefused(visit.Page);
            await visit.Context.CloseAsync();
        }
        finally
        {
            watch.Kill();
        }
    }

    private async Task AssertRefused(IPage page)
    {
        // The identity service rereads a changed user file within moments.
        var status = 200;
        var body = "";
        for (var attempt = 0; attempt < 20; attempt++)
        {
            var response = await page.GotoAsync(portal.Url + "/data/portal.json");
            status = response!.Status;
            body = await page.ContentAsync();
            if (!body.Contains("componentId", StringComparison.Ordinal))
            {
                break;
            }
            await Task.Delay(250);
        }
        Assert.DoesNotContain("componentId", body);
        Assert.True(status == 403 || page.Url.Contains("/auth/", StringComparison.Ordinal), $"{status} {page.Url}");
    }

    private sealed class GrantStore : IDisposable
    {
        private readonly string _folder = Directory.CreateTempSubdirectory("openwaf-grants-").FullName;
        private readonly string _users;
        private readonly string _original;

        public DateTimeOffset Expires { get; }

        public GrantStore(Portal portal, TimeSpan expiresIn)
        {
            _users = portal.SiteFile("identity/users/users.yml");
            _original = File.ReadAllText(_users);
            var now = DateTimeOffset.UtcNow;
            Expires = now + expiresIn;
            static string Stamp(DateTimeOffset moment) => moment.ToString("yyyy-MM-dd'T'HH:mm:ss'Z'");
            var grant = new JsonObject
            {
                ["schemaVersion"] = "1.0.0", ["grant"] = "grant-a", ["actor"] = "admin-a", ["approver"] = "owner-a",
                ["target"] = "management", ["scope"] = "admin", ["approvedAt"] = Stamp(now.AddDays(-1)),
                ["lastUsedAt"] = Stamp(now.AddDays(-1)), ["revalidatedAt"] = Stamp(now.AddDays(-1)),
                ["expiresAt"] = Stamp(Expires), ["revokedAt"] = null,
            };
            File.WriteAllText(Path.Combine(_folder, "grants.json"), new JsonObject { ["grants"] = new JsonArray(grant) }.ToJsonString());
            File.WriteAllText(Path.Combine(_folder, "revocations.json"), "[]");
        }

        public Process Start(params string[] action)
        {
            var root = Environment.GetEnvironmentVariable("OPENWAF_E2E_ROOT")!;
            return Process.Start(new ProcessStartInfo("python3",
            [
                Path.Combine(root, "deploy/identity/grants.py"), .. action,
                "--grants", Path.Combine(_folder, "grants.json"),
                "--revocations", Path.Combine(_folder, "revocations.json"), "--users", _users,
            ]) { RedirectStandardOutput = true, RedirectStandardError = true })!;
        }

        public void Run(params string[] action)
        {
            using var process = Start(action);
            var error = process.StandardError.ReadToEndAsync();
            process.StandardOutput.ReadToEnd();
            process.WaitForExit();
            Assert.True(process.ExitCode == 0, error.Result);
        }

        /// <summary>Other cases share the stack: give the user file back as it was.</summary>
        public void Dispose()
        {
            File.WriteAllText(_users, _original);
            Directory.Delete(_folder, recursive: true);
        }
    }
}
