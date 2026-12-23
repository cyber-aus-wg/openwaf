#nullable enable
using System.Text.Json;
using System.Text.Json.Nodes;

namespace CyberAus.OpenWAF.Tests.RuleUpdates;

/// <summary>Locates the shared rule-update fixture corpus by walking up from the test binary.</summary>
internal static class RuleFixtures
{
    private static readonly Lazy<string> Root = new(FindRoot);

    public static string Path(string relative) => System.IO.Path.Combine(Root.Value, relative);

    public static string Text(string relative) => File.ReadAllText(Path(relative));

    public static JsonNode Node(string relative) => JsonNode.Parse(Text(relative))!;

    private static string FindRoot()
    {
        var folder = new DirectoryInfo(AppContext.BaseDirectory);
        while (folder is not null)
        {
            var candidate = System.IO.Path.Combine(folder.FullName, "tests", "fixtures", "rule-updates");
            if (Directory.Exists(candidate))
            {
                return candidate;
            }
            folder = folder.Parent;
        }
        throw new DirectoryNotFoundException("tests/fixtures/rule-updates was not found above the test binary");
    }
}
