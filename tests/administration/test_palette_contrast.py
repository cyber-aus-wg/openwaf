"""The proposed theme meets WCAG 2.2 AA contrast in both modes (UI-01, colour).

Reads the palette table in the 003 plan. This checks the proposed values only;
the rendered portal must still be measured when it exists. Disabled controls
and purely decorative dividers are exempt under WCAG and are not checked.
"""
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PLAN = ROOT / "specs/003-administration/plan.md"
COPY = ROOT / "design/OpenWAF-implementation-plan.md"
ACCENTS = ("Primary", "Secondary", "Tertiary", "Info", "Success", "Warning", "Error")
CANVASES = ("Background", "BackgroundGray", "Surface", "TableStriped", "TableHover")


def palette(path):
    rows = re.findall(r"(?m)^\| (\w+) \| (#[0-9A-Fa-f]{6}) \| (#[0-9A-Fa-f]{6}) \|", path.read_text())
    return {mode: {name: values[i] for name, *values in rows} for i, mode in enumerate(("light", "dark"))}


def luminance(colour):
    channels = (int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5))
    r, g, b = (c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4 for c in channels)
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(one, two):
    light, dark = sorted((luminance(one), luminance(two)), reverse=True)
    return (light + 0.05) / (dark + 0.05)


def pairs():
    """(foreground, background, minimum ratio)."""
    for accent in ACCENTS:
        for shade in ("", "Darken", "Lighten"):
            yield f"{accent}ContrastText", accent + shade, 4.5
        for canvas in CANVASES:
            yield accent, canvas, 4.5          # links, text and outlined buttons
    for canvas in CANVASES:
        yield "TextPrimary", canvas, 4.5
        yield "TextSecondary", canvas, 4.5
        yield "ActionDefault", canvas, 3.0     # icons
        yield "LinesInputs", canvas, 3.0       # input boundaries
    yield "DarkContrastText", "Dark", 4.5
    yield "DrawerText", "DrawerBackground", 4.5
    yield "DrawerIcon", "DrawerBackground", 3.0
    yield "AppbarText", "AppbarBackground", 4.5


class Contrast(unittest.TestCase):
    def test_known_ratios(self):
        self.assertAlmostEqual(contrast("#000000", "#FFFFFF"), 21.0, places=2)
        self.assertAlmostEqual(contrast("#777777", "#FFFFFF"), 4.48, places=2)

    def test_every_pair_in_both_modes(self):
        for mode, colours in palette(PLAN).items():
            for front, back, minimum in pairs():
                with self.subTest(mode=mode, pair=f"{front} on {back}"):
                    ratio = contrast(colours[front], colours[back])
                    self.assertGreaterEqual(round(ratio, 2), minimum, f"{colours[front]} on {colours[back]}")

    def test_the_design_copy_of_the_table_agrees(self):
        self.assertEqual(palette(PLAN), palette(COPY))


if __name__ == "__main__":
    unittest.main()
