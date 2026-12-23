using System.Text.Json;
using System.Text.Json.Nodes;

namespace CyberAus.OpenWAF.Tests;

internal static class SetupFixtures
{
    public static string Folder { get; } = Path.Combine(TestRepository.Root, "tests/006-wizard/fixtures");

    public static string Draft(string file) => File.ReadAllText(Path.Combine(Folder, "draft/v1", file));

    public static string Projection => File.ReadAllText(Path.Combine(Folder, "projection.json"));

    public static SetupContext Context(JsonNode context) =>
        context.Deserialize<SetupContext>(new JsonSerializerOptions(JsonSerializerDefaults.Web))!;

    public static SetupContext Context() => Context(JsonNode.Parse(Projection)!["context"]!);

    public static IEnumerable<object[]> Cases(string expectedFile)
    {
        using var expected = JsonDocument.Parse(File.ReadAllText(expectedFile));
        foreach (var item in expected.RootElement.GetProperty("cases").EnumerateArray())
        {
            yield return
            [
                item.GetProperty("file").GetString()!,
                item.GetProperty("expect").EnumerateArray().Select(code => code.GetString()!).ToArray(),
            ];
        }
    }

    public static bool SameJson(string expected, string actual) =>
        JsonNode.DeepEquals(JsonNode.Parse(expected), JsonNode.Parse(actual));
}
