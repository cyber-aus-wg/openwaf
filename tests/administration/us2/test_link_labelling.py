"""US2, TASK-PORT-02: external links are labelled, and the artwork is the supplied square PNG.

FR-003-05, PORT-02 ("External references are clearly identified"). Needs Hugo; a missing Hugo
is an error, not a skip. Synthetic guides only.
"""
import json
import re
import sys
import tempfile
import unittest
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FIXTURES = ROOT / "tests/administration/fixtures"
sys.path[:0] = [str(ROOT / "portal"), str(ROOT / "portal/recovery"), str(ROOT / "tools")]
import artwork  # noqa: E402
import build  # noqa: E402

LABEL = "(external website)"
META = json.loads((ROOT / "portal/data/components.json").read_text())
EXTENSION = json.loads((FIXTURES / "valid/extension-metadata.json").read_text())
EXTERNAL = re.compile(r"^(?:[a-z][a-z0-9+.-]*:)?//", re.IGNORECASE)


class Anchors(HTMLParser):
    """Every anchor of a page as (href, rel, target, text)."""

    def __init__(self):
        super().__init__()
        self.found, self._open = [], None

    def handle_starttag(self, tag, attrs):
        if tag == "a":
            self._open = [dict(attrs), ""]

    def handle_data(self, data):
        if self._open:
            self._open[1] += data

    def handle_endtag(self, tag):
        if tag == "a" and self._open:
            attrs, text = self._open
            self.found.append((attrs.get("href") or "", (attrs.get("rel") or "").split(),
                               attrs.get("target"), " ".join(text.split())))
            self._open = None


def anchors(html):
    parser = Anchors()
    parser.feed(html)
    return parser.found


def defects(html):
    """Reasons a page breaks the labelling rule; empty when it keeps it."""
    reasons = []
    for href, rel, target, text in anchors(html):
        if EXTERNAL.match(href):
            if not href.lower().startswith("https://"):
                reasons.append(f"{href}: external link is not HTTPS")
            if not text.endswith(LABEL):
                reasons.append(f"{href}: external link is not labelled")
            if not {"noopener", "noreferrer"} <= set(rel):
                reasons.append(f"{href}: external link keeps the opener or referrer")
        else:
            if LABEL in text:
                reasons.append(f"{href}: local link is labelled external")
            if target == "_blank":
                reasons.append(f"{href}: local link opens a new window")
    return reasons


class Rule(unittest.TestCase):
    """The checker itself: a positive control and each defect, before any page is judged."""

    def test_a_labelled_external_link_and_a_local_link_pass(self):
        page = ('<a href="https://example.org/" rel="noreferrer noopener">Reference (external website)</a>'
                '<a href="/docs/recovery/">Recovery</a><a href="#top">Top</a>')
        self.assertEqual(defects(page), [])

    def test_each_defect_is_named(self):
        for page, reason in (
                ('<a href="https://example.org/" rel="noreferrer noopener">Reference</a>', "not labelled"),
                ('<a href="https://example.org/">Reference (external website)</a>', "opener or referrer"),
                ('<a href="http://example.org/" rel="noreferrer noopener">R (external website)</a>', "not HTTPS"),
                ('<a href="//example.org/" rel="noreferrer noopener">R (external website)</a>', "not HTTPS"),
                ('<a href="/docs/">Guides (external website)</a>', "labelled external"),
                ('<a href="/docs/" target="_blank">Guides</a>', "new window")):
            with self.subTest(page=page):
                self.assertTrue(any(reason in found for found in defects(page)), defects(page))


