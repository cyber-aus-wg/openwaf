using System.Diagnostics;
using System.Text.Json.Nodes;
using Xunit;

namespace CyberAus.OpenWAF.Tests.Cli;

// T027 and T028 (CON-10, FR-009-10). Each case runs the real CLI process with a grant file, a revision file
// and an audit file written for that case. Expectations come from tests/consolidation/adapters/cli-cases.json.
// Evidence folders are new per run and are never overwritten.
public class CliProcessTests
{
    private static readonly string Fixture = Path.Combine(
        TestRepository.Root, "tests", "consolidation", "adapters", "cli-cases.json");

    private static readonly string Cli = Path.Combine(AppContext.BaseDirectory, "openwaf.dll");

    public static IEnumerable<object[]> Cases()
    {
        foreach (var entry in JsonNode.Parse(File.ReadAllText(Fixture))!["cases"]!.AsArray())
        {
            yield return new object[] { entry!["name"]!.GetValue<string>() };
        }
    }

    [Theory]
    [MemberData(nameof(Cases))]
    public async Task RealProcessMatchesTheHandWrittenExitOutcomeAndAudit(string name)
    {
        var document = JsonNode.Parse(File.ReadAllText(Fixture))!;
        var entry = document["cases"]!.AsArray().Single(c => c!["name"]!.GetValue<string>() == name)!;
        var run = Path.Combine(TestRepository.Root, "evidence", "009-consolidation", "cli-runs",
            name + "-" + DateTime.UtcNow.ToString("yyyyMMddHHmmssfff"));
        Directory.CreateDirectory(run);

        var grantFile = Path.Combine(run, "grant.json");
        var grantScope = entry["grant"]?.GetValue<string>();
        var expires = entry["expired"]?.GetValue<bool>() == true ? "2020-12-23T09:00:00Z" : "2099-12-23T18:00:00Z";
        if (grantScope is not null)
        {
            File.WriteAllText(grantFile, new JsonObject
            {
                ["subject"] = "operator-example",
                ["scopes"] = new JsonArray(grantScope),
                ["expiresAt"] = expires,
            }.ToJsonString());
        }
        var revisionFile = Path.Combine(run, "revision");
        File.WriteAllText(revisionFile, document["revision"]!.GetValue<string>());
        var auditFile = Path.Combine(run, "audit.jsonl");
        var state = Path.Combine(run, "state");

        var start = new ProcessStartInfo("dotnet")
        {
            RedirectStandardOutput = true,
            RedirectStandardError = true,
            UseShellExecute = false,
        };
        start.ArgumentList.Add(Cli);
        foreach (var arg in entry["args"]!.AsArray())
        {
            start.ArgumentList.Add(arg!.GetValue<string>().Replace("{grant}", grantFile, StringComparison.Ordinal));
        }
        start.Environment["OPENWAF_AUDIT_FILE"] = auditFile;
        start.Environment["OPENWAF_STATE_DIR"] = state;
        start.Environment["OPENWAF_CURRENT_REVISION_FILE"] = revisionFile;

        using var process = Process.Start(start)!;
        var stdout = await process.StandardOutput.ReadToEndAsync();
        var stderr = await process.StandardError.ReadToEndAsync();
        await process.WaitForExitAsync();
        File.WriteAllText(Path.Combine(run, "stdout.json"), stdout);
        File.WriteAllText(Path.Combine(run, "stderr.txt"), stderr);

        Assert.Equal(entry["exit"]!.GetValue<int>(), process.ExitCode);
        var auditLines = File.Exists(auditFile) ? File.ReadAllLines(auditFile).Count(l => l.Length > 0) : 0;
        Assert.Equal(entry["auditLines"]!.GetValue<int>(), auditLines);

        if (entry["outcome"] is { } outcome)
        {
            var result = JsonNode.Parse(stdout)!;
            Assert.Equal(outcome.GetValue<string>(), result["outcome"]!.GetValue<string>());
            if (entry["observedRevision"] is { } observed)
            {
                Assert.Equal(observed.GetValue<string>(), result["observedRevision"]!.GetValue<string>());
            }
            // Responses disclose no grant file path or audit path.
            Assert.DoesNotContain(grantFile, stdout, StringComparison.Ordinal);
            Assert.DoesNotContain(auditFile, stdout, StringComparison.Ordinal);
        }
    }
}
