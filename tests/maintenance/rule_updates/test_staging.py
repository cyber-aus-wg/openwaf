"""T014 (RULE-05, FR-008-05): staging of a verified rule archive outside live directories.

Inert archives are built at test time from hand-written member lists. Nothing is executed and no
network is used. Bounds are the review.md Q9b rule (four times the measured current archive for
bytes, entries and expanded size; 120 seconds). The bounds used here are test values chosen by
hand from the synthetic fixture, not the production measurement, which is an integration input.
"""
import errno
import gzip
import io
import shutil
import sys
import tarfile
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/rule_updates"))
import staging  # noqa: E402

INERT = b"# synthetic inert member\n"
BOUNDS = {"bytes": 4096, "entries": 12, "expandedBytes": 65536, "seconds": 120}


def make_archive(path, members):
    """members: list of (name, kind, payload). kind is 'file', 'symlink', 'hardlink', 'fifo' or 'dir'."""
    buffer = io.BytesIO()
    with tarfile.open(fileobj=buffer, mode="w", format=tarfile.PAX_FORMAT) as archive:
        for name, kind, payload in members:
            info = tarfile.TarInfo(name)
            info.mtime = 0
            info.mode = payload.get("mode", 0o644) if isinstance(payload, dict) else 0o644
            if kind == "file":
                data = payload if isinstance(payload, bytes) else payload["data"]
                info.size = len(data)
                archive.addfile(info, io.BytesIO(data))
            elif kind == "symlink":
                info.type, info.linkname = tarfile.SYMTYPE, payload["target"]
                archive.addfile(info)
            elif kind == "hardlink":
                info.type, info.linkname = tarfile.LNKTYPE, payload["target"]
                archive.addfile(info)
            elif kind == "fifo":
                info.type = tarfile.FIFOTYPE
                archive.addfile(info)
            elif kind == "dir":
                info.type = tarfile.DIRTYPE
                archive.addfile(info)
    Path(path).write_bytes(gzip.compress(buffer.getvalue(), mtime=0))
    return Path(path)


GOOD = [
    ("rules/REQUEST-901-INITIALIZATION.conf", "file", INERT),
    ("rules/REQUEST-949-BLOCKING-EVALUATION.conf", "file", INERT),
    ("LICENSE", "file", b"Synthetic licence placeholder.\n"),
]


