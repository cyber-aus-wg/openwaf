using System.Globalization;
using System.Net;
using System.Net.Sockets;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

namespace CyberAus.OpenWAF;

/// <summary>Rules a document must satisfy wherever it is read: browser, server or importer.</summary>
public static partial class SetupRules
{
    private const int ListLimit = 32;

    public static SetupReadResult<SetupDraft> ReadDraft(string json) => Read<SetupDraft>(json);

    public static SetupReadResult<T> Read<T>(string json) where T : class =>
        SetupJson.Read<T>(json, value => value switch
        {
            SetupDraft draft => CheckDraft(draft),
            ValidationResult result => CheckValidation(result),
            ActivationOperation operation => CheckOperation(operation),
            SetupSummary summary => CheckSummary(summary),
            SiteConfiguration site => CheckSite(site, new()),
            _ => throw new NotSupportedException(typeof(T).Name),
        });

    /// <summary>The identity of what a draft would publish.</summary>
    public static string ComputeContentDigest(string siteId, string expectedActiveRevision, SetupInputs inputs) =>
        "sha256:" + Convert.ToHexStringLower(SHA256.HashData(Encoding.UTF8.GetBytes(
            SetupJson.WriteCanonical(new { siteId, expectedActiveRevision, inputs }))));

    /// <summary>The furthest step the saved values support, with no gap before it.</summary>
    public static SetupStep FindLastStep(SetupInputs inputs) =>
        !IsComplete(inputs.Website) ? SetupStep.Secure
        : !IsComplete(inputs.Certificate) ? SetupStep.Website
        : !IsComplete(inputs.Protection) ? SetupStep.Certificates
        : SetupStep.Protection;

    public static bool IsComplete(WebsiteSettings? website) =>
        website is
        {
            PublicHostname: not null, OriginAddress: not null, OriginPort: not null, ExpectedName: not null,
            TrustReference: not null, ApplicationProfile: not null,
        };

    public static bool IsComplete(CertificateSettings? certificate) =>
        certificate is { Mode: not null, Reference: not null }
        && (certificate.Mode != CertificateMode.Acme || certificate.Challenge is not null)
        && (certificate.Mode != CertificateMode.Private || certificate.PrivateIssuer is not null);

    public static bool IsComplete(ProtectionSettings? protection) =>
        protection is { PolicyId: not null, PolicyVersion: not null };

    public static bool IsIdentifier(string value) => Identifier().IsMatch(value);

    /// <summary>
    /// Refuses settings the first release does not offer. The gateway takes rates and exceptions from the
    /// signed policy, so there is nothing that would apply them per site.
    /// </summary>
    public static IEnumerable<FieldIssue> CheckOffered(SetupInputs inputs)
    {
        if (inputs.Protection is { RequestsPerSecond: not null } or { Burst: not null })
        {
            yield return new("protection.requestsPerSecond", "NOT_OFFERED");
        }
        if (inputs.Protection is { Exceptions.Count: > 0 })
        {
            yield return new("protection.exceptions", "NOT_OFFERED");
        }
    }

    /// <summary>Format rules for whatever values are present. Approval is judged in projection.</summary>
    public static IEnumerable<FieldIssue> CheckInputs(SetupInputs inputs)
    {
        List<FieldIssue> issues = [];
        void Require(bool holds, string field, string code)
        {
            if (!holds)
            {
                issues.Add(new(field, code));
            }
        }

        if (inputs.Website is { } web)
        {
            Require(web.PublicHostname is null || IsPublicName(web.PublicHostname), "website.publicHostname", "INVALID_HOST");
            Require(web.OriginAddress is null || IsHost(web.OriginAddress), "website.originAddress", "INVALID_HOST");
            Require(web.OriginPort is null or (>= 1 and <= 65535), "website.originPort", "INVALID_PORT");
            Require(web.ExpectedName is null || IsHost(web.ExpectedName), "website.expectedName", "INVALID_HOST");
            Require(web.TrustReference is null or "system" || SecretReference().IsMatch(web.TrustReference),
                "website.trustReference", "INVALID_REFERENCE");
            Require(web.ApplicationProfile is null || IsIdentifier(web.ApplicationProfile),
                "website.applicationProfile", "SCHEMA");
            Require(web.TrustedProxies.Count <= ListLimit && web.TrustedProxies.All(IsProxy),
                "website.trustedProxies", "INVALID_HOST");
        }
        if (inputs.Certificate is { } certificate)
        {
            Require(certificate.Reference is null || SecretReference().IsMatch(certificate.Reference),
                "certificate.reference", "INVALID_REFERENCE");
            // D3: certificate import and DNS-01 only; port 80 stays closed.
            Require(certificate.Challenge is null
                    || (certificate.Challenge == "dns-01" && certificate.Mode == CertificateMode.Acme),
                "certificate.challenge", "UNSUPPORTED_CHALLENGE");
            Require(certificate.PrivateIssuer is null || certificate.Mode == CertificateMode.Private,
                "certificate.privateIssuer", "SCHEMA");
        }
        if (inputs.Protection is { } protection)
        {
            Require(protection.PolicyId is null || IsIdentifier(protection.PolicyId), "protection.policyId", "SCHEMA");
            Require(protection.PolicyVersion is null || IsIdentifier(protection.PolicyVersion),
                "protection.policyVersion", "SCHEMA");
            foreach (var (name, number) in new[]
                     {
                         ("bodyBytes", protection.BodyBytes), ("connectSeconds", protection.ConnectSeconds),
                         ("readSeconds", protection.ReadSeconds), ("requestsPerSecond", protection.RequestsPerSecond),
                         ("burst", protection.Burst),
                     })
            {
                Require(number is null or >= 1, "protection." + name, "OUT_OF_POLICY");
            }
            Require(protection.Exceptions.Count <= ListLimit && protection.Exceptions.All(exception =>
                    IsIdentifier(exception.Owner) && exception.Reason.Length > 0
                    && exception.Route.StartsWith('/') && exception.RuleId >= 1),
                "protection.exceptions", "SCHEMA");
        }
        return issues;
    }

