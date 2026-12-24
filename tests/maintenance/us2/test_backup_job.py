"""TEST-BAK-10: a write during backup, an omitted member, the alert and backup-manifest.json.

Real restic on a disposable local repository; no custody separation is shown.
"""
import json
import shutil
import sqlite3
import subprocess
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


class BackupJob(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        (self.dir / "site").mkdir()
        for name in recovery.FILE_MEMBERS:
            (self.dir / "site" / name).write_text(f"synthetic {name}\n")
        (self.dir / "site/permissions").write_text(json.dumps({"grants": []}))
        self.sql("create table record(label text)", "insert into record values ('before-cut')")
        (self.dir / "password").write_text("synthetic-fixture-only\n")
        self.config = {"repository": str(self.dir / "repo"), "passwordFile": str(self.dir / "password"),
                       "site": str(self.dir / "site"), "database": str(self.dir / "identity.sqlite3"),
                       "release": "release-a", "migrationVersion": "schema-1", "revocationsAsOf": "2026-12-22T00:00:00Z",
                       "keyCustodyRef": "secret:recovery/key-a", "state": str(self.dir / "state")}
        self.repo = recovery.Repository(self.config["repository"], self.config["passwordFile"])
        self.repo.init()

    def sql(self, *statements):
        with closing(sqlite3.connect(self.dir / "identity.sqlite3")) as con, con:
            for statement in statements:
                con.execute(statement)

    def state(self, name):
        return json.loads((self.dir / "state" / name).read_text())

    def test_a_write_after_the_cut_is_not_in_the_restored_set(self):
        take = recovery.Repository.snapshot

        def during(repository, folder):
            self.sql("insert into record values ('during-backup')")
            return take(repository, folder)

        with mock.patch.object(recovery.Repository, "snapshot", during):
            made = backup_job.run(self.config, "2026-12-22T01:00:00Z")
        self.assertEqual(made["result"], "complete")
        self.repo.restore(made["snapshot"], self.dir / "restored")
        with closing(sqlite3.connect(self.dir / "restored/identity-database")) as con:
            self.assertEqual(con.execute("select label from record").fetchall(), [("before-cut",)])
        manifest = self.state("backup-manifest.json")
        self.assertEqual((manifest["createdAt"], len(manifest["members"])), ("2026-12-22T01:00:00Z", 8))
        self.assertEqual(list((self.dir / "state").glob("export*")), [], "plaintext export left behind")

    def test_a_member_changing_during_export_is_not_a_consistent_set(self):
        copy = shutil.copyfile

        def racing(source, target):
            copy(source, target)
            if Path(source).name == "release":
                (self.dir / "site/policy").write_text("changed mid-export\n")

        with mock.patch.object(recovery.shutil, "copyfile", racing):
            made = backup_job.run(self.config, "2026-12-22T01:00:00Z")
        self.assertEqual((made["result"], made["reasons"]), ("incomplete", ["INCONSISTENT_MEMBER:policy"]))

    def test_an_omitted_member_alerts_and_keeps_the_last_complete_set(self):
        first = backup_job.run(self.config, "2026-12-22T01:00:00Z")
        (self.dir / "site/documents").unlink()
        config = self.dir / "backup.json"
        config.write_text(json.dumps(self.config))
        done = subprocess.run([sys.executable, "-I", backup_job.__file__, str(config)],
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 1, done.stderr)
        self.assertEqual(self.state("backup-alert.json")["reasons"], ["MISSING_MEMBER:documents"])
        self.assertEqual(self.state("last-complete.json")["snapshot"], first["snapshot"])
        self.assertEqual(self.state("backup-manifest.json")["createdAt"], "2026-12-22T01:00:00Z")

    def test_an_unreachable_repository_alerts(self):
        made = backup_job.run({**self.config, "repository": str(self.dir / "absent")}, "2026-12-22T01:00:00Z")
        self.assertEqual(made["reasons"], ["REPOSITORY_ERROR"])
        self.assertEqual(self.state("backup-alert.json")["reasons"], ["REPOSITORY_ERROR"])


if __name__ == "__main__":
    unittest.main()
