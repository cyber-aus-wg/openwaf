#nullable enable
using System.Text.RegularExpressions;

namespace CyberAus.OpenWAF;

/// <summary>Portable validation of rule-update records. Pure: no network, disk or clock.</summary>
/// <remarks>
/// Each method returns sorted, distinct reason codes; an empty list means accepted. Only the
/// official OWASP CRS source is approved for production. A source of kind <c>fixture-local</c> is
/// accepted only with <c>testScope</c>, for tests.
/// </remarks>
public static class RuleUpdateValidator
{
    public const string SupportedSchema = "1.0.0";
    public const string ApprovedLine = "4.25";
    public const string ApprovedRepository = "coreruleset/coreruleset";
    public const int MaximumPolicyCheckMinutes = 15;
    public const int MaximumCatalogueRefreshHours = 6;

    private static readonly Regex Fingerprint = new("^[0-9a-f]{40}$", RegexOptions.CultureInvariant);
    private static readonly Regex Version = new(@"^\d+\.\d+\.\d+(-rc\d+)?$", RegexOptions.CultureInvariant);
    private static readonly Regex TagForm = new(@"^v\d", RegexOptions.CultureInvariant);

    public static IReadOnlyList<string> ValidateProvider(RuleProviderRecord provider, bool testScope = false)
    {
        var reasons = new List<string>();
        if (provider.SchemaVersion is null || string.IsNullOrWhiteSpace(provider.Provider))
        {
            return Schema();
        }
        if (provider.SchemaVersion != SupportedSchema)
        {
            return Unsupported();
        }
        if (provider.Collection is null || provider.Collection.Length == 0)
        {
            reasons.Add("SCHEMA");
        }
        if (provider.Source is null || !SourceApproved(provider.Source, testScope))
        {
            reasons.Add("UNAPPROVED_SOURCE");
        }
        if (provider.Trust is null || string.IsNullOrWhiteSpace(provider.Trust.Keyring)
            || provider.Trust.Fingerprint is null || !Fingerprint.IsMatch(provider.Trust.Fingerprint))
        {
            reasons.Add("MISSING_TRUST_REFERENCE");
        }
        return Sorted(reasons);
    }

    /// <summary>Checks the set together. A collection claimed by two providers is refused.</summary>
    public static IReadOnlyList<string> ValidateRegistry(RuleRegistry registry)
    {
        if (registry.SchemaVersion != SupportedSchema)
        {
            return Unsupported();
        }
        var collections = registry.Providers.Select(p => p.Collection).ToList();
        return collections.Distinct(StringComparer.Ordinal).Count() == collections.Count
            ? Array.Empty<string>()
            : new[] { "COLLECTION_CLAIMED" };
    }

    public static IReadOnlyList<string> ValidateSettings(RuleSettingsRecord settings,
        IReadOnlyList<RuleProviderRecord> providers)
    {
        if (settings.SchemaVersion is null)
        {
            return Schema();
        }
        if (settings.SchemaVersion != SupportedSchema)
        {
            return Unsupported();
        }
        var reasons = new List<string>();
        if (!providers.Any(p => p.Provider == settings.Provider))
        {
            reasons.Add("UNKNOWN_PROVIDER");
        }
        if (settings.Channel is not ("Stable" or "Current"))
        {
            reasons.Add("UNKNOWN_CHANNEL");
        }
        if (settings.Activation is not ("automatic" or "manual"))
        {
            reasons.Add("UNKNOWN_ACTIVATION");
        }
        if (settings.Connection is not ("online" or "disconnected"))
        {
            reasons.Add("UNKNOWN_CONNECTION");
        }
        if (settings.ApprovedLine != ApprovedLine)
        {
            reasons.Add("UNAPPROVED_LINE");
        }
        if (settings.Channel == "Current" && !settings.CompatibilityApproved)
        {
            reasons.Add("CURRENT_NOT_APPROVED");
        }
        if (settings.Channel == "Current" && settings.Activation == "automatic")
        {
            reasons.Add("AUTOMATIC_NOT_STABLE");
        }
        if (settings.Schedule is null
            || settings.Schedule.PolicyCheckMinutes <= 0
            || settings.Schedule.PolicyCheckMinutes > MaximumPolicyCheckMinutes
            || settings.Schedule.CatalogueRefreshHours <= 0
            || settings.Schedule.CatalogueRefreshHours > MaximumCatalogueRefreshHours)
        {
            reasons.Add("SCHEDULE_TOO_SLOW");
        }
        return Sorted(reasons);
    }

    /// <summary>Reject ambiguity in a version request. Nothing is fetched or written here.</summary>
    public static IReadOnlyList<string> ValidateRequest(RuleVersionRequest request,
        IReadOnlyList<RuleProviderRecord> providers)
    {
        if (request.SchemaVersion is null)
        {
            return Schema();
        }
        if (request.SchemaVersion != SupportedSchema)
        {
            return Unsupported();
        }
        var reasons = new List<string>();
        if (request.Version is null)
        {
            reasons.Add("SCHEMA");
        }
        else if (TagForm.IsMatch(request.Version))
        {
            reasons.Add("AMBIGUOUS_TAG");
        }
        else if (!Version.IsMatch(request.Version))
        {
            reasons.Add("UNKNOWN_VERSION");
        }
        if (!providers.Any(p => p.Provider == request.Provider))
        {
            reasons.Add("UNKNOWN_PROVIDER");
        }
        return Sorted(reasons);
    }

    private static bool SourceApproved(RuleSource source, bool testScope) =>
        (source.Kind == "github-releases" && source.Repository == ApprovedRepository)
        || (testScope && source.Kind == "fixture-local");

    private static IReadOnlyList<string> Schema() => new[] { "SCHEMA" };

    private static IReadOnlyList<string> Unsupported() => new[] { "UNSUPPORTED_VERSION" };

    private static IReadOnlyList<string> Sorted(IEnumerable<string> reasons) =>
        reasons.Distinct(StringComparer.Ordinal).OrderBy(r => r, StringComparer.Ordinal).ToArray();
}
