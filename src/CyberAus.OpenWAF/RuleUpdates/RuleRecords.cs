#nullable enable
namespace CyberAus.OpenWAF;

/// <summary>Where a rule provider publishes its releases. Feature 008, schema 1.0.0.</summary>
public sealed record RuleSource(string Kind, string Repository);

/// <summary>A keyring and the full signer fingerprint, provisioned independently of the feed.</summary>
public sealed record RuleTrustReference(string Keyring, string Fingerprint);

/// <summary>One rule provider. A provider can replace only its own collection.</summary>
public sealed record RuleProviderRecord(
    string SchemaVersion,
    string Provider,
    string Collection,
    RuleSource? Source,
    RuleTrustReference? Trust);

/// <summary>Several providers, checked together so that no two claim one collection.</summary>
public sealed record RuleRegistry(string SchemaVersion, IReadOnlyList<RuleProviderRecord> Providers);

/// <summary>Cadence of the policy availability check and the full catalogue refresh.</summary>
public sealed record RuleSchedule(int PolicyCheckMinutes, int CatalogueRefreshHours);

/// <summary>Channel, activation, connection and compatibility decisions for one provider.</summary>
public sealed record RuleSettingsRecord(
    string SchemaVersion,
    string Provider,
    string Channel,
    string Activation,
    string Connection,
    string ApprovedLine,
    bool CompatibilityApproved,
    string Engine,
    RuleSchedule Schedule,
    bool NotifyFailures,
    int RetainRevisions);

/// <summary>A version someone asked for. It is validated before any network or disk effect.</summary>
public sealed record RuleVersionRequest(string SchemaVersion, string Provider, string Version);
