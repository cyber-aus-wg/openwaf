using System.Net;
using System.Text;
using System.Text.Json.Nodes;
using CyberAus.OpenWAF.Api;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.Extensions.Logging;
using Xunit;

namespace CyberAus.OpenWAF.Api.Tests;

// FR-006-11 and WIZ-11: real HTTP on loopback, a spy for the host and the audit trail, and the real
// orchestration service. Only the 001 host, lock and audit are doubles; the grant and anti-forgery are read by
// the test delegates standing in for 003's session.
public sealed class SetupApiTests : IAsyncLifetime
{
    private static readonly DateTimeOffset Now = new(2026, 12, 23, 0, 0, 0, TimeSpan.Zero);
    private const string Origin = "https://manage.openwaf.test";
    private const string AntiForgery = "token-current";
    private readonly string root = Directory.CreateTempSubdirectory("openwaf-api-").FullName;
    private WebApplication? app;
    private HttpClient? client;
    private SetupDraftStore? drafts;
    private string draftId = "";
    private readonly SpyHost host = new();
    private readonly SpyAudit audit = new();
    private readonly SpyOperations operations = new();
    private readonly SpyLock deployment = new();

    public async Task InitializeAsync()
    {
        drafts = new SetupDraftStore(Path.Combine(root, "drafts"), () => Now);
        var created = drafts.Create(new SetupPrincipal("admin-a", "fixture-a", true, Now.AddHours(1)),
            "site-a", "revision-a", Complete());
        draftId = created.Draft!.DraftId;
        var builder = WebApplication.CreateBuilder(Array.Empty<string>());
        builder.WebHost.UseUrls("http://127.0.0.1:0");
        builder.Logging.ClearProviders();
        app = builder.Build();
        app.MapSetupApi(new SetupApiOptions(
            Origin,
            context => context.Request.Headers["X-Test-Grant"].ToString() switch
            {
                "current" => new SetupPrincipal("admin-a", "fixture-a", true, Now.AddHours(1)),
                "expired" => new SetupPrincipal("admin-a", "fixture-a", true, Now.AddMinutes(-1)),
                _ => null,
            },
            context => context.Request.Headers["X-Anti-Forgery"].ToString() == AntiForgery,
            drafts,
            new SetupActivationService(drafts, host, operations, deployment, audit, ["generic-https"], () => Now)));
        await app.StartAsync();
        client = new HttpClient { BaseAddress = new Uri(app.Urls.Single()) };
    }

    public async Task DisposeAsync()
    {
        client?.Dispose();
        if (app is not null)
        {
            await app.StopAsync();
            await app.DisposeAsync();
        }
        Directory.Delete(root, recursive: true);
    }

    private sealed record Call(string? Grant = "current", string? Origin = Origin, string? AntiForgery = AntiForgery,
        string? Key = "op-api-0001", object? Body = null);

    private async Task<HttpResponseMessage> Activate(Call call, string? draft = null)
    {
        using var request = new HttpRequestMessage(HttpMethod.Post, $"/api/setup/drafts/{draft ?? draftId}/activate")
        {
            Content = new StringContent((call.Body ?? new { expectedActiveRevision = "revision-a", draftVersion = 1 }).ToJson(),
                Encoding.UTF8, "application/json"),
        };
        Decorate(request, call);
        return await client!.SendAsync(request);
    }

    private async Task<HttpResponseMessage> Read(string operationId, Call call)
    {
        using var request = new HttpRequestMessage(HttpMethod.Get, $"/api/setup/operations/{operationId}");
        Decorate(request, call);
        return await client!.SendAsync(request);
    }

    private static void Decorate(HttpRequestMessage request, Call call)
    {
        if (call.Grant is not null)
        {
            request.Headers.Add("X-Test-Grant", call.Grant);
        }
        if (call.Origin is not null)
        {
            request.Headers.Add("Origin", call.Origin);
        }
        if (call.AntiForgery is not null)
        {
            request.Headers.Add("X-Anti-Forgery", call.AntiForgery);
        }
        if (call.Key is not null)
        {
            request.Headers.Add("Idempotency-Key", call.Key);
        }
    }

    private static SetupInputs Complete() => new()
    {
        Website = new()
        {
            PublicHostname = "a.example.test", OriginAddress = "origin-a.example.test", OriginPort = 8443,
            ExpectedName = "origin-a.example.test", TrustReference = "secret:trust/origin-a", ApplicationProfile = "generic-https",
        },
        Certificate = new() { Mode = CertificateMode.Acme, Reference = "secret:tls/site-a", Challenge = "dns-01", Renewal = CertificateRenewal.Automatic },
        Protection = new() { PolicyId = "policy-a", PolicyVersion = "1" },
    };

