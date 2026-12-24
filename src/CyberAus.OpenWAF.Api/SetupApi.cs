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
    SetupActivationService Activation);

/// <summary>
/// FR-006-11. Thin private handlers over the tested services. Every route needs current authority, including reads.
/// Writes also need the expected origin and anti-forgery evidence. Refusals happen before any service call.
/// </summary>
public static class SetupApi
{
    private const int BodyLimit = 16 * 1024;

    public static IEndpointRouteBuilder MapSetupApi(this IEndpointRouteBuilder endpoints, SetupApiOptions options)
    {
        endpoints.MapPost("/api/setup/drafts/{draftId}/activate", (string draftId, HttpContext context) =>
            Activate(options, draftId, context));
        endpoints.MapGet("/api/setup/operations/{operationId}", (string operationId, HttpContext context) =>
            Read(options, operationId, context));
        return endpoints;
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

        var response = options.Activation.Activate(principal, new ActivationRequest(key, draftId, version.Value, expected));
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
