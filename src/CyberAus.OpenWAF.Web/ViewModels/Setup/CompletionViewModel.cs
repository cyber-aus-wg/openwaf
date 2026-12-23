using CyberAus.OpenWAF;

namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

/// <summary>What the gateway is observed to do. Verified traffic needs evidence that did not come from the gateway.</summary>
public enum TrafficState { AwaitingTraffic, Verified, AttentionRequired }

public sealed record CompletionContext(
    string WebsiteName, string? ActiveRevision, TrafficState Traffic, bool IndependentEvidence,
    IReadOnlyList<string> ManagementLinks, string DraftId, int DraftVersion);

/// <summary>
/// The outcome after activation. It is outside the seven numbered steps. "Configuration applied" needs a
/// confirmed live revision; "Protection verified" needs independent evidence of traffic.
/// </summary>
public sealed class CompletionViewModel
{
    private readonly CompletionContext context;

    public CompletionViewModel(CompletionContext context)
    {
        this.context = context;
        var confirmed = context.ActiveRevision is not null;
        Heading = confirmed ? "Configuration applied" : "Configuration not confirmed";
        TrafficText = context.Traffic switch
        {
            TrafficState.Verified when context.IndependentEvidence => "Verified traffic",
            TrafficState.AttentionRequired => "Attention required",
            TrafficState.Verified => "Awaiting independent evidence",
            _ => "Awaiting traffic",
        };
        ProtectionVerified = confirmed && context.Traffic == TrafficState.Verified && context.IndependentEvidence;
        Links = [.. context.ManagementLinks.Where(link => link.StartsWith('/') && PortalDocument.IsSafeDestination(link))];
        Errors = confirmed ? [] : [new("revision", "NOT_CONFIRMED",
            "The live revision is not confirmed yet. Check the status before you tell anyone the site is protected.")];
    }

    public CompletionContext Context => context;

    public string Heading { get; }

    public string TrafficText { get; }

    public bool ProtectionVerified { get; }

    /// <summary>Local management paths only. Anything that leaves the appliance is dropped.</summary>
    public IReadOnlyList<string> Links { get; }

    public IReadOnlyList<CardIssue> Errors { get; }

    /// <summary>The summary without secrets, in the form the summary schema accepts.</summary>
    public string RedactedExport()
    {
        List<string> outstanding = [];
        if (!ProtectionVerified)
        {
            outstanding.Add("Verify traffic from an approved client");
        }
        return SetupJson.Write(new SetupSummary(
            SetupJson.SchemaVersion, context.DraftId, context.DraftVersion, [], Links, [], outstanding));
    }
}