    [Fact]
    public async Task ACurrentGrantSubmitsOnceAndTheOperationIsReadableByItsId()
    {
        // The host runs asynchronously: the request stays pending until it answers.
        host.Asynchronous = true;
        var response = await Activate(new Call());

        Assert.Equal(HttpStatusCode.Accepted, response.StatusCode);
        Assert.Equal("/api/setup/operations/op-api-0001", response.Headers.Location?.OriginalString);
        Assert.Single(host.Submissions);
        var read = await Read("op-api-0001", new Call());
        Assert.Equal(HttpStatusCode.OK, read.StatusCode);
        Assert.Equal("requested", JsonNode.Parse(await read.Content.ReadAsStringAsync())!["phase"]!.GetValue<string>());
    }

    [Fact]
    public async Task AnExpiredGrantIsDeniedBeforeAnySideEffect()
    {
        var response = await Activate(new Call(Grant: "expired"));

        Assert.Equal(HttpStatusCode.Forbidden, response.StatusCode);
        Assert.Empty(host.Submissions);
        Assert.Empty(operations.Records);
        Assert.Empty(audit.Records);
        Assert.Equal(1, drafts!.Read(new SetupPrincipal("admin-a", "fixture-a", true, Now.AddHours(1)), draftId).Draft!.DraftVersion);
    }

    [Fact]
    public async Task AMissingGrantIsUnauthorisedBeforeAnySideEffect()
    {
        var response = await Activate(new Call(Grant: null));

        Assert.Equal(HttpStatusCode.Unauthorized, response.StatusCode);
        Assert.Empty(host.Submissions);
        Assert.Empty(operations.Records);
    }

    [Fact]
    public async Task ADirectCallWithoutTheExpectedOriginIsForbiddenBeforeAnySideEffect()
    {
        var response = await Activate(new Call(Origin: null));

        Assert.Equal(HttpStatusCode.Forbidden, response.StatusCode);
        Assert.Empty(host.Submissions);
        Assert.Empty(operations.Records);
    }

    [Fact]
    public async Task AMissingAntiForgeryEvidenceIsForbiddenBeforeAnySideEffect()
    {
        var response = await Activate(new Call(AntiForgery: null));

        Assert.Equal(HttpStatusCode.Forbidden, response.StatusCode);
        Assert.Empty(host.Submissions);
        Assert.Empty(operations.Records);
    }

    [Fact]
    public async Task ARepeatedSubmitWithTheSameKeyDoesNotActivateTwice()
    {
        Assert.Equal(HttpStatusCode.Accepted, (await Activate(new Call())).StatusCode);

        var repeated = await Activate(new Call());

        Assert.Equal(HttpStatusCode.OK, repeated.StatusCode);
        Assert.Single(host.Submissions);
        Assert.Equal(1, audit.Count("op-api-0001", "intent"));
        Assert.Equal(1, audit.Count("op-api-0001", "applied"));
    }

    [Fact]
    public async Task ALostResponseIsRecoveredByOperationIdWithoutASecondActivation()
    {
        // The host switches and the reply is lost before the API can answer.
        host.LoseReply = true;

        var first = await Activate(new Call());
        Assert.Equal(HttpStatusCode.Accepted, first.StatusCode);
        Assert.Equal("indeterminate", JsonNode.Parse(await first.Content.ReadAsStringAsync())!["phase"]!.GetValue<string>());

        var retry = await Activate(new Call());
        Assert.Equal(HttpStatusCode.OK, retry.StatusCode);
        var read = await Read("op-api-0001", new Call());
        Assert.Equal("applied", JsonNode.Parse(await read.Content.ReadAsStringAsync())!["phase"]!.GetValue<string>());

        Assert.Single(host.Submissions);
        Assert.Equal(1, audit.Count("op-api-0001", "applied"));
    }

    [Fact]
    public async Task AnOriginOutsideTheApprovedMatrixReturnsStableFieldErrorsWithoutInternals()
    {
        var bad = drafts!.Save(new SetupPrincipal("admin-a", "fixture-a", true, Now.AddHours(1)), draftId, 1,
            Complete() with { Website = Complete().Website! with { OriginPort = 9443 } });
        Assert.Equal(DraftOutcome.Ok, bad.Outcome);

        var refused = await Activate(new Call(Body: new { expectedActiveRevision = "revision-a", draftVersion = 2 }));

        Assert.Equal(HttpStatusCode.UnprocessableEntity, refused.StatusCode);
        var body = await refused.Content.ReadAsStringAsync();
        Assert.Contains("ORIGIN_NOT_APPROVED", body);
        Assert.DoesNotContain("Exception", body, StringComparison.Ordinal);
        Assert.DoesNotContain(root, body, StringComparison.Ordinal);
        Assert.DoesNotContain("StackTrace", body, StringComparison.Ordinal);
        Assert.Empty(host.Submissions);
    }

    [Fact]
    public async Task AMalformedBodyIsABadRequest()
    {
        using var request = new HttpRequestMessage(HttpMethod.Post, $"/api/setup/drafts/{draftId}/activate")
        {
            Content = new StringContent("{\"expectedActiveRevision\":", Encoding.UTF8, "application/json"),
        };
        Decorate(request, new Call());

        var response = await client!.SendAsync(request);

        Assert.Equal(HttpStatusCode.BadRequest, response.StatusCode);
        Assert.Empty(host.Submissions);
    }

