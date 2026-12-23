using System.Text.Json.Nodes;
using CyberAus.OpenWAF;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Contracts;

// T022 (CON-08, FR-009-08). Expectations are hand-written in tests/consolidation/contracts/expected.json,
// never taken from the contract code. Round trips use the same bytes both ways.
public class OperationContractTests
{
    private static readonly string Folder = Path.Combine(TestRepository.Root, "tests", "consolidation", "contracts");

    private static JsonNode Expected() =>
        JsonNode.Parse(File.ReadAllText(Path.Combine(Folder, "expected.json")))!;

    public static IEnumerable<object[]> ValidCases()
    {
        foreach (var entry in Expected()["cases"]!.AsArray())
        {
            if (entry!["outcome"]!.GetValue<string>() == "valid")
            {
                yield return new object[] { entry["file"]!.GetValue<string>() };
            }
        }
    }

    public static IEnumerable<object[]> InvalidCases()
    {
        foreach (var entry in Expected()["cases"]!.AsArray())
        {
            if (entry!["outcome"]!.GetValue<string>() == "invalid")
            {
                yield return new object[] { entry["file"]!.GetValue<string>() };
            }
        }
    }

    [Theory]
    [MemberData(nameof(ValidCases))]
    public void ValidInputsRoundTripToTheSameDocument(string file)
    {
        var text = File.ReadAllText(Path.Combine(Folder, file));
        var read = OperationContract.Read(text);

        Assert.Empty(read.Issues);
        Assert.NotNull(read.Value);
        var written = JsonNode.Parse(OperationContract.Write(read.Value!));
        Assert.True(JsonNode.DeepEquals(JsonNode.Parse(text), written), "round trip changed the document");
    }

    [Theory]
    [MemberData(nameof(InvalidCases))]
    public void InvalidInputsReportTheExpectedFieldsAndCodes(string file)
    {
        var entry = Expected()["cases"]!.AsArray().Single(e => e!["file"]!.GetValue<string>() == file)!;
        var expected = entry["fields"]!.AsArray()
            .Select(f => $"{f!["field"]!.GetValue<string>()}:{f["code"]!.GetValue<string>()}")
            .OrderBy(s => s, StringComparer.Ordinal).ToArray();

        var read = OperationContract.Read(File.ReadAllText(Path.Combine(Folder, file)));

        Assert.Null(read.Value);
        var actual = read.Issues.Select(i => $"{i.Field}:{i.Code}")
            .OrderBy(s => s, StringComparer.Ordinal).ToArray();
        Assert.Equal(expected, actual);
    }

    [Fact]
    public void RefusalOutcomesMapToOneExitStatusAndHttpStatusEverywhere()
    {
        // The same outcome gives the same exit status for the CLI and the same status for HTTP.
        Assert.Equal(0, OperationExit.Code(OperationOutcome.Succeeded));
        Assert.Equal(2, OperationExit.Code(OperationOutcome.Invalid));
        Assert.Equal(3, OperationExit.Code(OperationOutcome.Denied));
        Assert.Equal(4, OperationExit.Code(OperationOutcome.Conflict));
        Assert.Equal(5, OperationExit.Code(OperationOutcome.Pending));
        Assert.Equal(6, OperationExit.Code(OperationOutcome.Unavailable));
        Assert.Equal(403, OperationExit.HttpStatus(OperationOutcome.Denied));
        Assert.Equal(409, OperationExit.HttpStatus(OperationOutcome.Conflict));
        Assert.Equal(422, OperationExit.HttpStatus(OperationOutcome.Invalid));
    }
}
