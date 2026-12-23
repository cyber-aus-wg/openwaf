using System.Diagnostics;
using System.Globalization;
using System.Net;
using System.Net.Sockets;
using System.Text.Json.Nodes;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Telemetry;

// T038 and T039 (CON-13, FR-009-13). Expectations are hand-written or hand-checked and live under
// tests/consolidation/telemetry/. Every run copies its fixtures into a new evidence folder first, so no
// fixture file is changed by a test.
public class TelemetryTests
{
    private static readonly string Fixtures = Path.Combine(TestRepository.Root, "tests", "consolidation", "telemetry");
    private static readonly string Binary = Path.Combine(AppContext.BaseDirectory, "openwaf-telemetry.dll");

    private static string NewRun(string name)
    {
        var run = Path.Combine(TestRepository.Root, "evidence", "009-consolidation", "telemetry-runs",
            name + "-" + DateTime.UtcNow.ToString("yyyyMMddHHmmssfff", CultureInfo.InvariantCulture));
        Directory.CreateDirectory(run);
        return run;
    }

    private static void CopyFolder(string source, string target)
    {
        Directory.CreateDirectory(target);
        foreach (var file in Directory.GetFiles(source))
        {
            File.Copy(file, Path.Combine(target, Path.GetFileName(file)));
        }
    }

    private static async Task<(int Exit, string Stdout, string Stderr)> Run(
        IEnumerable<string> args, IDictionary<string, string> env)
    {
        var start = new ProcessStartInfo("dotnet") { RedirectStandardOutput = true, RedirectStandardError = true, UseShellExecute = false };
        start.ArgumentList.Add(Binary);
        foreach (var arg in args)
        {
            start.ArgumentList.Add(arg);
        }
        foreach (var (key, value) in env)
        {
            start.Environment[key] = value;
        }
        using var process = Process.Start(start)!;
        var stdout = await process.StandardOutput.ReadToEndAsync();
        var stderr = await process.StandardError.ReadToEndAsync();
        await process.WaitForExitAsync();
        return (process.ExitCode, stdout, stderr);
    }

    [Fact]
    public async Task AdapterConvertsTheFixtureToTheHandCheckedEvents()
    {
        var run = NewRun("adapter");
        var input = Path.Combine(run, "input");
        var output = Path.Combine(run, "output");
        CopyFolder(Path.Combine(Fixtures, "adapter", "input"), input);
        Directory.CreateDirectory(output);

        // Two passes, as the reference adapter: a dispatch line is converted one pass after it is seen.
        for (var pass = 0; pass < 2; pass++)
        {
            var result = await Run(["adapter", input, output, "--once"], new Dictionary<string, string>());
            Assert.Equal(0, result.Exit);
        }

        var expected = File.ReadAllLines(Path.Combine(Fixtures, "adapter", "expected", "gateway.log"))
            .Where(l => l.Length > 0).Select(l => JsonNode.Parse(l)!.ToJsonString()).ToArray();
        var actual = File.ReadAllLines(Path.Combine(output, "gateway.log"))
            .Where(l => l.Length > 0).Select(l => JsonNode.Parse(l)!.ToJsonString()).ToArray();
        Assert.Equal(expected, actual);
    }

    [Fact]
    public async Task MissingRecordsProduceNoEventsAndNoError()
    {
        var run = NewRun("adapter-missing");
        var input = Path.Combine(run, "input");
        var output = Path.Combine(run, "output");
        Directory.CreateDirectory(input);
        Directory.CreateDirectory(output);

        var result = await Run(["adapter", input, output, "--once"], new Dictionary<string, string>());

        Assert.Equal(0, result.Exit);
        var path = Path.Combine(output, "gateway.log");
        Assert.True(!File.Exists(path) || File.ReadAllText(path).Length == 0);
    }

    [Fact]
    public async Task AdapterRunsInAContainerWithoutANetwork()
    {
        // The compose file sets network_mode none for the adapter. The same isolation is requested here with
        // docker run --network none, a read-only root, all capabilities dropped and an unprivileged user.
        // If Docker or the runtime image is missing, the assertion fails: the result is open, not a pass.
        var run = NewRun("adapter-no-network");
        var input = Path.Combine(run, "input");
        var output = Path.Combine(run, "output");
        CopyFolder(Path.Combine(Fixtures, "adapter", "input"), input);
        Directory.CreateDirectory(output);

        // SetUnixFileMode is Unix-only; guard it to avoid CA1416 on Windows
        if (!OperatingSystem.IsWindows())
        {
            File.SetUnixFileMode(output, UnixFileMode.UserRead | UnixFileMode.UserWrite | UnixFileMode.UserExecute
                | UnixFileMode.GroupRead | UnixFileMode.GroupWrite | UnixFileMode.GroupExecute
                | UnixFileMode.OtherRead | UnixFileMode.OtherWrite | UnixFileMode.OtherExecute);
        }

        var container = "openwaf-009-adapter-" + Path.GetFileName(run);
        var folder = Path.GetDirectoryName(Binary)!;

        var start = new ProcessStartInfo("docker") { RedirectStandardOutput = true, RedirectStandardError = true, UseShellExecute = false };
        foreach (var arg in new[]
        {
            "run", "--rm", "--name", container, "--network", "none", "--read-only", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges:true", "--user", "10514:10514", "--tmpfs", "/tmp",
            "-v", folder + ":/app:ro", "-v", input + ":/in:ro", "-v", output + ":/out",
            "--entrypoint", "sh", "mcr.microsoft.com/dotnet/aspnet:10.0", "-c",
            "cat /proc/net/dev | tail -n +3 | cut -d: -f1; dotnet /app/openwaf-telemetry.dll adapter /in /out --once; " +
            "dotnet /app/openwaf-telemetry.dll adapter /in /out --once",
        })
        {
            start.ArgumentList.Add(arg);
        }
        using var process = Process.Start(start)!;
        var stdout = await process.StandardOutput.ReadToEndAsync();
        var stderr = await process.StandardError.ReadToEndAsync();
        await process.WaitForExitAsync();
        File.WriteAllText(Path.Combine(run, "container-stdout.txt"), stdout);
        File.WriteAllText(Path.Combine(run, "container-stderr.txt"), stderr);

        Assert.Equal(0, process.ExitCode);
        // Only the loopback interface exists inside the container.
        Assert.Equal("lo", stdout.Split('\n', StringSplitOptions.RemoveEmptyEntries)[0].Trim());
        var expected = File.ReadAllLines(Path.Combine(Fixtures, "adapter", "expected", "gateway.log"))
            .Where(l => l.Length > 0).Select(l => JsonNode.Parse(l)!.ToJsonString()).ToArray();
        var actual = File.ReadAllLines(Path.Combine(output, "gateway.log"))
            .Where(l => l.Length > 0).Select(l => JsonNode.Parse(l)!.ToJsonString()).ToArray();
        Assert.Equal(expected, actual);
    }

