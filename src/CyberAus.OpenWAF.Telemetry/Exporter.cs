using System.Globalization;
using System.Net.Security;
using System.Net.Sockets;
using System.Security.Cryptography.X509Certificates;
using System.Text.Json.Nodes;

namespace CyberAus.OpenWAF.Telemetry;

/// <summary>
/// Port of the read-only Prometheus exporter. It reads counters, statistics and verification results; it takes no
/// raw gateway log and no positional input. Labels are bounded: no actor, target or identifier is ever a label.
/// </summary>
public static class Exporter
{
    private static readonly string[] Thresholds = ["SOURCE_STALE_SECONDS", "VERIFICATION_STALE_SECONDS", "AUTH_FAILURE_THRESHOLD"];
    private static readonly string[] Kinds = ["decision", "authentication", "privilege", "process", "execution", "configuration", "release", "delivery"];
    private static readonly string[] Results = ["allowed", "denied", "failed", "succeeded"];
    private static readonly string[] Required = ["EXPECTED_SOURCES", "COLLECTOR_HOST", "COLLECTOR_PORT", "COLLECTOR_NAME", .. Thresholds];
    private static readonly object Gate = new();
    private static double progressSize;
    private static double progressTime;

    public static async Task<int> RunAsync(string[] args, Func<string, string?> environment)
    {
        var port = 9514;
        if (args.Length == 3 && args[1] == "--port" && int.TryParse(args[2], NumberStyles.None, CultureInfo.InvariantCulture, out var chosen)
            && chosen is > 0 and < 65536)
        {
            port = chosen;
        }
        else if (args.Length != 1)
        {
            // Any other argument, including a path to raw gateway logs, is refused before it is read.
            Console.Error.WriteLine("openwaf-telemetry: exporter takes no input path; only --port N");
            return 2;
        }
        foreach (var name in Required)
        {
            if (string.IsNullOrEmpty(environment(name)))
            {
                Console.Error.WriteLine($"openwaf-telemetry: {name} is not set");
                return 2;
            }
        }

        var paths = new Paths(
            environment("OPENWAF_TELEMETRY_LOGS") ?? "/var/lib/openwaf-logs",
            environment("OPENWAF_TELEMETRY_VERIFICATION") ?? "/var/lib/openwaf-verification",
            environment("OPENWAF_TELEMETRY_TLS") ?? "/etc/openwaf/tls");
        var sources = environment("EXPECTED_SOURCES")!.Split(',');

        var builder = WebApplication.CreateBuilder(Array.Empty<string>());
        builder.Logging.ClearProviders();
        builder.WebHost.ConfigureKestrel(options => options.ListenAnyIP(port));
        var app = builder.Build();
        app.MapGet("/metrics", (HttpContext context) =>
        {
            context.Response.ContentType = "text/plain; version=0.0.4";
            return Metrics(paths, sources, environment);
        });
        await app.RunAsync();
        return 0;
    }

    /// <summary>The exposition text, in the reference order.</summary>
    public static string Metrics(Paths paths, IReadOnlyList<string> sources, Func<string, string?> environment)
    {
        var output = new List<string>();
        foreach (var name in Thresholds)
        {
            // Site thresholds are published so that alert rules need no templating.
            output.Add($"openwaf_config_{name.ToLowerInvariant()} {Number(double.Parse(environment(name)!, CultureInfo.InvariantCulture))}");
        }
        output.Add($"openwaf_collector_reachable {(Reachable(paths.Tls, environment) ? 1 : 0)}");

        var stats = Statistics(paths.Logs);
        var queues = new[] { ("core.queue", "forward queue"), ("core.queue", "forward queue[DA]") }
            .Where(stats.ContainsKey).Select(k => stats[k]).ToList();
        if (queues.Count > 0)
        {
            var size = queues.Sum(q => q.Size);
            var statsPath = Path.Combine(paths.Logs, "stats.json");
            lock (Gate)
            {
                // "Progress" is an empty or shrinking queue. It is not proof of retention.
                if (size == 0 || size < progressSize)
                {
                    progressTime = Seconds(File.GetLastWriteTimeUtc(statsPath));
                }
                progressSize = size;
                output.Add($"openwaf_queue_messages {Number(size)}");
                output.Add($"openwaf_queue_discarded_total {Number(queues.Sum(q => q.Discarded))}");
                output.Add($"openwaf_forward_last_progress_timestamp_seconds {Number(progressTime)}");
            }
        }
        var statsFile = Path.Combine(paths.Logs, "stats.json");
        output.Add(File.Exists(statsFile)
            ? $"openwaf_stats_timestamp_seconds {Number(Seconds(File.GetLastWriteTimeUtc(statsFile)))}"
            : "openwaf_stats_timestamp_seconds 0");

        var seen = sources.ToDictionary(s => s, _ => 0.0, StringComparer.Ordinal);
        var counts = new Dictionary<(string, string), long>();
        foreach (var kind in Kinds)
        {
            foreach (var result in Results)
            {
                counts[(kind, result)] = 0;
            }
        }
        foreach (var line in Lines(Path.Combine(paths.Logs, "accepted.jsonl")))
        {
            try
            {
                var record = JsonNode.Parse(line)!.AsObject();
                var key = (record["kind"]!.GetValue<string>(), record["result"]!.GetValue<string>());
                counts[key] = counts.GetValueOrDefault(key) + 1;
                var source = record["source"]!.GetValue<string>();
                if (seen.ContainsKey(source))
                {
                    seen[source] = Math.Max(seen[source], Epoch(record["time"]!.GetValue<string>()));
                }
            }
            catch (Exception ex) when (ex is System.Text.Json.JsonException or KeyNotFoundException or NullReferenceException
                                           or InvalidOperationException or FormatException)
            {
                continue;
            }
        }
        foreach (var (source, time) in seen)
        {
            output.Add($"openwaf_source_last_event_timestamp_seconds{{source=\"{source}\"}} {Number(time)}");
        }
        foreach (var ((kind, result), n) in counts)
        {
            output.Add($"openwaf_events_total{{kind=\"{kind}\",result=\"{result}\"}} {n}");
        }
        output.Add($"openwaf_records_rejected_total {Lines(Path.Combine(paths.Logs, "rejected.log")).Count()}");

        // Independent enforcement observations only; service health never sets this.
        var passed = 0.0;
        if (Directory.Exists(paths.Verification))
        {
            foreach (var path in Directory.GetFiles(paths.Verification, "*.json"))
            {
                try
                {
                    if (JsonNode.Parse(File.ReadAllText(path))!["verdict"]!.GetValue<string>() == "Passed")
                    {
                        passed = Math.Max(passed, Seconds(File.GetLastWriteTimeUtc(path)));
                    }
                }
                catch (Exception ex) when (ex is System.Text.Json.JsonException or IOException or UnauthorizedAccessException
                                               or NullReferenceException or InvalidOperationException)
                {
                    continue;
                }
            }
        }
        output.Add($"openwaf_verification_last_passed_timestamp_seconds {Number(passed)}");
        return string.Join('\n', output) + "\n";
    }

