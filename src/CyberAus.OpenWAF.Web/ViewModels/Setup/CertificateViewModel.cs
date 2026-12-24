using CyberAus.OpenWAF;

namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

/// <summary>What the certificate card carries: the choice and the contact for an authority account.</summary>
public sealed record CertificateInput(CertificateSettings Settings, string ContactEmail);

/// <summary>The checked facts about a stored or imported certificate. The card never holds its key.</summary>
public sealed record CertificateEvidence(IReadOnlyList<string> Names, DateTimeOffset NotAfter, bool KeyMatches, bool ChainComplete);

public sealed record CertificateContext(string PublicHostname, DateTimeOffset Now, CertificateEvidence? Evidence);

public enum IssuanceState { Idle, Pending, Issued, Failed, Unknown }

/// <summary>
/// WIZ-06 (FR-006-06). One method at a time. Port 80 stays closed (D3), so only the DNS challenge is offered.
/// A request is sent once; a lost reply is reconciled by status, never by sending it again.
/// </summary>
public sealed class CertificateViewModel
{
    private static readonly string[] BlockingCodes = ["CERT_NAME_MISMATCH", "KEY_MISMATCH", "CHAIN_INCOMPLETE", "CERT_EXPIRED"];

    private readonly CertificateContext context;
    private readonly IIssuanceClient client;
    private bool busy;
    private bool challengeRefused;
    private string? handle;
    private string? issuanceCode;

    public CertificateViewModel(CertificateContext context, IIssuanceClient client, CertificateInput input)
    {
        this.context = context;
        this.client = client;
        Input = input;
        Recompute();
    }

    public CertificateContext Context => context;

    public CertificateInput Input { get; private set; }

    public CertificateMode? ExpandedSection => Input.Settings.Mode;

    public IReadOnlyList<CardIssue> Errors { get; private set; } = [];

    public IReadOnlyList<CardAction> Actions { get; private set; } = [];

    public IssuanceState Issuance { get; private set; } = IssuanceState.Idle;

    public bool Usable { get; private set; }

    public bool CanExposeKey => false;

    /// <summary>The scoped handle of an issued certificate. Never key material.</summary>
    public string? IssuedReference => Issuance == IssuanceState.Issued ? handle : null;

    public void SelectMode(CertificateMode mode)
    {
        var previous = Input.Settings;
        Input = Input with
        {
            Settings = new CertificateSettings
            {
                Mode = mode,
                Renewal = previous.Renewal,
            },
        };
        challengeRefused = false;
        Issuance = IssuanceState.Idle;
        handle = null;
        issuanceCode = null;
        Recompute();
    }

    public void SetChallenge(string challenge)
    {
        if (challenge == "dns-01")
        {
            challengeRefused = false;
            Input = Input with { Settings = Input.Settings with { Challenge = challenge } };
        }
        else
        {
            challengeRefused = true;
        }
        Recompute();
    }

    public void SetContactEmail(string email)
    {
        Input = Input with { ContactEmail = email.Trim() };
        Recompute();
    }

    public async Task RequestAsync()
    {
        if (busy || !(IsEnabled("request") || IsEnabled("retry")))
        {
            return;
        }

        busy = true;
        Issuance = IssuanceState.Pending;
        Recompute();
        try
        {
            var reply = await client.RequestAsync(
                new IssuanceRequest(context.PublicHostname, Input.Settings.Challenge!, Input.ContactEmail),
                CancellationToken.None);
            ApplyReply(reply);
        }
        catch (Exception)
        {
            Issuance = IssuanceState.Unknown;
            issuanceCode = "ISSUANCE_UNKNOWN";
        }
        finally
        {
            busy = false;
            Recompute();
        }
    }

    public async Task CheckStatusAsync()
    {
        if (busy || !IsEnabled("checkStatus"))
        {
            return;
        }

        busy = true;
        Recompute();
        try
        {
            ApplyReply(await client.StatusAsync(handle ?? string.Empty, CancellationToken.None));
        }
        catch (Exception)
        {
            Issuance = IssuanceState.Unknown;
            issuanceCode = "ISSUANCE_UNKNOWN";
        }
        finally
        {
            busy = false;
            Recompute();
        }
    }

    public bool IsEnabled(string id) => Actions.Any(action => action.Id == id && action.Enabled);

    private void ApplyReply(IssuanceReply reply)
    {
        Issuance = reply.Status switch
        {
            IssuanceStatus.Issued => IssuanceState.Issued,
            IssuanceStatus.Failed => IssuanceState.Failed,
            _ => IssuanceState.Pending,
        };
        handle = reply.Handle ?? handle;
        issuanceCode = reply.Code;
    }

