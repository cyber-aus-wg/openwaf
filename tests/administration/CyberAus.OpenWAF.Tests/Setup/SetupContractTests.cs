using System.Text.Json;
using System.Text.Json.Nodes;
using Xunit;

namespace CyberAus.OpenWAF.Tests;

// WIZ-01: the draft, result and site contracts against examples written apart from them.
public class SetupContractTests
{
    private static readonly string SiteFolder = Path.Combine(TestRepository.Root, "tests/fixtures/site/v1");

    public static IEnumerable<object[]> DraftExamples() =>
        SetupFixtures.Cases(Path.Combine(SetupFixtures.Folder, "draft/v1/expected.json"));

    public static IEnumerable<object[]> SharedSiteExamples() =>
        SetupFixtures.Cases(Path.Combine(SiteFolder, "expected.json"));

    public static IEnumerable<object[]> ProjectionExamples() =>
        JsonNode.Parse(SetupFixtures.Projection)!["cases"]!.AsArray()
            .Select(item => new object[] { item!["name"]!.GetValue<string>() });

    [Theory]
    [MemberData(nameof(DraftExamples))]
    public void ReadDraftReturnsTheExpectedVerdict(string file, string[] expected)
    {
        var result = SetupRules.ReadDraft(SetupFixtures.Draft(file));
        Assert.Equal(expected, result.Codes);
        Assert.Equal(expected.Length == 0, result.Value is not null);
        Assert.DoesNotContain("synthetic-canary", JsonSerializer.Serialize(result.Issues));
    }

    [Theory]
    [InlineData("valid/site-a.json")]
    [InlineData("valid/site-b-system-trust.json")]
    [InlineData("valid/partial.json")]
    public void DraftRoundTripsInBothDirections(string file)
    {
        var json = SetupFixtures.Draft(file);
        var draft = SetupRules.ReadDraft(json).Value!;
        var written = SetupJson.Write(draft);
        Assert.True(SetupFixtures.SameJson(json, written), written);
        Assert.Equal(written, SetupJson.Write(SetupRules.ReadDraft(written).Value!));
    }

    [Theory]
    [MemberData(nameof(SharedSiteExamples))]
    public void ReadSiteAgreesWithTheSharedExamples(string file, string[] expected)
    {
        using var all = JsonDocument.Parse(File.ReadAllText(Path.Combine(SiteFolder, "expected.json")));
        var context = all.RootElement.GetProperty("cases").EnumerateArray()
            .Single(item => item.GetProperty("file").GetString() == file).GetProperty("context");
        var observed = context.Deserialize<SiteObservation>(new JsonSerializerOptions(JsonSerializerDefaults.Web));

        var result = SiteConfiguration.Read(File.ReadAllText(Path.Combine(SiteFolder, file)), observed);

        Assert.Equal(expected, result.Codes);
        Assert.Equal(expected.Length == 0, result.Value is not null);
    }

    [Fact]
    public void ProjectionOfTheValidDraftEqualsTheSharedSiteExample()
    {
        var draft = SetupRules.ReadDraft(SetupFixtures.Draft("valid/site-a.json")).Value!;

        var result = SetupProjection.ToSiteConfiguration(draft, Active(), "revision-b", SetupFixtures.Context());

        Assert.Empty(result.Issues);
        var shared = JsonNode.Parse(File.ReadAllText(Path.Combine(SiteFolder, "valid/candidate-b.json")))!;
        var site = JsonNode.Parse(SetupJson.Write(result.Value!))!;
        Assert.Equal("revision-b", site["revision"]!.GetValue<string>());
        Assert.Equal("revision-a", site["expectedActiveRevision"]!.GetValue<string>());
        // The fixture draft names the origin as the expected certificate name, as the shared site does.
        Assert.True(JsonNode.DeepEquals(shared["sites"]![0], site["sites"]![0]), site.ToJsonString());
    }

    [Theory]
    [MemberData(nameof(ProjectionExamples))]
    public void ProjectionRefusesWhatTheServerHasNotApproved(string name)
    {
        var all = JsonNode.Parse(SetupFixtures.Projection)!;
        var example = all["cases"]!.AsArray().Single(item => item!["name"]!.GetValue<string>() == name)!;
        var root = new JsonObject
        {
            ["context"] = all["context"]!.DeepClone(),
            ["inputs"] = JsonNode.Parse(SetupFixtures.Draft("valid/site-a.json"))!["inputs"]!.DeepClone(),
        };
        foreach (var (path, value) in example["set"]!.AsObject())
        {
            var parts = path.Split('.');
            var node = parts[..^1].Aggregate((JsonNode)root, (current, part) => current[part]!);
            node[parts[^1]] = value?.DeepClone();
        }
        var draft = SetupRules.ReadDraft(SetupFixtures.Draft("valid/site-a.json")).Value! with
        {
            Inputs = root["inputs"].Deserialize<SetupInputs>(new JsonSerializerOptions(JsonSerializerDefaults.Web)
            {
                Converters = { new System.Text.Json.Serialization.JsonStringEnumConverter() },
            })!,
        };

        var result = SetupProjection.ToSiteConfiguration(
            draft, Active(), "revision-b", SetupFixtures.Context(root["context"]!));

        Assert.Equal(example["expect"]!.AsArray().Select(code => code!.GetValue<string>()), result.Codes);
        Assert.Null(result.Value);
    }

