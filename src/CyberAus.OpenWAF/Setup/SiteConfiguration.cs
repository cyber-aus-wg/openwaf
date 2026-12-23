using System.Text.Json.Serialization;

namespace CyberAus.OpenWAF;

public sealed record SiteOrigin(
    [property: JsonRequired] string Address,
    [property: JsonRequired] int Port,
    [property: JsonRequired] string ExpectedName,
    [property: JsonRequired] string TrustRef,
    [property: JsonRequired] bool VerifyTls);

public sealed record SiteLimits(
    [property: JsonRequired] int BodyBytes,
    [property: JsonRequired] int ConnectSeconds,
    [property: JsonRequired] int ReadSeconds);

public sealed record SiteDefinition(
    [property: JsonRequired] string Id,
    [property: JsonRequired] string Hostname,
    [property: JsonRequired] string CertificateRef,
    [property: JsonRequired] SiteOrigin Origin,
    [property: JsonRequired] IReadOnlyList<string> TrustedProxies,
    [property: JsonRequired] SiteLimits Limits,
    [property: JsonRequired] string PolicyRef);

/// <summary>What the caller observed independently of the document. An absent member skips its rule.</summary>
public sealed record SiteObservation
{
    public string? ActiveRevision { get; init; }
    public IReadOnlyDictionary<string, IReadOnlyList<string>>? OriginNames { get; init; }
}

/// <summary>Contract urn:cyberaus:openwaf:site:1.0.0, owned by 002.</summary>
public sealed record SiteConfiguration(
    [property: JsonRequired] string SchemaVersion,
    [property: JsonRequired] string Revision,
    [property: JsonRequired] string ExpectedActiveRevision,
    [property: JsonRequired] IReadOnlyList<SiteDefinition> Sites)
{
    public static SetupReadResult<SiteConfiguration> Read(string json, SiteObservation? observed = null) =>
        SetupJson.Read<SiteConfiguration>(json, value => SetupRules.CheckSite(value, observed ?? new()));
}