    private void Recompute()
    {
        var settings = Input.Settings;
        var host = context.PublicHostname;
        List<CardIssue> issues = [];
        List<CardAction> actions = [];

        if (challengeRefused)
        {
            issues.Add(new("certificate.challenge", "UNSUPPORTED_CHALLENGE",
                "The HTTP challenge needs port 80 on the gateway, which stays closed in this release. "
                + "Use the DNS challenge or import a certificate."));
        }

        var contactValid = Input.ContactEmail.Length is > 2 and <= 254 && Input.ContactEmail.Contains('@')
            && !Input.ContactEmail.Contains(' ');
        var prerequisites = settings.Challenge == "dns-01" && contactValid;
        switch (settings.Mode)
        {
            case CertificateMode.Acme:
                if (Input.ContactEmail.Length == 0)
                {
                    issues.Add(new("certificate.contact", "CONTACT_REQUIRED",
                        "Enter a contact e-mail for the certificate authority account."));
                }
                else if (!contactValid)
                {
                    issues.Add(new("certificate.contact", "INVALID_CONTACT", "Enter a valid e-mail address."));
                }
                if (Issuance == IssuanceState.Failed && issuanceCode is { } failure)
                {
                    issues.Add(new("certificate.issuance", failure,
                        failure == "ISSUANCE_UNAVAILABLE"
                            ? "Certificates cannot be requested on this appliance yet. Nothing was sent."
                            : "The DNS record is not in place yet. Add it, then retry."));
                }
                if (Issuance == IssuanceState.Unknown)
                {
                    issues.Add(new("certificate.issuance", "ISSUANCE_UNKNOWN",
                        "No reply arrived from the authority. Check the status; the request is not sent again."));
                }
                Usable = Issuance == IssuanceState.Issued;
                actions.Add(new("checkPrerequisites", "Check prerequisites", true));
                switch (Issuance)
                {
                    case IssuanceState.Idle:
                        actions.Add(new("request", "Request certificate", prerequisites && !busy));
                        break;
                    case IssuanceState.Failed:
                        actions.Add(new("retry", "Retry", prerequisites && !busy));
                        break;
                    case IssuanceState.Pending:
                    case IssuanceState.Unknown:
                        actions.Add(new("checkStatus", "Check status", !busy));
                        break;
                }
                break;

            case CertificateMode.Stored:
            case CertificateMode.Import:
                if (settings.Reference is null)
                {
                    actions.Add(new(settings.Mode == CertificateMode.Stored ? "searchCertificates" : "chooseChain",
                        settings.Mode == CertificateMode.Stored ? "Search by hostname" : "Choose chain", true));
                    if (settings.Mode == CertificateMode.Import)
                    {
                        actions.Add(new("chooseKey", "Choose key", true));
                    }
                }
                Usable = settings.Reference is not null && Evaluate(issues);
                break;

            case CertificateMode.Private:
                actions.Add(new("chooseIssuer", "Internal CA / Self-signed", true));
                break;
        }

        Errors = issues;
        Actions = actions;
    }

    /// <summary>Adds the findings for the stored certificate and reports whether it may be used.</summary>
    private bool Evaluate(List<CardIssue> issues)
    {
        var evidence = context.Evidence;
        if (evidence is null)
        {
            return false;
        }
        if (!Covers(evidence.Names, context.PublicHostname))
        {
            issues.Add(new("certificate.reference", "CERT_NAME_MISMATCH",
                "This certificate does not cover the public name. Choose a certificate for that name."));
        }
        if (!evidence.KeyMatches)
        {
            issues.Add(new("certificate.reference", "KEY_MISMATCH", "The key does not belong to this certificate."));
        }
        if (!evidence.ChainComplete)
        {
            issues.Add(new("certificate.reference", "CHAIN_INCOMPLETE", "The certificate chain is incomplete."));
        }
        if (evidence.NotAfter <= context.Now)
        {
            issues.Add(new("certificate.reference", "CERT_EXPIRED", "This certificate has expired."));
        }
        else if (evidence.NotAfter <= context.Now.AddDays(30))
        {
            issues.Add(new("certificate.reference", "CERT_EXPIRES_SOON",
                "This certificate expires within 30 days. Renew it before then."));
        }
        return !issues.Any(issue => BlockingCodes.Contains(issue.Code));
    }

    private static bool Covers(IReadOnlyList<string> names, string host) => names.Any(name =>
        name.Equals(host, StringComparison.OrdinalIgnoreCase)
        || (name.StartsWith("*.", StringComparison.Ordinal)
            && host.EndsWith(name[1..], StringComparison.OrdinalIgnoreCase)
            && host[..^(name.Length - 1)].IndexOf('.') < 0));
}