    [Fact]
    public void ProjectionRefusesAHostnameAnotherSiteAlreadyServes()
    {
        var draft = SetupRules.ReadDraft(SetupFixtures.Draft("valid/site-a.json")).Value! with { SiteId = "site-c" };
        var result = SetupProjection.ToSiteConfiguration(draft, Active(), "revision-b", SetupFixtures.Context());
        Assert.Equal(["DUPLICATE_HOSTNAME"], result.Codes);
    }

    [Fact]
    public void ResultProjectionsRoundTripAndRejectUnknownMembers()
    {
        var at = new DateTimeOffset(2026, 12, 23, 0, 0, 0, TimeSpan.Zero);
        var digest = "sha256:" + new string('0', 64);
        var validation = new ValidationResult("1.0.0", "draft-" + new string('a', 32), 3, digest, "revision-a", "1", "1",
            at, at.AddMinutes(10), [new("configuration", CheckStatus.Passed, [])]);
        var operation = new ActivationOperation("1.0.0", "op-00000001", validation.DraftId, digest, "admin-a",
            "revision-a", "revision-b", ActivationPhase.Verified, RecoveryOutcome.None) { ObservedRevision = "revision-b" };
        var summary = new SetupSummary("1.0.0", validation.DraftId, 3, [new("certificate.reference", null, null, true)],
            ["/docs/"], [new("configuration", at)], ["Verify origin restrictions"]);

        AssertRoundTrip(validation);
        AssertRoundTrip(operation);
        AssertRoundTrip(summary);
    }

    [Theory]
    [InlineData("expiry")]
    [InlineData("no-checks")]
    [InlineData("duplicate-check")]
    [InlineData("unverified")]
    [InlineData("unsafe-link")]
    [InlineData("masked-value")]
    public void ResultProjectionsRefuseContradictions(string fault)
    {
        var at = new DateTimeOffset(2026, 12, 23, 0, 0, 0, TimeSpan.Zero);
        var digest = "sha256:" + new string('0', 64);
        var draftId = "draft-" + new string('a', 32);
        ValidationCheck check = new("configuration", CheckStatus.Passed, []);
        ValidationResult validation = new("1.0.0", draftId, 3, digest, "revision-a", "1", "1", at, at.AddMinutes(10), [check]);

        var codes = fault switch
        {
            "expiry" => SetupRules.Read<ValidationResult>(SetupJson.Write(validation with { ExpiresAt = at })).Codes,
            "no-checks" => SetupRules.Read<ValidationResult>(SetupJson.Write(validation with { Checks = [] })).Codes,
            "duplicate-check" => SetupRules.Read<ValidationResult>(
                SetupJson.Write(validation with { Checks = [check, check] })).Codes,
            "unverified" => SetupRules.Read<ActivationOperation>(SetupJson.Write(new ActivationOperation("1.0.0",
                "op-00000001", draftId, digest, "admin-a", "revision-a", "revision-b", ActivationPhase.Verified,
                RecoveryOutcome.None))).Codes,
            "unsafe-link" => SetupRules.Read<SetupSummary>(SetupJson.Write(new SetupSummary("1.0.0", draftId, 3, [],
                ["https://console.example.test/?token=synthetic-canary"], [], []))).Codes,
            _ => SetupRules.Read<SetupSummary>(SetupJson.Write(new SetupSummary("1.0.0", draftId, 3,
                [new("certificate.reference", "secret:tls/a", "secret:tls/b", true)], [], [], []))).Codes,
        };

        Assert.NotEmpty(codes);
    }

    [Fact]
    public void OnlyACurrentCompletePassPermitsActivation()
    {
        var draft = SetupRules.ReadDraft(SetupFixtures.Draft("valid/site-a.json")).Value!;
        var at = new DateTimeOffset(2026, 12, 23, 0, 0, 0, TimeSpan.Zero);
        var pass = new ValidationResult("1.0.0", draft.DraftId, draft.DraftVersion, draft.ContentDigest, "revision-a",
            "1", "1", at, at.AddMinutes(10), [new("configuration", CheckStatus.Passed, [])]);

        Assert.True(pass.IsCurrentPass(draft, "revision-a", "1", "1", at));
        Assert.False(pass.IsCurrentPass(draft, "revision-c", "1", "1", at));
        Assert.False(pass.IsCurrentPass(draft, "revision-a", "2", "1", at));
        Assert.False(pass.IsCurrentPass(draft, "revision-a", "1", "1", at.AddMinutes(10)));
        Assert.False(pass.IsCurrentPass(draft with { DraftVersion = 4 }, "revision-a", "1", "1", at));
        Assert.False((pass with { Checks = [new("audit", CheckStatus.Inconclusive, [])] })
            .IsCurrentPass(draft, "revision-a", "1", "1", at));
    }

    internal static SiteConfiguration? Active()
    {
        var shared = SiteConfiguration.Read(File.ReadAllText(Path.Combine(SiteFolder, "valid/candidate-b.json"))).Value!;
        return shared with { Revision = "revision-a", ExpectedActiveRevision = "none" };
    }

    private static void AssertRoundTrip<T>(T value) where T : class
    {
        var written = SetupJson.Write(value);
        var read = SetupRules.Read<T>(written);
        Assert.Empty(read.Issues);
        Assert.Equal(written, SetupJson.Write(read.Value!));
        Assert.Equal(["SCHEMA"], SetupRules.Read<T>(written[..^1] + ",\"token\":\"x\"}").Codes);
    }
}