    [Fact]
    public async Task AnOversizedChunkedBodyIsRefusedAsTooLargeWithoutAnActivation()
    {
        // No Content-Length, so the early size check cannot see it. The handler must still stop reading at the limit.
        var padding = new string('a', 64 * 1024);
        using var request = new HttpRequestMessage(HttpMethod.Post, $"/api/setup/drafts/{draftId}/activate")
        {
            Content = new StringContent("{\"expectedActiveRevision\":\"" + padding + "\",\"draftVersion\":1}",
                Encoding.UTF8, "application/json"),
        };
        request.Headers.TransferEncodingChunked = true;
        Decorate(request, new Call());

        var response = await client!.SendAsync(request);

        Assert.Equal(HttpStatusCode.RequestEntityTooLarge, response.StatusCode);
        Assert.Contains("BODY_TOO_LARGE", await response.Content.ReadAsStringAsync());
        Assert.Empty(host.Submissions);
    }

    [Fact]
    public async Task AnUnknownDraftIsNotFound()
    {
        var response = await Activate(new Call(), draft: "draft-00000000000000000000000000000000");

        Assert.Equal(HttpStatusCode.NotFound, response.StatusCode);
        Assert.Empty(host.Submissions);
    }

    [Fact]
    public async Task AHeldDeploymentLockIsServiceUnavailable()
    {
        deployment.Available = false;

        var response = await Activate(new Call());

        Assert.Equal(HttpStatusCode.ServiceUnavailable, response.StatusCode);
        Assert.Empty(host.Submissions);
    }

    [Fact]
    public async Task ReadingAnOperationNeedsCurrentAuthority()
    {
        Assert.Equal(HttpStatusCode.Accepted, (await Activate(new Call())).StatusCode);
        host.ResultReads = 0;

        var response = await Read("op-api-0001", new Call(Grant: "expired"));

        Assert.Equal(HttpStatusCode.Forbidden, response.StatusCode);
        Assert.Equal(0, host.ResultReads);
    }

    /// <summary>The site the host serves at revision-a, held for the other site so rebase is not needed.</summary>
    private static readonly SiteConfiguration ServedSite = new(SetupJson.SchemaVersion, "revision-a", "revision-0",
    [
        new SiteDefinition("site-b", "b.example.test", "secret:tls/site-b",
            new SiteOrigin("origin-b.example.test", 443, "origin-b.example.test", "secret:trust/origin-a", VerifyTls: true),
            [], new SiteLimits(1048576, 5, 30), "policy-a"),
    ]);

    private sealed class SpyHost : IActivationHost
    {
        public HostStatusReading? Reading = new("revision-a", ServedSite, [new("origin-a.example.test", 8443)],
            ["secret:trust/origin-a"], [new("policy-a", "1", new SiteLimits(1, 1, 1), new SiteLimits(2, 2, 2))]);
        public readonly List<ActivationSubmission> Submissions = [];
        public readonly Dictionary<string, ActivationHostResult> Published = [];
        public bool LoseReply;
        public bool Asynchronous;
        public int ResultReads;

        public HostStatusReading? Status() => Reading;

        public void Submit(ActivationSubmission submission)
        {
            Submissions.Add(submission);
            if (LoseReply)
            {
                // The host switches; the caller never hears back.
                Publish(submission);
                throw new IOException("reply lost");
            }
            if (!Asynchronous)
            {
                Publish(submission);
            }
        }

        private void Publish(ActivationSubmission submission)
        {
            Published[submission.OperationId] = new(submission.OperationId, submission.CandidateRevision, "applied", []);
            Reading = Reading! with { ActiveRevision = submission.CandidateRevision };
        }

        public ActivationHostResult? Result(string operationId)
        {
            ResultReads++;
            return Published.GetValueOrDefault(operationId);
        }

        public ActivationHostResult? Restore(string operationId, string revision) => null;
    }

    private sealed class SpyOperations : IActivationOperations
    {
        public readonly Dictionary<string, ActivationOperation> Records = [];

        public ActivationOperation? Find(string operationId) => Records.GetValueOrDefault(operationId);

        public void Save(ActivationOperation operation) => Records[operation.OperationId] = operation;
    }

    private sealed class SpyLock : IDeploymentLock
    {
        public bool Available { get; set; } = true;

        public IDisposable? TryAcquire() => Available ? new Released() : null;

        private sealed class Released : IDisposable
        {
            public void Dispose()
            {
            }
        }
    }

    private sealed class SpyAudit : IActivationAudit
    {
        public readonly List<(string OperationId, string Step, string Code)> Records = [];

        public bool Available => true;

        public void Record(string operationId, string step, string code) => Records.Add((operationId, step, code));

        public int Count(string operationId, string step) => Records.Count(record => record.OperationId == operationId && record.Step == step);
    }
}

internal static class JsonExtensions
{
    public static string ToJson(this object value) => System.Text.Json.JsonSerializer.Serialize(value);
}
