using System.Diagnostics;
using System.Text.Json.Nodes;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Setup;

// FR-006-10 through the 001 host service. The host runs the real request_service.py; only the gateway is a
// stand-in (tests/006-wizard/activation/host_driver.py). Real gateway activation is 001 T048 and 006 T045.
public sealed class SetupActivationHostTests : IDisposable
{
    private readonly string root = Directory.CreateTempSubdirectory("openwaf-host-").FullName;

    private string Volume => Path.Combine(root, "volume");

    private string HostState => Path.Combine(root, "host-state");

    private string StandIn => Path.Combine(root, "standin.json");

    private string Driver => Path.Combine(TestRepository.Root, "tests/006-wizard/activation/host_driver.py");

    public void Dispose() => Directory.Delete(root, recursive: true);

    private void Prepare()
    {
        foreach (var folder in new[] { "requests", "candidates", "results" })
        {
            Directory.CreateDirectory(Path.Combine(Volume, folder));
        }
        Directory.CreateDirectory(Path.Combine(HostState, "journal"));
        var policy = new JsonObject
        {
            ["name"] = "policy-a", ["revision"] = "1", ["digest"] = "sha256:" + new string('a', 64), ["mode"] = "enforce",
            ["limits"] = new JsonObject
            {
                ["defaults"] = new JsonObject { ["bodyBytes"] = 1048576, ["connectSeconds"] = 5, ["readSeconds"] = 30 },
                ["maximums"] = new JsonObject { ["bodyBytes"] = 10485760, ["connectSeconds"] = 30, ["readSeconds"] = 300 },
            },
        };
        var origins = new JsonArray(
            new JsonObject { ["address"] = "origin-a.example.test", ["port"] = 8443 },
            new JsonObject { ["address"] = "origin-b.example.test", ["port"] = 443 });
        var standIn = new JsonObject
        {
            ["revision"] = "revision-a",
            ["site"] = JsonNode.Parse(SetupJson.Write(SetupActivationTests.OtherSite)),
            ["origins"] = origins,
            ["trustReferences"] = new JsonArray("secret:trust/origin-a"),
            ["policies"] = new JsonArray(policy),
            ["calls"] = new JsonArray(),
        };
        File.WriteAllText(StandIn, standIn.ToJsonString());
    }

    /// <summary>Runs the real host service once. The stand-in records its own switches in its file.</summary>
    private void RunHost(bool failSwitch = false, bool restored = false)
    {
        var start = new ProcessStartInfo("python3") { RedirectStandardOutput = true, RedirectStandardError = true };
        start.ArgumentList.Add("-I");
        start.ArgumentList.Add(Driver);
        start.ArgumentList.Add(Volume);
        start.ArgumentList.Add(HostState);
        start.ArgumentList.Add(StandIn);
        if (failSwitch)
        {
            start.ArgumentList.Add("--fail-switch");
        }
        if (restored)
        {
            start.ArgumentList.Add("--restored");
        }
        using var process = Process.Start(start) ?? throw new InvalidOperationException("python3 did not start");
        var stderr = process.StandardError.ReadToEnd();
        process.StandardOutput.ReadToEnd();
        process.WaitForExit();
        Assert.True(process.ExitCode == 0, "host service run failed: " + stderr);
    }

    private JsonNode StandInDocument() => JsonNode.Parse(File.ReadAllText(StandIn))!;

    private SetupActivationService Service(SetupDraftStore drafts) => new(
        drafts,
        new FileActivationHost(Volume),
        new FileActivationOperations(Path.Combine(root, "operations")),
        new FileDeploymentLock(Path.Combine(root, "operations")),
        new FileActivationAudit(Path.Combine(root, "audit")),
        ["generic-https"],
        () => SetupActivationTests.Now);

    private (SetupDraftStore Drafts, string DraftId) DraftWithSite()
    {
        Directory.CreateDirectory(Path.Combine(root, "audit"));
        var drafts = new SetupDraftStore(Path.Combine(root, "drafts"), () => SetupActivationTests.Now);
        var created = drafts.Create(SetupActivationTests.Owner, "site-a", "revision-a", SetupActivationTests.Complete());
        return (drafts, created.Draft!.DraftId);
    }

