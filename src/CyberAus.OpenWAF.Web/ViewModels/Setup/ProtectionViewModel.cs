using System.Globalization;
using CyberAus.OpenWAF;

namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

/// <summary>A signed policy as the activation status publishes it. Null limits mean none is signed yet.</summary>
public sealed record ProtectionPolicy(string Id, string Version, SiteLimits? Defaults, SiteLimits? Maximums);

public sealed record ProtectionContext(IReadOnlyList<ProtectionPolicy> Policies, DateTimeOffset Now);

/// <summary>The chosen profile (an approved policy identifier) and any overrides. Null overrides mean the default.</summary>
public sealed record ProtectionInput(string Profile, ProtectionSettings Settings);

/// <summary>
/// WIZ-07 (FR-006-07). Standard blocking is the default. Only signed policies with signed limits are offered,
/// and only the three limits the site contract carries can be adjusted. Rates, bursts and exceptions are
/// refused rather than offered (R3), so the card shows no controls for them.
/// </summary>
public sealed class ProtectionViewModel
{
    public const string DefaultProfile = "standard";

    private static readonly string[] Adjustable = ["bodyBytes", "connectSeconds", "readSeconds"];

    private readonly ProtectionContext context;
    private ProtectionPolicy? policy;

    public ProtectionViewModel(ProtectionContext context, ProtectionInput input)
    {
        this.context = context;
        Input = input;
        Recompute();
    }

    public ProtectionContext Context => context;

    public ProtectionInput Input { get; private set; }

    public string? SelectedProfile => Input.Profile;

    /// <summary>The profile's policy identity and the overrides the operator chose.</summary>
    public ProtectionSettings Settings { get; private set; } = new();

    public IReadOnlyList<string> OfferedProfiles { get; private set; } = [];

    public IReadOnlyList<string> AdjustableSettings => Adjustable;

    public bool CanOfferRateOrExceptions => false;

    public IReadOnlyList<CardIssue> Errors { get; private set; } = [];

    public IReadOnlyList<CardAction> Actions { get; private set; } = [];

    public int? EffectiveBodyBytes => Effective(Settings.BodyBytes, policy?.Defaults?.BodyBytes);

    public int? EffectiveConnectSeconds => Effective(Settings.ConnectSeconds, policy?.Defaults?.ConnectSeconds);

    public int? EffectiveReadSeconds => Effective(Settings.ReadSeconds, policy?.Defaults?.ReadSeconds);

    public void SelectProfile(string profile)
    {
        Input = new(profile, new());
        Recompute();
    }

    public void SetBodyBytes(int? value)
    {
        Input = Input with { Settings = Input.Settings with { BodyBytes = value } };
        Recompute();
    }

    public void SetConnectSeconds(int? value)
    {
        Input = Input with { Settings = Input.Settings with { ConnectSeconds = value } };
        Recompute();
    }

    public void SetReadSeconds(int? value)
    {
        Input = Input with { Settings = Input.Settings with { ReadSeconds = value } };
        Recompute();
    }

    public void RestoreDefaults()
    {
        Input = Input with
        {
            Settings = Input.Settings with
            {
                BodyBytes = null, ConnectSeconds = null, ReadSeconds = null,
                RequestsPerSecond = null, Burst = null, Exceptions = [],
            },
        };
        Recompute();
    }

    /// <summary>Clears exception requests only. Overrides and the signed policy identity are kept.</summary>
    public void RemoveExceptions()
    {
        Input = Input with { Settings = Input.Settings with { Exceptions = [] } };
        Recompute();
    }

    public bool IsEnabled(string id) => Actions.Any(action => action.Id == id && action.Enabled);

    private static int? Effective(int? overridden, int? fallback) => overridden ?? fallback;

    private void Recompute()
    {
        List<CardIssue> issues = [];
        var settings = Input.Settings;
        policy = context.Policies.FirstOrDefault(candidate => candidate.Id == Input.Profile);
        var signed = policy is { Defaults: not null, Maximums: not null };

        OfferedProfiles = [.. context.Policies.Where(candidate => candidate.Defaults is not null
            && candidate.Maximums is not null).Select(candidate => candidate.Id)];

        if (policy is null)
        {
            issues.Add(new("protection.profile", "PROFILE_NOT_OFFERED",
                "This protection profile is not available. Choose one of the approved profiles."));
        }
        else if (!signed)
        {
            issues.Add(new("protection.profile", "LIMITS_NOT_SIGNED",
                "No limits are signed for this profile yet, so it cannot be offered."));
        }

        if (signed)
        {
            Bound("protection.bodyBytes", settings.BodyBytes, policy!.Maximums!.BodyBytes, "bytes", issues);
            Bound("protection.connectSeconds", settings.ConnectSeconds, policy.Maximums.ConnectSeconds, "seconds", issues);
            Bound("protection.readSeconds", settings.ReadSeconds, policy.Maximums.ReadSeconds, "seconds", issues);
        }

        if (settings.RequestsPerSecond is not null || settings.Burst is not null)
        {
            issues.Add(new("protection.requestsPerSecond", "NOT_OFFERED",
                "Request rates are not offered in this release. Remove them to continue."));
        }
        if (settings.Exceptions.Count > 0)
        {
            issues.Add(new("protection.exceptions", "EXCEPTION_NOT_OFFERED",
                "Exceptions are not offered in this release. Remove them to continue."));
            foreach (var exception in settings.Exceptions.Where(item => item.ExpiresAt <= context.Now))
            {
                issues.Add(new("protection.exceptions", "EXCEPTION_EXPIRED",
                    "This exception expired on "
                    + exception.ExpiresAt.UtcDateTime.ToString("yyyy-MM-dd", CultureInfo.InvariantCulture)
                    + " and has no effect."));
            }
        }

        Settings = policy is null ? settings : settings with
        {
            PolicyId = policy.Id,
            PolicyVersion = policy.Version,
        };
        Errors = issues;

        List<CardAction> actions = [new("restoreDefaults", "Restore profile defaults", policy is not null)];
        if (settings.Exceptions.Count > 0)
        {
            actions.Add(new("removeExceptions", "Remove exceptions", true));
        }
        actions.Add(new("continue", "Continue →", issues.Count == 0 && signed));
        Actions = actions;
    }

    private static void Bound(string field, int? value, int maximum, string unit, List<CardIssue> issues)
    {
        if (value is { } number && (number < 1 || number > maximum))
        {
            issues.Add(new(field, "OUT_OF_POLICY",
                $"Enter a value from 1 to {maximum.ToString(CultureInfo.InvariantCulture)} {unit}, the approved maximum."));
        }
    }
}
