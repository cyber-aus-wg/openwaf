using System.Net;
using System.Text;
using System.Text.Json.Nodes;
using CyberAus.OpenWAF.Api;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.Extensions.Logging;
using Xunit;

namespace CyberAus.OpenWAF.Api.Tests;

// FR-006-11 and FR-006-02 over real HTTP: the draft routes. Grant and anti-forgery come from test delegates that
// stand in for 003's session; nothing here claims that session exists.
public sealed class SetupDraftApiTests : IAsyncLifetime
{
    private static readonly DateTimeOffset Now = new(2026, 12, 23, 0, 0, 0, TimeSpan.Zero);
    private const string Origin = "https://manage.openwaf.test";
    private readonly string root = Directory.CreateTempSubdirectory("openwaf-draft-api-").FullName;
    private WebApplication app = null!;
    private HttpClient client = null!;

    public async Task InitializeAsync()
    {
        (app, client) = await SetupApiHarness.StartAsync(root, Now, Origin);
    }

    public async Task DisposeAsync()
    {
        client.Dispose();
        await app.StopAsync();
        await app.DisposeAsync();
        Directory.Delete(root, recursive: true);
    }

    private async Task<HttpResponseMessage> Send(HttpMethod method, string path, object? body = null,
        string? grant = "current", string? origin = Origin, string? antiForgery = "token-current", string? ifMatch = null)
    {
        using var request = new HttpRequestMessage(method, path);
        if (body is not null)
        {
            request.Content = new StringContent(body as string ?? SetupJson.Write(body), Encoding.UTF8, "application/json");
        }
        if (grant is not null) request.Headers.Add("X-Test-Grant", grant);
        if (origin is not null) request.Headers.Add("Origin", origin);
        if (antiForgery is not null) request.Headers.Add("X-Anti-Forgery", antiForgery);
        if (ifMatch is not null) request.Headers.TryAddWithoutValidation("If-Match", ifMatch);
        return await client.SendAsync(request);
    }

    private static object Inputs(string host) => new
    {
        inputs = new SetupInputs
        {
            Website = new()
            {
                PublicHostname = host, OriginAddress = "origin-a.example.test", OriginPort = 8443,
                ExpectedName = "origin-a.example.test", TrustReference = "system", ApplicationProfile = "generic-https",
            },
        },
    };

    private int DraftFiles() => Directory.Exists(Path.Combine(root, "drafts"))
        ? Directory.GetFiles(Path.Combine(root, "drafts"), "*.json").Length : 0;

    private async Task<SetupDraft> Created(string host = "a.example.test")
    {
        var response = await Send(HttpMethod.Post, "/api/setup/drafts", Inputs(host));
        Assert.Equal(HttpStatusCode.Created, response.StatusCode);
        Assert.Equal("\"1\"", response.Headers.ETag!.Tag);
        return SetupRules.ReadDraft(await response.Content.ReadAsStringAsync()).Value!;
    }

    [Theory]
    [InlineData(null, Origin, "token-current", HttpStatusCode.Unauthorized)]
    [InlineData("expired", Origin, "token-current", HttpStatusCode.Forbidden)]
    [InlineData("current", "https://other.example.test", "token-current", HttpStatusCode.Forbidden)]
    [InlineData("current", Origin, null, HttpStatusCode.Forbidden)]
    public async Task ARefusedCreateWritesNoDraft(string? grant, string origin, string? token, HttpStatusCode expected)
    {
        var response = await Send(HttpMethod.Post, "/api/setup/drafts", Inputs("a.example.test"), grant, origin, token);

        Assert.Equal(expected, response.StatusCode);
        Assert.Equal(0, DraftFiles());
    }

    [Fact]
    public async Task ACreatedDraftIsBoundToTheObservedRevisionAndTheCaller()
    {
        var draft = await Created();

        Assert.Equal("revision-a", draft.ExpectedActiveRevision);
        Assert.Equal("admin-a", draft.OwnerScope);
        var current = await Send(HttpMethod.Get, "/api/setup/drafts");
        Assert.Equal(HttpStatusCode.OK, current.StatusCode);
        Assert.Equal(draft.DraftId, SetupRules.ReadDraft(await current.Content.ReadAsStringAsync()).Value!.DraftId);
    }

    [Fact]
    public async Task NoDraftIsNoContent() =>
        Assert.Equal(HttpStatusCode.NoContent, (await Send(HttpMethod.Get, "/api/setup/drafts")).StatusCode);

    [Fact]
    public async Task ASaveNeedsIfMatchAndAStaleOneIsRefusedWithoutAChange()
    {
        var draft = await Created();
        var path = "/api/setup/drafts/" + draft.DraftId;

        Assert.Equal(HttpStatusCode.BadRequest, (await Send(HttpMethod.Put, path, Inputs("b.example.test"))).StatusCode);
        var saved = await Send(HttpMethod.Put, path, Inputs("b.example.test"), ifMatch: "\"1\"");
        Assert.Equal(HttpStatusCode.OK, saved.StatusCode);
        Assert.Equal("\"2\"", saved.Headers.ETag!.Tag);
        var stale = await Send(HttpMethod.Put, path, Inputs("c.example.test"), ifMatch: "\"1\"");
        Assert.Equal(HttpStatusCode.PreconditionFailed, stale.StatusCode);

        var read = await Send(HttpMethod.Get, path);
        Assert.Equal("\"2\"", read.Headers.ETag!.Tag);
        Assert.Contains("b.example.test", await read.Content.ReadAsStringAsync());
    }

    [Fact]
    public async Task DiscardRemovesOnlyTheDraftAtTheStatedVersion()
    {
        var draft = await Created();
        var path = "/api/setup/drafts/" + draft.DraftId;

        Assert.Equal(HttpStatusCode.PreconditionFailed, (await Send(HttpMethod.Delete, path, ifMatch: "\"9\"")).StatusCode);
        Assert.Equal(1, DraftFiles());
        Assert.Equal(HttpStatusCode.NoContent, (await Send(HttpMethod.Delete, path, ifMatch: "\"1\"")).StatusCode);
        Assert.Equal(0, DraftFiles());
    }

    [Fact]
    public async Task CapabilitiesNeedAuthorityAndCarryNoSecretReference()
    {
        Assert.Equal(HttpStatusCode.Unauthorized,
            (await Send(HttpMethod.Get, "/api/setup/capabilities", grant: null)).StatusCode);

        var response = await Send(HttpMethod.Get, "/api/setup/capabilities");
        var text = await response.Content.ReadAsStringAsync();

        Assert.Equal(HttpStatusCode.OK, response.StatusCode);
        Assert.Equal("revision-a", JsonNode.Parse(text)!["activeRevision"]!.GetValue<string>());
        Assert.Contains("b.example.test", text);
        Assert.DoesNotContain("secret:", text);
    }

    [Theory]
    [InlineData("{", HttpStatusCode.BadRequest)]
    [InlineData("{\"inputs\":{\"unknown\":1}}", HttpStatusCode.UnprocessableEntity)]
    public async Task ABadBodyWritesNoDraft(string body, HttpStatusCode expected)
    {
        var response = await Send(HttpMethod.Post, "/api/setup/drafts", body);

        Assert.Equal(expected, response.StatusCode);
        Assert.Equal(0, DraftFiles());
    }
}