    private static ActivationRequest Request(string draftId, string operationId = "op-host-0001") =>
        new(operationId, draftId, 1, "revision-a");

    [Fact]
    public void ActivationThroughTheHostServiceAppliesOnceAndMovesTheRevision()
    {
        Prepare();
        RunHost();
        var (drafts, draftId) = DraftWithSite();
        var service = Service(drafts);

        // The host runs asynchronously, so the request is pending until the host service handles it.
        var response = service.Activate(SetupActivationTests.Owner, Request(draftId));
        Assert.Equal(ActivationOutcome.Accepted, response.Outcome);
        Assert.Equal(ActivationPhase.Requested, response.Operation!.Phase);

        RunHost();
        var reconciled = service.Reconcile(SetupActivationTests.Owner, "op-host-0001");
        Assert.Equal((ActivationPhase.Applied, RecoveryOutcome.None), (reconciled.Operation!.Phase, reconciled.Operation.Recovery));
        var sentRevision = reconciled.Operation.CandidateRevision;
        var calls = StandInDocument()["calls"]!.AsArray().Select(call => call!.GetValue<string>()).ToArray();
        Assert.Equal(new[] { sentRevision }, calls);
        Assert.Equal(sentRevision, StandInDocument()["revision"]!.GetValue<string>());

        // A replay with the same key does not reach the host again.
        Assert.Equal(ActivationOutcome.Existing, Service(drafts).Activate(SetupActivationTests.Owner, Request(draftId)).Outcome);
        RunHost();
        Assert.Single(StandInDocument()["calls"]!.AsArray());
    }

    [Fact]
    public void AFailedSwitchIsIsolatedBecauseTheHostOffersNoRestoreRequest()
    {
        Prepare();
        RunHost(failSwitch: true);
        var (drafts, draftId) = DraftWithSite();
        var service = Service(drafts);

        var response = service.Activate(SetupActivationTests.Owner, Request(draftId, "op-host-0002"));
        Assert.Equal(ActivationPhase.Requested, response.Operation!.Phase);

        RunHost(failSwitch: true);
        var reconciled = service.Reconcile(SetupActivationTests.Owner, "op-host-0002");
        Assert.Equal((ActivationPhase.Isolated, RecoveryOutcome.Isolated), (reconciled.Operation!.Phase, reconciled.Operation.Recovery));
        Assert.Equal("POST_SWITCH_FAILED", reconciled.Operation.ErrorCode);
    }

    [Fact]
    public void ARestoreTheHostMadeItselfIsReportedAsRestored()
    {
        Prepare();
        RunHost();
        var (drafts, draftId) = DraftWithSite();
        var service = Service(drafts);
        service.Activate(SetupActivationTests.Owner, Request(draftId, "op-host-0007"));

        RunHost(restored: true);
        var operation = service.Reconcile(SetupActivationTests.Owner, "op-host-0007").Operation!;

        Assert.Equal((ActivationPhase.Refused, RecoveryOutcome.Restored), (operation.Phase, operation.Recovery));
        Assert.Equal(("POST_SWITCH_FAILED", "revision-a"), (operation.ErrorCode, operation.ObservedRevision));
    }

    [Fact]
    public void SubmitWritesTheCandidateByDigestAndTheRequestByRename()
    {
        Prepare();
        var host = new FileActivationHost(Volume);
        var candidate = System.Text.Encoding.UTF8.GetBytes(SetupJson.Write(SetupActivationTests.OtherSite));
        var digest = "sha256:" + Convert.ToHexStringLower(System.Security.Cryptography.SHA256.HashData(candidate));

        host.Submit(new ActivationSubmission("op-host-0003", "revision-a", "rev-candidate-0003", digest, candidate));

        var stored = Path.Combine(Volume, "candidates", digest["sha256:".Length..] + ".json");
        Assert.Equal(candidate, File.ReadAllBytes(stored));
        var request = JsonNode.Parse(File.ReadAllText(Path.Combine(Volume, "requests", "op-host-0003.json")))!;
        Assert.Equal(
            new JsonObject
            {
                ["schemaVersion"] = "1.0.0", ["operationId"] = "op-host-0003",
                ["expectedActiveRevision"] = "revision-a", ["draftDigest"] = digest,
            }.ToJsonString(),
            request.ToJsonString());
        Assert.DoesNotContain(Directory.EnumerateFiles(Path.Combine(Volume, "requests")), name => !name.EndsWith(".json", StringComparison.Ordinal));
    }

