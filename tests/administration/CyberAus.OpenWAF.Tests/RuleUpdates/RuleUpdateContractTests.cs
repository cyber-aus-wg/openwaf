#nullable enable
using System.Text.Json.Nodes;
using CyberAus.OpenWAF;
using Xunit;

namespace CyberAus.OpenWAF.Tests.RuleUpdates;

// T005 (RULE-01, FR-008-01). Expectations come from tests/fixtures/rule-updates/expected-reasons.json,
// written by hand, never from the validator's output.
public class RuleUpdateContractTests
{
    private static readonly RuleProviderRecord KnownProvider =
        RuleDocuments.Read<RuleProviderRecord>(RuleFixtures.Text("provider/owasp-crs.json")).Value!;

    private static readonly IReadOnlyList<RuleProviderRecord> Known = new[] { KnownProvider };

    public static IEnumerable<object[]> ExpectedCases()
    {
        foreach (var entry in RuleFixtures.Node("expected-reasons.json")["cases"]!.AsArray())
        {
            var reasons = entry!["reasons"]!.AsArray().Select(r => r!.GetValue<string>())
                .OrderBy(r => r, StringComparer.Ordinal).ToArray();
            yield return new object[] { entry["file"]!.GetValue<string>(), entry["kind"]!.GetValue<string>(), reasons };
        }
    }

    [Theory]
    [MemberData(nameof(ExpectedCases))]
    public void FixtureProducesTheExpectedReasons(string file, string kind, string[] expected)
    {
        var actual = Reasons(file, kind).OrderBy(r => r, StringComparer.Ordinal).ToArray();
        Assert.Equal(expected, actual);
    }

    [Theory]
    [InlineData("provider/owasp-crs.json")]
    [InlineData("settings/default.json")]
    [InlineData("settings/disconnected.json")]
    [InlineData("request/canonical.json")]
    public void SupportedFixturesRoundTripUnchanged(string file)
    {
        var original = RuleFixtures.Node(file);
        var written = file switch
        {
            "provider/owasp-crs.json" => RuleDocuments.Write(RuleDocuments.Read<RuleProviderRecord>(RuleFixtures.Text(file)).Value!),
            "request/canonical.json" => RuleDocuments.Write(RuleDocuments.Read<RuleVersionRequest>(RuleFixtures.Text(file)).Value!),
            _ => RuleDocuments.Write(RuleDocuments.Read<RuleSettingsRecord>(RuleFixtures.Text(file)).Value!),
        };
        Assert.True(JsonNode.DeepEquals(original, written), written.ToJsonString());
    }

    [Fact]
    public void UndeclaredPropertyIsRejectedAsSchema()
    {
        const string json = """
            {"schemaVersion":"1.0.0","provider":"owasp-crs","collection":"crs",
             "source":{"kind":"github-releases","repository":"coreruleset/coreruleset"},
             "trust":{"keyring":"owasp-crs-signers","fingerprint":"0123456789abcdef0123456789abcdef01234567"},
             "surprise":true}
            """;
        var (_, reasons) = RuleDocuments.Read<RuleProviderRecord>(json);
        Assert.Contains("SCHEMA", reasons);
    }

    [Fact]
    public void UnsupportedSchemaVersionIsRejected()
    {
        var request = new RuleVersionRequest("2.0.0", "owasp-crs", "4.25.2");
        Assert.Contains("UNSUPPORTED_VERSION", RuleUpdateValidator.ValidateRequest(request, Known));
    }

    [Fact]
    public void FixtureLocalProviderIsAcceptedOnlyInTestScope()
    {
        var fake = new RuleProviderRecord("1.0.0", "fixture-crs-copy", "crs-copy",
            new RuleSource("fixture-local", "fixture/crs-copy"),
            new RuleTrustReference("fixture-signers", "fedcba9876543210fedcba9876543210fedcba98"));
        Assert.Empty(RuleUpdateValidator.ValidateProvider(fake, testScope: true));
        Assert.Equal(new[] { "UNAPPROVED_SOURCE" }, RuleUpdateValidator.ValidateProvider(fake, testScope: false));
    }

    private static IEnumerable<string> Reasons(string file, string kind)
    {
        switch (kind)
        {
            case "provider":
            {
                var (value, reasons) = RuleDocuments.Read<RuleProviderRecord>(RuleFixtures.Text(file));
                return reasons.Count > 0 ? reasons : RuleUpdateValidator.ValidateProvider(value!, testScope: false);
            }
            case "registry":
            {
                var (value, reasons) = RuleDocuments.Read<RuleRegistry>(RuleFixtures.Text(file));
                return reasons.Count > 0 ? reasons : RuleUpdateValidator.ValidateRegistry(value!);
            }
            case "settings":
            {
                var (value, reasons) = RuleDocuments.Read<RuleSettingsRecord>(RuleFixtures.Text(file));
                return reasons.Count > 0 ? reasons : RuleUpdateValidator.ValidateSettings(value!, Known);
            }
            case "request":
            {
                var (value, reasons) = RuleDocuments.Read<RuleVersionRequest>(RuleFixtures.Text(file));
                return reasons.Count > 0 ? reasons : RuleUpdateValidator.ValidateRequest(value!, Known);
            }
            default:
                throw new ArgumentException($"unknown fixture kind {kind}");
        }
    }
}
