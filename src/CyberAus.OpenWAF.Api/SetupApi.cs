using System.Globalization;
using System.Text.Json;
using System.Text.Json.Nodes;
using Microsoft.AspNetCore.Builder;
using Microsoft.AspNetCore.Http;
using Microsoft.AspNetCore.Routing;

namespace CyberAus.OpenWAF.Api;

/// <summary>What the route needs from the host. Each delegate reads server-side state, never the client's word.</summary>
public sealed record SetupApiOptions(
    string ExpectedOrigin,
    Func<HttpContext, SetupPrincipal?> Principal,
    Func<HttpContext, bool> AntiForgeryValid,
    SetupDraftStore Drafts,
    SetupActivationService Activation)
{
    /// <summary>The 001 status the draft routes read. Without it, drafts cannot be created.</summary>
    public IActivationHost? Host { get; init; }

    /// <summary>The value this session must return on writes, given to it with its capabilities.</summary>
    public Func<HttpContext, string?>? AntiForgeryToken { get; init; }
}

/// <summary>
/// FR-006-11. Thin private handlers over the tested services. Every route needs current authority, including reads.
/// Writes also need the expected origin and anti-forgery evidence. Refusals happen before any service call.
/// </summary>
public static class SetupApi
{
    private const int BodyLimit = 16 * 1024;

    public static IEndpointRouteBuilder MapSetupApi(this IEndpointRouteBuilder endpoints, SetupApiOptions options)
    {
        endpoints.MapGet("/api/setup/capabilities", (HttpContext context) => Capabilities(options, context));
        endpoints.MapGet("/api/setup/drafts", (HttpContext context) => Latest(options, context));
        endpoints.MapPost("/api/setup/drafts", (Delegate)((HttpContext context) => Create(options, context)));
        endpoints.MapGet("/api/setup/drafts/{draftId}", (string draftId, HttpContext context) =>
            ReadDraft(options, draftId, context));
        endpoints.MapPut("/api/setup/drafts/{draftId}", (string draftId, HttpContext context) =>
            Save(options, draftId, context));
        endpoints.MapDelete("/api/setup/drafts/{draftId}", (string draftId, HttpContext context) =>
            Discard(options, draftId, context));
        endpoints.MapPost("/api/setup/drafts/{draftId}/rebase", (string draftId, HttpContext context) =>
            Rebase(options, draftId, context));
        endpoints.MapPost("/api/setup/drafts/{draftId}/activate", (string draftId, HttpContext context) =>
            Activate(options, draftId, context));
        endpoints.MapGet("/api/setup/operations/{operationId}", (string operationId, HttpContext context) =>
            Read(options, operationId, context));
        return endpoints;
    }

    /// <summary>Current authority for a read; writes also need the expected origin and anti-forgery evidence.</summary>
    private static (SetupPrincipal? Principal, IResult? Refusal) Admit(SetupApiOptions options, HttpContext context,
        string correlation, bool write)
    {
        var principal = options.Principal(context);
        if (principal is null)
        {
            return (null, Refuse(401, "AUTHORITY_REQUIRED", correlation));
        }
        if (write && context.Request.Headers.Origin.ToString() != options.ExpectedOrigin)
        {
            return (null, Refuse(403, "ORIGIN_NOT_EXPECTED", correlation));
        }
        if (write && !options.AntiForgeryValid(context))
        {
            return (null, Refuse(403, "ANTI_FORGERY_MISSING", correlation));
        }
        return (principal, null);
    }

    private static IResult Capabilities(SetupApiOptions options, HttpContext context)
    {
        var correlation = Correlation(context);
        var (principal, refusal) = Admit(options, context, correlation, write: false);
        if (principal is null)
        {
            return refusal!;
        }
        // The draft store holds the authority rule; a principal it refuses is told so before anything is shown.
        if (options.Drafts.FindLatest(principal).Outcome == DraftOutcome.Denied)
        {
            return Refuse(403, "AUTHORITY_DENIED", correlation);
        }
        var status = options.Host?.Status();
        context.Response.Headers.CacheControl = "no-store";
        return Results.Json(new
        {
            correlationId = correlation,
            grantExpiresAt = principal.GrantExpiresAt,
            antiForgery = options.AntiForgeryToken?.Invoke(context),
            activeRevision = status?.ActiveRevision,
            origins = status?.Origins.Select(origin => new { address = origin.Address, port = origin.Port }),
            policies = status?.Policies.Select(policy => new
            {
                id = policy.Id, version = policy.Version, defaults = policy.Defaults, maximums = policy.Maximums,
            }),
            // Public names only: no certificate, trust reference or origin of a served site.
            configuredHostnames = status?.ActiveSite?.Sites.Select(site => site.Hostname) ?? [],
        });
    }