    /// <summary>The same rules and codes as tools/contracts.py applies to the site contract.</summary>
    internal static IEnumerable<FieldIssue> CheckSite(SiteConfiguration site, SiteObservation observed)
    {
        static bool IsText(string value) => value.Length is > 0 and <= 512;

        var shaped = IsIdentifier(site.Revision) && IsIdentifier(site.ExpectedActiveRevision) && site.Sites.Count > 0
            && site.Sites.All(item => IsIdentifier(item.Id) && IsText(item.Hostname)
                && SecretReference().IsMatch(item.CertificateRef) && IsIdentifier(item.PolicyRef)
                && IsText(item.Origin.Address) && item.Origin.Port is >= 1 and <= 65535
                && IsText(item.Origin.ExpectedName) && IsText(item.Origin.TrustRef) && item.Origin.VerifyTls
                && item.TrustedProxies.All(IsText)
                && item.Limits is { BodyBytes: >= 1, ConnectSeconds: >= 1, ReadSeconds: >= 1 });
        if (!shaped)
        {
            yield return new("sites", "SCHEMA");
            yield break;
        }
        if (site.Sites.Select(item => item.Id).Distinct(StringComparer.Ordinal).Count() != site.Sites.Count)
        {
            yield return new("sites.id", "DUPLICATE_ID");
        }
        if (site.Sites.Select(item => NormaliseHost(item.Hostname)).Distinct(StringComparer.Ordinal).Count()
            != site.Sites.Count)
        {
            yield return new("sites.hostname", "DUPLICATE_HOSTNAME");
        }
        if (observed.ActiveRevision is { } active && site.ExpectedActiveRevision != active)
        {
            yield return new("expectedActiveRevision", "STALE_REVISION");
        }
        if (observed.OriginNames is { } names && site.Sites.Any(item =>
                names.TryGetValue(item.Id, out var allowed) && !allowed.Contains(item.Origin.ExpectedName)))
        {
            yield return new("sites.origin.expectedName", "ORIGIN_TRUST_MISMATCH");
        }
    }

    internal static string NormaliseHost(string host) => host.ToLowerInvariant().TrimEnd('.');

    private static IEnumerable<FieldIssue> CheckDraft(SetupDraft draft)
    {
        var shaped = DraftIdentifier().IsMatch(draft.DraftId) && IsIdentifier(draft.InstallationId)
            && IsIdentifier(draft.SiteId) && IsIdentifier(draft.OwnerScope)
            && IsIdentifier(draft.ExpectedActiveRevision) && draft.DraftVersion >= 1;
        if (!shaped)
        {
            return [new("$", "SCHEMA")];
        }
        List<FieldIssue> issues = [.. CheckInputs(draft.Inputs)];
        if (draft.ContentDigest != ComputeContentDigest(draft.SiteId, draft.ExpectedActiveRevision, draft.Inputs))
        {
            issues.Add(new("contentDigest", "DIGEST_MISMATCH"));
        }
        if (draft.LastValidStep != FindLastStep(draft.Inputs))
        {
            issues.Add(new("lastValidStep", "STEP_MISMATCH"));
        }
        return issues;
    }