    /// <summary>A verified TLS handshake with the collector, using the site's own CA and client identity.</summary>
    public static bool Reachable(string tls, Func<string, string?> environment)
    {
        try
        {
            var ca = X509CertificateLoader.LoadCertificateFromFile(Path.Combine(tls, "ca.crt"));
            using var client = X509Certificate2.CreateFromPemFile(Path.Combine(tls, "client.crt"), Path.Combine(tls, "client.key"));
            using var tcp = new TcpClient();
            var connect = tcp.ConnectAsync(environment("COLLECTOR_HOST")!, int.Parse(environment("COLLECTOR_PORT")!, CultureInfo.InvariantCulture));
            if (!connect.Wait(TimeSpan.FromSeconds(3)))
            {
                return false;
            }
            using var stream = new SslStream(tcp.GetStream(), leaveInnerStreamOpen: false, (_, certificate, chain, _) =>
            {
                if (certificate is null || chain is null)
                {
                    return false;
                }
                chain.ChainPolicy.TrustMode = X509ChainTrustMode.CustomRootTrust;
                chain.ChainPolicy.CustomTrustStore.Clear();
                chain.ChainPolicy.CustomTrustStore.Add(ca);
                return chain.Build(new X509Certificate2(certificate));
            });
            var options = new SslClientAuthenticationOptions
            {
                TargetHost = environment("COLLECTOR_NAME")!,
                ClientCertificates = [client],
            };
            stream.AuthenticateAsClientAsync(options, default).Wait(TimeSpan.FromSeconds(3));
            return stream.IsAuthenticated;
        }
        catch (Exception ex) when (ex is IOException or System.Security.Authentication.AuthenticationException
                                       or System.Net.Sockets.SocketException or AggregateException or FormatException
                                       or InvalidOperationException or System.Security.Cryptography.CryptographicException)
        {
            return false;
        }
    }

    private static Dictionary<(string, string), Stat> Statistics(string logs)
    {
        var latest = new Dictionary<(string, string), Stat>();
        foreach (var line in Lines(Path.Combine(logs, "stats.json")).TakeLast(200))
        {
            var start = line.IndexOf('{', StringComparison.Ordinal);
            if (start < 0)
            {
                continue;
            }
            try
            {
                var item = JsonNode.Parse(line[start..])!.AsObject();
                var key = (item["origin"]!.GetValue<string>(), item["name"]!.GetValue<string>());
                latest[key] = new Stat(
                    item["size"]!.GetValue<long>(),
                    item["discarded.full"]!.GetValue<long>() + item["discarded.nf"]!.GetValue<long>());
            }
            catch (Exception ex) when (ex is System.Text.Json.JsonException or KeyNotFoundException or NullReferenceException
                                           or InvalidOperationException or FormatException)
            {
                continue;
            }
        }
        return latest;
    }

    private static IEnumerable<string> Lines(string path)
    {
        if (!File.Exists(path))
        {
            return [];
        }
        return File.ReadAllLines(path);
    }

    private static double Epoch(string text) =>
        DateTimeOffset.ParseExact(text, "yyyy-MM-dd'T'HH:mm:ss'Z'", CultureInfo.InvariantCulture,
            DateTimeStyles.AssumeUniversal).ToUnixTimeMilliseconds() / 1000.0;

    private static double Seconds(DateTime utc) => (utc - DateTime.UnixEpoch).TotalSeconds;

    private static string Number(double value) => value.ToString("R", CultureInfo.InvariantCulture);

    public sealed record Paths(string Logs, string Verification, string Tls);

    private sealed record Stat(long Size, long Discarded);
}
