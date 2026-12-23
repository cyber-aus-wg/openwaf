"""TEST-EXE-10 Syft leg (FR-001-07): a disposable Debian package with dpkg records.

Builds an inert package, installs it with dpkg into a disposable root (dpkg
--root under fakeroot, so its records are written as dpkg writes them), asks Syft
to catalogue the root, then checks the signed file manifest diff against an
unknown benign file and a replaced approved file. Missing tools fail the test;
they are not skipped.

    python3 -m unittest tests/appliance/host/test_syft_leg.py -v
    python3 tests/appliance/host/test_syft_leg.py --evidence DIR   (writes execution-manifest-diff.json)
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "deploy/appliance/execution"))

import manifest  # noqa: E402

NOW = "2026-12-23T00:00:00Z"
PACKAGE = "openwaf-fixture-tool"
APPROVED = "usr/bin/fixture-approved"
BENIGN = "usr/bin/benign-note"


def need(tool):
    if shutil.which(tool) is None:
        raise AssertionError(f"required tool missing, result open: {tool}")
    return tool


def build_package(folder):
    tree = folder / "pkg"
    (tree / "DEBIAN").mkdir(parents=True)
    (tree / "usr/bin").mkdir(parents=True)
    (tree / "DEBIAN/control").write_text(
        f"Package: {PACKAGE}\nVersion: 1.0\nArchitecture: all\n"
        "Maintainer: Synthetic Fixture <fixture@example.test>\n"
        "Description: synthetic inert fixture for execution manifest tests\n")
    (tree / APPROVED).write_text("#!/bin/sh\necho approved\n")
    (tree / APPROVED).chmod(0o755)
    deb = folder / "fixture.deb"
    subprocess.run([need("dpkg-deb"), "--root-owner-group", "--build", str(tree), str(deb)],
                   check=True, capture_output=True)
    return deb


def install_into_root(folder, deb):
    root = folder / "root"
    for sub in ("var/lib/dpkg/info", "var/lib/dpkg/updates", "var/lib/dpkg/parts",
                "var/cache/apt/archives/partial", "var/log"):
        (root / sub).mkdir(parents=True, exist_ok=True)
    (root / "var/lib/dpkg/status").touch()
    (root / "var/lib/dpkg/available").touch()
    subprocess.run([need("fakeroot"), "--", need("dpkg"), f"--root={root}", "--force-not-root",
                    "--force-bad-path", "-i", str(deb)], check=True, capture_output=True)
    return root


def syft_packages(root):
    done = subprocess.run([need("syft"), f"dir:{root}", "-o", "json", "-q"],
                          capture_output=True, text=True, timeout=300, check=True)
    return sorted((a["name"], a["version"]) for a in json.loads(done.stdout)["artifacts"]
                  if a.get("type") == "deb")


def evidence_document(root):
    """Diff the approved file against an unknown benign file and a replaced approved file."""
    before = manifest.build("release-a", [str(root / APPROVED)], NOW)
    (root / APPROVED).write_text("#!/bin/sh\necho replaced\n")
    (root / BENIGN).write_text("harmless\n")
    after = manifest.build("release-a", [str(root / APPROVED), str(root / BENIGN)], NOW)
    again = manifest.build("release-a", [str(root / APPROVED), str(root / BENIGN)], NOW)
    return {
        "schemaVersion": "1.0.0",
        "fixture": "synthetic",
        "package": {"name": PACKAGE, "version": "1.0", "recordedBy": "dpkg --root (fakeroot)"},
        "syftCatalogue": [{"name": n, "version": v} for n, v in syft_packages(root)],
        "diff": manifest.diff(before, after),
        "rebuildIdentical": manifest.canonical(after) == manifest.canonical(again),
        "paths": "relative to the disposable root; the root itself is a temporary directory",
    }


class SyftLeg(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.deb = build_package(self.folder)
        # INSTALL-STEP (added after the first red run, see evidence): dpkg writes the records.
        self.root = install_into_root(self.folder, self.deb)

    def test_syft_catalogues_the_package_from_dpkg_records(self):
        self.assertIn((PACKAGE, "1.0"), syft_packages(self.root))

    def test_manifest_diff_flags_unknown_file_and_replaced_approved_file(self):
        before = manifest.build("release-a", [str(self.root / APPROVED)], NOW)
        (self.root / APPROVED).write_text("#!/bin/sh\necho replaced\n")
        (self.root / BENIGN).write_text("harmless\n")
        after = manifest.build("release-a", [str(self.root / APPROVED), str(self.root / BENIGN)], NOW)
        result = manifest.diff(before, after)
        self.assertEqual(result["added"], [str(self.root / BENIGN)])
        self.assertEqual(result["changed"], [str(self.root / APPROVED)])
        self.assertEqual(result["removed"], [])

    def test_rebuilding_identical_release_gives_the_same_list(self):
        paths = [str(self.root / APPROVED)]
        first = manifest.build("release-a", paths, NOW)
        second = manifest.build("release-a", paths, NOW)
        self.assertEqual(manifest.canonical(first), manifest.canonical(second))
        self.assertEqual(manifest.diff(first, second), {"added": [], "removed": [], "changed": []})

    def test_document_carries_the_catalogue_diff_and_rebuild_check(self):
        document = evidence_document(self.root)
        self.assertEqual(document["syftCatalogue"], [{"name": PACKAGE, "version": "1.0"}])
        self.assertEqual(document["diff"]["added"], [str(self.root / BENIGN)])
        self.assertEqual(document["diff"]["changed"], [str(self.root / APPROVED)])
        self.assertTrue(document["rebuildIdentical"])

if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--evidence":
        with tempfile.TemporaryDirectory() as folder:
            fixture = install_into_root(Path(folder), build_package(Path(folder)))
            written = Path(sys.argv[2])
            written.mkdir(parents=True, exist_ok=True)
            (written / "execution-manifest-diff.json").write_text(
                json.dumps(evidence_document(fixture), indent=2) + "\n")
    else:
        unittest.main()