    private static IEnumerable<FieldIssue> CheckValidation(ValidationResult result)
    {
        if (!(DraftIdentifier().IsMatch(result.DraftId) && result.DraftVersion >= 1
              && Digest().IsMatch(result.CandidateDigest) && IsIdentifier(result.BaseRevision)
              && IsIdentifier(result.PolicyVersion) && IsIdentifier(result.TrustVersion)
              && result.ExpiresAt > result.CheckedAt && result.Checks.Count > 0
              && result.Checks.All(check => IsIdentifier(check.Id))))
        {
            return [new("$", "SCHEMA")];
        }
        return result.Checks.Select(check => check.Id).Distinct(StringComparer.Ordinal).Count() == result.Checks.Count
            ? []
            : [new("checks", "DUPLICATE_ID")];
    }

    private static IEnumerable<FieldIssue> CheckOperation(ActivationOperation operation)
    {
        if (!(OperationIdentifier().IsMatch(operation.OperationId) && DraftIdentifier().IsMatch(operation.DraftId)
              && Digest().IsMatch(operation.RequestDigest) && IsIdentifier(operation.CallerScope)
              && IsIdentifier(operation.PreviousRevision) && IsIdentifier(operation.CandidateRevision)
              && (operation.ObservedRevision is null || IsIdentifier(operation.ObservedRevision))
              && (operation.ErrorCode is null || ReasonCode().IsMatch(operation.ErrorCode))))
        {
            return [new("$", "SCHEMA")];
        }
        var live = operation.Phase is ActivationPhase.Applied or ActivationPhase.Verified;
        var failed = operation.Phase
            is ActivationPhase.Refused or ActivationPhase.Isolated or ActivationPhase.Indeterminate;
        return (live && operation.ObservedRevision != operation.CandidateRevision) || (failed && operation.ErrorCode is null)
            ? [new("phase", "CONTRADICTORY_RESULT")]
            : [];
    }

    private static IEnumerable<FieldIssue> CheckSummary(SetupSummary summary)
    {
        if (!DraftIdentifier().IsMatch(summary.DraftId) || summary.DraftVersion < 1)
        {
            yield return new("$", "SCHEMA");
        }
        if (summary.Changes.Any(change => change.Masked && (change.Before is not null || change.After is not null)))
        {
            yield return new("changes", "SECRET_BEARING");
        }
        if (!summary.ManagementLinks.All(PortalDocument.IsSafeDestination))
        {
            yield return new("managementLinks", "UNSAFE_LINK");
        }
    }

    // Stored names are canonical so that browser and server never need to agree on a normalisation.
    private static bool IsName(string value)
    {
        if (value.Length is 0 or > 253)
        {
            return false;
        }
        var labels = value.Split('.');
        if (!labels.All(label => Label().IsMatch(label)) || labels[^1].All(char.IsAsciiDigit))
        {
            return false;
        }
        try
        {
            var idn = new IdnMapping();
            return labels.All(label => !label.StartsWith("xn--", StringComparison.Ordinal) || idn.GetUnicode(label).Length > 0);
        }
        catch (ArgumentException)
        {
            return false;
        }
    }

    private static bool IsPublicName(string value) => IsName(value) && value.Contains('.');

    private static bool IsAddress(string value) =>
        IPAddress.TryParse(value, out var address) && address.ToString() == value
        && (address.AddressFamily == AddressFamily.InterNetwork || !value.Contains('%'));

    private static bool IsHost(string value) => IsAddress(value) || IsName(value);

    private static bool IsProxy(string value)
    {
        var parts = value.Split('/');
        return parts.Length switch
        {
            1 => IsAddress(value),
            2 => IsAddress(parts[0]) && IPNetwork.TryParse(value, out var network) && network.PrefixLength > 0,
            _ => false,
        };
    }

    [GeneratedRegex(@"^[a-z0-9][a-z0-9._-]{0,63}\z")]
    private static partial Regex Identifier();

    [GeneratedRegex(@"^draft-[0-9a-f]{32}\z")]
    internal static partial Regex DraftIdentifier();

    // The pattern 001 accepts in an activation request.
    [GeneratedRegex(@"^[a-z0-9][a-z0-9-]{7,63}\z")]
    private static partial Regex OperationIdentifier();

    [GeneratedRegex(@"^sha256:[0-9a-f]{64}\z")]
    private static partial Regex Digest();

    [GeneratedRegex(@"^secret:[a-z0-9._/-]+\z")]
    private static partial Regex SecretReference();

    [GeneratedRegex(@"^[A-Z][A-Z_]{1,47}\z")]
    private static partial Regex ReasonCode();

    [GeneratedRegex(@"^[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?\z")]
    private static partial Regex Label();
}
