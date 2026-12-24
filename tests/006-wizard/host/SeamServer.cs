using System.Net;
using CyberAus.OpenWAF;
using CyberAus.OpenWAF.Web.ViewModels.Setup;

namespace CyberAus.OpenWAF.SetupHost;

/// <summary>
/// An in-memory stand-in for the setup API, seeded by name. Synthetic values only. It does ask the host's
/// /api/setup/capabilities, so that a test can stop the API or end the session at the network.
/// </summary>
public sealed class SeamServer(string state, HttpClient http) : ISetupServer
{
    private const string DraftId = "draft-0123456789abcdef0123456789abcdef";
    private const string SeededOperation = "op-0123456789abcdef";

    private const string LongHostname =
        "an-unusually-long-public-hostname-label-that-reaches-the-dns-max.another-unusually-long-label-for-the-same-website-used-in-tests.example.com.au";

    private SetupDraft? draft = Seed(state);
    private ActivationOperation? operation = state switch
    {
        "activating" => Operation(ActivationPhase.Requested, null),
        "completion" or "completed" => Operation(ActivationPhase.Verified, "revision-b"),
        _ => null,
    };

#pragma warning disable CS0067
    public event Action<SetupAvailability>? Lost;
#pragma warning restore CS0067

    public SetupCard? Entry { get; } = state switch
    {
        "administrator" => SetupCard.Administrator,
        "website" => SetupCard.Website,
        "certificate" => SetupCard.Certificate,
        "protection" => SetupCard.Protection,
        "review" or "review-long-labels" => SetupCard.Review,
        "verification" or "activating" => SetupCard.Verification,
        "completion" or "completed" => SetupCard.Completion,
        _ => null,
    };

    public async Task<SetupSnapshot> LoadAsync(string? operationId, CancellationToken cancellation)
    {
        try
        {
            using var reply = await http.GetAsync("api/setup/capabilities", cancellation);
            if (reply.StatusCode is HttpStatusCode.Unauthorized or HttpStatusCode.Forbidden)
            {
                return SetupSnapshot.Lost(SetupAvailability.SessionEnded);
            }
        }
        catch (HttpRequestException)
        {
            return SetupSnapshot.Lost(SetupAvailability.Unavailable);
        }

        var now = DateTimeOffset.UtcNow;
        var administrator = state == "administrator"
            ? new AdministratorContext(false, false, false, false, null, now)
            : new AdministratorContext(true, true, true, true, now.AddHours(1), now);
        var limits = new SiteLimits(10_485_760, 5, 30);
        return new(SetupAvailability.Ready, administrator, draft, operation, new("revision-a",
            [new("web01.example.com.au", 443), new("web01.example.com.au", 8443), new("192.0.2.50", 8443)],
            [new("standard", "1.0.0", limits, new SiteLimits(52_428_800, 10, 60))], []));
    }

    public Task<DraftResponse> CreateAsync(SetupInputs inputs, CancellationToken cancellation)
    {
        draft = Draft(inputs, 1);
        return Task.FromResult(new DraftResponse(DraftOutcome.Ok, draft, []));
    }

    public Task<DraftResponse> SaveAsync(string draftId, int expectedVersion, SetupInputs inputs,
        CancellationToken cancellation)
    {
        draft = Draft(inputs, expectedVersion + 1);
        operation = null;
        return Task.FromResult(new DraftResponse(DraftOutcome.Ok, draft, []));
    }

    public Task<DraftResponse> DiscardAsync(string draftId, int expectedVersion, CancellationToken cancellation)
    {
        draft = null;
        return Task.FromResult(new DraftResponse(DraftOutcome.Ok, null, []));
    }

    public Task<ConnectionCheck> CheckAsync(WebsiteSettings settings, CancellationToken cancellation) =>
        Task.FromResult(new ConnectionCheck(true, null));

    public Task<IssuanceReply> RequestAsync(IssuanceRequest request, CancellationToken cancellation) =>
        Task.FromResult(new IssuanceReply(IssuanceStatus.Issued, "secret:tls/web01", null));

    public Task<IssuanceReply> StatusAsync(string handle, CancellationToken cancellation) =>
        Task.FromResult(new IssuanceReply(IssuanceStatus.Issued, handle, null));

    public Task<ValidationResult> ValidateAsync(string draftId, int draftVersion, CancellationToken cancellation)
    {
        var now = DateTimeOffset.UtcNow;
        return Task.FromResult(new ValidationResult("1.0.0", draftId, draftVersion, "sha256:" + new string('1', 64),
            "revision-a", "1.0.0", "trust-1", now, now.AddMinutes(10),
            [.. new[] { "configuration", "connection", "allowed-request", "denial", "audit" }
                .Select(id => new ValidationCheck(id, CheckStatus.Passed, []))]));
    }

    public Task<ActivationOperation> ActivateAsync(string operationId, string draftId, string candidateDigest,
        string expectedRevision, CancellationToken cancellation)
    {
        operation = Operation(ActivationPhase.Verified, "revision-b") with { OperationId = operationId };
        return Task.FromResult(operation);
    }

    public Task<ActivationOperation> OperationAsync(string operationId, CancellationToken cancellation) =>
        Task.FromResult(operation ?? Operation(ActivationPhase.Requested, null));

    private static ActivationOperation Operation(ActivationPhase phase, string? observed) =>
        new("1.0.0", SeededOperation, DraftId, "", "admin-a", "revision-a", "revision-b", phase, RecoveryOutcome.None)
        {
            ObservedRevision = observed,
        };

    private static SetupDraft? Seed(string state)
    {
        if (state is "welcome" or "fresh" or "administrator" or "website")
        {
            // The website card opens with typed values to normalise, as its own card scenario does.
            return state != "website" ? null : Draft(new()
            {
                Website = Website("www.example.com.au"),
            }, 1);
        }
        var inputs = new SetupInputs
        {
            Website = Website(state == "review-long-labels" ? LongHostname : "www.example.com.au"),
            Certificate = new() { Mode = CertificateMode.Import, Reference = "secret:trust/web01-cert" },
            Protection = new() { PolicyId = "standard", PolicyVersion = "1.0.0" },
        };
        return Draft(inputs, 2);
    }

    private static WebsiteSettings Website(string hostname) => new()
    {
        PublicHostname = hostname, OriginAddress = "web01.example.com.au", OriginPort = 443,
        ExpectedName = "web01.example.com.au", TrustReference = "system", ApplicationProfile = "generic-https",
    };

    private static SetupDraft Draft(SetupInputs inputs, int version) => new("1.0.0", DraftId, "fixture-a", "site-a",
        "admin-a", "revision-a", version, SetupRules.FindLastStep(inputs),
        SetupRules.ComputeContentDigest("site-a", "revision-a", inputs), inputs);
}
