using System.Globalization;
using System.Net;
using System.Net.Http.Headers;
using System.Text;
using System.Text.Json;
using System.Text.Json.Nodes;
using CyberAus.OpenWAF;

namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

/// <summary>
/// The private configuration API (/api/setup) seen from the browser. The session cookie travels with each request;
/// nothing is kept in web storage. The anti-forgery value arrives with the capabilities and is held in memory;
/// without one the server refuses every write. Connection, certificate and check runs have no route yet and are never sent.
/// </summary>
public sealed class HttpSetupServer(HttpClient http, Func<DateTimeOffset> clock, Func<string?>? antiForgery = null)
    : ISetupServer
{
    private int draftVersion;
    private string? issued;

    public event Action<SetupAvailability>? Lost;

    public async Task<SetupSnapshot> LoadAsync(string? operationId, CancellationToken cancellation)
    {
        try
        {
            var (state, capabilities) = await ReadJson("api/setup/capabilities", cancellation);
            if (state != SetupAvailability.Ready || capabilities is null)
            {
                return SetupSnapshot.Lost(state == SetupAvailability.Ready ? SetupAvailability.Unavailable : state);
            }
            issued = capabilities["antiForgery"]?.GetValue<string>();
            var now = clock();
            var expires = capabilities["grantExpiresAt"]!.GetValue<DateTimeOffset>();
            var environment = new SetupEnvironment(
                capabilities["activeRevision"]?.GetValue<string>(),
                capabilities["origins"]?.AsArray()
                    .Select(item => new ApprovedOrigin(item!["address"]!.GetValue<string>(), item["port"]!.GetValue<int>()))
                    .ToList(),
                capabilities["policies"]?.AsArray().Select(item => new ProtectionPolicy(
                    item!["id"]!.GetValue<string>(), item["version"]!.GetValue<string>(),
                    Limits(item["defaults"]), Limits(item["maximums"]))).ToList() ?? [],
                [.. capabilities["configuredHostnames"]!.AsArray().Select(item => item!.GetValue<string>())]);

            using var latest = await Send(HttpMethod.Get, "api/setup/drafts", null, cancellation);
            SetupDraft? draft = null;
            if (latest.StatusCode != HttpStatusCode.NoContent)
            {
                draft = (await ReadDraft(latest, cancellation)).Draft;
                if (draft is null)
                {
                    return SetupSnapshot.Lost(Classify(latest.StatusCode) ?? SetupAvailability.Unavailable);
                }
            }

            ActivationOperation? operation = null;
            if (operationId is not null && draft is not null)
            {
                using var reply = await Send(HttpMethod.Get, "api/setup/operations/" + Uri.EscapeDataString(operationId),
                    null, cancellation);
                if (reply.IsSuccessStatusCode)
                {
                    operation = Operation(await Body(reply, cancellation), operationId, draft.DraftId);
                }
            }
            // A principal the server serves holds a current grant; the sign-in itself belongs to 003.
            return new(SetupAvailability.Ready, new(true, true, true, true, expires, now), draft, operation, environment);
        }
        catch (Exception error) when (error is HttpRequestException or JsonException or InvalidOperationException
            or NullReferenceException or FormatException or OperationCanceledException)
        {
            return SetupSnapshot.Lost(SetupAvailability.Unavailable);
        }
    }

    public async Task<DraftResponse> CreateAsync(SetupInputs inputs, CancellationToken cancellation)
    {
        using var reply = await Send(HttpMethod.Post, "api/setup/drafts", SetupJson.Write(new { inputs }), cancellation);
        return await ReadDraft(reply, cancellation);
    }

    public async Task<DraftResponse> SaveAsync(string draftId, int expectedVersion, SetupInputs inputs,
        CancellationToken cancellation)
    {
        using var reply = await Send(HttpMethod.Put, "api/setup/drafts/" + draftId, SetupJson.Write(new { inputs }),
            cancellation, expectedVersion);
        return await ReadDraft(reply, cancellation);
    }

    public async Task<DraftResponse> DiscardAsync(string draftId, int expectedVersion, CancellationToken cancellation)
    {
        using var reply = await Send(HttpMethod.Delete, "api/setup/drafts/" + draftId, null, cancellation, expectedVersion);
        return reply.IsSuccessStatusCode ? new(DraftOutcome.Ok, null, []) : await ReadDraft(reply, cancellation);
    }

    public Task<ConnectionCheck> CheckAsync(WebsiteSettings settings, CancellationToken cancellation) =>
        Task.FromResult(new ConnectionCheck(false, "CHECK_UNAVAILABLE"));

    public Task<IssuanceReply> RequestAsync(IssuanceRequest request, CancellationToken cancellation) =>
        Task.FromResult(new IssuanceReply(IssuanceStatus.Failed, null, "ISSUANCE_UNAVAILABLE"));

    public Task<IssuanceReply> StatusAsync(string handle, CancellationToken cancellation) =>
        Task.FromResult(new IssuanceReply(IssuanceStatus.Failed, null, "ISSUANCE_UNAVAILABLE"));

    public Task<ValidationResult> ValidateAsync(string draftId, int draftVersion, CancellationToken cancellation) =>
        Task.FromException<ValidationResult>(new SetupUnavailableException("CHECKS_UNAVAILABLE"));

    public async Task<ActivationOperation> ActivateAsync(string operationId, string draftId, string candidateDigest,
        string expectedRevision, CancellationToken cancellation)
    {
        var body = SetupJson.Write(new { expectedActiveRevision = expectedRevision, draftVersion });
        using var reply = await Send(HttpMethod.Post, $"api/setup/drafts/{draftId}/activate", body, cancellation,
            key: operationId);
        // A server error does not say whether anything happened: the card reconciles by operation ID.
        if ((int)reply.StatusCode >= 500)
        {
            throw new HttpRequestException("activation reply " + (int)reply.StatusCode);
        }
        return Operation(await Body(reply, cancellation), operationId, draftId);
    }

    public async Task<ActivationOperation> OperationAsync(string operationId, CancellationToken cancellation)
    {
        using var reply = await Send(HttpMethod.Get, "api/setup/operations/" + operationId, null, cancellation);
        if ((int)reply.StatusCode >= 500)
        {
            throw new HttpRequestException("operation reply " + (int)reply.StatusCode);
        }
        return Operation(await Body(reply, cancellation), operationId, "");
    }

    /// <summary>The version the next activation states, taken from the last draft the server returned.</summary>
    private async Task<DraftResponse> ReadDraft(HttpResponseMessage reply, CancellationToken cancellation)
    {
        if (reply.IsSuccessStatusCode)
        {
            var read = SetupRules.ReadDraft(await reply.Content.ReadAsStringAsync(cancellation));
            if (read.Value is { } draft)
            {
                draftVersion = draft.DraftVersion;
                return new(DraftOutcome.Ok, draft, []);
            }
            return new(DraftOutcome.Unavailable, null, read.Issues);
        }
        var outcome = reply.StatusCode switch
        {
            HttpStatusCode.Unauthorized or HttpStatusCode.Forbidden => DraftOutcome.Denied,
            HttpStatusCode.NotFound => DraftOutcome.NotFound,
            HttpStatusCode.PreconditionFailed => DraftOutcome.Conflict,
            HttpStatusCode.UnprocessableEntity => DraftOutcome.Invalid,
            _ => DraftOutcome.Unavailable,
        };
        return new(outcome, null, []);
    }

    private static SiteLimits? Limits(JsonNode? node) => node is null ? null : new(
        node["bodyBytes"]!.GetValue<int>(), node["connectSeconds"]!.GetValue<int>(), node["readSeconds"]!.GetValue<int>());

    private static async Task<JsonNode?> Body(HttpResponseMessage reply, CancellationToken cancellation) =>
        reply.Content.Headers.ContentType?.MediaType == "application/json"
            ? JsonNode.Parse(await reply.Content.ReadAsStringAsync(cancellation)) : null;

    /// <summary>The server's summary as the card reads it. A refusal carries its reason code.</summary>
    private static ActivationOperation Operation(JsonNode? node, string operationId, string draftId)
    {
        var phase = node?["phase"]?.GetValue<string>();
        var code = node?["errorCode"]?.GetValue<string>() ?? node?["error"]?.GetValue<string>()
            ?? node?["errors"]?.AsArray().FirstOrDefault()?["code"]?.GetValue<string>();
        _ = Enum.TryParse<RecoveryOutcome>(node?["recovery"]?.GetValue<string>(), ignoreCase: true, out var recovery);
        return new(SetupJson.SchemaVersion, operationId, draftId, "", "", "", "",
            Enum.TryParse<ActivationPhase>(phase, ignoreCase: true, out var parsed) ? parsed : ActivationPhase.Refused,
            recovery)
        {
            ObservedRevision = node?["observedRevision"]?.GetValue<string>(),
            ErrorCode = phase is null ? code ?? "NOT_ACCEPTED" : code,
        };
    }

    private async Task<(SetupAvailability, JsonNode?)> ReadJson(string path, CancellationToken cancellation)
    {
        using var reply = await Send(HttpMethod.Get, path, null, cancellation);
        if (Classify(reply.StatusCode) is { } state)
        {
            return (state, null);
        }
        // A page served in place of the API (no route mounted) is not an answer.
        var body = reply.IsSuccessStatusCode ? await Body(reply, cancellation) : null;
        return (body is null ? SetupAvailability.Unavailable : SetupAvailability.Ready, body);
    }

    private static SetupAvailability? Classify(HttpStatusCode status) =>
        status is HttpStatusCode.Unauthorized or HttpStatusCode.Forbidden ? SetupAvailability.SessionEnded : null;

    private async Task<HttpResponseMessage> Send(HttpMethod method, string path, string? json,
        CancellationToken cancellation, int? ifMatch = null, string? key = null)
    {
        using var request = new HttpRequestMessage(method, path);
        if (json is not null)
        {
            request.Content = new StringContent(json, Encoding.UTF8, "application/json");
        }
        if (method != HttpMethod.Get && (antiForgery?.Invoke() ?? issued) is { } token)
        {
            request.Headers.Add("X-Anti-Forgery", token);
        }
        if (ifMatch is { } version)
        {
            request.Headers.IfMatch.Add(new EntityTagHeaderValue("\"" + version.ToString(CultureInfo.InvariantCulture) + "\""));
        }
        if (key is not null)
        {
            request.Headers.Add("Idempotency-Key", key);
        }
        var reply = await http.SendAsync(request, cancellation);
        if (method != HttpMethod.Get && reply.StatusCode is HttpStatusCode.Unauthorized)
        {
            Lost?.Invoke(SetupAvailability.SessionEnded);
        }
        return reply;
    }
}
