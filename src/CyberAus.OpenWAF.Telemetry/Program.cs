using CyberAus.OpenWAF.Telemetry;

// One binary, two roles. The role is chosen by the first argument and may be confirmed by OPENWAF_TELEMETRY_ROLE.
// A missing or contradictory selection exits 2 before any input is read.
var role = Roles.Select(args, Environment.GetEnvironmentVariable);
if (role is null)
{
    Console.Error.WriteLine("openwaf-telemetry: a single role is required: adapter or exporter");
    return 2;
}

if (role == "adapter")
{
    return Adapter.RunFromArguments(args);
}

return await Exporter.RunAsync(args, Environment.GetEnvironmentVariable);
