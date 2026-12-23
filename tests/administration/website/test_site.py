"""Public website: served as Pages serves it, under /openwaf/, without a browser.

Needs the pinned Hugo for the reproducibility check.
"""
import functools
import re
import subprocess
import sys
import tempfile
import threading
import unittest
import urllib.parse
import urllib.request
from html.parser import HTMLParser
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs"
BASE = "https://cyber-aus-wg.github.io/openwaf/"
GROUP = "https://www.linkedin.com/groups/40991368/"
GENERATED = (ROOT / "website/generated.txt").read_text().split()
HTML = [f for f in GENERATED if f.endswith(".html")]


class Page(HTMLParser):
    def __init__(self, text):
        super().__init__()
        self.links, self.images, self.ids, self.tags, self.anchors = [], [], set(), [], []
        self.title, self.description, self.canonical, self.text = "", "", "", []
        self._open = []
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.append(tag)
        self._open.append(tag)
        if "id" in a:
            self.ids.add(a["id"])
        if tag == "a":
            self.anchors.append(a)
            self.links.append(a.get("href", ""))
        elif tag == "img" or tag == "image":
            self.images.append(a)
            self.links.append(a.get("src") or a.get("href"))
        elif tag == "link":
            self.links.append(a["href"])
            if a.get("rel") == "canonical":
                self.canonical = a["href"]
        elif tag == "meta" and a.get("name") == "description":
            self.description = a["content"]

    def handle_data(self, data):
        if self._open and self._open[-1] == "title":
            self.title += data
        self.text.append(data)

    def handle_endtag(self, tag):
        self._open = self._open[:-1]


class Quiet(SimpleHTTPRequestHandler):
    extensions_map = {**SimpleHTTPRequestHandler.extensions_map, ".md": "text/markdown", ".txt": "text/plain"}

    def log_message(self, *args):
        pass


