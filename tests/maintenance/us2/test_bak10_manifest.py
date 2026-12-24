"""T025 (BAK-10): the manifest names the migration version and release by digest,
and every failed export alerts instead of crashing.

Real restic on a disposable local repository, synthetic data only.
"""
import json
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "tools/recovery"))
import backup_job  # noqa: E402
import contracts  # noqa: E402
import recovery  # noqa: E402

AT = "2026-12-22T01:00:00Z"


class Manifest(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        (self.dir / "site").mkdir()
        for name in recovery.FILE_MEMBERS:
            (self.dir / "site" / name).write_text(f"synthetic {name}\n")
        (self.dir / "site/permissions").write_text(json.dumps({"grants": []}))
        with closing(sqlite3.connect(self.dir / "identity.sqlite3")) as con, con:
            con.execute("create table record(label text)")
        (self.dir / "password").write_text("synthetic-fixture-only\n")
        self.config = {"repository": str(self.dir / "repo"), "passwordFile": str(self.dir / "password"),
                       "site": str(self.dir / "site"), "database": str(self.dir / "identity.sqlite3"),
                       "release": "release-a", "migrationVersion": "schema-7",
                       "revocationsAsOf": "2026-12-22T00:00:00Z", "keyCustodyRef": "secret:recovery/key-a",
                       "state": str(self.dir / "state")}
        self.repo = recovery.Repository(self.config["repository"], self.config["passwordFile"])
        self.repo.init()

    def made(self):
        made = backup_job.run(self.config, AT)
        self.assertEqual(made["result"], "complete", made)
        return made, json.loads((self.dir / "state/backup-manifest.json").read_text())

    def test_manifest_carries_migration_version_and_release_digest(self):
        _, manifest = self.made()
        self.assertEqual(manifest.get("migrationVersion"), "schema-7")
        self.assertEqual(manifest.get("releaseDigest"), recovery.digest(self.dir / "site/release"))

    def test_contract_requires_both_fields_and_a_sha256_digest(self):
        _, manifest = self.made()
        self.assertEqual(contracts.check("recovery-set", manifest, {}), [])
        for field, bad in (("migrationVersion", None), ("releaseDigest", None), ("migrationVersion", ""),
                           ("releaseDigest", "release-a"), ("releaseDigest", "sha256:" + "a" * 63)):
            with self.subTest(field=field, bad=bad):
                changed = {**manifest, field: bad}
                if bad is None:
                    del changed[field]
                self.assertTrue(contracts.check("recovery-set", changed, {}))

    def test_a_release_digest_that_is_not_the_release_member_is_refused(self):
        self.made()
        export = self.dir / "export"
        made = recovery.backup(self.repo, self.dir / "site", self.dir / "identity.sqlite3", export,
                               self.dir / "last.json", "release-a", AT, AT, "secret:recovery/key-a", "schema-7")
        self.assertEqual(made["result"], "complete", made)
        manifest = json.loads((export / "manifest.json").read_text())
        manifest["releaseDigest"] = "sha256:" + "0" * 64
        (export / "manifest.json").write_text(json.dumps(manifest))
        report = recovery.restore(
            self.repo, self.repo.snapshot(export), self.dir / "restored",
            revocations={"asOf": AT, "revoked": []}, eligible=lambda release: [], verify=lambda folder: True,
            incident=AT, clock=lambda: AT, targets={"recoveryTimeSeconds": 600, "dataAgeSeconds": 600})
        self.assertEqual((report["admit"], report["reasons"]), (False, ["RELEASE_DIGEST_MISMATCH"]))

    def test_an_unreadable_database_alerts_and_keeps_the_last_complete_set(self):
        first, _ = self.made()
        (self.dir / "identity.sqlite3").write_bytes(b"not a database at all" * 100)
        made = backup_job.run(self.config, "2026-12-22T02:00:00Z")
        self.assertEqual(made["reasons"], ["INCONSISTENT_MEMBER:identity-database"])
        state = self.dir / "state"
        self.assertEqual(json.loads((state / "backup-alert.json").read_text())["reasons"], made["reasons"])
        self.assertEqual(json.loads((state / "last-complete.json").read_text())["snapshot"], first["snapshot"])
        self.assertEqual(list(state.glob("export*")), [])


if __name__ == "__main__":
    unittest.main()
