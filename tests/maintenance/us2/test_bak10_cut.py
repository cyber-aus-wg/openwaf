"""TEST-BAK-10 cut and completeness on the clean-host restore path (T025, T027).

Synthetic data and a disposable local restic repository only. Budgets and
retention are synthetic and not production-approved (MVP owner decision).

Two cases:
- a labelled record written while the backup runs is recovered at the declared
  cut by recovery.restore(), and the write after the cut is absent;
- an incomplete snapshot (one required member omitted, manifest otherwise
  valid, so the schema alone does not catch it) is refused by restore().
"""
import json
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/recovery"))
import backup_job  # noqa: E402
import recovery  # noqa: E402

CUT = "2026-12-22T01:00:00Z"
INCIDENT = "2026-12-22T02:00:00Z"
TARGETS = {"recoveryTimeSeconds": 600, "dataAgeSeconds": 86400}  # synthetic, not approved
CURRENT = {"asOf": "2026-12-22T01:30:00Z", "revoked": []}


class CutAndCompleteness(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.site = self.dir / "site"
        self.site.mkdir()
        for name in recovery.FILE_MEMBERS:
            (self.site / name).write_text(f"synthetic {name}\n")
        (self.site / "permissions").write_text(json.dumps({"grants": []}))
        self.db = self.dir / "identity.sqlite3"
        self.sql("create table record(label text)", "insert into record values ('before-cut')")
        (self.dir / "password").write_text("synthetic-fixture-only\n")
        self.config = {"repository": str(self.dir / "repo"), "passwordFile": str(self.dir / "password"),
                       "site": str(self.site), "database": str(self.db), "release": "release-a",
                       "migrationVersion": "schema-1", "revocationsAsOf": "2026-12-22T00:00:00Z", "keyCustodyRef": "secret:recovery/key-a",
                       "state": str(self.dir / "state")}
        self.repo = recovery.Repository(self.config["repository"], self.config["passwordFile"])
        self.repo.init()
        self.n = 0

    def sql(self, *statements):
        with closing(sqlite3.connect(self.db)) as con, con:
            for statement in statements:
                con.execute(statement)

    def labels(self, folder):
        with closing(sqlite3.connect(Path(folder) / recovery.DATABASE)) as con:
            return [row[0] for row in con.execute("select label from record order by rowid")]

    def restore(self, snapshot, verify=None):
        self.n += 1
        return recovery.restore(self.repo, snapshot, self.dir / f"restore-{self.n}", revocations=CURRENT,
                                eligible=lambda release: [], verify=verify or (lambda folder: True),
                                incident=INCIDENT, clock=lambda: "2026-12-22T02:05:00Z",
                                targets=TARGETS)

    def test_write_during_backup_is_recovered_exactly_at_the_declared_cut(self):
        take = recovery.Repository.snapshot

        def during(repository, folder):
            self.sql("insert into record values ('during-backup')")
            return take(repository, folder)

        with mock.patch.object(recovery.Repository, "snapshot", during):
            made = backup_job.run(self.config, CUT)
        self.assertEqual(made["result"], "complete")
        seen = {}

        def verify(folder):
            seen["labels"] = self.labels(folder)
            return seen["labels"] == ["before-cut"]

        report = self.restore(made["snapshot"], verify=verify)
        self.assertEqual((report["admit"], report["reasons"]), (True, []), seen)
        self.assertEqual(seen["labels"], ["before-cut"])

    def test_snapshot_omitting_a_required_member_is_refused_by_restore(self):
        # Built directly with restic, as a damaged or hand-made set could be: documents is absent,
        # the manifest lists the other seven members and passes the schema.
        export = self.dir / "partial-export"
        export.mkdir(mode=0o700)
        members = [m for m in recovery.FILE_MEMBERS if m != "documents"]
        for name in members:
            (export / name).write_text((self.site / name).read_text())
        with closing(sqlite3.connect(self.db)) as source, closing(
                sqlite3.connect(export / recovery.DATABASE)) as target:
            source.backup(target)
        manifest = {"schemaVersion": "1.0.0", "set": "set-partial", "createdAt": CUT, "release": "release-a",
                    "releaseDigest": recovery.digest(export / "release"), "migrationVersion": "schema-1",
                    "members": [{"kind": n, "sha256": recovery.digest(export / n), "consistent": True}
                                for n in (*members, recovery.DATABASE)],
                    "revocationsAsOf": "2026-12-22T00:00:00Z", "keyCustodyRef": "secret:recovery/key-a"}
        (export / "manifest.json").write_text(json.dumps(manifest))
        snapshot = self.repo.snapshot(export)
        report = self.restore(snapshot)
        self.assertEqual((report["admit"], report["reasons"]), (False, ["MISSING_MEMBER:documents"]))


if __name__ == "__main__":
    unittest.main()
