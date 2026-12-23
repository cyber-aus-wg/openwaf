using System.Security.Cryptography;
using System.Text;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Setup;

// FR-006-10 and WIZ-10: the server validates, locks, records intent, asks 001 once, verifies and recovers.
public sealed class SetupActivationTests : IDisposable
{
    internal static readonly DateTimeOffset Now = new(2026, 12, 23, 0, 0, 0, TimeSpan.Zero);
    internal static readonly SetupPrincipal Owner = new("admin-a", "fixture-a", true, Now.AddHours(1));

    private readonly string root = Directory.CreateTempSubdirectory("openwaf-activation-").FullName;

    public void Dispose() => Directory.Delete(root, recursive: true);

    internal static SetupInputs Complete(int port = 8443, string origin = "origin-a.example.test", string host = "a.example.test") => new()
    {
        Website = new()
        {
            PublicHostname = host, OriginAddress = origin, OriginPort = port, ExpectedName = origin,
            TrustReference = "secret:trust/origin-a", ApplicationProfile = "generic-https",
        },
        Certificate = new() { Mode = CertificateMode.Acme, Reference = "secret:tls/site-a", Challenge = "dns-01", Renewal = CertificateRenewal.Automatic },
        Protection = new() { PolicyId = "policy-a", PolicyVersion = "1" },
    };

    internal static readonly SiteConfiguration OtherSite = new(SetupJson.SchemaVersion, "revision-a", "revision-0",
    [
        new SiteDefinition("site-b", "b.example.test", "secret:tls/site-b",
            new SiteOrigin("origin-b.example.test", 443, "origin-b.example.test", "secret:trust/origin-a", VerifyTls: true),
            [], new SiteLimits(1048576, 5, 30), "policy-a"),
    ]);

    internal static HostStatusReading LiveStatus(string revision = "revision-a", bool served = true) => new(
        revision,
        served ? OtherSite : null,
        [new ApprovedOrigin("origin-a.example.test", 8443), new ApprovedOrigin("origin-b.example.test", 443)],
        ["system", "secret:trust/origin-a"],
        [new ApprovedPolicy("policy-a", "1", new SiteLimits(1048576, 5, 30), new SiteLimits(10485760, 30, 300))]);

    /// <summary>Every fake writes to one trace, so a test can assert the order of effects.</summary>
    private sealed class Trace
    {
        public List<string> Steps { get; } = [];
    }

    private sealed class FakeHost(Trace trace) : IActivationHost
    {
        public HostStatusReading? Reading = LiveStatus();
        public readonly List<ActivationSubmission> Submissions = [];
        public readonly Dictionary<string, ActivationHostResult> Published = [];
        public Action<ActivationSubmission> OnSubmit = _ => { };
        public Func<string, ActivationHostResult?> OnRestore = _ => null;

        public HostStatusReading? Status()
        {
            trace.Steps.Add("status");
            return Reading;
        }

        public void Submit(ActivationSubmission submission)
        {
            trace.Steps.Add("submit");
            Submissions.Add(submission);
            OnSubmit(submission);
        }

        public ActivationHostResult? Result(string operationId)
        {
            trace.Steps.Add("result");
            return Published.GetValueOrDefault(operationId);
        }

        public ActivationHostResult? Restore(string operationId, string revision)
        {
            trace.Steps.Add("restore:" + revision);
            return OnRestore(revision);
        }
    }

    private sealed class FakeOperations(Trace trace) : IActivationOperations
    {
        public readonly Dictionary<string, ActivationOperation> Records = [];

        public ActivationOperation? Find(string operationId) => Records.GetValueOrDefault(operationId);

        public void Save(ActivationOperation operation)
        {
            trace.Steps.Add("save:" + operation.Phase);
            Records[operation.OperationId] = operation;
        }
    }

    private sealed class FakeLock(Trace trace) : IDeploymentLock
    {
        public bool Available = true;

        public IDisposable? TryAcquire()
        {
            if (!Available)
            {
                return null;
            }
            trace.Steps.Add("lock");
            return new Release(trace);
        }

        private sealed class Release(Trace trace) : IDisposable
        {
            public void Dispose() => trace.Steps.Add("unlock");
        }
    }

    private sealed class FakeAudit(Trace trace) : IActivationAudit
    {
        public bool Available { get; set; } = true;
        public readonly List<(string OperationId, string Step, string Code)> Records = [];

