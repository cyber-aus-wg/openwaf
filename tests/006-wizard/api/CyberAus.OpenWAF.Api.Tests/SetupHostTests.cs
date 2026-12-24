using System.Net;
using System.Text;
using System.Text.Json.Nodes;
using Microsoft.AspNetCore.Builder;
using Xunit;

namespace CyberAus.OpenWAF.Api.Tests;

// WIZ-04 and WIZ-11 at the destination: the composed setup API host with its file stores. The identity
// service is a recording stand-in for Authelia's auth-request endpoint; the activation volume is a folder.
public sealed class SetupHostTests : IAsyncLifetime
{
    private static readonly DateTimeOffset Now = new(2026, 12, 24, 0, 0, 0, TimeSpan.Zero);
    private const string Portal = "https://portal.openwaf.test:8443";
    private const string Inputs = """
        {"inputs":{"website":{"publicHostname":"a.example.test","originAddress":"origin-a.example.test",
        "originPort":8443,"expectedName":"origin-a.example.test","trustReference":"system",
        "applicationProfile":"generic-https"}}}
        """;

    private readonly string root = Directory.CreateTempSubdirectory("openwaf-host-").FullName;
    private readonly Identity identity = new();
    private WebApplication app = null!;
    private HttpClient http = null!;

    public async Task InitializeAsync()
    {
        foreach (var folder in new[] { "activation/requests", "activation/candidates", "activation/results", "audit" })
        {
            Directory.CreateDirectory(Path.Combine(root, folder));
        }
        File.WriteAllText(Path.Combine(root, "activation/results/status.json"),
            """{"activeRevision":"none","activeSite":null,"origins":[],"trustReferences":[],"policies":[]}""");
        await Start();
    }

    public async Task DisposeAsync()
    {
        await Stop();
        Directory.Delete(root, recursive: true);
    }

    private async Task Start()
    {
        app = SetupHost.Build(new SetupHostSettings(new Uri(Portal), "portal.openwaf.test",
                new Uri("http://identity.invalid:9091"), Path.Combine(root, "state"), Path.Combine(root, "activation"),
                Path.Combine(root, "audit")),
            () => Now, identity, "http://127.0.0.1:0");
        await app.StartAsync();
        http = new HttpClient { BaseAddress = new Uri(app.Urls.Single()) };
    }

    private async Task Stop()
    {
        http.Dispose();
        await app.StopAsync();
        await app.DisposeAsync();
    }

    private async Task<(HttpStatusCode Status, JsonNode? Body)> Send(HttpMethod method, string path,
        string? session = "session-a", string? token = null, string? origin = Portal, string? body = null,
        params (string, string)[] headers)
    {
        using var request = new HttpRequestMessage(method, path);
        if (session is not null)
        {
            request.Headers.Add("Cookie", "other=1; authelia_session=" + session);
        }
        if (method != HttpMethod.Get)
        {
            request.Content = new StringContent(body ?? Inputs, Encoding.UTF8, "application/json");
            if (origin is not null)
            {
                request.Headers.Add("Origin", origin);
            }
        }
        if (token is not null)
        {
            request.Headers.Add("X-Anti-Forgery", token);
        }
        foreach (var (name, value) in headers)
        {
            request.Headers.Add(name, value);
        }
        using var reply = await http.SendAsync(request);
        var text = await reply.Content.ReadAsStringAsync();
        return (reply.StatusCode, text.StartsWith('{') ? JsonNode.Parse(text) : null);
    }

    private async Task<string> Token(string session = "session-a")
    {
        var (status, body) = await Send(HttpMethod.Get, "api/setup/capabilities", session);
        Assert.Equal(HttpStatusCode.OK, status);
        return body!["antiForgery"]!.GetValue<string>();
    }

    [Fact]
    public async Task ASignedInAdministratorIsCheckedWithIdentityAndCreatesADraft()
    {
        var token = await Token();
        var (status, body) = await Send(HttpMethod.Post, "api/setup/drafts", token: token);

        Assert.Equal(HttpStatusCode.Created, status);
        Assert.Equal("admin-a", body!["ownerScope"]!.GetValue<string>());
        Assert.Equal("portal.openwaf.test", body["installationId"]!.GetValue<string>());
        var asked = identity.Seen[^1];
        Assert.Equal("http://identity.invalid:9091/auth/api/authz/auth-request", asked.Url);
        Assert.Equal("POST", asked.Headers["X-Original-Method"]);
        Assert.Equal(Portal + "/api/setup/drafts", asked.Headers["X-Original-URL"]);
        Assert.Equal("authelia_session=session-a", asked.Headers["Cookie"]);
    }

