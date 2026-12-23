using System.Globalization;
using System.Net;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.RegularExpressions;

namespace CyberAus.OpenWAF.Telemetry;

/// <summary>
/// Port of the gateway adapter (004 FR-004-01, FR-004-02). Allow-list only: URLs, headers, bodies and matched
/// data are never read into an event or into state. A dispatch line is converted one pass after it is first
/// seen, so that its audit record has been written. The adapter opens no socket.
/// </summary>
public static partial class Adapter
{
    private const int KeptAudits = 5000;
    private const long InputLimit = 8L << 20;
    private const long OutputLimit = 16L << 20;
    private static readonly int[] Summary = [949, 959, 980];
    private static readonly string[] Methods = ["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS"];

    [GeneratedRegex("^[a-z0-9][a-z0-9._-]{0,63}$")] private static partial Regex Name();
    [GeneratedRegex("^[0-9a-f]{32}$")] private static partial Regex Request();
    [GeneratedRegex("^sha256:[0-9a-f]{64}$")] private static partial Regex Digest();

    public static int RunFromArguments(string[] args)
    {
        // args: adapter INPUT OUTPUT [--once | --follow SECONDS]
        if (args.Length < 3)
        {
            Console.Error.WriteLine("openwaf-telemetry: adapter needs INPUT and OUTPUT");
            return 2;
        }
        var adapter = new AdapterState(args[1], args[2]);
        if (args.Length >= 4 && args[3] == "--once")
        {
            adapter.Step();
            return 0;
        }
        if (args.Length >= 5 && args[3] == "--follow" && double.TryParse(args[4], CultureInfo.InvariantCulture, out var seconds))
        {
            while (true)
            {
                adapter.Step();
                Thread.Sleep(TimeSpan.FromSeconds(seconds));
            }
        }
        Console.Error.WriteLine("openwaf-telemetry: adapter takes --once or --follow SECONDS");
        return 2;
    }

    /// <summary>One dispatch record and the rule IDs matched for it; null if unusable.</summary>
    public static JsonObject? Convert(JsonObject record, IReadOnlyList<int> rules)
    {
        if (!Text(record, "request_id", out var ident) || !Text(record, "site", out var site)
            || !Text(record, "revision", out var revision) || !Text(record, "policy", out var policy)
            || !Text(record, "mode", out var mode) || !Text(record, "time", out var time)
            || !Text(record, "method", out var method) || !Integer(record, "status", out var status)
            || !record.ContainsKey("upstream"))
        {
            return null;
        }
        if (!Request().IsMatch(ident) || !Name().IsMatch(site) || !Name().IsMatch(revision)
            || !Digest().IsMatch(policy) || mode is not ("enforce" or "detect"))
        {
            return null;
        }
        if (!DateTimeOffset.TryParse(time, CultureInfo.InvariantCulture, DateTimeStyles.AssumeUniversal, out var moment))
        {
            return null;
        }
        var dispatched = Truthy(record["upstream"]);
        var client = Client(record);

        var evt = new JsonObject
        {
            ["schemaVersion"] = "1.0.0",
            ["eventId"] = "gw-" + ident,
            ["correlationId"] = ident,
            ["transactionId"] = ident,
            ["time"] = moment.ToUniversalTime().ToString("yyyy-MM-dd'T'HH:mm:ss'Z'", CultureInfo.InvariantCulture),
            ["source"] = "gateway",
            ["kind"] = "decision",
            ["actor"] = "client-" + client,
            ["target"] = site,
            ["action"] = Array.IndexOf(Methods, method) >= 0 ? method.ToLowerInvariant() : "other",
            ["result"] = "allowed",
            ["activeRevision"] = revision,
            ["site"] = site,
            ["mode"] = mode,
            ["policyDigest"] = policy,
            ["dispatch"] = dispatched ? "dispatched" : "not-dispatched",
        };
        var deciding = rules.Cast<int?>().FirstOrDefault(r => !Summary.Contains(r!.Value / 1000))
            ?? (rules.Count > 0 ? rules[0] : null);
        var scored = rules.Any(r => r / 1000 is 949 or 959);
        if (status == 499 || status is 502 or 504 || (!dispatched && status >= 500))
        {
            evt["kind"] = "delivery";
            evt["result"] = "failed";
            evt["dispatch"] = "unknown";
            evt["reason"] = $"http-{status}";
        }
        else if ((!dispatched && status >= 400) || (mode == "enforce" && status == 403 && scored))
        {
            evt["result"] = "denied";
            if (deciding is null)
            {
                evt["reason"] = $"http-{status}";
            }
            else
            {
                evt["ruleId"] = deciding.Value;
            }
        }
        else if (mode == "detect" && deciding is not null)
        {
            evt["ruleId"] = deciding.Value;
        }
        return evt;
    }

    private static bool Text(JsonObject record, string name, out string value)
    {
        value = "";
        if (record.TryGetPropertyValue(name, out var node) && node is JsonValue v && v.TryGetValue<string>(out var text))
        {
            value = text;
            return true;
        }
        return false;
    }

    private static bool Integer(JsonObject record, string name, out int value)
    {
        value = 0;
        if (!record.TryGetPropertyValue(name, out var node) || node is not JsonValue v)
        {
            return false;
        }
        if (v.TryGetValue<int>(out value))
        {
            return true;
        }
        return v.TryGetValue<string>(out var text) && int.TryParse(text, NumberStyles.AllowLeadingSign,
            CultureInfo.InvariantCulture, out value);
    }

    private static bool Truthy(JsonNode? node) => node switch
    {
        null => false,
        JsonValue v when v.TryGetValue<bool>(out var b) => b,
        JsonValue v when v.TryGetValue<string>(out var s) => s.Length > 0,
        JsonValue v when v.TryGetValue<double>(out var d) => d != 0,
        _ => true,
    };