    [Fact]
    public async Task ExporterServesTheHandCheckedMetrics()
    {
        var run = NewRun("exporter");
        var logs = Path.Combine(run, "logs");
        var verification = Path.Combine(run, "verification");
        CopyFolder(Path.Combine(Fixtures, "exporter", "logs"), logs);
        CopyFolder(Path.Combine(Fixtures, "exporter", "verification"), verification);
        var expected = JsonNode.Parse(File.ReadAllText(Path.Combine(Fixtures, "exporter", "expected", "metrics.json")))!;
        var env = expected["env"]!.AsObject().ToDictionary(p => p.Key, p => p.Value!.GetValue<string>());
        env["OPENWAF_TELEMETRY_LOGS"] = logs;
        env["OPENWAF_TELEMETRY_VERIFICATION"] = verification;
        env["OPENWAF_TELEMETRY_TLS"] = Path.Combine(run, "tls-absent");

        var port = FreePort();
        using var process = StartExporter(port, env);
        try
        {
            var body = await Fetch(port);
            var actual = body.Split('\n', StringSplitOptions.RemoveEmptyEntries)
                .Where(l => !l.StartsWith('#')).ToDictionary(l => l[..l.LastIndexOf(' ')], l => l[(l.LastIndexOf(' ') + 1)..]);
            var passedMtime = File.GetLastWriteTimeUtc(Path.Combine(verification, "passed.json"))
                .Subtract(DateTime.UnixEpoch).TotalSeconds;
            foreach (var line in expected["lines"]!.AsArray().Select(l => l!.GetValue<string>()))
            {
                var key = line[..line.LastIndexOf(' ')];
                var value = line[(line.LastIndexOf(' ') + 1)..]
                    .Replace("EPOCH_2026_12_23_10_00_05", new DateTimeOffset(2026, 12, 23, 10, 0, 5, TimeSpan.Zero).ToUnixTimeSeconds().ToString(CultureInfo.InvariantCulture), StringComparison.Ordinal)
                    .Replace("MTIME_PASSED", passedMtime.ToString("R", CultureInfo.InvariantCulture), StringComparison.Ordinal);
                Assert.True(actual.ContainsKey(key), $"metric missing: {key}");
                Assert.Equal(double.Parse(value, CultureInfo.InvariantCulture),
                    double.Parse(actual[key], CultureInfo.InvariantCulture), 3);
            }
        }
        finally
        {
            process.Kill(entireProcessTree: true);
        }
    }

    [Fact]
    public async Task MissingOrConflictingModeIsRefused()
    {
        var none = await Run([], new Dictionary<string, string>());
        Assert.Equal(2, none.Exit);

        var conflict = await Run(["adapter", "/tmp-not-used", "/tmp-not-used"],
            new Dictionary<string, string> { ["OPENWAF_TELEMETRY_ROLE"] = "exporter" });
        Assert.Equal(2, conflict.Exit);
    }

    [Fact]
    public async Task ExporterRefusesTheRawGatewayLogAsAnArgument()
    {
        var run = NewRun("exporter-raw");
        var raw = Path.Combine(run, "gateway-raw");
        Directory.CreateDirectory(raw);
        File.WriteAllText(Path.Combine(raw, "dispatch.log"), "{}\n");

        var result = await Run(["exporter", raw], new Dictionary<string, string>());

        Assert.Equal(2, result.Exit);
    }

    private static int FreePort()
    {
        var listener = new TcpListener(IPAddress.Loopback, 0);
        listener.Start();
        var port = ((IPEndPoint)listener.LocalEndpoint).Port;
        listener.Stop();
        return port;
    }

    private static Process StartExporter(int port, IDictionary<string, string> env)
    {
        var start = new ProcessStartInfo("dotnet") { RedirectStandardOutput = true, RedirectStandardError = true, UseShellExecute = false };
        start.ArgumentList.Add(Binary);
        start.ArgumentList.Add("exporter");
        start.ArgumentList.Add("--port");
        start.ArgumentList.Add(port.ToString(CultureInfo.InvariantCulture));
        foreach (var (key, value) in env)
        {
            start.Environment[key] = value;
        }
        return Process.Start(start)!;
    }

    private static async Task<string> Fetch(int port)
    {
        using var client = new HttpClient();
        for (var attempt = 0; attempt < 50; attempt++)
        {
            try
            {
                return await client.GetStringAsync($"http://127.0.0.1:{port}/metrics");
            }
            catch (HttpRequestException)
            {
                await Task.Delay(100);
            }
        }
        throw new TimeoutException("exporter did not answer");
    }
}
