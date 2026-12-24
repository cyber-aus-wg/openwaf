using CyberAus.OpenWAF.Api;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Hosting;
using Microsoft.Extensions.Logging;

namespace CyberAus.OpenWAF.Api.Tests;

/// <summary>The setup routes on loopback with a fixed host status. The delegates stand in for 003's session.</summary>
internal static class SetupApiHarness
{
    private static readonly SiteConfiguration Served = new(SetupJson.SchemaVersion, "revision-a", "revision-0",
    [
        new SiteDefinition("site-b", "b.example.test", "secret:tls/site-b",
            new SiteOrigin("origin-b.example.test", 443, "origin-b.example.test", "secret:trust/origin-a", VerifyTls: true),
            [], new SiteLimits(1048576, 5, 30), "policy-a"),
    ]);

    public static async Task<(WebApplication App, HttpClient Client)> StartAsync(string root, DateTimeOffset now,
        string origin)
    {
        var drafts = new SetupDraftStore(Path.Combine(root, "drafts"), () => now);
        var host = new Host();
        var builder = WebApplication.CreateBuilder(Array.Empty<string>());
        builder.WebHost.UseUrls("http://127.0.0.1:0");
        builder.Logging.ClearProviders();
        var app = builder.Build();
        app.MapSetupApi(new SetupApiOptions(
            origin,
            context => context.Request.Headers["X-Test-Grant"].ToString() switch
            {
                "current" => new SetupPrincipal("admin-a", "fixture-a", true, now.AddHours(1)),
                "expired" => new SetupPrincipal("admin-a", "fixture-a", true, now.AddMinutes(-1)),
                _ => null,
            },
            context => context.Request.Headers["X-Anti-Forgery"].ToString() == "token-current",
            drafts,
            new SetupActivationService(drafts, host, new Operations(), new Unlocked(), new Audit(), ["generic-https"],
                () => now))
        {
            Host = host,
        });
        await app.StartAsync();
        return (app, new HttpClient { BaseAddress = new Uri(app.Urls.Single()) });
    }

    private sealed class Host : IActivationHost
    {
        private HostStatusReading reading = new("revision-a", Served, [new("origin-a.example.test", 8443)],
            ["secret:trust/origin-a"], [new("policy-a", "1", new SiteLimits(1, 1, 1), new SiteLimits(2, 2, 2))]);
        private readonly Dictionary<string, ActivationHostResult> published = [];

        public HostStatusReading? Status() => reading;

        public void Submit(ActivationSubmission submission)
        {
            published[submission.OperationId] = new(submission.OperationId, submission.CandidateRevision, "applied", []);
            reading = reading with { ActiveRevision = submission.CandidateRevision };
        }

        public ActivationHostResult? Result(string operationId) => published.GetValueOrDefault(operationId);

        public ActivationHostResult? Restore(string operationId, string revision) => null;
    }

    private sealed class Operations : IActivationOperations
    {
        private readonly Dictionary<string, ActivationOperation> saved = [];

        public ActivationOperation? Find(string operationId) => saved.GetValueOrDefault(operationId);

        public void Save(ActivationOperation operation) => saved[operation.OperationId] = operation;
    }

    private sealed class Unlocked : IDeploymentLock, IDisposable
    {
        public IDisposable? TryAcquire() => this;

        public void Dispose()
        {
        }
    }

    private sealed class Audit : IActivationAudit
    {
        public bool Available => true;

        public void Record(string operationId, string step, string code)
        {
        }
    }
}
