"""The product logo stays visible on the backgrounds it is shown on.

WCAG exempts logotypes; this holds the logo to the 3:1 graphics level anyway.
"""
import sys
import unittest
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "tools"), str(Path(__file__).parent)]
import artwork  # noqa: E402
from test_palette_contrast import PLAN, contrast, palette  # noqa: E402


def main_colours(name):
    """Colours covering at least 1% of the opaque pixels."""
    _, _, rows = artwork.read_png(ROOT / "artwork" / name)
    counts = Counter(tuple((v & 0xF0) + 8 for v in row[x:x + 3])
                     for row in rows[::3] for x in range(0, len(row), 12) if row[x + 3] > 250)
    total = sum(counts.values())
    return {"#%02X%02X%02X" % c: n / total for c, n in counts.items() if n / total >= 0.01}


class Logo(unittest.TestCase):
    def assert_visible(self, colours, backgrounds):
        for background in backgrounds:
            for colour in colours:
                with self.subTest(colour=colour, background=background):
                    self.assertGreaterEqual(contrast(colour, background), 3.0)

    def test_dark_variant_on_every_dark_surface(self):
        theme = palette(PLAN)
        backgrounds = {theme["dark"][n] for n in ("Background", "Surface", "AppbarBackground", "DrawerBackground")}
        backgrounds |= {theme["light"]["AppbarBackground"], "#0D1117"}  # GitHub dark
        self.assert_visible(main_colours("logo-dark.png"), sorted(backgrounds))

    def test_original_main_colours_on_light_surfaces(self):
        theme = palette(PLAN)["light"]
        main = [c for c, share in main_colours("logo.png").items() if share >= 0.05]
        self.assert_visible(main, [theme["Background"], theme["Surface"]])


if __name__ == "__main__":
    unittest.main()
