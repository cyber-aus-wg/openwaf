"""US2: FR-005-03 to FR-005-05. MAINT-03, OPS-01 (logic), TEST-BAK-10.

Uses the real restic binary with a disposable local repository. Missing restic
is an error. A local repository shows nothing about custody separation.
"""
import json
import shutil
import sqlite3
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/recovery"))
import recovery  # noqa: E402

NOW = "2026-12-22T02:00:00Z"
CURRENT = {"asOf": "2026-12-22T01:30:00Z", "revoked": ["grant-removed"]}
TARGETS = {"recoveryTimeSeconds": 600, "dataAgeSeconds": 86400}


class Recovery(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.site = self.dir / "site"
        self.site.mkdir()
        for name in recovery.FILE_MEMBERS:
            (self.site / name).write_text(f"synthetic {name}\n")
        (self.site / "permissions").write_text(json.dumps(
            {"grants": [{"grant": "grant-removed", "revokedAt": None}, {"grant": "grant-kept", "revokedAt": None}]}))
        self.db = self.dir / "identity.sqlite3"
        with sqlite3.connect(self.db) as con:
            con.execute("create table totp(user text)")
            con.execute("insert into totp values ('admin-a')")
        password = self.dir / "password"
        password.write_text("synthetic-fixture-only\n")
        self.repo = recovery.Repository(self.dir / "repo", password)
        self.repo.init()
        self.n = 0

    def backup(self, at="2026-12-22T00:00:00Z"):
        self.n += 1
        return recovery.backup(self.repo, self.site, self.db, self.dir / f"export-{self.n}",
                               self.dir / "last-complete.json", "release-a", at, "2026-12-22T00:00:00Z",
                               "secret:recovery/key-a", "schema-1")

    def restore(self, snapshot, **changes):
        self.n += 1
        args = {"revocations": CURRENT, "eligible": lambda release: [], "verify": lambda folder: True,
                "incident": NOW, "clock": lambda: "2026-12-22T02:05:00Z", "targets": TARGETS, **changes}
        return recovery.restore(self.repo, snapshot, self.dir / f"restore-{self.n}", **args)

    def test_complete_set_restores_with_current_revocations(self):
        made = self.backup()
        self.assertEqual(made["result"], "complete")
        report = self.restore(made["snapshot"])
        self.assertEqual((report["admit"], report["reasons"]), (True, []))
        self.assertEqual((report["elapsedSeconds"], report["dataAgeSeconds"]), (300, 7200))
        folder = Path(report["folder"])
        grants = {g["grant"]: g["revokedAt"] for g in json.loads((folder / "permissions").read_text())["grants"]}
        self.assertEqual(grants, {"grant-removed": CURRENT["asOf"], "grant-kept": None})
        with sqlite3.connect(folder / "identity-database") as con:
            self.assertEqual(con.execute("select user from totp").fetchall(), [("admin-a",)])

    def test_incomplete_set_never_replaces_the_last_complete_one(self):
        first = self.backup()
        (self.site / "policy").unlink()
        second = self.backup()
        self.assertEqual((second["result"], second["reasons"]), ("incomplete", ["MISSING_MEMBER:policy"]))
        self.assertEqual(json.loads((self.dir / "last-complete.json").read_text())["snapshot"], first["snapshot"])

    def test_every_deficient_restore_stays_isolated(self):
        snapshot = self.backup()["snapshot"]
        cases = (({"revocations": None}, "NO_CURRENT_REVOCATIONS"),
                 ({"revocations": {"asOf": "2026-12-01T00:00:00Z", "revoked": []}}, "REVOCATIONS_OLDER_THAN_SET"),
                 ({"eligible": lambda release: ["RELEASE_REVOKED"]}, "INELIGIBLE_RELEASE:RELEASE_REVOKED"),
                 ({"verify": lambda folder: False}, "VERIFICATION_FAILED"),
                 ({"targets": {**TARGETS, "recoveryTimeSeconds": 60}}, "RECOVERY_TIME_EXCEEDED"),
                 ({"targets": {**TARGETS, "dataAgeSeconds": 60}}, "DATA_TOO_OLD"),
                 ({"targets": None}, "NO_APPROVED_TARGETS"))
        for change, reason in cases:
            with self.subTest(reason):
                report = self.restore(snapshot, **change)
                self.assertEqual((report["admit"], report["reasons"]), (False, [reason]))

    def test_altered_member_and_damaged_repository_are_refused(self):
        made = self.backup()
        export = self.dir / "export-1"
        (export / "policy").write_text("altered\n")
        altered = self.repo.snapshot(export)
        self.assertEqual(self.restore(altered)["reasons"], ["CORRUPT_MEMBER:policy"])
        packs = [p for p in (self.dir / "repo/data").rglob("*") if p.is_file()]
        for pack in packs:
            pack.chmod(0o600)
            pack.write_bytes(b"\0" * pack.stat().st_size)
        self.assertEqual(self.restore(made["snapshot"])["reasons"], ["REPOSITORY_ERROR"])

    def test_wrong_key_cannot_read_the_set(self):
        snapshot = self.backup()["snapshot"]
        (self.dir / "password").write_text("wrong\n")
        self.assertEqual(self.restore(snapshot)["reasons"], ["REPOSITORY_ERROR"])


if __name__ == "__main__":
    unittest.main()
