"""US3: signed execution manifest and imported execution evidence (FR-001-07, FR-001-08)."""
import hashlib
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "deploy/appliance/execution"))

import manifest  # noqa: E402

NOW = "2026-12-22T00:00:00Z"


class Manifest(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.tool = self.folder / "tool"
        self.tool.write_text("#!/bin/sh\necho approved\n")
        for name in ("key", "other"):
            subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", self.folder / name],
                           check=True, capture_output=True)
            subprocess.run(["openssl", "pkey", "-in", self.folder / name, "-pubout", "-out",
                            self.folder / f"{name}.pub"], check=True, capture_output=True)
        self.document = manifest.build("release-a", [str(self.tool)], NOW)
        self.signature = manifest.sign(self.document, self.folder / "key")

    def trust(self, document=None, key="key.pub"):
        return manifest.trust_lines(document or self.document, self.signature, self.folder / key)

    def test_trust_entry_has_path_size_and_digest(self):
        data = self.tool.read_bytes()
        self.assertEqual(self.trust(), [f"{self.tool} {len(data)} {hashlib.sha256(data).hexdigest()}"])

    def test_altered_manifest_or_wrong_key_is_refused(self):
        altered = {**self.document, "release": "release-b"}
        for arguments in ({"document": altered}, {"key": "other.pub"}):
            with self.assertRaises(manifest.Refused):
                self.trust(**arguments)

    def test_file_changed_after_signing_is_refused(self):
        self.tool.write_text("#!/bin/sh\necho replaced\n")
        with self.assertRaises(manifest.Refused):
            self.trust()

    def test_unsafe_paths_are_refused(self):
        link = self.folder / "link"
        link.symlink_to(self.tool)
        spaced = self.folder / "a b"
        spaced.write_text("x")
        for path in ("relative", str(link), str(spaced), str(self.folder), str(self.folder / "absent")):
            with self.assertRaises(manifest.Refused, msg=path):
                manifest.build("release-a", [path], NOW)


def observation(location, **changes):
    return {"location": location, "observedAt": NOW, "allowedRan": True, "deniedRefused": True,
            "collectorReceived": True, **changes}


class Review(unittest.TestCase):
    def judge(self, observations, now=NOW):
        return manifest.review(["debian-host", "windows-workstation"], observations, now)

    def test_each_location_is_judged_separately(self):
        result = self.judge([observation("debian-host")])
        self.assertEqual(result, {"debian-host": "verified", "windows-workstation": "unverified"})

    def test_missing_refusal_or_receipt_is_not_verified(self):
        for field, verdict in (("deniedRefused", "failed"), ("allowedRan", "failed"),
                               ("collectorReceived", "unreceived")):
            result = self.judge([observation("debian-host", **{field: False})])
            self.assertEqual(result["debian-host"], verdict)

    def test_lapsed_annual_review_is_overdue_and_history_is_kept(self):
        history = [observation("debian-host", observedAt="2025-01-01T00:00:00Z")]
        self.assertEqual(self.judge(history)["debian-host"], "overdue")
        self.assertEqual(len(history), 1)

    def test_future_dated_evidence_is_not_accepted(self):
        history = [observation("debian-host", observedAt="2027-01-01T00:00:00Z")]
        self.assertEqual(self.judge(history)["debian-host"], "unverified")


class ManifestDiff(unittest.TestCase):
    """TEST-EXE-10: an unknown file and a replaced approved file are both flagged."""

    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.approved = self.folder / "approved-tool"
        self.approved.write_text("#!/bin/sh\necho approved\n")
        self.before = manifest.build("release-a", [str(self.approved)], NOW)

    def test_rebuilding_the_identical_release_gives_the_same_list(self):
        again = manifest.build("release-a", [str(self.approved)], NOW)
        self.assertEqual(manifest.canonical(again), manifest.canonical(self.before))
        self.assertEqual(manifest.diff(self.before, again), {"added": [], "removed": [], "changed": []})

    def test_unknown_benign_file_is_flagged_as_added(self):
        benign = self.folder / "benign-note"
        benign.write_text("harmless\n")
        after = manifest.build("release-a", [str(self.approved), str(benign)], NOW)
        self.assertEqual(manifest.diff(self.before, after)["added"], [str(benign)])

    def test_replaced_approved_file_at_the_same_path_is_flagged_as_changed(self):
        self.approved.write_text("#!/bin/sh\necho replaced\n")
        after = manifest.build("release-a", [str(self.approved)], NOW)
        result = manifest.diff(self.before, after)
        self.assertEqual(result["changed"], [str(self.approved)])
        self.assertEqual(result["added"], [])
        self.assertEqual(result["removed"], [])

    def test_removed_file_is_flagged(self):
        after = manifest.build("release-a", [], NOW)
        self.assertEqual(manifest.diff(self.before, after)["removed"], [str(self.approved)])


if __name__ == "__main__":
    unittest.main()