    private static IResult Latest(SetupApiOptions options, HttpContext context)
    {
        var correlation = Correlation(context);
        var (principal, refusal) = Admit(options, context, correlation, write: false);
        if (principal is null)
        {
            return refusal!;
        }
        var found = options.Drafts.FindLatest(principal);
        return found.Outcome == DraftOutcome.NotFound ? Results.NoContent() : Draft(found, correlation, 200, context);
    }

    private static IResult ReadDraft(SetupApiOptions options, string draftId, HttpContext context)
    {
        var correlation = Correlation(context);
        var (principal, refusal) = Admit(options, context, correlation, write: false);
        return principal is null ? refusal! : Draft(options.Drafts.Read(principal, draftId), correlation, 200, context);
    }

    private static async Task<IResult> Create(SetupApiOptions options, HttpContext context)
    {
        var correlation = Correlation(context);
        var (principal, refusal) = Admit(options, context, correlation, write: true);
        if (principal is null)
        {
            return refusal!;
        }
        var (inputs, invalid) = await ReadInputs(context, correlation);
        if (inputs is null)
        {
            return invalid!;
        }
        var revision = options.Host?.Status()?.ActiveRevision;
        if (revision is null)
        {
            return Refuse(503, "UNAVAILABLE", correlation);
        }
        var created = options.Drafts.Create(principal, "site-" + Guid.NewGuid().ToString("N")[..16], revision, inputs);
        if (created.Draft is { } draft)
        {
            context.Response.Headers.Location = "/api/setup/drafts/" + draft.DraftId;
        }
        return Draft(created, correlation, 201, context);
    }

    private static async Task<IResult> Save(SetupApiOptions options, string draftId, HttpContext context)
    {
        var correlation = Correlation(context);
        var (principal, refusal) = Admit(options, context, correlation, write: true);
        if (principal is null)
        {
            return refusal!;
        }
        if (IfMatch(context) is not { } version)
        {
            return Refuse(400, "IF_MATCH_REQUIRED", correlation);
        }
        var (inputs, invalid) = await ReadInputs(context, correlation);
        return inputs is null ? invalid! : Draft(options.Drafts.Save(principal, draftId, version, inputs), correlation, 200, context);
    }

    private static IResult Discard(SetupApiOptions options, string draftId, HttpContext context)
    {
        var correlation = Correlation(context);
        var (principal, refusal) = Admit(options, context, correlation, write: true);
        if (principal is null)
        {
            return refusal!;
        }
        if (IfMatch(context) is not { } version)
        {
            return Refuse(400, "IF_MATCH_REQUIRED", correlation);
        }
        var discarded = options.Drafts.Discard(principal, draftId, version);
        return discarded.Outcome == DraftOutcome.Ok ? Results.NoContent() : Draft(discarded, correlation, 200, context);
    }

    private static IResult Rebase(SetupApiOptions options, string draftId, HttpContext context)
    {
        var correlation = Correlation(context);
        var (principal, refusal) = Admit(options, context, correlation, write: true);
        if (principal is null)
        {
            return refusal!;
        }
        if (IfMatch(context) is not { } version)
        {
            return Refuse(400, "IF_MATCH_REQUIRED", correlation);
        }
        var status = options.Host?.Status();
        if (status?.ActiveRevision is not { } revision)
        {
            return Refuse(503, "UNAVAILABLE", correlation);
        }
        var rebased = options.Drafts.Rebase(principal, draftId, version, new ActiveSnapshot(revision, status.ActiveSite));
        if (rebased.Outcome != DraftOutcome.Ok)
        {
            return Draft(new(rebased.Outcome, rebased.Draft, rebased.Issues), correlation, 200, context);
        }
        context.Response.Headers.ETag = Tag(rebased.Draft!.DraftVersion);
        return Results.Text(SetupJson.Write(rebased.Report!), "application/json");
    }

