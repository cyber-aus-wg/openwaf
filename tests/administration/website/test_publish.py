"""Publication checks (review H-26): every guide is listed or excluded, and the published tree is served correctly.

The post-deployment check (website/check_published.py) runs against a local server here, so
its failure cases are proven without contacting the public site.
"""
import functools
import http.server
import sys
import threading
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
DOCS = ROOT / "docs"
sys.path.insert(0, str(ROOT / "website"))
import build  # noqa: E402
import check_published  # noqa: E402

FEATURE_FOLDERS = ("administration", "maintenance", "monitoring", "protection")


class GuideList(unittest.TestCase):
    def test_every_guide_under_a_feature_is_listed_or_excluded(self):
        found = {p.relative_to(DOCS).as_posix() for folder in FEATURE_FOLDERS
                 for p in (DOCS / folder).rglob("*.md")}
        accounted = set(build.GUIDES) | set(build.EXCLUDED_GUIDES)
        self.assertEqual(sorted(found - accounted), [], "guides neither published nor excluded")

    def test_every_listed_guide_exists(self):
        self.assertEqual([g for g in build.GUIDES if not (DOCS / g).is_file()], [])

    def test_no_guide_is_both_listed_and_excluded(self):
        self.assertEqual(sorted(set(build.GUIDES) & set(build.EXCLUDED_GUIDES)), [])

    def test_exclusions_name_real_files_and_a_reason(self):
        for name, reason in build.EXCLUDED_GUIDES.items():
            with self.subTest(guide=name):
                self.assertTrue((DOCS / name).is_file())
                self.assertTrue(reason.strip())


class Handler(http.server.SimpleHTTPRequestHandler):
    """Serves docs/, optionally with a wrong content type for HTML, to prove the check fails."""
    wrong_html = False

    def guess_type(self, path):
        if self.wrong_html and str(path).endswith(".html"):
            return "text/plain"
        return super().guess_type(path)

    def log_message(self, *args):
        pass


class PublishedCheck(unittest.TestCase):
    def serve(self, wrong_html=False):
        handler = type("H", (Handler,), {"wrong_html": wrong_html})
        server = http.server.ThreadingHTTPServer(("127.0.0.1", 0),
                                                 functools.partial(handler, directory=str(DOCS)))
        threading.Thread(target=server.serve_forever, daemon=True).start()
        self.addCleanup(server.server_close)
        self.addCleanup(server.shutdown)
        return f"http://127.0.0.1:{server.server_address[1]}/"

    def test_a_correct_publication_has_no_failures(self):
        failures = check_published.check(self.serve(), check_published.manifest())
        self.assertEqual(failures, [])

    def test_a_missing_page_is_a_failure(self):
        failures = check_published.check(self.serve(), ["no-such-page/index.html"])
        self.assertEqual([f[0] for f in failures], ["no-such-page/index.html"])
        self.assertIn("404", failures[0][1])

    def test_a_wrong_content_type_is_a_failure(self):
        failures = check_published.check(self.serve(wrong_html=True), ["about/index.html"])
        self.assertEqual(len(failures), 1)
        self.assertIn("text/plain", failures[0][1])

    def test_the_manifest_is_the_build_output(self):
        self.assertEqual(check_published.manifest(), (ROOT / "website/generated.txt").read_text().split())


if __name__ == "__main__":
    unittest.main()
