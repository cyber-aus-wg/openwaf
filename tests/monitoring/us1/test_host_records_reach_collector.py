"""US1: real 003 privilege changes and 005 job records reach the synthetic collector (FR-004-02; LOG-10, LOG-12).

The changes are made by the real reconciler (deploy/identity/grants.py) and the real job writer
(tools/maintenance/assessment/job.py). The two host adapters read those files and write into the
producer folder that the forwarder reads. Only the collector is synthetic. A feed location carries
a canary in a credential position, and a password hash in the user file carries another.
"""
import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools"), str(ROOT / "tools/maintenance/assessment"),
                str(ROOT / "deploy/monitoring/adapter")]
import access_grants  # noqa: E402
import job  # noqa: E402
import maintenance_jobs  # noqa: E402
import rig  # noqa: E402

SPEC = importlib.util.spec_from_file_location("identity_grants", ROOT / "deploy/identity/grants.py")
identity_grants = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(identity_grants)

CANARY = "SECRETCANARY"
NOW = "2026-12-23T00:00:00Z"
USERS = {"users": {
    "admin-a": {"displayname": "Synthetic Admin A", "groups": ["openwaf-admins"],
                "password": {"algorithm": "argon2", "hash": f"$argon2id$v=19$m=65536,t=3,p=4$x${CANARY}"}},
    "admin-b": {"displayname": "Synthetic Admin B", "groups": ["openwaf-admins"],
                "password": {"algorithm": "argon2", "hash": "$argon2id$v=19$m=65536,t=3,p=4$y$ZGlnZXN0"}}}}
GRANT = {"schemaVersion": "1.0.0", "grant": "grant-0001", "actor": "admin-a", "approver": "admin-b",
           "target": "management", "scope": "admin", "approvedAt": "2026-12-01T09:00:00Z",
           "lastUsedAt": "2026-12-20T09:00:00Z", "revalidatedAt": "2026-12-01T09:00:00Z",
           "expiresAt": "2027-06-01T00:00:00Z", "revokedAt": None}


def refuse():
    raise OSError("synthetic refusal")


class HostRecords(unittest.TestCase):
    def test_privilege_and_maintenance_records_arrive_once_without_secrets(self):
        stack = rig.Rig("openwaf-004-test", sources="identity")
        self.addCleanup(stack.stop)
        folder = Path(tempfile.mkdtemp(prefix="openwaf-004-host-"))
        self.addCleanup(shutil.rmtree, folder, True)
        identity, state = folder / "identity", folder / "maintenance"
        (state / "feeds").mkdir(parents=True)
        identity.mkdir()
        producers = stack.dir / "producers"
        grants, revocations, users = identity / "grants.json", identity / "revocations.json", identity / "users.yml"
        grants.write_text(json.dumps({"grants": [GRANT]}))
        revocations.write_text("[]\n")
        users.write_text(json.dumps(USERS))
        (state / "feeds/scanner-db.json").write_text(json.dumps(
            {"source": "scanner-db", "lastAttemptAt": "2026-12-23T00:00:00Z", "lastSuccessAt": None,
             "lastError": "DOWNLOAD_FAILED", "publishedAt": None,
             "location": f"https://ci-user:{CANARY}@feeds.example.test/db.tar.gz"}))
        job.run(str(state / "assessment.job.json"), refuse, "2026-12-23T00:00:00Z", 12, 0)

        stack.start("logging", "collector")
        # The host jobs run in order, each reading what the producers have changed.
        self.assertTrue(access_grants.step(grants, revocations, users, producers))
        self.assertEqual(maintenance_jobs.step(state, producers), 2)
        job.run(str(state / "assessment.job.json"), lambda: None, "2026-12-23T12:00:00Z", 12, 0)
        maintenance_jobs.step(state, producers)

        identity_grants.revoke("grant-0001", revocations, approver="test-admin")
        identity_grants.reconcile(grants, revocations, users, identity_grants.moment(NOW))
        self.assertTrue(access_grants.step(grants, revocations, users, producers))

        expected = {}
        for name in ("access.log", "maintenance.log"):
            for line in (producers / name).read_text().splitlines():
                expected[json.loads(line)["eventId"]] = json.loads(line)
        # access: approval, two memberships, two accounts, then revocation and two withdrawals;
        # maintenance: a failed run, a failed feed, then a successful run.
        self.assertEqual(len(expected), 8 + 3)
        rig.wait_for(lambda: len(stack.received()) >= len(expected), seconds=60, what="host receipts")
        received = stack.received()
        self.assertEqual(len(received), len(expected))
        self.assertEqual(sorted(r["eventId"] for r in received), sorted(expected))
        self.assertEqual({(r["action"], r["target"], r["result"]) for r in received},
                         {(e["action"], e["target"], e["result"]) for e in expected.values()})
        self.assertIn(("grant-revoked", "admin-a", "succeeded"),
                      {(r["action"], r["target"], r["result"]) for r in received})
        exported = json.dumps(received)
        self.assertNotIn(CANARY, exported)


if __name__ == "__main__":
    unittest.main()