    private static IResult Draft(DraftResponse response, string correlation, int success, HttpContext context)
    {
        switch (response.Outcome)
        {
            case DraftOutcome.Ok when response.Draft is { } draft:
                context.Response.Headers.ETag = Tag(draft.DraftVersion);
                context.Response.Headers.CacheControl = "no-store";
                return Results.Text(SetupJson.Write(draft), "application/json", statusCode: success);
            case DraftOutcome.Denied:
                return Refuse(403, "AUTHORITY_DENIED", correlation);
            case DraftOutcome.NotFound:
                return Refuse(404, "NOT_FOUND", correlation);
            case DraftOutcome.Conflict:
                return Refuse(412, "DRAFT_MOVED", correlation);
            case DraftOutcome.Invalid:
                return Fields(422, response.Issues, correlation);
            default:
                return Refuse(503, "UNAVAILABLE", correlation);
        }
    }

    private static string Tag(int version) => "\"" + version.ToString(CultureInfo.InvariantCulture) + "\"";

    private static int? IfMatch(HttpContext context)
    {
        var value = context.Request.Headers.IfMatch.ToString();
        return value.Length > 2 && value[0] == '"' && value[^1] == '"'
            && int.TryParse(value.AsSpan(1, value.Length - 2), NumberStyles.None, CultureInfo.InvariantCulture, out var version)
            ? version : null;
    }

    /// <summary>The body is exactly {"inputs": ...}. An unknown member is refused, never dropped.</summary>
    private static async Task<(SetupInputs? Inputs, IResult? Refusal)> ReadInputs(HttpContext context, string correlation)
    {
        if (context.Request.ContentLength is > BodyLimit)
        {
            return (null, Refuse(413, "BODY_TOO_LARGE", correlation));
        }
        var (read, parsed) = await ReadBody(context);
        if (read == BodyRead.TooLarge)
        {
            return (null, Refuse(413, "BODY_TOO_LARGE", correlation));
        }
        if (parsed is not JsonObject body)
        {
            return (null, Refuse(400, "MALFORMED_MESSAGE", correlation));
        }
        try
        {
            var inputs = body.Count == 1 ? SetupJson.ReadMember<SetupInputs>(body["inputs"]) : null;
            return inputs is null ? (null, Fields(422, [new("inputs", "SCHEMA")], correlation)) : (inputs, null);
        }
        catch (JsonException)
        {
            return (null, Fields(422, [new("inputs", "SCHEMA")], correlation));
        }
    }

    private static async Task<IResult> Activate(SetupApiOptions options, string draftId, HttpContext context)
    {
        var correlation = Correlation(context);
        var principal = options.Principal(context);
        if (principal is null)
        {
            return Refuse(401, "AUTHORITY_REQUIRED", correlation);
        }
        if (context.Request.Headers.Origin.ToString() != options.ExpectedOrigin)
        {
            return Refuse(403, "ORIGIN_NOT_EXPECTED", correlation);
        }
        if (!options.AntiForgeryValid(context))
        {
            return Refuse(403, "ANTI_FORGERY_MISSING", correlation);
        }
        var key = context.Request.Headers["Idempotency-Key"].ToString();
        if (key.Length == 0)
        {
            return Refuse(400, "IDEMPOTENCY_KEY_REQUIRED", correlation);
        }
        if (context.Request.ContentLength is > BodyLimit)
        {
            return Refuse(413, "BODY_TOO_LARGE", correlation);
        }

        var (read, parsed) = await ReadBody(context);
        if (read == BodyRead.TooLarge)
        {
            return Refuse(413, "BODY_TOO_LARGE", correlation);
        }
        if (parsed is null)
        {
            return Refuse(400, "MALFORMED_MESSAGE", correlation);
        }
        var expected = parsed["expectedActiveRevision"]?.GetValueKind() == JsonValueKind.String
            ? parsed["expectedActiveRevision"]!.GetValue<string>() : null;
        var version = parsed["draftVersion"]?.GetValueKind() == JsonValueKind.Number
            && parsed["draftVersion"]!.GetValue<JsonElement>().TryGetInt32(out var number) ? number : (int?)null;
        if (expected is null || version is null)
        {
            return Fields(422, [new("expectedActiveRevision", "SCHEMA")], correlation);
        }

        var response = options.Activation.Activate(principal, new ActivationRequest(key, draftId, version.Value, expected)
        {
            CorrelationId = correlation,
        });
        return Respond(response, correlation, key);
    }

