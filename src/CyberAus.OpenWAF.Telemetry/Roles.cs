namespace CyberAus.OpenWAF.Telemetry;

/// <summary>Role selection. The exporter takes no positional input: raw gateway logs are never its argument.</summary>
public static class Roles
{
    public static string? Select(string[] args, Func<string, string?> environment)
    {
        if (args.Length == 0)
        {
            return null;
        }
        var named = args[0];
        if (named is not ("adapter" or "exporter"))
        {
            return null;
        }
        var confirmed = environment("OPENWAF_TELEMETRY_ROLE");
        if (confirmed is not null && confirmed != named)
        {
            return null;
        }
        return named;
    }
}