class Site(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        (Path(folder.name) / "openwaf").symlink_to(DOCS)
        server = ThreadingHTTPServer(("127.0.0.1", 0), functools.partial(Quiet, directory=folder.name))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        cls.addClassCleanup(server.server_close)
        cls.addClassCleanup(server.shutdown)
        cls.origin = f"http://127.0.0.1:{server.server_address[1]}"
        cls.cache = {}

    def fetch(self, path):
        if path not in self.cache:
            with urllib.request.urlopen(f"{self.origin}{path}", timeout=10) as response:
                self.assertEqual(urllib.parse.urlparse(response.url).path, path, "unexpected redirect")
                self.cache[path] = (response.headers.get_content_type(), response.read())
        return self.cache[path]

    def page(self, name):
        path = "/openwaf/" + name.removesuffix("index.html")
        kind, body = self.fetch(path)
        self.assertEqual(kind, "text/html", path)
        return path, Page(body.decode())

    def follow(self, source, link, pages):
        """Resolve a link from a served page or file; check target and fragment."""
        if link.startswith(BASE):
            link = "/openwaf/" + link[len(BASE):]
        elif re.match(r"[a-z]+:", link):
            return
        url = urllib.parse.urlparse(urllib.parse.urljoin(f"{self.origin}{source}", link))
        self.assertTrue(url.path.startswith("/openwaf/"), f"{source}: {link} leaves the site")
        kind, body = self.fetch(url.path)
        if url.fragment and kind == "text/html":
            self.assertIn(url.fragment, Page(body.decode()).ids, f"{source}: {link}")

    def test_docs_holds_the_current_build(self):
        done = subprocess.run([sys.executable, str(ROOT / "website/build.py"), "--check"],
                              capture_output=True, text=True, timeout=300)
        self.assertEqual(done.returncode, 0, done.stderr)

    def test_every_page_has_identity_structure_and_working_links(self):
        titles = {}
        for name in HTML:
            path, page = self.page(name)
            self.assertEqual(page.tags.count("h1"), 1, path)
            self.assertNotIn("script", page.tags, path)
            self.assertTrue(page.description and page.title, path)
            self.assertEqual(page.canonical, BASE + path.removeprefix("/openwaf/"), path)
            self.assertNotIn(page.title, titles, f"{path} and {titles.get(page.title)}")
            titles[page.title] = path
            self.assertNotIn("{{", "".join(page.text), path)
            for link in page.links:
                self.assertFalse(link.startswith("/"), f"{path}: host-root link {link}")
                self.follow(path, link, HTML)
            home = [a for a in page.anchors if a.get("aria-label") == "OpenWAF home"]
            self.assertEqual(len(home), 1, path)
            publisher = [a for a in page.anchors if a.get("aria-label") == "CyberAus on LinkedIn"]
            self.assertEqual([a["href"] for a in publisher], [GROUP], path)
            self.assertIn("Published by", "".join(page.text), path)
            self.assertTrue(any(i.get("src", "").endswith("brand/cyberaus-logo.png") for i in page.images), path)

    def test_images_state_their_size(self):
        for name in HTML:
            for image in self.page(name)[1].images:
                if "src" in image:
                    self.assertTrue(image.get("width") and image.get("height") and "alt" in image, (name, image))

    def test_one_homepage_and_the_old_guide_addresses_remain(self):
        for kept in ("index.html", "getting-started.html", "test-vm.html", "protection/index.html",
                     "guides/index.html", "about/index.html", "deployment/index.html"):
            self.assertIn(kept, GENERATED)
        self.assertFalse((DOCS / "index.md").exists())

    def test_home_explains_without_a_browser(self):
        _, page = self.page("index.html")
        text = " ".join("".join(page.text).split())
        for phrase in ("In development", "reverse proxy", "ModSecurity", "Planned features",
                       "Administrators manage OpenWAF over a separate private connection"):
            self.assertIn(phrase, text)
        for anchor in ("features", "block-attacks", "several-sites", "why-blocked", "exceptions",
                       "private-administration", "recover"):
            self.assertIn(anchor, page.ids)
        self.assertEqual(text.count("How it works."), 6)

    def test_deployment_has_three_described_layouts(self):
        _, page = self.page("deployment/index.html")
        self.assertLessEqual({"two-interfaces", "one-interface", "three-interfaces", "check", "where-it-runs"}, page.ids)
        self.assertEqual(page.tags.count("svg"), 3)
        self.assertEqual("".join(page.text).count("the diagram in words"), 3)
        self.assertIn("illustrative", "".join(page.text))

    def test_about_links_the_group_in_text_and_artwork(self):
        _, page = self.page("about/index.html")
        self.assertGreaterEqual(page.links.count(GROUP), 4)
        self.assertIn("Visit the CyberAus LinkedIn group", "".join(page.text))

    def test_llms_index_and_markdown_copies(self):
        kind, body = self.fetch("/openwaf/llms.txt")
        self.assertEqual(kind, "text/plain")
        links = re.findall(r"\]\((https?://[^)]+)\)", body.decode())
        self.assertIn(GROUP, links)
        for link in links:
            self.follow("/openwaf/llms.txt", link, HTML)
        markdown = [f for f in GENERATED if f.startswith("markdown/")]
        self.assertGreaterEqual(len(markdown), len(HTML))
        for name in markdown:
            path = f"/openwaf/{name}"
            kind, body = self.fetch(path)
            self.assertEqual(kind, "text/markdown", path)
            text = body.decode()
            self.assertTrue(text.lstrip().startswith(("# ", "## ")), path)
            prose = re.sub(r"(?ms)```.*?```|`[^`\n]*`", "", text)
            self.assertNotRegex(prose, r"\{\{|<(section|div|article|img|span|svg|!--)|\{[#.]", path)
            for link in re.findall(r"\]\(([^)\s]+)\)", prose):
                self.follow(path, link, HTML)
        for name in HTML:
            _, page = self.page(name)
            self.assertTrue(any(a.get("href", "").endswith(".md") for a in page.anchors), name)

    def test_llms_index_links_the_design_documents(self):
        text = self.fetch("/openwaf/llms.txt")[1].decode()
        heading = "## Design documents and specifications\n"
        self.assertIn(heading, text)
        section = text.split(heading)[1].split("\n## ")[0]
        self.assertIn("input for the feature specifications", section)
        self.assertIn("agents implement the specifications", section)
        self.assertIn("five features", section)
        self.assertIn("dated reading copy", section)
        repository = "https://github.com/cyber-aus-wg/openwaf/"
        paths = re.findall(rf"\]\({repository}(?:blob|tree)/main/([^)#]+)\)", section)
        expected = {f"design/{name}.md" for name in (
            "README", "OpenWAF-design", "OpenWAF-implementation-plan", "OpenWAF-portal", "OpenWAF-test-plan",
            "OpenWAF-specifications", "constitution-amendment-006-007")} | {"AGENTS.md", "specs"}
        self.assertEqual(set(paths), expected)
        for path in paths:
            self.assertTrue((ROOT / path).exists(), path)

    def test_text_colours_meet_wcag_aa(self):
        css = (ROOT / "website/site.css").read_text()

        def luminance(colour):
            values = [int(colour[i:i + 2], 16) / 255 for i in (1, 3, 5)]
            linear = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in values]
            return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]

        for text, background in (("#1b2538", "#ffffff"), ("#081838", "#e8f6f4"), ("#0b6e6e", "#ffffff"),
                                 ("#0b6e6e", "#e8f6f4"), ("#1b2538", "#e8f6f4"), ("#8a4b00", "#fff6e5")):
            for colour in (text, background):
                self.assertTrue(colour in css or colour == "#ffffff" and "#fff" in css, colour)
            high, low = sorted((luminance(text), luminance(background)), reverse=True)
            self.assertGreaterEqual((high + 0.05) / (low + 0.05), 4.5, (text, background))

    def test_brand_assets_are_published_copies_of_the_approved_artwork(self):
        for name in ("openwaf-logo.png", "openwaf-mark.png", "openwaf-icon-16.png", "openwaf-icon-32.png",
                     "cyberaus-logo.png"):
            self.assertEqual((DOCS / "assets/brand" / name).read_bytes()[:8], b"\x89PNG\r\n\x1a\n", name)

    def test_nothing_private_or_unpublishable_is_in_the_published_tree(self):
        # Pages serves every file under docs/, linked or not.
        for path in DOCS.rglob("*"):
            relative = path.relative_to(DOCS).as_posix()
            self.assertNotRegex(relative, r"security-scan|AGENTS|brief|\.key$|\.pem$")
            if path.is_file() and path.suffix in (".md", ".html", ".txt"):
                self.assertNotRegex(path.read_text(), r"/home/[a-z]|\.private/|BEGIN [A-Z ]*PRIVATE KEY", relative)


if __name__ == "__main__":
    unittest.main()
