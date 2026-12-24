using CyberAus.OpenWAF.Api;

static string Required(string name) => Environment.GetEnvironmentVariable(name) is { Length: > 0 } value
    ? value : throw new InvalidOperationException($"{name} is not set");

static string Or(string name, string fallback) => Environment.GetEnvironmentVariable(name) is { Length: > 0 } value
    ? value : fallback;

var portal = new Uri(Required("OPENWAF_PORTAL_URL"));
var settings = new SetupHostSettings(portal, Required("OPENWAF_PORTAL_HOST"),
    new Uri(Or("OPENWAF_IDENTITY_URL", "http://identity:9091")),
    Or("OPENWAF_SETUP_STATE", "/var/lib/openwaf/setup"),
    Or("OPENWAF_ACTIVATION", "/var/lib/openwaf/activation"),
    Or("OPENWAF_SETUP_AUDIT", "/var/lib/openwaf/audit"));
// Reached only by the management proxy on the internal setup network (flow F2). No port is published.
await SetupHost.Build(settings, () => DateTimeOffset.UtcNow, identity: null, "http://0.0.0.0:8060").RunAsync();
