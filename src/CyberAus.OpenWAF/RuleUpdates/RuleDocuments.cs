#nullable enable
using System.Text.Json;
using System.Text.Json.Nodes;
using System.Text.Json.Serialization;

namespace CyberAus.OpenWAF;

/// <summary>Reads and writes rule-update documents. Shared by the host, the API and the tests.</summary>
public static class RuleDocuments
{
    // Undeclared properties are refused, as the shared schemas require.
    private static readonly JsonSerializerOptions Options = new(JsonSerializerDefaults.Web)
    {
        WriteIndented = true,
        UnmappedMemberHandling = JsonUnmappedMemberHandling.Disallow,
    };

    /// <summary>Returns the document, or no value and the reason SCHEMA when it is malformed.</summary>
    public static (T? Value, IReadOnlyList<string> Reasons) Read<T>(string json)
    {
        try
        {
            return (JsonSerializer.Deserialize<T>(json, Options), Array.Empty<string>());
        }
        catch (JsonException)
        {
            return (default, new[] { "SCHEMA" });
        }
    }

    public static JsonNode Write<T>(T value) =>
        JsonSerializer.SerializeToNode(value, Options)!;
}