    private static string Client(JsonObject record)
    {
        if (!record.TryGetPropertyValue("client", out var node) || node is not JsonValue v
            || !v.TryGetValue<string>(out var text) || !IPAddress.TryParse(text, out var address))
        {
            return "unknown";
        }
        return address.ToString().Replace(':', '-').Split('%')[0];
    }

    /// <summary>Persistent state and the two input files, as the reference adapter keeps them.</summary>
    private sealed class AdapterState(string input, string output)
    {
        private readonly string statePath = Path.Combine(output, "adapter.state");

        public void Step()
        {
            var state = LoadState();
            foreach (var (end, text) in CompleteLines(Path.Combine(input, "audit.log"), state.Audit))
            {
                state.Audit = end;
                var rules = ParseAudit(text);
                if (rules is not null)
                {
                    state.Rules[rules.Value.Id] = rules.Value.Rules;
                }
            }
            var lines = CompleteLines(Path.Combine(input, "dispatch.log"), state.Dispatch);
            var events = new List<JsonObject>();
            foreach (var (end, text) in lines)
            {
                if (end > state.Seen)
                {
                    break;
                }
                state.Dispatch = end;
                var evt = Parse(text) is { } record
                    ? Convert(record, state.Rules.TryGetValue(Text(record, "request_id"), out var r) ? r : [])
                    : null;
                if (evt is not null)
                {
                    events.Add(evt);
                }
                else
                {
                    Console.Error.WriteLine("openwaf-telemetry: unusable dispatch record skipped");
                }
            }
            state.Seen = lines.Count > 0 ? lines[^1].End : state.Dispatch;
            state.Rules = state.Rules.Skip(Math.Max(0, state.Rules.Count - KeptAudits)).ToDictionary(p => p.Key, p => p.Value);
            if (events.Count > 0)
            {
                Append(events);
            }
            foreach (var (name, key) in new[] { ("audit.log", "audit"), ("dispatch.log", "dispatch") })
            {
                var offset = key == "audit" ? state.Audit : state.Dispatch;
                if (File.Exists(Path.Combine(input, name)) && Empty(name, offset) != offset)
                {
                    if (key == "audit")
                    {
                        state.Audit = 0;
                    }
                    else
                    {
                        state.Dispatch = 0;
                        state.Seen = 0;
                    }
                }
            }
            SaveState(state);
        }

        private long Empty(string name, long offset)
        {
            var path = Path.Combine(input, name);
            // A line written between the size check and the truncation is lost, as in the reference.
            if (offset > InputLimit && new FileInfo(path).Length == offset)
            {
                File.WriteAllBytes(path, []);
                return 0;
            }
            return offset;
        }

        private void Append(List<JsonObject> events)
        {
            var path = Path.Combine(output, "gateway.log");
            if (File.Exists(path) && new FileInfo(path).Length > OutputLimit)
            {
                File.WriteAllBytes(path, []);
            }
            using var stream = new FileStream(path, FileMode.Append, FileAccess.Write);
            using var writer = new StreamWriter(stream);
            foreach (var evt in events)
            {
                writer.Write(evt.ToJsonString() + "\n");
            }
        }

        private State LoadState()
        {
            if (!File.Exists(statePath))
            {
                return new State();
            }
            try
            {
                return JsonSerializer.Deserialize<State>(File.ReadAllText(statePath)) ?? new State();
            }
            catch (JsonException)
            {
                return new State();
            }
        }

        private void SaveState(State state)
        {
            var temporary = statePath + ".tmp";
            File.WriteAllText(temporary, JsonSerializer.Serialize(state));
            File.Move(temporary, statePath, overwrite: true);
        }

        private static List<(long End, string Text)> CompleteLines(string path, long offset)
        {
            var found = new List<(long, string)>();
            if (!File.Exists(path))
            {
                return found;
            }
            var bytes = File.ReadAllBytes(path);
            if (bytes.Length < offset)
            {
                offset = 0;
            }
            var position = offset;
            var start = (int)offset;
            for (var i = start; i < bytes.Length; i++)
            {
                if (bytes[i] == '\n')
                {
                    position = i + 1;
                    found.Add((position, System.Text.Encoding.UTF8.GetString(bytes, start, i - start)));
                    start = i + 1;
                }
            }
            return found;
        }

        private static JsonObject? Parse(string text)
        {
            try
            {
                return JsonNode.Parse(text) as JsonObject;
            }
            catch (JsonException)
            {
                return null;
            }
        }

        private static string Text(JsonObject record, string name) =>
            record.TryGetPropertyValue(name, out var node) && node is JsonValue v && v.TryGetValue<string>(out var s) ? s : "";

        private static (string Id, List<int> Rules)? ParseAudit(string text)
        {
            var root = Parse(text);
            if (root?["transaction"] is not JsonObject transaction
                || transaction["unique_id"] is not JsonValue idNode || !idNode.TryGetValue<string>(out var id)
                || !Request().IsMatch(id))
            {
                return null;
            }
            var rules = new List<int>();
            if (transaction["messages"] is JsonArray messages)
            {
                foreach (var message in messages)
                {
                    if (message?["details"]?["ruleId"] is not JsonValue rule || !rule.TryGetValue<string>(out var rid)
                        || !int.TryParse(rid, NumberStyles.AllowLeadingSign, CultureInfo.InvariantCulture, out var number))
                    {
                        return null;
                    }
                    rules.Add(number);
                }
            }
            return (id, rules);
        }

        private sealed class State
        {
            public long Audit { get; set; }
            public long Dispatch { get; set; }
            public long Seen { get; set; }
            public Dictionary<string, List<int>> Rules { get; set; } = new(StringComparer.Ordinal);
        }
    }
}