    private static IResult Read(SetupApiOptions options, string operationId, HttpContext context)
    {
        var correlation = Correlation(context);
        var principal = options.Principal(context);
        if (principal is null)
        {
            return Refuse(401, "AUTHORITY_REQUIRED", correlation);
        }
        return Respond(options.Activation.Reconcile(principal, operationId), correlation, operationId);
    }

    private static IResult Respond(ActivationResponse response, string correlation, string operationId)
    {
        var location = "/api/setup/operations/" + operationId;
        return response.Outcome switch
        {
            ActivationOutcome.Accepted => Results.Json(Summary(response, correlation), statusCode: 202)
                is var accepted && accepted is IResult ? WithLocation(accepted, location) : accepted,
            ActivationOutcome.Existing => Results.Json(Summary(response, correlation), statusCode: 200),
            ActivationOutcome.Denied => Refuse(403, "AUTHORITY_DENIED", correlation),
            ActivationOutcome.NotFound => Refuse(404, "NOT_FOUND", correlation),
            ActivationOutcome.Conflict => Fields(409, response.Issues, correlation),
            ActivationOutcome.Invalid => Fields(422, response.Issues, correlation),
            _ => Refuse(503, "UNAVAILABLE", correlation),
        };
    }

    /// <summary>The Location header of an accepted operation, set on the response once it is built.</summary>
    private static IResult WithLocation(IResult result, string location) => new LocatedResult(result, location);

    private sealed class LocatedResult(IResult inner, string location) : IResult
    {
        public Task ExecuteAsync(HttpContext httpContext)
        {
            httpContext.Response.Headers.Location = location;
            return inner.ExecuteAsync(httpContext);
        }
    }

    private static object Summary(ActivationResponse response, string correlation)
    {
        var operation = response.Operation;
        return new
        {
            correlationId = correlation,
            operationId = operation?.OperationId,
            phase = operation?.Phase.ToString().ToLowerInvariant(),
            recovery = operation?.Recovery.ToString().ToLowerInvariant(),
            observedRevision = operation?.ObservedRevision,
            errorCode = operation?.ErrorCode,
        };
    }

    private static IResult Refuse(int status, string code, string correlation) =>
        Results.Json(new { correlationId = correlation, error = code }, statusCode: status);

    private static IResult Fields(int status, IReadOnlyList<FieldIssue> issues, string correlation) =>
        Results.Json(new
        {
            correlationId = correlation,
            errors = issues.Select(issue => new { field = issue.Field, code = issue.Code }),
        }, statusCode: status);

    private static string Correlation(HttpContext context) => Guid.NewGuid().ToString("N");

    private enum BodyRead { Ok, TooLarge, Malformed }

    /// <summary>Reads at most the limit plus one byte, so an unsized (chunked) body cannot exhaust memory.</summary>
    private static async Task<(BodyRead Result, JsonNode? Node)> ReadBody(HttpContext context)
    {
        var buffer = new byte[BodyLimit + 1];
        var count = 0;
        try
        {
            while (count < buffer.Length)
            {
                var read = await context.Request.Body.ReadAsync(buffer.AsMemory(count), context.RequestAborted);
                if (read == 0)
                {
                    break;
                }
                count += read;
            }
            if (count > BodyLimit)
            {
                return (BodyRead.TooLarge, null);
            }
            using var stream = new MemoryStream(buffer, 0, count);
            return JsonNode.Parse(stream) is JsonObject node ? (BodyRead.Ok, node) : (BodyRead.Malformed, null);
        }
        catch (JsonException)
        {
            return (BodyRead.Malformed, null);
        }
    }
}