        public void Record(string operationId, string step, string code)
        {
            trace.Steps.Add("audit:" + step);
            Records.Add((operationId, step, code));
        }
    }

    private sealed class Rig
    {
        public required SetupActivationService Service { get; init; }
        public required SetupDraftStore Drafts { get; init; }
        public required FakeHost Host { get; init; }
        public required FakeOperations Operations { get; init; }
        public required FakeLock Lock { get; init; }
        public required FakeAudit Audit { get; init; }
        public required Trace Trace { get; init; }
        public required string DraftId { get; init; }
    }

    private Rig Build(SetupInputs? inputs = null, string expectedRevision = "revision-a", HostStatusReading? reading = null)
    {
        var trace = new Trace();
        var drafts = new SetupDraftStore(Path.Combine(root, "drafts"), () => Now);
        var created = drafts.Create(Owner, "site-a", expectedRevision, inputs ?? Complete());
        Assert.True(created.Draft is not null, "Draft not created: " + string.Join(", ", created.Issues.Select(i => i.Field + "=" + i.Code)) + " outcome " + created.Outcome);
        var draftId = created.Draft!.DraftId;
        var host = new FakeHost(trace) { Reading = reading ?? LiveStatus(expectedRevision, served: expectedRevision != "none") };
        var operations = new FakeOperations(trace);
        var fakeLock = new FakeLock(trace);
        var audit = new FakeAudit(trace);
        // The default host publishes success and switches to the candidate revision.
        host.OnSubmit = submission =>
        {
            host.Published[submission.OperationId] = new(submission.OperationId, submission.CandidateRevision, "applied", []);
            host.Reading = host.Reading! with { ActiveRevision = submission.CandidateRevision };
        };
        var service = new SetupActivationService(drafts, host, operations, fakeLock, audit,
            ["generic-https"], () => Now);
        return new()
        {
            Service = service, Drafts = drafts, Host = host, Operations = operations, Lock = fakeLock,
            Audit = audit, Trace = trace, DraftId = draftId,
        };
    }

    private static ActivationRequest Request(Rig rig, string operationId = "op-valid-0001", int draftVersion = 1,
        string expectedRevision = "revision-a") => new(operationId, rig.DraftId, draftVersion, expectedRevision);

    [Fact]
    public void ValidChangeIsSubmittedOnceAndEndsAppliedInThisOrder()
    {
        var rig = Build();

        var response = rig.Service.Activate(Owner, Request(rig));

        Assert.Equal(ActivationOutcome.Accepted, response.Outcome);
        Assert.Single(rig.Host.Submissions);
        var sent = rig.Host.Submissions[0];
        var candidate = SiteConfiguration.Read(Encoding.UTF8.GetString(sent.Candidate)).Value;
        Assert.NotNull(candidate);
        Assert.Equal(sent.CandidateRevision, candidate.Revision);
        Assert.Equal("revision-a", candidate.ExpectedActiveRevision);
        Assert.Contains(candidate.Sites, site => site.Id == "site-a" && site.Hostname == "a.example.test");
        Assert.Contains(candidate.Sites, site => site.Id == "site-b");
        Assert.Equal("sha256:" + Convert.ToHexStringLower(SHA256.HashData(sent.Candidate)), sent.CandidateDigest);

        var operation = response.Operation!;
        Assert.Equal((ActivationPhase.Applied, RecoveryOutcome.None, sent.CandidateRevision), (operation.Phase, operation.Recovery, operation.ObservedRevision));
        Assert.Equal(new[]
        {
            "lock", "status", "save:Recorded", "audit:intent", "submit", "result", "status", "save:Applied", "audit:applied", "unlock",
        }, rig.Trace.Steps);
    }

    [Fact]
    public void ValidationFailureRefusesBeforeAnyRecordOrSubmission()
    {
        var rig = Build(Complete(port: 9443));

        var response = rig.Service.Activate(Owner, Request(rig));

        Assert.Equal(ActivationOutcome.Invalid, response.Outcome);
        Assert.Contains(new FieldIssue("website.originAddress", "ORIGIN_NOT_APPROVED"), response.Issues);
        Assert.Empty(rig.Host.Submissions);
        Assert.Empty(rig.Operations.Records);
        Assert.Empty(rig.Audit.Records);
        Assert.Equal(new[] { "lock", "status", "unlock" }, rig.Trace.Steps);
        Assert.Equal(1, rig.Drafts.Read(Owner, rig.DraftId).Draft!.DraftVersion);
    }

