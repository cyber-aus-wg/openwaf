using CyberAus.OpenWAF.Web.ViewModels.Setup;
using Microsoft.AspNetCore.Builder;
using Xunit;

namespace CyberAus.OpenWAF.Api.Tests;

// The browser's client against the real routes and draft store: one authorised draft, end to end. The grant and
// anti-forgery delegates stand in for 003's session.
public sealed class SetupClientTests : IAsyncLifetime
{
    private static readonly DateTimeOffset Now = new(2026, 12, 23, 0, 0, 0, TimeSpan.Zero);
    private const string Origin = "https://manage.openwaf.test";
    private readonly string root = Directory.CreateTempSubdirectory("openwaf-client-").FullName;
    private WebApplication app = null!;
    private HttpClient http = null!;

    public async Task InitializeAsync()
    {
        (app, http) = await SetupApiHarness.StartAsync(root, Now, Origin);
        http.DefaultRequestHeaders.Add("X-Test-Grant", "current");
        http.DefaultRequestHeaders.Add("Origin", Origin);
    }

    public async Task DisposeAsync()
    {
        http.Dispose();
        await app.StopAsync();
        await app.DisposeAsync();
        Directory.Delete(root, recursive: true);
    }

    private HttpSetupServer Server() => new(http, () => Now, () => "token-current");

    private static SetupInputs Inputs() => new()
    {
        Website = new()
        {
            PublicHostname = "a.example.test", OriginAddress = "origin-a.example.test", OriginPort = 8443,
            ExpectedName = "origin-a.example.test", TrustReference = "secret:trust/origin-a", ApplicationProfile = "generic-https",
        },
        Certificate = new() { Mode = CertificateMode.Import, Reference = "secret:tls/a" },
        Protection = new() { PolicyId = "policy-a", PolicyVersion = "1" },
    };

    [Fact]
    public async Task ADraftIsCreatedSavedReloadedActivatedOnceAndReadBack()
    {
        var server = Server();
        var empty = await server.LoadAsync(null, default);
        Assert.Equal(SetupAvailability.Ready, empty.Availability);
        Assert.Null(empty.Draft);
        Assert.Equal("revision-a", empty.Environment.ActiveRevision);

        var created = (await server.CreateAsync(Inputs(), default)).Draft!;
        var saved = await server.SaveAsync(created.DraftId, 1, Inputs(), default);
        Assert.Equal(2, saved.Draft!.DraftVersion);
        Assert.Equal(DraftOutcome.Conflict, (await server.SaveAsync(created.DraftId, 1, Inputs(), default)).Outcome);

        var reopened = Server();
        Assert.Equal(2, (await reopened.LoadAsync(null, default)).Draft!.DraftVersion);
        var operation = await reopened.ActivateAsync("op-client-0001", created.DraftId, "", "revision-a", default);
        Assert.True(operation.Phase == ActivationPhase.Applied, operation.ErrorCode);
        Assert.Equal(ActivationPhase.Applied, (await Server().LoadAsync("op-client-0001", default)).Operation!.Phase);
    }

    [Theory]
    [InlineData(null, SetupAvailability.SessionEnded)]
    [InlineData("expired", SetupAvailability.SessionEnded)]
    public async Task WithoutAuthorityNothingIsLoaded(string? grant, SetupAvailability expected)
    {
        http.DefaultRequestHeaders.Remove("X-Test-Grant");
        if (grant is not null) http.DefaultRequestHeaders.Add("X-Test-Grant", grant);

        var snapshot = await Server().LoadAsync(null, default);

        Assert.Equal(expected, snapshot.Availability);
        Assert.Null(snapshot.Draft);
    }

    [Fact]
    public async Task APageServedInPlaceOfTheApiIsUnavailable()
    {
        using var other = new HttpClient(new Fixed()) { BaseAddress = new Uri("http://127.0.0.1/") };

        var snapshot = await new HttpSetupServer(other, () => Now).LoadAsync(null, default);

        Assert.Equal(SetupAvailability.Unavailable, snapshot.Availability);
    }

    private sealed class Fixed : HttpMessageHandler
    {
        protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken cancellation) =>
            Task.FromResult(new HttpResponseMessage { Content = new StringContent("<!doctype html>", null, "text/html") });
    }
}
