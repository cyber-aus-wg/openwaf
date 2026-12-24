using System.Net;
using System.Security.Cryptography;
using System.Text;
using Microsoft.AspNetCore.Http;

namespace CyberAus.OpenWAF.Api;

/// <summary>
/// The 003 management session, checked at this destination (flow F3). Every request asks the identity service
/// about its own session cookie, so a withdrawn grant or an ended session counts at once. Identity headers sent
/// by a caller are never read. The anti-forgery value is bound to the session cookie by a server key.
/// </summary>
public sealed class ManagementSession(HttpMessageHandler transport, Uri identity, Uri portal, string installationId,
    Func<DateTimeOffset> clock, byte[] key) : IDisposable
{
    private const string Cookie = "authelia_session";
    private const string Group = "openwaf-admins";
    /// <summary>The identity service's inactivity limit (deploy/identity/configuration.yml).</summary>
    private static readonly TimeSpan Freshness = TimeSpan.FromMinutes(5);
    private static readonly object Admitted = new();

    private readonly HttpClient client = new(transport) { Timeout = TimeSpan.FromSeconds(5) };
    private readonly string origin = portal.GetLeftPart(UriPartial.Authority);

    public SetupPrincipal? Principal(HttpContext context) => context.Items[Admitted] as SetupPrincipal;

    public string? Token(HttpContext context) =>
        Session(context) is { } session
            ? Convert.ToBase64String(HMACSHA256.HashData(key, Encoding.UTF8.GetBytes(session)))
            : null;

    public bool TokenValid(HttpContext context) =>
        Token(context) is { } expected && CryptographicOperations.FixedTimeEquals(
            Encoding.UTF8.GetBytes(expected), Encoding.UTF8.GetBytes(context.Request.Headers["X-Anti-Forgery"].ToString()));

    /// <summary>Admits the request's principal, or returns the status that refuses it.</summary>
    public async Task<int?> AdmitAsync(HttpContext context)
    {
        if (Session(context) is not { } session)
        {
            return StatusCodes.Status401Unauthorized;
        }
        using var request = new HttpRequestMessage(HttpMethod.Get, new Uri(identity, "/auth/api/authz/auth-request"));
        var headers = request.Headers;
        // A value that cannot be a header is not a session this service issued.
        if (!headers.TryAddWithoutValidation("Cookie", Cookie + "=" + session))
        {
            return StatusCodes.Status401Unauthorized;
        }
        headers.Add("X-Original-Method", context.Request.Method);
        headers.Add("X-Original-URL", origin + context.Request.PathBase + context.Request.Path + context.Request.QueryString);
        headers.Add("X-Forwarded-Proto", "https");
        headers.Add("X-Forwarded-Host", portal.Authority);
        // The proxy rebuilds this header from the peer it saw; anything that is not one address is dropped.
        var forwarded = IPAddress.TryParse(context.Request.Headers["X-Forwarded-For"].ToString(), out var address)
            ? address : context.Connection.RemoteIpAddress;
        if (forwarded is not null)
        {
            headers.Add("X-Forwarded-For", forwarded.ToString());
        }
        try
        {
            using var reply = await client.SendAsync(request, context.RequestAborted);
            switch (reply.StatusCode)
            {
                case HttpStatusCode.OK:
                    var user = Value(reply, "Remote-User");
                    if (user.Length == 0)
                    {
                        return StatusCodes.Status401Unauthorized;
                    }
                    context.Items[Admitted] = new SetupPrincipal(Scope(user), installationId,
                        Value(reply, "Remote-Groups").Split(',').Contains(Group), clock() + Freshness);
                    return null;
                case HttpStatusCode.Forbidden:
                    return StatusCodes.Status403Forbidden;
                case var status when (int)status < 500:
                    return StatusCodes.Status401Unauthorized;
                default:
                    return StatusCodes.Status503ServiceUnavailable;
            }
        }
        catch (Exception error) when (error is HttpRequestException or OperationCanceledException)
        {
            return StatusCodes.Status503ServiceUnavailable;
        }
    }

    public void Dispose() => client.Dispose();

    /// <summary>
    /// The session value exactly as the browser sent it. The parsed cookie collection decodes percent escapes,
    /// which would name a different session. Two session cookies are ambiguous and count as none.
    /// </summary>
    private static string? Session(HttpContext context)
    {
        var found = context.Request.Headers.Cookie.ToString().Split(';', StringSplitOptions.TrimEntries)
            .Where(pair => pair.StartsWith(Cookie + "=", StringComparison.Ordinal))
            .Select(pair => pair[(Cookie.Length + 1)..])
            .ToList();
        return found is [{ Length: > 0 } value] ? value : null;
    }

    private static string Value(HttpResponseMessage reply, string name) =>
        reply.Headers.TryGetValues(name, out var values) ? string.Join(",", values).Trim() : "";

    /// <summary>The draft owner. A name outside the identifier form is replaced by its digest, never trimmed.</summary>
    private static string Scope(string user) => SetupRules.IsIdentifier(user)
        ? user
        : "u-" + Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(user)))[..32];
}
