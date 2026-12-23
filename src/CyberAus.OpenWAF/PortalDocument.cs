using System.Text.Json;
using System.Text.Json.Serialization;
using System.Text.RegularExpressions;

namespace CyberAus.OpenWAF;

/// <summary>The three local guides every managed component has.</summary>
public sealed record PortalGuides(
    [property: JsonRequired] string Developer,
    [property: JsonRequired] string Operations,
    [property: JsonRequired] string HowTo);

/// <summary>One card. A visible destination conveys no authority.</summary>
public sealed record PortalEntry(
    [property: JsonRequired] string ComponentId,
    [property: JsonRequired] string Name,
    [property: JsonRequired] string Version,
    [property: JsonRequired] string Purpose,
    [property: JsonRequired] string Management,
    [property: JsonRequired] string Destination,
    [property: JsonRequired] PortalGuides Guides,
    [property: JsonRequired] string Upstream)
{
    public bool IsHeadless => Management == "headless";
}

/// <summary>Publication state, written beside the portal document.</summary>
public sealed record PortalStatus(string Release, string GeneratedAt, bool Stale);

/// <summary>A parsed document, or the stable reason codes for refusing it.</summary>
public sealed record PortalReadResult(PortalDocument? Document, IReadOnlyList<string> Reasons);

/// <summary>Contract urn:cyberaus:openwaf:portal-entry:1.0.0.</summary>
public sealed partial record PortalDocument(
    [property: JsonRequired] string SchemaVersion,
    [property: JsonRequired] string Release,
    [property: JsonRequired] IReadOnlyList<PortalEntry> Entries)
{
    private const string Version = "1.0.0";

    private static readonly JsonSerializerOptions Options = new(JsonSerializerDefaults.Web)
    {
        PropertyNameCaseInsensitive = false,
        UnmappedMemberHandling = JsonUnmappedMemberHandling.Disallow,
    };

    public static PortalReadResult Read(string json)
    {
        PortalDocument? document;
        try
        {
            using var parsed = JsonDocument.Parse(json);
            if (parsed.RootElement.ValueKind == JsonValueKind.Object
                && parsed.RootElement.TryGetProperty("schemaVersion", out var version)
                && (version.ValueKind != JsonValueKind.String || version.GetString() != Version))
            {
                return Refused("UNSUPPORTED_VERSION");
            }
            document = parsed.RootElement.Deserialize<PortalDocument>(Options);
        }
        catch (JsonException)
        {
            return Refused("SCHEMA");
        }

        if (document is null || !document.HasValidShape())
        {
            return Refused("SCHEMA");
        }

        var reasons = new SortedSet<string>(StringComparer.Ordinal);
        if (document.Entries.Select(entry => entry.ComponentId).Distinct().Count() != document.Entries.Count)
        {
            reasons.Add("DUPLICATE_ID");
        }
        foreach (var entry in document.Entries)
        {
            Classify(entry.Destination, localAllowed: true, reasons);
            Classify(entry.Upstream, localAllowed: false, reasons);
        }
        return reasons.Count == 0 ? new(document, []) : new(null, [.. reasons]);
    }

    /// <summary>A local path, or HTTPS without credentials or secret-like query keys.</summary>
    public static bool IsSafeDestination(string link)
    {
        var reasons = new SortedSet<string>();
        Classify(link, localAllowed: true, reasons);
        return reasons.Count == 0;
    }

    private static PortalReadResult Refused(string reason) => new(null, [reason]);

    private static void Classify(string link, bool localAllowed, ISet<string> reasons)
    {
        if (LocalPath().IsMatch(link))
        {
            if (!localAllowed)
            {
                reasons.Add("UNSAFE_LINK");
            }
            return;
        }
        if (!Uri.TryCreate(link, UriKind.Absolute, out var uri))
        {
            reasons.Add("UNSAFE_LINK");
        }
        else if (uri.UserInfo.Length > 0 || SecretKey().IsMatch(uri.Query))
        {
            reasons.Add("SECRET_BEARING");
        }
        else if (!link.StartsWith("https://", StringComparison.Ordinal) || uri.Host.Length == 0)
        {
            reasons.Add("UNSAFE_LINK");
        }
    }

    private bool HasValidShape() =>
        Release is not null && Identifier().IsMatch(Release)
        && Entries is { Count: > 0 }
        && Entries.All(entry => entry is not null
            && entry.ComponentId is not null && Identifier().IsMatch(entry.ComponentId)
            && IsText(entry.Name) && IsText(entry.Version) && IsText(entry.Purpose)
            && entry.Management is "native-ui" or "headless"
            && IsText(entry.Destination) && IsText(entry.Upstream)
            && entry.Guides is not null
            && IsGuide(entry.Guides.Developer) && IsGuide(entry.Guides.Operations) && IsGuide(entry.Guides.HowTo));

    private static bool IsText(string? value) => value is { Length: > 0 and <= 512 };

    private static bool IsGuide(string? value) => value is not null && GuidePath().IsMatch(value);

    [GeneratedRegex(@"^[a-z0-9][a-z0-9._-]{0,63}\z")]
    private static partial Regex Identifier();

    [GeneratedRegex(@"^/docs/[a-z0-9/_-]*\z")]
    private static partial Regex GuidePath();

    [GeneratedRegex(@"^/(?!/)[A-Za-z0-9._~/-]*\z")]
    private static partial Regex LocalPath();

    // Matches a query key, not a value.
    [GeneratedRegex(@"[?&][^=&]*(token|secret|password|key)[^=&]*(=|&|\z)", RegexOptions.IgnoreCase)]
    private static partial Regex SecretKey();
}
