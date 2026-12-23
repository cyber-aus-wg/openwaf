using System.Globalization;

namespace CyberAus.OpenWAF;

public sealed record ApprovedOrigin(string Address, int Port);

public sealed record ApprovedPolicy(string Id, string Version, SiteLimits Defaults, SiteLimits Maximums);

/// <summary>Server-side facts a draft is judged against. None of them come from the browser.</summary>
public sealed record SetupContext(
    string ActiveRevision,
    IReadOnlyList<ApprovedOrigin> ApprovedOrigins,
    IReadOnlyList<string> TrustReferences,
    IReadOnlyList<string> ApplicationProfiles,
    IReadOnlyList<ApprovedPolicy> Policies,
    DateTimeOffset Now);

public static class SetupProjection
{
    private const string NoRevision = "none";

    /// <summary>
    /// Builds the complete site candidate a draft asks for, or says why the server will not. It
    /// publishes nothing. Rate limits and exceptions are refused because the site contract cannot express
    /// them. The application profile is checked but has no member there, nor has the certificate mode.
    /// </summary>
    public static SetupReadResult<SiteConfiguration> ToSiteConfiguration(
        SetupDraft draft, SiteConfiguration? active, string revision, SetupContext context)
    {
        List<FieldIssue> issues = [.. SetupRules.CheckInputs(draft.Inputs)];
        if (issues.Count > 0)
        {
            return new(null, issues);
        }
        var (web, certificate, protection) = (draft.Inputs.Website, draft.Inputs.Certificate, draft.Inputs.Protection);
        if (!SetupRules.IsComplete(web) || !SetupRules.IsComplete(certificate) || !SetupRules.IsComplete(protection))
        {
            return new(null, [new("inputs", "INCOMPLETE")]);
        }

        void Require(bool holds, string field, string code)
        {
            if (!holds)
            {
                issues.Add(new(field, code));
            }
        }

        Require(draft.ExpectedActiveRevision == context.ActiveRevision
                && (active?.Revision ?? NoRevision) == context.ActiveRevision,
            "expectedActiveRevision", "STALE_REVISION");
        Require(SetupRules.IsIdentifier(revision) && revision != NoRevision && revision != context.ActiveRevision,
            "revision", "REVISION_MISMATCH");
        // The 001 host service applies the same exact match and refuses anything else.
        Require(context.ApprovedOrigins.Contains(new(web!.OriginAddress!, web.OriginPort!.Value)),
            "website.originAddress", "ORIGIN_NOT_APPROVED");
        Require(context.TrustReferences.Contains(web.TrustReference!), "website.trustReference", "UNAPPROVED_TRUST");
        Require(context.ApplicationProfiles.Contains(web.ApplicationProfile!),
            "website.applicationProfile", "UNSUPPORTED_PROFILE");

        var policy = context.Policies.SingleOrDefault(
            item => item.Id == protection!.PolicyId && item.Version == protection.PolicyVersion);
        Require(policy is not null, "protection.policyId", "UNAPPROVED_POLICY");
        SiteLimits? limits = null;
        if (policy is not null)
        {
            limits = new(protection!.BodyBytes ?? policy.Defaults.BodyBytes,
                protection.ConnectSeconds ?? policy.Defaults.ConnectSeconds,
                protection.ReadSeconds ?? policy.Defaults.ReadSeconds);
            Require(limits.BodyBytes <= policy.Maximums.BodyBytes, "protection.bodyBytes", "OUT_OF_POLICY");
            Require(limits.ConnectSeconds <= policy.Maximums.ConnectSeconds, "protection.connectSeconds", "OUT_OF_POLICY");
            Require(limits.ReadSeconds <= policy.Maximums.ReadSeconds, "protection.readSeconds", "OUT_OF_POLICY");
        }
        Require(protection!.RequestsPerSecond is null && protection.Burst is null,
            "protection.requestsPerSecond", "NOT_REPRESENTABLE");
        Require(protection.Exceptions.Count == 0, "protection.exceptions", "EXCEPTION_PENDING");
        Require(protection.Exceptions.All(item => item.ExpiresAt > context.Now),
            "protection.exceptions", "EXCEPTION_EXPIRED");

        var others = active?.Sites.Where(item => item.Id != draft.SiteId).ToList() ?? [];
        Require(others.All(item => SetupRules.NormaliseHost(item.Hostname) != web.PublicHostname),
            "website.publicHostname", "DUPLICATE_HOSTNAME");
        if (issues.Count > 0)
        {
            return new(null, issues);
        }

        var site = new SiteDefinition(draft.SiteId, web.PublicHostname!, certificate!.Reference!,
            new(web.OriginAddress!, web.OriginPort!.Value, web.ExpectedName!, web.TrustReference!, VerifyTls: true),
            web.TrustedProxies, limits!, policy!.Id);
        List<SiteDefinition> sites = [.. active?.Sites ?? []];
        var position = sites.FindIndex(item => item.Id == draft.SiteId);
        if (position < 0)
        {
            sites.Add(site);
        }
        else
        {
            sites[position] = site;
        }
        var candidate = new SiteConfiguration(SetupJson.SchemaVersion, revision, context.ActiveRevision, sites);
        issues.AddRange(SetupRules.CheckSite(candidate, new() { ActiveRevision = context.ActiveRevision }));
        return new(issues.Count == 0 ? candidate : null, issues);
    }

