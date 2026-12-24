using System.Globalization;
using CyberAus.OpenWAF;

namespace CyberAus.OpenWAF.Web.ViewModels.Setup;

/// <summary>What the operator typed on the website card. Values are text until they are read.</summary>
public sealed record WebsiteInput(string PublicHostname, string OriginAddress, string Port, string ExpectedName);

/// <summary>The approved origins the activation status publishes. Null means not yet known.</summary>
public sealed record WebsiteContext(IReadOnlyList<ApprovedOrigin>? ApprovedOrigins);

public enum ConnectionState { NotTested, Running, Verified, Failed }

/// <summary>
/// WIZ-05 (FR-006-05). Normalises the public name and the internal server, refuses what the approved network
/// matrix does not list, and keeps a connection result only for the exact inputs it was run against.
/// </summary>
public sealed class WebsiteViewModel
{
    public const string MatrixText =
        "Origins outside the approved network matrix are refused. An operator adds the address and port to the "
        + "matrix before setup can use them. This wizard cannot add one.";

    private readonly WebsiteContext context;
    private readonly IConnectionChecker checker;
    private WebsiteSettings? settings;
    private string? currentKey;
    private string? resultKey;
    private ConnectionCheck? result;
    private bool running;

    public WebsiteViewModel(WebsiteContext context, IConnectionChecker checker, WebsiteInput input)
    {
        this.context = context;
        this.checker = checker;
        Input = input;
        Recompute();
    }

    public WebsiteInput Input { get; private set; }

    public string? PublicHostname => settings?.PublicHostname;

    public string? OriginAddress => settings?.OriginAddress;

    public int? OriginPort => settings?.OriginPort;

    public string? ExpectedName => settings?.ExpectedName;

    public IReadOnlyList<CardIssue> Errors { get; private set; } = [];

    public IReadOnlyList<CardAction> Actions { get; private set; } = [];

    public bool CanOfferIgnoreCertificateErrors => false;

    public ConnectionState Connection
    {
        get
        {
            if (running)
            {
                return ConnectionState.Running;
            }
            if (result is null || resultKey != currentKey)
            {
                return ConnectionState.NotTested;
            }
            return result.Passed ? ConnectionState.Verified : ConnectionState.Failed;
        }
    }

    public string MatrixNotice => MatrixText;

    public void Edit(WebsiteInput changed)
    {
        Input = changed;
        Recompute();
    }

    public async Task TestConnectionAsync()
    {
        if (running || !IsEnabled("test") && !IsEnabled("retest") || settings is null)
        {
            return;
        }

        running = true;
        var key = currentKey;
        var target = settings;
        Recompute();
        var reply = await checker.CheckAsync(target, CancellationToken.None);
        running = false;
        if (key == currentKey)
        {
            result = reply;
            resultKey = key;
        }
        Recompute();
    }

    public bool IsEnabled(string id) => Actions.Any(action => action.Id == id && action.Enabled);

    private void Recompute()
    {
        List<CardIssue> issues = [];
        var publicName = WebsiteInputParser.Parse(Input.PublicHostname, "website.publicHostname", allowPort: false);
        var origin = WebsiteInputParser.Parse(Input.OriginAddress, "website.originAddress", allowPort: true);
        issues.AddRange(publicName.Issues);
        issues.AddRange(origin.Issues);

        int? fieldPort = null;
        var portText = Input.Port.Trim();
        if (portText.Length > 0)
        {
            if (int.TryParse(portText, NumberStyles.None, CultureInfo.InvariantCulture, out var number)
                && number is >= 1 and <= 65535)
            {
                fieldPort = number;
            }
            else
            {
                issues.Add(new("website.originPort", "INVALID_PORT", "Enter a port from 1 to 65535."));
            }
        }
        if (origin.Port is { } addressPort && fieldPort is { } typedPort && addressPort != typedPort)
        {
            issues.Add(new("website.originPort", "AMBIGUOUS_PORT",
                "The port in the address and the port field differ. Enter one port."));
        }

        settings = null;
        if (publicName.Host is { } publicHost && origin.Host is { } originHost)
        {
            var port = origin.Port ?? fieldPort ?? 443;
            var typedExpected = Input.ExpectedName.Trim().ToLowerInvariant().TrimEnd('.');
            var expected = typedExpected.Length > 0 ? typedExpected
                : WebsiteInputParser.IsAddress(originHost) ? null
                : originHost;
            if (expected is null && !issues.Any(issue => issue.Field == "website.originAddress"))
            {
                issues.Add(new("website.expectedName", "EXPECTED_NAME_REQUIRED",
                    "For an IP address, enter the name on its server certificate."));
            }
            settings = new WebsiteSettings
            {
                PublicHostname = publicHost,
                OriginAddress = originHost,
                OriginPort = port,
                ExpectedName = expected,
                TrustReference = "system",
                ApplicationProfile = "generic-https",
            };
        }

        if (settings is not null)
        {
            foreach (var issue in SetupRules.CheckInputs(new SetupInputs { Website = settings }))
            {
                if (!issues.Any(existing => existing.Field == issue.Field))
                {
                    issues.Add(new(issue.Field, issue.Code, MessageFor(issue.Code)));
                }
            }
        }

        var approved = true;
        if (settings?.OriginAddress is { } address && settings.OriginPort is { } approvedPort
            && context.ApprovedOrigins is { } matrix)
        {
            approved = matrix.Any(entry => entry.Address == address && entry.Port == approvedPort);
            if (!approved && issues.Count == 0)
            {
                issues.Add(new("website.originAddress", "ORIGIN_NOT_APPROVED",
                    "This address and port are not in the approved network matrix, so setup refuses them. "
                    + "An operator adds them to the matrix first."));
            }
        }

        currentKey = settings is null ? null
            : string.Join('|', settings.PublicHostname, settings.OriginAddress, settings.OriginPort,
                settings.ExpectedName, settings.TrustReference, settings.ApplicationProfile);
        var valid = settings is not null && issues.Count == 0 && approved;
        var connection = Connection;

        List<CardAction> actions = [];
        switch (connection)
        {
            case ConnectionState.NotTested:
                actions.Add(new("test", "Test connection", valid && !running));
                break;
            case ConnectionState.Running:
                actions.Add(new("test", "Testing…", false));
                break;
            case ConnectionState.Verified:
                actions.Add(new("retest", "Test again", valid));
                break;
            case ConnectionState.Failed:
                issues.Add(FailureIssue(result!.Code));
                actions.Add(new("reviewName", "Review name", true));
                actions.Add(new("retest", "Test again", valid));
                actions.Add(new("technicalDetails", "Technical details", true));
                break;
        }
        Errors = issues;
        Actions = actions;
    }

    private static CardIssue FailureIssue(string? code) => code switch
    {
        "CERT_NAME_MISMATCH" => new("website.expectedName", code,
            "The server answered, but its certificate does not match. Check the server certificate name."),
        "CHECK_UNAVAILABLE" => new("website.originAddress", code,
            "The connection check is not available on this appliance yet. Nothing was sent to your server."),
        _ => new("website.originAddress", code ?? "UNREACHABLE",
            "The server did not answer on this address and port. Check them, then test again."),
    };

    private static string MessageFor(string code) => code switch
    {
        "INVALID_HOST" => "Enter a valid name or address.",
        "INVALID_PORT" => "Enter a port from 1 to 65535.",
        _ => "Check this value.",
    };
}