    [Fact]
    public void SubmitIsNeverRepeatedForTheSameOperation()
    {
        Prepare();
        var host = new FileActivationHost(Volume);
        var candidate = System.Text.Encoding.UTF8.GetBytes(SetupJson.Write(SetupActivationTests.OtherSite));
        var submission = new ActivationSubmission("op-host-0004", "revision-a", "rev-candidate-0004",
            "sha256:" + Convert.ToHexStringLower(System.Security.Cryptography.SHA256.HashData(candidate)), candidate);
        host.Submit(submission);

        Assert.Throws<IOException>(() => host.Submit(submission));
    }

    [Fact]
    public void StatusKeepsOnlyPoliciesWithSignedLimitsAndIsUnavailableWhenAbsent()
    {
        Prepare();
        var host = new FileActivationHost(Volume);
        Assert.Null(host.Status());

        var published = StandInDocument();
        published["schemaVersion"] = "1.0.0";
        published["recordedAt"] = "2026-12-23T00:00:00Z";
        published["activeRevision"] = "revision-a";
        published["activeSite"] = JsonNode.Parse(SetupJson.Write(SetupActivationTests.OtherSite));
        published["origins"] = new JsonArray(new JsonObject { ["address"] = "origin-a.example.test", ["port"] = 8443 });
        published["trustReferences"] = new JsonArray("secret:trust/origin-a");
        var unsigned = new JsonObject
        {
            ["name"] = "policy-a", ["revision"] = "1", ["digest"] = "sha256:" + new string('a', 64), ["mode"] = "enforce",
            ["limits"] = null,
        };
        var signed = new JsonObject
        {
            ["name"] = "policy-b", ["revision"] = "2", ["digest"] = "sha256:" + new string('b', 64), ["mode"] = "enforce",
            ["limits"] = new JsonObject
            {
                ["defaults"] = new JsonObject { ["bodyBytes"] = 1, ["connectSeconds"] = 1, ["readSeconds"] = 1 },
                ["maximums"] = new JsonObject { ["bodyBytes"] = 2, ["connectSeconds"] = 2, ["readSeconds"] = 2 },
            },
        };
        published["policies"] = new JsonArray(unsigned, signed);
        File.WriteAllText(Path.Combine(Volume, "results", "status.json"), published.ToJsonString());

        var reading = host.Status();

        Assert.NotNull(reading);
        Assert.Equal("revision-a", reading.ActiveRevision);
        Assert.Equal("policy-b", Assert.Single(reading.Policies).Id);
        Assert.Equal("origin-a.example.test", Assert.Single(reading.Origins).Address);
        Assert.Equal("revision-a", reading.ActiveSite!.Revision);
    }

    [Fact]
    public void ResultIsNullUntilThePublishedDocumentExists()
    {
        Prepare();
        var host = new FileActivationHost(Volume);
        Assert.Null(host.Result("op-host-0005"));

        File.WriteAllText(Path.Combine(Volume, "results", "op-host-0005.json"),
            """{"schemaVersion":"1.0.0","operationId":"op-host-0005","draftDigest":"sha256:cccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccccc","expectedActiveRevision":"revision-a","activeRevision":"rev-x","state":"applied","codes":[],"recordedAt":"2026-12-23T00:00:00Z"}""");

        var result = host.Result("op-host-0005");

        Assert.NotNull(result);
        Assert.Equal(("applied", "rev-x"), (result.State, result.ActiveRevision));
    }

    [Fact]
    public void RestoreIsUnavailableBecauseTheHostHasNoRestoreRequest()
    {
        Prepare();
        Assert.Null(new FileActivationHost(Volume).Restore("op-host-0006", "revision-a"));
    }
}
