using CyberAus.OpenWAF;
using CyberAus.OpenWAF.Web.ViewModels.Setup;

namespace CyberAus.OpenWAF.SetupHost;

/// <summary>Deterministic states for each card. Synthetic values only; nothing here calls a service.</summary>
public static class CardScenarios
{
    private static readonly DateTimeOffset SavedAt = new(2026, 12, 23, 10, 0, 0, TimeSpan.Zero);

    private static readonly DateTimeOffset Now = new(2026, 12, 23, 10, 0, 0, TimeSpan.Zero);

    public static AdministratorViewModel Administrator(string scenario) => scenario switch
    {
        "trust" => new(new(false, false, false, false, null, Now)),
        "expired" => new(new(true, true, true, true, Now.AddMinutes(-1), Now)),
        "recovery" => new(new(true, true, true, false, Now.AddMinutes(5), Now)),
        "verified" => new(new(true, true, true, true, Now.AddMinutes(5), Now)),
        _ => throw new ArgumentOutOfRangeException(nameof(scenario), scenario, "No administrator scenario with this name"),
    };

    private static readonly IReadOnlyList<CyberAus.OpenWAF.ApprovedOrigin> Matrix =
        [new("web01.example.com.au", 443), new("web01.example.com.au", 8443), new("192.0.2.50", 8443)];

    /// <summary>Fakes the connection checker: the name on the certificate never matches the 'retest' case.</summary>
    private sealed class FixedChecker(ConnectionCheck answer) : IConnectionChecker
    {
        public Task<ConnectionCheck> CheckAsync(WebsiteSettings settings, CancellationToken cancellation) =>
            Task.FromResult(answer);
    }

    public static async Task<WebsiteViewModel> WebsiteAsync(string scenario)
    {
        var model = scenario switch
        {
            "normalise" => new WebsiteViewModel(new(Matrix), new FixedChecker(new(true, null)),
                new("https://WWW.Example.com.au/", "web01.example.com.au", "", "")),
            "ip" => new WebsiteViewModel(new(Matrix), new FixedChecker(new(true, null)),
                new("www.example.com.au", "192.0.2.50", "8443", "")),
            "port" => new WebsiteViewModel(new(Matrix), new FixedChecker(new(true, null)),
                new("www.example.com.au", "web01.example.com.au", "8443", "")),
            "retest" => new WebsiteViewModel(new(Matrix), new FixedChecker(new(false, "CERT_NAME_MISMATCH")),
                new("www.example.com.au", "web01.example.com.au", "443", "old01.example.com.au")),
            _ => throw new ArgumentOutOfRangeException(nameof(scenario), scenario, "No website scenario with this name"),
        };
        if (scenario == "retest")
        {
            await model.TestConnectionAsync();
        }
        return model;
    }

    private static readonly DateTimeOffset Today = new(2026, 12, 23, 10, 0, 0, TimeSpan.Zero);

    /// <summary>Fakes the authority: the first request fails for a missing DNS record, nothing is contacted.</summary>
    private sealed class FakeIssuer(IssuanceReply first) : IIssuanceClient
    {
        private bool answered;

        public Task<IssuanceReply> RequestAsync(IssuanceRequest request, CancellationToken cancellation)
        {
            if (answered)
            {
                return Task.FromResult(new IssuanceReply(IssuanceStatus.Issued, "handle-1", null));
            }
            answered = true;
            return Task.FromResult(first);
        }

        public Task<IssuanceReply> StatusAsync(string handle, CancellationToken cancellation) =>
            Task.FromResult(new IssuanceReply(IssuanceStatus.Pending, handle, null));
    }

    private static CertificateInput Acme(string email = "ops@example.com.au") =>
        new(new() { Mode = CertificateMode.Acme, Challenge = "dns-01", Renewal = CertificateRenewal.Automatic }, email);

    public static async Task<CertificateViewModel> CertificateAsync(string scenario)
    {
        var context = new CertificateContext("www.example.com.au", Today, null);
        CertificateViewModel model = scenario switch
        {
            "acme" => new(context, new FakeIssuer(new(IssuanceStatus.Pending, null, null)), Acme()),
            "mismatch" => new(context with
                {
                    Evidence = new(["other.example.com.au"], Today.AddDays(200), true, true),
                }, new FakeIssuer(new(IssuanceStatus.Pending, null, null)),
                new(new() { Mode = CertificateMode.Import, Reference = "secret:trust/web01-cert" }, "")),
            "expiring" => new(context with
                {
                    Evidence = new(["www.example.com.au"], Today.AddDays(10), true, true),
                }, new FakeIssuer(new(IssuanceStatus.Pending, null, null)),
                new(new() { Mode = CertificateMode.Stored, Reference = "secret:trust/web01-cert" }, "")),
            "retry" => new(context, new FakeIssuer(new(IssuanceStatus.Failed, null, "DNS_RECORD_MISSING")), Acme()),
            _ => throw new ArgumentOutOfRangeException(nameof(scenario), scenario, "No certificate scenario with this name"),
        };
        if (scenario == "retry")
        {
            await model.RequestAsync();
        }
        return model;
    }

