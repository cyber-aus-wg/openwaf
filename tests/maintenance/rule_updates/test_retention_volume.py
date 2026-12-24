"""T027 (RULE-11, FR-008-11): a fifth revision, a really full volume, a revoked retained revision and a
restore of older state.

The volume case runs this file inside a throw-away container whose /vol is a 1 MiB tmpfs, so the
storage failure is the kernel's ENOSPC, not an injected error. It needs Docker and the python:3.14-slim
image; absence is an error. Expectations are hand-written from spec.md RULE-11.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve()
TOOLS = Path(os.environ.get("RULE_UPDATE_TOOLS") or HERE.parents[3] / "tools/maintenance/rule_updates")
sys.path.insert(0, str(TOOLS))
import retention  # noqa: E402

IMAGE = "python:3.14-slim"


def source(folder, name, size=1000):
    path = Path(folder) / f"source-{name}"
    (path / "rules").mkdir(parents=True)
    (path / "rules/a.conf").write_bytes(name.encode().ljust(size, b"#"))
    return path


def contents(folder):
    return {str(p.relative_to(folder)): p.read_bytes() for p in Path(folder).rglob("*") if p.is_file()}


class Revisions(unittest.TestCase):
    base = None

    def setUp(self):
        self.work = Path(tempfile.mkdtemp(prefix="openwaf-008-t027-", dir=self.base))
        self.addCleanup(shutil.rmtree, self.work, ignore_errors=True)
        self.revisions = self.work / "revisions"
        self.revisions.mkdir()
        self.backup = self.work / "independent-backup"
        self.backup.mkdir()
        (self.backup / "keep").write_text("independent")
        self.names = ["4.25.0", "4.25.1", "4.25.2", "4.25.3"]
        for name in self.names:
            self.assertEqual(retention.install_revision(self.revisions, name, source(self.work, name)),
                             {"ok": True, "reason": None})
            shutil.rmtree(self.work / f"source-{name}")

    def test_fifth_revision_leaves_active_plus_three_prior(self):
        retention.install_revision(self.revisions, "4.25.4", source(self.work, "4.25.4"))
        plan = retention.plan_retention(self.names + ["4.25.4"], "4.25.4", [], [])
        self.assertEqual(retention.apply_plan(self.revisions, plan), {"removed": ["4.25.0"], "failed": {}})
        self.assertEqual(sorted(p.name for p in self.revisions.iterdir()), ["4.25.1", "4.25.2", "4.25.3", "4.25.4"])
        self.assertEqual((self.backup / "keep").read_text(), "independent")

    def test_an_installed_revision_is_never_overwritten(self):
        before = contents(self.revisions)
        result = retention.install_revision(self.revisions, "4.25.2", source(self.work, "other"))
        self.assertEqual(result, {"ok": False, "reason": "REVISION_EXISTS"})
        self.assertEqual(contents(self.revisions), before)

    def test_a_name_that_leaves_the_revisions_folder_is_refused(self):
        result = retention.install_revision(self.revisions, "../escape", source(self.work, "x"))
        self.assertEqual(result, {"ok": False, "reason": "REVISION_NAME"})
        self.assertFalse((self.work / "escape").exists())

    def test_restore_skips_a_revoked_retained_revision(self):
        switched = []
        result = retention.restore_revision(self.names, "4.25.3", {"4.25.2"}, lambda r: [], switched.append)
        self.assertEqual((result, switched), ({"restored": "4.25.1", "reason": None}, ["4.25.1"]))

    def test_restore_of_older_state_with_nothing_eligible_switches_nothing(self):
        switched = []
        result = retention.restore_revision(self.names, "4.25.3", {"4.25.2"}, lambda r: ["EXPIRED"],
                                            switched.append)
        self.assertEqual((result, switched), ({"restored": None, "reason": "NO_ELIGIBLE_REVISION"}, []))

    def test_in_flight_and_recovery_references_come_from_the_005_state(self):
        state = self.work / "state"
        state.mkdir()
        (state / "active.json").write_text(json.dumps({"release": "4.25.1"}))
        (state / "journal.json").write_text(json.dumps(
            {"candidate": {"release": "4.25.3"}, "previous": {"release": "4.25.0"}, "phase": "staged"}))
        self.assertEqual(retention.protected_references(state), {"4.25.0", "4.25.1", "4.25.3"})


class FullVolume(unittest.TestCase):
    """Runs StorageFull below on a 1 MiB volume; the inner run must execute exactly that one test."""

    def test_exhausted_storage_on_a_real_volume(self):
        done = subprocess.run(
            ["docker", "run", "--rm", "--network", "none", "--read-only", "--cap-drop", "ALL",
             "--user", "65534:65534", "--tmpfs", "/vol:size=1m,mode=1777",
             "-v", f"{TOOLS}:/tools:ro", "-v", f"{HERE}:/case/test_retention_volume.py:ro",
             "-e", "RULE_UPDATE_TOOLS=/tools", "-e", "ON_SMALL_VOLUME=1", "-e", "PYTHONDONTWRITEBYTECODE=1",
             IMAGE, "python3", "/case/test_retention_volume.py", "-v", "StorageFull"],
            capture_output=True, text=True, timeout=300)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertRegex(done.stderr, r"Ran 1 test in [0-9.]+s\s+OK\s*$")


if os.environ.get("ON_SMALL_VOLUME"):    # defined only inside the small volume
    class StorageFull(unittest.TestCase):
        def test_install_fails_cleanly_and_prior_revisions_are_intact(self):
            work = Path("/vol")
            revisions, backup = work / "revisions", work / "independent-backup"
            revisions.mkdir()
            backup.mkdir()
            (backup / "keep").write_text("independent")
            sources = Path("/vol/sources")
            sources.mkdir()
            for name in ("4.25.1", "4.25.2"):
                self.assertTrue(retention.install_revision(revisions, name, source(sources, name))["ok"])
            large = source(sources, "4.25.3", size=300_000)
            with self.assertRaises(OSError):                      # positive control: the volume does fill
                with open(work / "filler", "wb") as handle:
                    while True:
                        handle.write(b"x" * 4096)
                        handle.flush()
            os.truncate(work / "filler", (work / "filler").stat().st_size - 65536)
            before = contents(revisions)
            result = retention.install_revision(revisions, "4.25.3", large)
            self.assertEqual(result, {"ok": False, "reason": "STORAGE_FULL"})
            self.assertEqual(sorted(p.name for p in revisions.iterdir()), ["4.25.1", "4.25.2"])
            self.assertEqual(contents(revisions), before)
            self.assertEqual((backup / "keep").read_text(), "independent")


if __name__ == "__main__":
    unittest.main()