    [Theory]
    [InlineData("a%41b^c!d*e$f#g&h")]
    [InlineData("100%_x+y=z~|")]
    public async Task TheSessionCookieReachesIdentityExactlyAsItArrived(string value)
    {
        var (status, _) = await Send(HttpMethod.Get, "api/setup/capabilities", value);

        Assert.Equal(HttpStatusCode.OK, status);
        Assert.Equal("authelia_session=" + value, identity.Seen[^1].Headers["Cookie"]);
    }

    [Fact]
    public async Task ForgedIdentityHeadersGrantNothing()
    {
        identity.Answer = HttpStatusCode.Unauthorized;

        var (status, _) = await Send(HttpMethod.Get, "api/setup/capabilities", "forged", headers:
            [("Remote-User", "admin-a"), ("Remote-Groups", "openwaf-admins")]);

        Assert.Equal(HttpStatusCode.Unauthorized, status);
    }

    [Fact]
    public async Task WithoutASessionCookieIdentityIsNotAsked()
    {
        var (status, _) = await Send(HttpMethod.Get, "api/setup/capabilities", session: null);

        Assert.Equal(HttpStatusCode.Unauthorized, status);
        Assert.Empty(identity.Seen);
    }

    [Theory]
    [InlineData(HttpStatusCode.Unauthorized, HttpStatusCode.Unauthorized)]
    [InlineData(HttpStatusCode.Found, HttpStatusCode.Unauthorized)]
    [InlineData(HttpStatusCode.Forbidden, HttpStatusCode.Forbidden)]
    [InlineData(HttpStatusCode.InternalServerError, HttpStatusCode.ServiceUnavailable)]
    [InlineData(null, HttpStatusCode.ServiceUnavailable)]
    public async Task AnIdentityRefusalOrOutageNeverAdmits(HttpStatusCode? answer, HttpStatusCode expected)
    {
        identity.Answer = answer;

        var (status, _) = await Send(HttpMethod.Get, "api/setup/capabilities");

        Assert.Equal(expected, status);
    }

    [Fact]
    public async Task ASessionOutsideTheAdministratorGroupIsDenied()
    {
        identity.Groups = "staff,openwaf-admins-old";

        var (status, _) = await Send(HttpMethod.Get, "api/setup/capabilities");

        Assert.Equal(HttpStatusCode.Forbidden, status);
    }

    [Fact]
    public async Task AWithdrawnGrantEndsTheNextRequest()
    {
        var token = await Token();
        identity.Groups = "staff";

        var (status, _) = await Send(HttpMethod.Post, "api/setup/drafts", token: token);

        Assert.Equal(HttpStatusCode.Forbidden, status);
        Assert.False(Directory.Exists(Path.Combine(root, "state/drafts"))
            && Directory.EnumerateFiles(Path.Combine(root, "state/drafts"), "*.json").Any());
    }

    [Fact]
    public async Task AWriteNeedsThisSessionsAntiForgeryValueAndTheManagementOrigin()
    {
        var own = await Token("session-a");
        var other = await Token("session-b");
        Assert.NotEqual(own, other);

        foreach (var (token, origin, code) in new (string?, string?, string)[]
        {
            (null, Portal, "ANTI_FORGERY_MISSING"),
            (other, Portal, "ANTI_FORGERY_MISSING"),
            ("not-base64!", Portal, "ANTI_FORGERY_MISSING"),
            (own, "https://elsewhere.example.test", "ORIGIN_NOT_EXPECTED"),
            (own, null, "ORIGIN_NOT_EXPECTED"),
        })
        {
            var (status, body) = await Send(HttpMethod.Post, "api/setup/drafts", token: token, origin: origin);
            Assert.Equal(HttpStatusCode.Forbidden, status);
            Assert.Equal(code, body!["error"]!.GetValue<string>());
        }
    }

    [Fact]
    public async Task ARestartKeepsTheDraftAndTheAntiForgeryValue()
    {
        var token = await Token();
        Assert.Equal(HttpStatusCode.Created, (await Send(HttpMethod.Post, "api/setup/drafts", token: token)).Status);

        await Stop();
        await Start();

        Assert.Equal(token, await Token());
        Assert.Equal(HttpStatusCode.OK, (await Send(HttpMethod.Get, "api/setup/drafts")).Status);
    }