    /// <summary>
    /// What the draft would change in the live site, in the site contract's terms. Certificate mode and
    /// application profile have no member there. References are reported as changed, without values.
    /// </summary>
    public static IReadOnlyList<SetupChange> Compare(SetupDraft draft, SiteDefinition? active)
    {
        List<SetupChange> changes = [];
        void Add(string field, object? before, object? after, bool masked = false, bool unsetCounts = false)
        {
            var (old, proposed) = (Text(before), Text(after));
            if (old != proposed && (proposed is not null || (unsetCounts && old is not null)))
            {
                changes.Add(new(field, masked ? null : old, masked ? null : proposed, masked));
            }
        }

        static string? Text(object? value) => value is null ? null : Convert.ToString(value, CultureInfo.InvariantCulture);

        var (web, certificate, protection) = (draft.Inputs.Website, draft.Inputs.Certificate, draft.Inputs.Protection);
        Add("website.publicHostname", active?.Hostname, web?.PublicHostname);
        Add("website.originAddress", active?.Origin.Address, web?.OriginAddress);
        Add("website.originPort", active?.Origin.Port, web?.OriginPort);
        Add("website.expectedName", active?.Origin.ExpectedName, web?.ExpectedName);
        Add("website.trustReference", active?.Origin.TrustRef, web?.TrustReference, masked: true);
        if (web is not null)
        {
            var proxies = string.Join(",", active?.TrustedProxies ?? []);
            var proposed = string.Join(",", web.TrustedProxies);
            if (proxies != proposed)
            {
                changes.Add(new("website.trustedProxies", proxies, proposed, Masked: false));
            }
        }
        Add("certificate.reference", active?.CertificateRef, certificate?.Reference, masked: true);
        Add("protection.policyId", active?.PolicyRef, protection?.PolicyId);
        // Once a policy is chosen, an unset limit means its default will replace the live value.
        var chosen = protection?.PolicyId is not null;
        Add("protection.bodyBytes", active?.Limits.BodyBytes, protection?.BodyBytes, unsetCounts: chosen);
        Add("protection.connectSeconds", active?.Limits.ConnectSeconds, protection?.ConnectSeconds, unsetCounts: chosen);
        Add("protection.readSeconds", active?.Limits.ReadSeconds, protection?.ReadSeconds, unsetCounts: chosen);
        return changes;
    }
}