    private static readonly SiteLimits ProtectionDefaults = new(10_485_760, 5, 30);
    private static readonly SiteLimits ProtectionMaximums = new(52_428_800, 10, 60);

    private static ProtectionContext ProtectionSigned() => new(
        [
            new("standard", "1.0.0", ProtectionDefaults, ProtectionMaximums),
            new("enhanced", "1.0.0", ProtectionDefaults, ProtectionMaximums),
        ], Today);

    public static ProtectionViewModel Protection(string scenario) => scenario switch
    {
        "defaults" => new(ProtectionSigned(), new("standard", new())),
        "bounds" => new(ProtectionSigned(), new("standard", new() { BodyBytes = ProtectionMaximums.BodyBytes + 1 })),
        "unsupported" => new(new([new("standard", "1.0.0", ProtectionDefaults, ProtectionMaximums)], Today),
            new("enhanced", new())),
        "expired" => new(ProtectionSigned(), new("standard", new()
        {
            Exceptions = [new("ops-a", "Legacy upload path", "/upload", 920100, new DateTimeOffset(2026, 12, 22, 10, 0, 0, TimeSpan.Zero))],
        })),
        _ => throw new ArgumentOutOfRangeException(nameof(scenario), scenario, "No protection scenario with this name"),
    };

    private const string DraftId = "draft-0123456789abcdef0123456789abcdef";

    private static SetupInputs CompleteInputs(string trust = "secret:trust/web01-ca") => new()
    {
        Website = new()
        {
            PublicHostname = "www.example.com.au", OriginAddress = "web01.example.com.au", OriginPort = 443,
            ExpectedName = "web01.example.com.au", TrustReference = trust, ApplicationProfile = "generic-https",
        },
        Certificate = new() { Mode = CertificateMode.Import, Reference = "secret:trust/web01-cert" },
        Protection = new() { PolicyId = "standard", PolicyVersion = "1.0.0" },
    };

    private static IReadOnlyList<ValidationCheck> PassedChecks() =>
    [
        new("origin-connection", CheckStatus.Passed, []),
        new("allowed-request", CheckStatus.Passed, []),
    ];

    /// <summary>Fakes the draft store: saves succeed with the next version, or report a conflict.</summary>
    private sealed class FakeDrafts(DraftOutcome outcome) : IDraftClient
    {
        public Task<DraftResponse> SaveAsync(string draftId, int expectedVersion, SetupInputs inputs, CancellationToken cancellation)
        {
            if (outcome == DraftOutcome.Conflict)
            {
                return Task.FromResult(new DraftResponse(DraftOutcome.Conflict, null, []));
            }
            var draft = new SetupDraft("1.0.0", draftId, "fixture-a", "site-a", "admin-a", "revision-a", expectedVersion + 1,
                SetupStep.Protection, SetupRules.ComputeContentDigest("site-a", "revision-a", inputs), inputs);
            return Task.FromResult(new DraftResponse(DraftOutcome.Ok, draft, []));
        }
    }

    public static ReviewViewModel Review(string scenario)
    {
        var committed = scenario == "incomplete" ? CompleteInputs() with { Certificate = null } : CompleteInputs();
        var active = scenario == "changes" ? CompleteInputs(trust: "secret:trust/old-ca") : null;
        var outcome = scenario == "conflict" ? DraftOutcome.Conflict : DraftOutcome.Ok;
        return scenario switch
        {
            "review" or "edit" or "conflict" or "changes" or "incomplete" => new(
                new(DraftId, 2, committed, active, PassedChecks()), new FakeDrafts(outcome)),
            _ => throw new ArgumentOutOfRangeException(nameof(scenario), scenario, "No review scenario with this name"),
        };
    }

    private const string VerificationDraft = "draft-0123456789abcdef0123456789abcdef";
    private const string VerificationDigest = "sha256:0000000000000000000000000000000000000000000000000000000000000001";

    private static readonly DateTimeOffset Checked = new(2026, 12, 23, 10, 0, 0, TimeSpan.Zero);

    private static ValidationResult VerificationResult(string denial) => new(
        "1.0.0", VerificationDraft, 2, VerificationDigest, "revision-a", "1.0.0", "trust-1", Checked, Checked.AddMinutes(10),
        [
            new("configuration", CheckStatus.Passed, []),
            new("connection", CheckStatus.Passed, []),
            new("allowed-request", CheckStatus.Passed, []),
            new("denial", denial == "failed" ? CheckStatus.Failed : CheckStatus.Passed, []),
            new("audit", CheckStatus.Passed, []),
        ]);

