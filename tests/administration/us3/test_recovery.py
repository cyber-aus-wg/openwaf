"""US3: material that works without the appliance.

FR-003-07, FR-003-08; PORT-05 (the separate copy only), PORT-07 (the automatable
part: what the operator is given). No independent operator takes part here.
Needs Hugo.
"""
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TOOL = ROOT / "portal/recovery/package.py"
FIXTURES = ROOT / "tests/administration/fixtures/valid"
sys.path[:0] = [str(ROOT / "portal"), str(ROOT / "tools")]
import build  # noqa: E402

# FR-003-07 names what the notes cover; each needs its own section.
BEFORE = ("Before you begin", "Establish certificate trust", "Enrol")
RECOVERY = ("Certificate failure", "Identity outage", "Configuration failure", "Portal failure",
            "Emergency access", "Roll back", "Restore", "After restoring")


def tool(*arguments):
    return subprocess.run([sys.executable, str(TOOL), *map(str, arguments)],
                          capture_output=True, text=True, timeout=600)


class Package(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        folder = tempfile.TemporaryDirectory()
        cls.addClassCleanup(folder.cleanup)
        cls.folder = Path(folder.name)
        meta = json.loads((ROOT / "portal/data/components.json").read_text())
        inventory = json.loads((FIXTURES / "inventory-release-b.json").read_text())
        build.publish(inventory, meta, ROOT / "docs/administration", cls.folder / "site", set())
        cls.package = cls.folder / "package"
        cls.done = tool("build", cls.folder / "site/current", "--out", cls.package)

    def setUp(self):
        self.assertEqual(self.done.returncode, 0, self.done.stderr)

    def test_before_installation_and_recovery_are_separate_and_complete(self):
        for part, page, headings in (("before-installation", "getting-started.html", BEFORE),
                                     ("recovery", "recovery.html", RECOVERY)):
            text = (self.package / part / page).read_text()
            for heading in headings:
                self.assertRegex(text, rf"<h2[^>]*>{heading}</h2>", f"{part}: {heading}")

    def test_before_installation_needs_no_appliance(self):
        done = tool("build", "--out", self.folder / "bootstrap")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertTrue((self.folder / "bootstrap/before-installation/getting-started.html").is_file())
        self.assertFalse((self.folder / "bootstrap/recovery").exists())

    def test_every_local_link_opens_from_disk_without_network_or_script(self):
        for page in self.package.rglob("*.html"):
            text = page.read_text()
            self.assertNotIn("<script", text)
            self.assertNotRegex(text, r'(?:src|<link[^>]+href)="(?:https?:)?//')
            for link in re.findall(r'(?:href|src)="([^"#]+)', text):
                if not re.match(r"[a-z]+:", link):
                    self.assertTrue((page.parent / link).resolve().is_file(), f"{page}: {link}")

    def test_the_manifest_detects_a_changed_missing_or_added_file(self):
        self.assertEqual(tool("verify", self.package).returncode, 0)
        for name, spoil in (("changed", lambda p: (p / "recovery/recovery.html").write_text("x")),
                            ("missing", lambda p: (p / "recovery/recovery.html").unlink()),
                            ("added", lambda p: (p / "recovery/extra.html").write_text("x"))):
            with self.subTest(name):
                copy = self.folder / name
                shutil.copytree(self.package, copy)
                spoil(copy)
                done = tool("verify", copy)
                self.assertEqual(done.returncode, 1, done.stdout + done.stderr)

    def test_a_stale_publication_is_labelled_in_the_copy(self):
        manifest = json.loads((self.package / "MANIFEST.json").read_text())
        self.assertEqual((manifest["release"], manifest["stale"]), ("release-b", False))

    def test_a_missing_publication_is_an_error_not_a_partial_package(self):
        done = tool("build", self.folder / "absent", "--out", self.folder / "none")
        self.assertEqual(done.returncode, 2, done.stdout)
        self.assertFalse((self.folder / "none").exists())


if __name__ == "__main__":
    unittest.main()