    [Fact]
    public void RevisionConflictUnderLockChangesNothing()
    {
        var rig = Build(reading: LiveStatus("revision-b"));

        var response = rig.Service.Activate(Owner, Request(rig));

        Assert.Equal(ActivationOutcome.Conflict, response.Outcome);
        Assert.Empty(rig.Host.Submissions);
        Assert.Empty(rig.Operations.Records);
        Assert.Equal(new[] { "lock", "status", "unlock" }, rig.Trace.Steps);
    }

    [Fact]
    public void StaleDraftVersionIsRefusedWithoutSideEffects()
    {
        var rig = Build();

        var response = rig.Service.Activate(Owner, Request(rig, draftVersion: 2));

        Assert.Equal(ActivationOutcome.Conflict, response.Outcome);
        Assert.Empty(rig.Host.Submissions);
        Assert.Empty(rig.Operations.Records);
    }

    [Fact]
    public void ReplayWithSameKeyAndPayloadReturnsTheExistingOperationWithoutSubmitting()
    {
        var rig = Build();
        Assert.Equal(ActivationOutcome.Accepted, rig.Service.Activate(Owner, Request(rig)).Outcome);

        var replay = rig.Service.Activate(Owner, Request(rig));

        Assert.Equal(ActivationOutcome.Existing, replay.Outcome);
        Assert.Equal(ActivationPhase.Applied, replay.Operation!.Phase);
        Assert.Single(rig.Host.Submissions);
    }

    [Fact]
    public void SameKeyWithAChangedPayloadIsRefusedAndNothingIsSubmitted()
    {
        var rig = Build();
        Assert.Equal(ActivationOutcome.Accepted, rig.Service.Activate(Owner, Request(rig)).Outcome);
        Assert.Equal(DraftOutcome.Ok, rig.Drafts.Save(Owner, rig.DraftId, 1, Complete(host: "c.example.test")).Outcome);

        var changed = rig.Service.Activate(Owner, Request(rig, draftVersion: 2));

        Assert.Equal(ActivationOutcome.Conflict, changed.Outcome);
        Assert.Single(rig.Host.Submissions);
    }

    [Fact]
    public void LostResponseIsRecordedAsIndeterminateAndNeverResubmitted()
    {
        var rig = Build();
        // The host takes the request and switches, then the reply is lost.
        rig.Host.OnSubmit = submission =>
        {
            rig.Host.Published[submission.OperationId] = new(submission.OperationId, submission.CandidateRevision, "applied", []);
            rig.Host.Reading = rig.Host.Reading! with { ActiveRevision = submission.CandidateRevision };
            throw new IOException("reply lost");
        };

        var first = rig.Service.Activate(Owner, Request(rig));
        Assert.Equal(ActivationOutcome.Accepted, first.Outcome);
        Assert.Equal(ActivationPhase.Indeterminate, first.Operation!.Phase);

        var retry = rig.Service.Activate(Owner, Request(rig));
        Assert.Equal(ActivationOutcome.Existing, retry.Outcome);
        Assert.Single(rig.Host.Submissions);

        var reconciled = rig.Service.Reconcile(Owner, "op-valid-0001");
        Assert.Equal(ActivationPhase.Applied, reconciled.Operation!.Phase);
        Assert.Single(rig.Host.Submissions);
    }

    [Fact]
    public void PostSwitchFailureRestoresTheEligiblePreviousRevision()
    {
        var rig = Build();
        // The host says it switched, but the observed revision does not move.
        rig.Host.OnSubmit = submission =>
            rig.Host.Published[submission.OperationId] = new(submission.OperationId, submission.CandidateRevision, "applied", []);
        rig.Host.OnRestore = _ => new("op-valid-0001", "revision-a", "applied", []);

        var response = rig.Service.Activate(Owner, Request(rig));

        Assert.Equal(ActivationOutcome.Accepted, response.Outcome);
        Assert.NotNull(response.Operation);
        var operation = response.Operation;
        Assert.Equal((ActivationPhase.Refused, RecoveryOutcome.Restored, "POST_SWITCH_FAILED"), (operation.Phase, operation.Recovery, operation.ErrorCode));
        Assert.Equal("revision-a", operation.ObservedRevision);
        Assert.Single(rig.Host.Submissions);
        Assert.Contains("restore:revision-a", rig.Trace.Steps);
        Assert.Equal(1, rig.Trace.Steps.Count(step => step.StartsWith("restore:", StringComparison.Ordinal)));
        Assert.Contains(rig.Audit.Records, record => record.Step == "restored");
    }

