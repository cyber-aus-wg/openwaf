using System.Globalization;
using System.Text.RegularExpressions;
using CyberAus.OpenWAF.Web;
using MudBlazor;
using MudBlazor.Utilities;
using Xunit;

namespace CyberAus.OpenWAF.Tests;

public partial class ThemeTests
{
    [Fact]
    public void CreateThemeMatchesEveryRowOfTheApprovedPalette()
    {
        var theme = OpenWafTheme.CreateTheme();
        var plan = File.ReadAllLines(Path.Combine(TestRepository.Root, "specs/003-administration/plan.md"));
        var rows = plan.Select(line => Row().Match(line)).Where(match => match.Success).ToList();
        Assert.True(rows.Count >= 60, $"only {rows.Count} palette rows were read");

        var wrong = new List<string>();
        foreach (var row in rows)
        {
            var name = row.Groups["name"].Value;
            foreach (var (mode, palette) in new (string, Palette)[] { ("light", theme.PaletteLight), ("dark", theme.PaletteDark) })
            {
                var expected = row.Groups[mode].Value.Trim();
                var actual = typeof(Palette).GetProperty(name)?.GetValue(palette);
                var same = actual switch
                {
                    MudColor colour => colour == new MudColor(expected),
                    double number => number == double.Parse(expected, CultureInfo.InvariantCulture),
                    // MudBlazor hands the derived shades back in rgb() form.
                    string text => new MudColor(text) == new MudColor(expected),
                    _ => false,
                };
                if (!same)
                {
                    wrong.Add($"{mode} {name}: expected {expected}, got {actual ?? "no such property"}");
                }
            }
        }
        Assert.Empty(wrong);
    }

    [GeneratedRegex(@"^\| (?<name>[A-Z][A-Za-z]+) \| (?<light>(#|rgba|[0-9])[^|]*) \| (?<dark>[^|]+) \|")]
    private static partial Regex Row();
}