class Staging(unittest.TestCase):
    def setUp(self):
        self.work = Path(tempfile.mkdtemp(prefix="openwaf-008-t014-"))
        self.root = self.work / "staging"
        self.root.mkdir()
        self.live = self.work / "live"
        self.live.mkdir()
        (self.live / "active.marker").write_text("active revision\n")
        self.sentinel = self.work / "sentinel"
        self.sentinel.mkdir()
        (self.sentinel / "keep").write_text("outside\n")

    def tearDown(self):
        shutil.rmtree(self.work, ignore_errors=True)

    def archive(self, members, name="candidate.tar.gz"):
        return make_archive(self.work / name, members)

    def assert_refused(self, result, reason):
        self.assertFalse(result["ok"], f"expected refusal {reason}")
        self.assertEqual(result["reason"], reason)
        self.assertEqual([p for p in self.root.rglob("*")], [], "no partial content may remain")
        self.assertEqual(sorted(p.name for p in self.live.iterdir()), ["active.marker"], "active state unchanged")
        self.assertEqual((self.sentinel / "keep").read_text(), "outside\n", "nothing written outside staging")

    def test_positive_control_a_valid_archive_is_staged_as_regular_files(self):
        result = staging.stage(self.archive(GOOD), self.root, BOUNDS)
        self.assertTrue(result["ok"], result)
        self.assertEqual(sorted(p.relative_to(self.root).as_posix() for p in self.root.rglob("*") if p.is_file()),
                         ["LICENSE", "rules/REQUEST-901-INITIALIZATION.conf", "rules/REQUEST-949-BLOCKING-EVALUATION.conf"])
        self.assertEqual(result["entries"], 3)

    def test_a_member_with_a_parent_traversal_is_refused(self):
        escape = self.work / "escape.conf"
        result = staging.stage(self.archive(GOOD + [("rules/../../escape.conf", "file", INERT)]), self.root, BOUNDS)
        self.assert_refused(result, "UNSAFE_PATH")
        self.assertFalse(escape.exists())

    def test_an_absolute_member_path_is_refused(self):
        target = self.work / "absolute-target.conf"
        result = staging.stage(self.archive(GOOD + [(str(target), "file", INERT)]), self.root, BOUNDS)
        self.assert_refused(result, "UNSAFE_PATH")
        self.assertFalse(target.exists())

    def test_a_symbolic_link_is_refused(self):
        result = staging.stage(self.archive(GOOD + [("rules/link.conf", "symlink", {"target": str(self.live)})]),
                               self.root, BOUNDS)
        self.assert_refused(result, "LINK_REFUSED")

    def test_a_hard_link_is_refused(self):
        result = staging.stage(self.archive(GOOD + [("rules/hard.conf", "hardlink", {"target": "rules/REQUEST-901-INITIALIZATION.conf"})]),
                               self.root, BOUNDS)
        self.assert_refused(result, "LINK_REFUSED")

    def test_two_members_for_one_destination_are_refused(self):
        result = staging.stage(self.archive(GOOD + [("./rules/REQUEST-901-INITIALIZATION.conf", "file", INERT)]),
                               self.root, BOUNDS)
        self.assert_refused(result, "DUPLICATE_DESTINATION")

    def test_fifos_and_devices_are_not_regular_files_and_are_refused(self):
        result = staging.stage(self.archive(GOOD + [("rules/pipe.conf", "fifo", {})]), self.root, BOUNDS)
        self.assert_refused(result, "NOT_REGULAR_FILE")

    def test_an_unexpected_file_is_refused_and_never_made_executable(self):
        script = self.root / "scripts" / "install.sh"
        result = staging.stage(self.archive(GOOD + [("scripts/install.sh", "file", {"data": b"#!/bin/sh\nexit 0\n", "mode": 0o755})]),
                               self.root, BOUNDS)
        self.assert_refused(result, "UNEXPECTED_FILE")
        self.assertFalse(script.exists())

    def test_excessive_expansion_is_refused(self):
        bomb = [("rules/bomb.conf", "file", b"\n" * (BOUNDS["expandedBytes"] + 1))]
        result = staging.stage(self.archive(GOOD + bomb), self.root, BOUNDS)
        self.assert_refused(result, "EXPANSION_EXCEEDED")

    def test_too_many_entries_are_refused(self):
        many = [(f"rules/extra-{i}.conf", "file", INERT) for i in range(BOUNDS["entries"])]
        result = staging.stage(self.archive(GOOD + many), self.root, BOUNDS)
        self.assert_refused(result, "ENTRY_LIMIT")

    def test_an_archive_larger_than_the_byte_bound_is_refused_before_extraction(self):
        big = self.archive(GOOD + [("rules/big.conf", "file", bytes(range(256)) * 64)], name="big.tar.gz")
        result = staging.stage(big, self.root, {**BOUNDS, "bytes": big.stat().st_size - 1})
        self.assert_refused(result, "BYTE_LIMIT")

    def test_a_full_disk_stops_staging_and_leaves_nothing(self):
        calls = {"n": 0}

        def writer(path, data):
            calls["n"] += 1
            if calls["n"] == 2:
                raise OSError(errno.ENOSPC, "No space left on device")
            Path(path).write_bytes(data)

        result = staging.stage(self.archive(GOOD), self.root, BOUNDS, writer=writer)
        self.assert_refused(result, "STORAGE_FULL")

    def test_an_interrupted_staging_leaves_nothing_and_changes_no_active_state(self):
        def interrupt(name):
            raise RuntimeError("worker terminated")

        result = staging.stage(self.archive(GOOD), self.root, BOUNDS, after_member=interrupt)
        self.assert_refused(result, "INTERRUPTED")

    def test_a_slow_archive_exceeds_the_time_bound(self):
        result = staging.stage(self.archive(GOOD), self.root, {**BOUNDS, "seconds": 0}, clock=iter([0, 1, 2, 3, 4, 5, 6, 7, 8]).__next__)
        self.assert_refused(result, "TIME_LIMIT")


if __name__ == "__main__":
    unittest.main()