class PublishedGuides(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.out = Path(folder.name) / "site"
        self.docs = Path(folder.name) / "docs"
        build.copy_tree(ROOT / "docs/administration", self.docs)
        build.copy_tree(FIXTURES / "valid/guides", self.docs)

    def publish(self):
        inventory = json.loads((FIXTURES / "valid/inventory-release-a.json").read_text())
        build.publish(inventory, {**META, "extension": EXTENSION}, self.docs, self.out, {"extension.openwaf.test"})
        return sorted((self.out / "current").rglob("*.html"))

    def test_every_published_page_keeps_the_rule(self):
        pages = self.publish()
        self.assertTrue(pages, "nothing was published")
        found = {str(page.relative_to(self.out)): defects(page.read_text()) for page in pages}
        self.assertEqual({page: reasons for page, reasons in found.items() if reasons}, {})

    def test_every_way_of_writing_an_external_link_is_labelled_or_removed(self):
        # Also the positive control: the shipped guides hold no external reference of their own
        # (the upstream link is in the menu), so the rule above would otherwise pass on nothing.
        guide = next(self.docs.rglob("*.md"))
        guide.write_text(guide.read_text() + "\n\n".join((
            "", "Inline [reference](https://inline.example.org/a).",
            "Autolink <https://autolink.example.org/b>.",
            "Bare https://bare.example.org/c in text.",
            "Reference [named][ref].",
            '<a href="https://raw.example.org/d">raw anchor</a>',
            "[ref]: https://reference.example.org/e", "")))
        pages = self.publish()
        html = "".join(page.read_text() for page in pages)
        self.assertEqual([reason for page in pages for reason in defects(page.read_text())], [])
        labelled = {href for href, _, _, text in anchors(html) if text.endswith(LABEL)}
        for host in ("inline", "autolink", "bare", "reference"):
            self.assertTrue(any(f"//{host}.example.org/" in href for href in labelled), host)
        self.assertNotIn("raw.example.org", html, "raw HTML anchors are not rendered")


class Catalogue(unittest.TestCase):
    """The Blazor menu and the setup cards, read from source: the browser suite needs the live stack."""

    LINK = re.compile(r"<(MudLink|a)\b(?P<attrs>[^>]*)>(?P<text>.*?)</\1>", re.DOTALL)

    def links(self):
        for path in sorted((ROOT / "src/CyberAus.OpenWAF.Web").rglob("*.razor")):
            if {"bin", "obj"} & set(path.parts):
                continue
            for match in self.LINK.finditer(path.read_text()):
                yield path.relative_to(ROOT), match["attrs"], " ".join(match["text"].split())

    def test_the_upstream_link_is_the_only_external_one_and_is_labelled(self):
        external = [(path, attrs, text) for path, attrs, text in self.links()
                    if re.search(r'href="(?:https?:)?//|\.Upstream\b', attrs, re.IGNORECASE)]
        self.assertEqual([str(path) for path, _, _ in external], ["src/CyberAus.OpenWAF.Web/Pages/Home.razor"])
        for path, attrs, text in external:
            self.assertTrue(text.endswith(LABEL), f"{path}: {text}")
            self.assertRegex(attrs, r'rel="[^"]*noreferrer[^"]*"')
            self.assertRegex(attrs, r'rel="[^"]*noopener[^"]*"')

    def test_no_local_link_is_labelled_external_or_leaves_the_window(self):
        for path, attrs, text in self.links():
            if ".Upstream" in attrs:
                continue
            with self.subTest(path=str(path), text=text):
                self.assertNotIn(LABEL, text)
                self.assertNotIn('Target="_blank"', attrs)

    def test_an_upstream_address_that_is_not_https_never_reaches_the_menu(self):
        inventory = json.loads((FIXTURES / "valid/inventory-release-a.json").read_text())
        for address in ("http://mudblazor.com/", "//mudblazor.com/", "javascript:alert(1)", ""):
            with self.subTest(address=address), tempfile.TemporaryDirectory() as folder:
                docs = Path(folder) / "docs"
                build.copy_tree(ROOT / "docs/administration", docs)
                build.copy_tree(FIXTURES / "valid/guides", docs)
                meta = {**META, "extension": EXTENSION, "portal": {**META["portal"], "upstream": address}}
                with self.assertRaises(build.Rejected) as refused:
                    build.publish(inventory, meta, docs, Path(folder) / "site", {"extension.openwaf.test"})
                self.assertIn("UNSAFE_LINK", str(refused.exception.reasons))


class Artwork(unittest.TestCase):
    """The supplied product logo is a square PNG, and every shipped copy is that file or derived from it."""

    def test_the_product_logo_is_a_square_png_large_enough_for_every_use(self):
        width, height, rows = artwork.read_png(ROOT / "artwork/logo.png")
        self.assertEqual(width, height)
        self.assertGreaterEqual(width, 512)
        self.assertEqual(len(rows), height)

    def test_the_derived_variants_are_reproduced_from_the_originals(self):
        with tempfile.TemporaryDirectory() as folder:
            copy = Path(folder)
            for name in ("logo.png", "cyber-aus-wg.png"):
                (copy / name).write_bytes((ROOT / "artwork" / name).read_bytes())
            original, artwork.ART = artwork.ART, copy
            try:
                artwork.dark_logo()
                artwork.badge()
            finally:
                artwork.ART = original
            for name in ("logo-dark.png", "cyber-aus-wg-badge.png"):
                self.assertEqual(artwork.read_png(copy / name), artwork.read_png(ROOT / "artwork" / name), name)

    def test_the_dark_variant_keeps_the_shape_of_the_original(self):
        _, _, light = artwork.read_png(ROOT / "artwork/logo.png")
        _, _, dark = artwork.read_png(ROOT / "artwork/logo-dark.png")
        self.assertEqual([row[3::4] for row in light], [row[3::4] for row in dark], "transparency differs")

    def test_the_published_portal_ships_the_same_files(self):
        with tempfile.TemporaryDirectory() as folder:
            docs, out = Path(folder) / "docs", Path(folder) / "site"
            build.copy_tree(ROOT / "docs/administration", docs)
            build.copy_tree(FIXTURES / "valid/guides", docs)
            inventory = json.loads((FIXTURES / "valid/inventory-release-a.json").read_text())
            build.publish(inventory, {**META, "extension": EXTENSION}, docs, out, {"extension.openwaf.test"})
            for name in ("logo.png", "logo-dark.png"):
                shipped = sorted((out / "current").rglob(name))
                self.assertTrue(shipped, f"{name} is not published")
                for copy in shipped:
                    self.assertEqual(copy.read_bytes(), (ROOT / "artwork" / name).read_bytes(), str(copy))

    def test_the_menu_and_guides_use_the_dark_variant_on_the_navy_bar_with_a_text_alternative(self):
        web = (ROOT / "src/CyberAus.OpenWAF.Web/CyberAus.OpenWAF.Web.csproj").read_text()
        for name in ("logo.png", "logo-dark.png"):
            self.assertIn(f'Include="../../artwork/{name}"', web)
        guides = (ROOT / "portal/hugo/layouts/_default/baseof.html").read_text()
        self.assertRegex(guides, r'<img src="\{\{ "logo-dark\.png" \| relURL \}\}" alt="OpenWAF"')


if __name__ == "__main__":
    unittest.main()