    /// <summary>Fakes the server: validation answers from the scenario; activation and status never reach a host.</summary>
    private sealed class FakeVerification(ValidationResult? result, ActivationOperation? activated,
        bool activationLost, ActivationOperation? lookup) : IValidationClient, IActivationClient
    {
        public Task<ValidationResult> ValidateAsync(string draftId, int draftVersion, CancellationToken cancellation) =>
            Task.FromResult(result ?? throw new InvalidOperationException("no validation scenario"));

        public Task<ActivationOperation> ActivateAsync(string operationId, string draftId, string candidateDigest,
            string expectedRevision, CancellationToken cancellation) =>
            activationLost
                ? Task.FromException<ActivationOperation>(new TimeoutException("reply lost"))
                : Task.FromResult(activated ?? throw new InvalidOperationException("no activation scenario"));

        public Task<ActivationOperation> OperationAsync(string operationId, CancellationToken cancellation) =>
            Task.FromResult(lookup ?? throw new InvalidOperationException("no operation scenario"));
    }

    private static ActivationOperation Operation(ActivationPhase phase, RecoveryOutcome recovery, string? observed, string? error) =>
        new("1.0.0", "op-0123456789abcdef", VerificationDraft, VerificationDigest, "admin-a", "revision-a", "revision-b", phase, recovery)
        {
            ObservedRevision = observed,
            ErrorCode = error,
        };

    public static async Task<VerificationViewModel> VerificationAsync(string scenario)
    {
        var context = new VerificationContext(VerificationDraft, 2);
        var newId = () => "op-0123456789abcdef";
        VerificationViewModel model = scenario switch
        {
            "pending" => new(context, new FakeVerification(null, null, false, null), new FakeVerification(null, null, false, null), newId),
            "failed" => Scenario(new FakeVerification(VerificationResult("failed"), null, false, null)),
            "passed" => Scenario(new FakeVerification(VerificationResult("passed"),
                Operation(ActivationPhase.Verified, RecoveryOutcome.None, "revision-b", null), false, null)),
            "lost" => Scenario(new FakeVerification(VerificationResult("passed"), null, true,
                Operation(ActivationPhase.Verified, RecoveryOutcome.None, "revision-b", null))),
            "refused" => Scenario(new FakeVerification(VerificationResult("passed"),
                Operation(ActivationPhase.Refused, RecoveryOutcome.None, "revision-a", "ORIGIN_NOT_APPROVED"), false, null)),
            "rollback" => Scenario(new FakeVerification(VerificationResult("passed"),
                Operation(ActivationPhase.Isolated, RecoveryOutcome.Restored, "revision-a", "HEALTH_FAILED"), false, null)),
            // Checks passed and an activation was already requested before the card opened (activation status read on load).
            "activating" => new(new VerificationContext(VerificationDraft, 2,
                    Operation(ActivationPhase.Requested, RecoveryOutcome.None, null, null)),
                new FakeVerification(VerificationResult("passed"), null, false, null),
                new FakeVerification(VerificationResult("passed"), null, false, null), newId),
            _ => throw new ArgumentOutOfRangeException(nameof(scenario), scenario, "No verification scenario with this name"),
        };
        if (scenario is "failed" or "passed" or "lost" or "refused" or "rollback" or "activating")
        {
            await model.RunValidationAsync();
        }
        return model;

        VerificationViewModel Scenario(FakeVerification fake) => new(context, fake, fake, newId);
    }

    public static CompletionViewModel Completion(string scenario) => scenario switch
    {
        "awaiting" => new(new("www.example.com.au", "revision-b", TrafficState.AwaitingTraffic, false,
            ["/", "https://evil.example.test/steal"], "draft-0123456789abcdef0123456789abcdef", 3)),
        "verified" => new(new("www.example.com.au", "revision-b", TrafficState.Verified, true,
            ["/"], "draft-0123456789abcdef0123456789abcdef", 3)),
        "unconfirmed" => new(new("www.example.com.au", null, TrafficState.AwaitingTraffic, false,
            ["/"], "draft-0123456789abcdef0123456789abcdef", 3)),
        _ => throw new ArgumentOutOfRangeException(nameof(scenario), scenario, "No completion scenario with this name"),
    };

    public static WelcomeViewModel Welcome(string scenario) => scenario switch
    {
        "new" => new(new(false, false, null, null, false)),
        "resume" => new(new(true, true, "www.example.com.au", SavedAt, false)),
        "expired" => new(new(false, false, null, null, true)),
        _ => throw new ArgumentOutOfRangeException(nameof(scenario), scenario, "No welcome scenario with this name"),
    };
}