    [Fact]
    public async Task AUserNameThatIsNotAnIdentifierStillOwnsOneStableScope()
    {
        identity.User = "Ada Admin@example.test";
        var token = await Token();

        var (status, body) = await Send(HttpMethod.Post, "api/setup/drafts", token: token);

        Assert.Equal(HttpStatusCode.Created, status);
        Assert.Matches("^u-[0-9a-f]{32}$", body!["ownerScope"]!.GetValue<string>());
        Assert.Equal(HttpStatusCode.OK, (await Send(HttpMethod.Get, "api/setup/drafts")).Status);
    }

    [Fact]
    public async Task WithoutTheActivationVolumeADraftCannotBeCreated()
    {
        File.Delete(Path.Combine(root, "activation/results/status.json"));
        var token = await Token();

        Assert.Equal(HttpStatusCode.ServiceUnavailable,
            (await Send(HttpMethod.Post, "api/setup/drafts", token: token)).Status);
    }

    [Fact]
    public async Task AnAcceptedActivationWritesOneRequestAndItsAuditCarriesTheCorrelationId()
    {
        File.WriteAllText(Path.Combine(root, "activation/results/status.json"), """
            {"activeRevision":"none","activeSite":null,"origins":[{"address":"origin-a.example.test","port":8443}],
            "trustReferences":["secret:trust/origin-a"],"policies":[{"name":"policy-a","revision":"1",
            "limits":{"defaults":{"bodyBytes":1,"connectSeconds":1,"readSeconds":1},
            "maximums":{"bodyBytes":2,"connectSeconds":2,"readSeconds":2}}}]}
            """);
        var token = await Token();
        const string complete = """
            {"inputs":{"website":{"publicHostname":"a.example.test","originAddress":"origin-a.example.test",
            "originPort":8443,"expectedName":"origin-a.example.test","trustReference":"secret:trust/origin-a",
            "applicationProfile":"generic-https"},"certificate":{"mode":"import","reference":"secret:tls/a"},
            "protection":{"policyId":"policy-a","policyVersion":"1"}}}
            """;
        var (created, draft) = await Send(HttpMethod.Post, "api/setup/drafts", token: token, body: complete);
        Assert.Equal(HttpStatusCode.Created, created);

        var activate = $"api/setup/drafts/{draft!["draftId"]!.GetValue<string>()}/activate";
        const string request = """{"expectedActiveRevision":"none","draftVersion":1}""";
        var (status, accepted) = await Send(HttpMethod.Post, activate, token: token, body: request,
            headers: [("Idempotency-Key", "op-host-0001")]);
        var (again, _) = await Send(HttpMethod.Post, activate, token: token, body: request,
            headers: [("Idempotency-Key", "op-host-0001")]);

        Assert.Equal(HttpStatusCode.Accepted, status);
        Assert.Equal(HttpStatusCode.OK, again);
        Assert.Single(Directory.GetFiles(Path.Combine(root, "activation/requests")));
        var trail = File.ReadAllLines(Path.Combine(root, "audit/activation-audit.jsonl"))
            .Select(line => JsonNode.Parse(line)!).ToList();
        var linked = Assert.Single(trail, line => line["correlationId"] is not null);
        Assert.Equal(accepted!["correlationId"]!.GetValue<string>(), linked["correlationId"]!.GetValue<string>());
        Assert.Equal("op-host-0001", linked["operationId"]!.GetValue<string>());
    }

    [Fact]
    public async Task HealthNeedsNoSessionAndTellsNothing()
    {
        var (status, body) = await Send(HttpMethod.Get, "healthz", session: null);

        Assert.Equal(HttpStatusCode.OK, status);
        Assert.Null(body);
        Assert.Empty(identity.Seen);
    }

    private sealed class Identity : HttpMessageHandler
    {
        public HttpStatusCode? Answer { get; set; } = HttpStatusCode.OK;
        public string User { get; set; } = "admin-a";
        public string Groups { get; set; } = "openwaf-admins";
        public List<(string Url, Dictionary<string, string> Headers)> Seen { get; } = [];

        protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellation)
        {
            Seen.Add((request.RequestUri!.ToString(),
                request.Headers.ToDictionary(header => header.Key, header => string.Join(",", header.Value))));
            if (Answer is not { } status)
            {
                throw new HttpRequestException("identity is down");
            }
            var reply = new HttpResponseMessage(status);
            if (status == HttpStatusCode.OK)
            {
                reply.Headers.Add("Remote-User", User);
                reply.Headers.Add("Remote-Groups", Groups);
            }
            return Task.FromResult(reply);
        }
    }
}
