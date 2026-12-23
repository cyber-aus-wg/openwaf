namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

public enum AdministratorState { TrustUnconfirmed, Claim, RegisterPasskey, RecoveryRequired, SignInExpired, Verified }

/// <summary>
/// What the administrator card knows. Proof is a fresh sign-in time from the identity provider; the card
/// never holds a password, token or WebAuthn material.
/// </summary>
public sealed record AdministratorContext(
    bool TrustConfirmed, bool Enrolled, bool PasskeyRegistered, bool RecoveryConfirmed,
    DateTimeOffset? ProofExpiresAt, DateTimeOffset Now);

public sealed record AdministratorStep(string Id, string Label, bool Done, bool Current);

/// <summary>
/// WIZ-04. Trust is confirmed first, then the claim, passkey and recovery, and a fresh sign-in last.
/// Management operations require the verified state; the card offers nothing before it.
/// </summary>
public sealed class AdministratorViewModel
{
    public AdministratorViewModel(AdministratorContext context)
    {
        Context = context;
        var fresh = context.ProofExpiresAt is { } expires && context.Now < expires;

        State = !context.TrustConfirmed ? AdministratorState.TrustUnconfirmed
            : !context.Enrolled ? AdministratorState.Claim
            : !context.PasskeyRegistered ? AdministratorState.RegisterPasskey
            : !context.RecoveryConfirmed ? AdministratorState.RecoveryRequired
            : !fresh ? AdministratorState.SignInExpired
            : AdministratorState.Verified;

        Steps =
        [
            new("trust", "Verify this appliance", context.TrustConfirmed, State == AdministratorState.TrustUnconfirmed),
            new("claim", "Claim this installation", context.Enrolled, State == AdministratorState.Claim),
            new("passkey", "Register security key or passkey", context.PasskeyRegistered, State == AdministratorState.RegisterPasskey),
            new("recovery", "Confirm recovery method", context.RecoveryConfirmed, State == AdministratorState.RecoveryRequired),
        ];

        List<CardIssue> errors = [];
        List<CardAction> actions = [];
        switch (State)
        {
            case AdministratorState.TrustUnconfirmed:
                errors.Add(new("trust", "TRUST_UNCONFIRMED",
                    "Compare the appliance fingerprint over an independent channel before you enter any credential."));
                actions.Add(new("howToCheck", "How to check", true));
                actions.Add(new("confirmTrust", "Fingerprint matches", true));
                break;
            case AdministratorState.Claim:
                actions.Add(new("enrolmentToken", "Enrolment token", true));
                break;
            case AdministratorState.RegisterPasskey:
                actions.Add(new("register", "Register", true));
                break;
            case AdministratorState.RecoveryRequired:
                errors.Add(new("recovery", "RECOVERY_NOT_CONFIRMED",
                    "Confirm a recovery method before management operations."));
                actions.Add(new("checkRecovery", "Check recovery", true));
                break;
            case AdministratorState.SignInExpired:
                errors.Add(new("signIn", "SIGN_IN_EXPIRED",
                    "Your sign-in is no longer fresh. Sign in again to continue."));
                actions.Add(new("signIn", "Sign in & continue", true));
                break;
            case AdministratorState.Verified:
                actions.Add(new("continue", "Continue", true));
                break;
        }
        Errors = errors;
        Actions = actions;
    }

    public AdministratorContext Context { get; }

    public AdministratorState State { get; }

    public IReadOnlyList<AdministratorStep> Steps { get; }

    public IReadOnlyList<CardIssue> Errors { get; }

    public IReadOnlyList<CardAction> Actions { get; }

    public bool CanAcceptTokenInUrl => false;

    public bool CanStoreCredentials => false;

    public bool IsEnabled(string id) => Actions.Any(action => action.Id == id && action.Enabled);
}
