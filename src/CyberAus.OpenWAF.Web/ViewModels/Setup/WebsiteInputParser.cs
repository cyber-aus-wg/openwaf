using System.Globalization;
using System.Net;

namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

/// <summary>
/// Reads what an operator types or pastes: a name, an IP address or an HTTPS origin. Credentials, paths and
/// plain HTTP are refused, and no refused value is echoed back.
/// </summary>
public static class WebsiteInputParser
{
    public sealed record Endpoint(string? Host, int? Port, IReadOnlyList<CardIssue> Issues);

    public static Endpoint Parse(string text, string field, bool allowPort)
    {
        List<CardIssue> issues = [];
        var value = text.Trim();
        if (value.Length == 0)
        {
            issues.Add(new(field, "REQUIRED", "Enter a name or address."));
            return new(null, null, issues);
        }

        var scheme = value.IndexOf("://", StringComparison.Ordinal);
        if (scheme >= 0)
        {
            if (!value[..scheme].Equals("https", StringComparison.OrdinalIgnoreCase))
            {
                issues.Add(new(field, "SCHEME_NOT_HTTPS", "Use https://, or enter the name without a scheme."));
            }
            value = value[(scheme + 3)..];
        }

        var pathAt = value.IndexOfAny(['/', '?', '#']);
        var authority = pathAt >= 0 ? value[..pathAt] : value;
        if (pathAt >= 0 && value[pathAt..] != "/")
        {
            issues.Add(new(field, "PATH_NOT_ALLOWED", "Enter only the server name and port, without a path."));
        }
        if (authority.Contains('@'))
        {
            issues.Add(new(field, "CREDENTIALS_NOT_ALLOWED",
                "Remove the user name and password. Credentials are never entered in an address."));
            return new(null, null, issues);
        }

        var hostPart = authority;
        string? portPart = null;
        if (authority.StartsWith('['))
        {
            var close = authority.IndexOf(']', StringComparison.Ordinal);
            if (close < 0)
            {
                issues.Add(new(field, "INVALID_HOST", "Enter a valid name or address."));
                return new(null, null, issues);
            }
            hostPart = authority[1..close];
            var after = authority[(close + 1)..];
            if (after.Length > 0 && after[0] == ':')
            {
                portPart = after[1..];
            }
            else if (after.Length > 0)
            {
                issues.Add(new(field, "INVALID_HOST", "Enter a valid name or address."));
            }
        }
        else if (authority.Count(character => character == ':') == 1)
        {
            var colon = authority.IndexOf(':');
            hostPart = authority[..colon];
            portPart = authority[(colon + 1)..];
        }

        int? port = null;
        if (portPart is not null)
        {
            if (!allowPort)
            {
                issues.Add(new(field, "PORT_NOT_ALLOWED", "The public name is always reached on HTTPS port 443."));
            }
            else if (int.TryParse(portPart, NumberStyles.None, CultureInfo.InvariantCulture, out var number)
                     && number is >= 1 and <= 65535)
            {
                port = number;
            }
            else
            {
                issues.Add(new(field, "INVALID_PORT", "Enter a port from 1 to 65535."));
            }
        }

        var host = hostPart.ToLowerInvariant().TrimEnd('.');
        if (host.Length == 0)
        {
            issues.Add(new(field, "REQUIRED", "Enter a name or address."));
            return new(null, port, issues);
        }
        if (host.Any(character => character > 127))
        {
            issues.Add(new(field, "INVALID_HOST", "Use the ASCII form of the name, such as the xn-- form."));
            return new(null, port, issues);
        }
        return new(host, port, issues);
    }

    public static bool IsAddress(string host) => IPAddress.TryParse(host, out _);
}
