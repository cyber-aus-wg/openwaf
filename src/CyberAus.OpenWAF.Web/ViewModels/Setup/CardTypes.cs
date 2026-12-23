namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

/// <summary>A refusal a card shows beside a field. The message holds plain words, never a submitted value.</summary>
public sealed record CardIssue(string Field, string Code, string Message);

/// <summary>An action a card offers. Disabled actions stay visible with the reason in the card's errors.</summary>
public sealed record CardAction(string Id, string Label, bool Enabled);