    [Fact]
    public void PostSwitchFailureWithNoEligibleRevisionIsolatesWithoutRestoring()
    {
        var rig = Build(expectedRevision: "none");
        rig.Host.OnSubmit = submission =>
            rig.Host.Published[submission.OperationId] = new(submission.OperationId, submission.CandidateRevision, "applied", []);

        var response = rig.Service.Activate(Owner, Request(rig, expectedRevision: "none"));

        Assert.Equal(ActivationOutcome.Accepted, response.Outcome);
        Assert.NotNull(response.Operation);
        var operation = response.Operation;
        Assert.Equal((ActivationPhase.Isolated, RecoveryOutcome.Isolated), (operation.Phase, operation.Recovery));
        Assert.DoesNotContain(rig.Trace.Steps, step => step.StartsWith("restore:", StringComparison.Ordinal));
        Assert.Contains(rig.Audit.Records, record => record.Step == "isolated");
    }

    [Fact]
    public void FailedRestoreIsolatesAndIsAudited()
    {
        var rig = Build();
        rig.Host.OnSubmit = submission =>
            rig.Host.Published[submission.OperationId] = new(submission.OperationId, submission.CandidateRevision, "applied", []);
        rig.Host.OnRestore = _ => null;

        var response = rig.Service.Activate(Owner, Request(rig));

        Assert.Equal(ActivationOutcome.Accepted, response.Outcome);
        Assert.NotNull(response.Operation);
        Assert.Equal((ActivationPhase.Isolated, RecoveryOutcome.Isolated), (response.Operation.Phase, response.Operation.Recovery));
        Assert.Contains(rig.Audit.Records, record => record.Step == "isolated");
    }

    [Fact]
    public void UnavailableAuditRefusesBeforeAnyIntentIsRecorded()
    {
        var rig = Build();
        rig.Audit.Available = false;

        var response = rig.Service.Activate(Owner, Request(rig));

        Assert.Equal(ActivationOutcome.Unavailable, response.Outcome);
        Assert.Empty(rig.Host.Submissions);
        Assert.Empty(rig.Operations.Records);
        Assert.DoesNotContain("save:Recorded", rig.Trace.Steps);
    }

    [Fact]
    public void HeldDeploymentLockRefusesWithoutSubmitting()
    {
        var rig = Build();
        rig.Lock.Available = false;

        var response = rig.Service.Activate(Owner, Request(rig));

        Assert.Equal(ActivationOutcome.Unavailable, response.Outcome);
        Assert.Empty(rig.Host.Submissions);
        Assert.Empty(rig.Trace.Steps);
    }

    [Fact]
    public void UnreachableHostRefusesWithoutSubmitting()
    {
        var rig = Build(reading: null);
        rig.Host.Reading = null;

        var response = rig.Service.Activate(Owner, Request(rig));

        Assert.Equal(ActivationOutcome.Unavailable, response.Outcome);
        Assert.Empty(rig.Host.Submissions);
    }

    [Fact]
    public void ActivationWithoutAuthorityIsDeniedBeforeAnyHostCall()
    {
        var rig = Build();
        var viewer = new SetupPrincipal("viewer-a", "fixture-a", false, Now.AddHours(1));

        var response = rig.Service.Activate(viewer, Request(rig));

        Assert.Equal(ActivationOutcome.Denied, response.Outcome);
        Assert.Empty(rig.Trace.Steps);
    }

    [Fact]
    public void ExpiredGrantIsDeniedBeforeAnyHostCall()
    {
        var rig = Build();
        var expired = Owner with { GrantExpiresAt = Now.AddMinutes(-1) };

        var response = rig.Service.Activate(expired, Request(rig));

        Assert.Equal(ActivationOutcome.Denied, response.Outcome);
        Assert.Empty(rig.Trace.Steps);
    }

    [Fact]
    public void MalformedIdempotencyKeyIsRefusedAsAFieldProblem()
    {
        var rig = Build();

        var response = rig.Service.Activate(Owner, Request(rig, operationId: "Bad Key!"));

        Assert.Equal(ActivationOutcome.Invalid, response.Outcome);
        Assert.Contains(new FieldIssue("operationId", "INVALID_IDENTIFIER"), response.Issues);
        Assert.Empty(rig.Trace.Steps);
    }
}
