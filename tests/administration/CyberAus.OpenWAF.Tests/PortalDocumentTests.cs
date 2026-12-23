using System.Text.Json;
using Xunit;

namespace CyberAus.OpenWAF.Tests;

// Consumer side of the portal-entry contract: the same shared examples the
// Python validator is held to.
public class PortalDocumentTests
{
    private static readonly string Root = TestRepository.Root;

    public static IEnumerable<object[]> SharedExamples()
    {
        var folder = Path.Combine(Root, "tests/fixtures/portal-entry/v1");
        using var expected = JsonDocument.Parse(File.ReadAllText(Path.Combine(folder, "expected.json")));
        foreach (var item in expected.RootElement.GetProperty("cases").EnumerateArray())
        {
            yield return
            [
                item.GetProperty("file").GetString()!,
                item.GetProperty("expect").EnumerateArray().Select(code => code.GetString()!).ToArray(),
            ];
        }
    }

    [Theory]
    [MemberData(nameof(SharedExamples))]
    public void ReadReturnsTheExpectedVerdict(string file, string[] expected)
    {
        var json = File.ReadAllText(Path.Combine(Root, "tests/fixtures/portal-entry/v1", file));
        var result = PortalDocument.Read(json);
        Assert.Equal(expected, result.Reasons);
        Assert.Equal(expected.Length == 0, result.Document is not null);
    }

    [Theory]
    [InlineData("not json")]
    [InlineData("null")]
    public void ReadRefusesUnreadableInput(string json)
    {
        var result = PortalDocument.Read(json);
        Assert.Null(result.Document);
        Assert.NotEmpty(result.Reasons);
    }

    [Theory]
    [InlineData("//elsewhere.example.test/x")]
    [InlineData("https://console.example.test/?token=x")]
    [InlineData("http://console.example.test/")]
    public void IsSafeDestinationRefusesUnsafeLinks(string link) => Assert.False(PortalDocument.IsSafeDestination(link));
}
