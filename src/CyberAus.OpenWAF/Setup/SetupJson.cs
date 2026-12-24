using System.Globalization;
using System.Text.Encodings.Web;
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.Json.Serialization;
using System.Text.RegularExpressions;

namespace CyberAus.OpenWAF;

/// <summary>
/// The one serialisation of the setup contracts, used by browser and server alike. Reading is strict:
/// no unknown, repeated or null members, no numbers as text, and no secret values.
/// </summary>
public static partial class SetupJson
{
    public const string SchemaVersion = "1.0.0";

    private const int Limit = 64 * 1024;
    private const int TextLimit = 512;

    private static readonly JsonSerializerOptions Options = new(JsonSerializerDefaults.Web)
    {
        PropertyNameCaseInsensitive = false,
        UnmappedMemberHandling = JsonUnmappedMemberHandling.Disallow,
        NumberHandling = JsonNumberHandling.Strict,
        RespectNullableAnnotations = true,
        AllowDuplicateProperties = false,
        DefaultIgnoreCondition = JsonIgnoreCondition.WhenWritingNull,
        Encoder = JavaScriptEncoder.UnsafeRelaxedJsonEscaping,
        Converters =
        {
            new JsonStringEnumConverter(JsonNamingPolicy.KebabCaseLower, allowIntegerValues: false),
            new UtcTimeConverter(),
        },
    };

    public static string Write<T>(T value) => JsonSerializer.Serialize(value, Options);

    /// <summary>One member of a request body under the same strict rules. Throws JsonException when it does not fit.</summary>
    public static T? ReadMember<T>(JsonNode? node) where T : class => node?.Deserialize<T>(Options);

    /// <summary>Members sorted by name, no white space: the form that content digests cover.</summary>
    internal static string WriteCanonical<T>(T value) =>
        Sort(JsonSerializer.SerializeToNode(value, Options))!.ToJsonString(Options);

    internal static SetupReadResult<T> Read<T>(string json, Func<T, IEnumerable<FieldIssue>> check) where T : class
    {
        if (json.Length > Limit)
        {
            return Refused<T>("$", "SCHEMA");
        }
        T? value;
        List<FieldIssue> issues = [];
        try
        {
            using var parsed = JsonDocument.Parse(json, new JsonDocumentOptions { AllowDuplicateProperties = false });
            var root = parsed.RootElement;
            if (root.ValueKind != JsonValueKind.Object)
            {
                return Refused<T>("$", "SCHEMA");
            }
            if (!root.TryGetProperty("schemaVersion", out var version)
                || version.ValueKind != JsonValueKind.String || version.GetString() != SchemaVersion)
            {
                return Refused<T>("schemaVersion", "UNSUPPORTED_VERSION");
            }
            Scan(root, "", issues);
            // A secret is reported as such even where the document is also malformed.
            if (issues.Any(issue => issue.Code == "SECRET_BEARING"))
            {
                return new(null, issues);
            }
            value = root.Deserialize<T>(Options);
        }
        catch (JsonException)
        {
            return Refused<T>("$", "SCHEMA");
        }
        if (value is null || issues.Count > 0)
        {
            return new(null, issues.Count > 0 ? issues : [new("$", "SCHEMA")]);
        }
        issues.AddRange(check(value));
        return new(issues.Count == 0 ? value : null, issues);
    }

    private static SetupReadResult<T> Refused<T>(string field, string code) where T : class =>
        new(null, [new(field, code)]);

    private static void Scan(JsonElement element, string path, List<FieldIssue> issues)
    {
        switch (element.ValueKind)
        {
            case JsonValueKind.Object:
                foreach (var member in element.EnumerateObject())
                {
                    Scan(member.Value, path.Length == 0 ? member.Name : $"{path}.{member.Name}", issues);
                }
                break;
            case JsonValueKind.Array:
                foreach (var item in element.EnumerateArray())
                {
                    if (item.ValueKind == JsonValueKind.Null)
                    {
                        issues.Add(new(path, "SCHEMA"));
                    }
                    Scan(item, path, issues);
                }
                break;
            case JsonValueKind.String:
                var text = element.GetString()!;
                if (SecretValue().IsMatch(text))
                {
                    issues.Add(new(path, "SECRET_BEARING"));
                }
                else if (text.Length > TextLimit)
                {
                    issues.Add(new(path, "SCHEMA"));
                }
                break;
        }
    }

    private static JsonNode? Sort(JsonNode? node) => node switch
    {
        JsonObject map => new JsonObject(map.OrderBy(member => member.Key, StringComparer.Ordinal)
            .Select(member => KeyValuePair.Create(member.Key, Sort(member.Value)))),
        JsonArray list => new JsonArray([.. list.Select(Sort)]),
        _ => node?.DeepClone(),
    };

    // Key material, URL credentials and name=value secrets. A "secret:" reference is not one.
    [GeneratedRegex(@"-----BEGIN|PRIVATE KEY|://[^/\s]*@|(password|passwd|token|secret|api[-_]?key)\s*(=|:\s)\s*\S",
        RegexOptions.IgnoreCase)]
    private static partial Regex SecretValue();

    private sealed class UtcTimeConverter : JsonConverter<DateTimeOffset>
    {
        private const string Format = "yyyy-MM-dd'T'HH:mm:ss'Z'";

        public override DateTimeOffset Read(ref Utf8JsonReader reader, Type type, JsonSerializerOptions options) =>
            reader.TokenType == JsonTokenType.String && DateTimeOffset.TryParseExact(reader.GetString(), Format,
                CultureInfo.InvariantCulture, DateTimeStyles.AssumeUniversal, out var time)
                ? time
                : throw new JsonException();

        public override void Write(Utf8JsonWriter writer, DateTimeOffset value, JsonSerializerOptions options) =>
            writer.WriteStringValue(value.UtcDateTime.ToString(Format, CultureInfo.InvariantCulture));
    }
}
