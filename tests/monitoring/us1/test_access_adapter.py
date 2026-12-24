"""US1: grant, revocation, administrator and account changes become identity events (FR-004-02; LOG-10).

The changes come from the real 003 reconciler (deploy/identity/grants.py): revoke and reconcile
write the revocation list and the user file. The user file carries a synthetic canary in a
password hash, which must never reach an event.
"""
import importlib.util
import io
import contextlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "deploy/monitoring/adapter")]
import access_grants  # noqa: E402
import contracts  # noqa: E402

SPEC = importlib.util.spec_from_file_location("identity_grants", ROOT / "deploy/identity/grants.py")
identity_grants = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(identity_grants)

CANARY = "SECRETCANARY"
USERS = f"""users:
  admin-a:
    displayname: Synthetic Admin A
    password:
      algorithm: argon2
      hash: '$argon2id$v=19$m=65536,t=3,p=4$c2FsdA${CANARY}'
    groups:
      - openwaf-admins
  admin-b:
    displayname: Synthetic Admin B
    password:
      algorithm: argon2
      hash: '$argon2id$v=19$m=65536,t=3,p=4$c2FsdB$ZGlnZXN0'
    groups:
      - openwaf-admins
  viewer-c:
    displayname: Synthetic Viewer C
    password:
      algorithm: argon2
      hash: '$argon2id$v=19$m=65536,t=3,p=4$c2FsdEM$ZGlnZXN0'
    groups: []
"""


def grant(**changes):
    record = {"schemaVersion": "1.0.0", "grant": "grant-0001", "actor": "admin-a", "approver": "admin-b",
              "target": "management", "scope": "admin", "approvedAt": "2026-12-01T09:00:00Z",
              "lastUsedAt": "2026-12-20T09:00:00Z", "revalidatedAt": "2026-12-01T09:00:00Z",
              "expiresAt": "2027-06-01T00:00:00Z", "revokedAt": None}
    record.update(changes)
    return record


class Access(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.grants, self.revocations = root / "grants.json", root / "revocations.json"
        self.users, self.out = root / "users.yml", root / "out"
        self.out.mkdir()
        self.users.write_text(USERS)
        self.grants.write_text(json.dumps({"grants": [grant()]}))
        self.revocations.write_text("[]\n")
        self.stderr = io.StringIO()

    def step(self):
        with contextlib.redirect_stderr(self.stderr):
            return access_grants.step(self.grants, self.revocations, self.users, self.out)

    def events(self):
        path = self.out / "access.log"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    def pairs(self, events):
        return sorted((e["action"], e["target"]) for e in events)

    def test_first_pass_records_existing_grants_and_accounts_once(self):
        self.assertTrue(self.step())
        events = self.events()
        self.assertEqual(self.pairs(events), sorted([
            ("account-added", "admin-a"), ("account-added", "admin-b"), ("account-added", "viewer-c"),
            ("grant-approved", "admin-a"), ("membership-added", "admin-a"), ("membership-added", "admin-b")]))
        by_action = {e["action"]: e for e in events if e["target"] == "admin-a"}
        self.assertEqual((by_action["grant-approved"]["actor"], by_action["grant-approved"]["time"],
                          by_action["grant-approved"]["reason"]),
                         ("admin-b", "2026-12-01T09:00:00Z", "approved"))
        self.assertEqual(by_action["membership-added"]["reason"], "first-observed")
        self.assertEqual(self.step(), True)
        self.assertEqual(len(self.events()), len(events))

    def test_use_revocation_and_removal_are_each_recorded_once(self):
        self.step()
        self.grants.write_text(json.dumps({"grants": [grant(lastUsedAt="2026-12-22T10:00:00Z")]}))
        self.step()
        used = [e for e in self.events() if e["action"] == "grant-used"]
        self.assertEqual([(e["actor"], e["time"], e["result"]) for e in used],
                         [("admin-a", "2026-12-22T10:00:00Z", "succeeded")])
        # The real reconciler: the revocation list is written, then the group is withdrawn.
        before = len(self.events())
        identity_grants.revoke("grant-0001", self.revocations, approver="test-admin")
        identity_grants.reconcile(self.grants, self.revocations, self.users,
                                  identity_grants.moment("2026-12-23T00:00:00Z"))
        self.step()
        # No grant names admin-b as its holder, so the reconciler withdraws its group too.
        self.assertEqual(sorted((e["action"], e["target"], e["reason"]) for e in self.events()[before:]),
                         [("grant-revoked", "admin-a", "revoked"),
                          ("membership-removed", "admin-a", "removed"),
                          ("membership-removed", "admin-b", "removed")])
        self.assertEqual(self.step(), True)
        self.assertEqual(len([e for e in self.events() if e["action"] == "grant-revoked"]), 1)

    def test_account_removal_is_recorded_and_the_password_canary_never_leaves(self):
        self.step()
        text = self.users.read_text()
        self.users.write_text(text.split("  viewer-c:")[0])
        self.step()
        removed = [e for e in self.events() if e["action"] == "account-removed"]
        self.assertEqual([(e["target"], e["reason"]) for e in removed], [("viewer-c", "removed")])
        records = [{k: v for k, v in e.items() if k not in ("schemaVersion", "receivedAt")}
                   for e in self.events()]
        self.assertEqual(contracts.check("event", {"schemaVersion": "1.0.0", "events": records}, {}), [])
        self.assertEqual(len({e["eventId"] for e in self.events()}), len(self.events()))
        self.assertNotIn(CANARY, json.dumps(self.events()))
        self.assertTrue(all(e["source"] == "identity" and e["kind"] == "privilege" for e in self.events()))

    def test_an_unreadable_grant_store_is_reported_and_changes_nothing(self):
        self.step()
        before = self.events()
        self.grants.write_text("{not json")
        self.assertFalse(self.step())
        self.assertIn("cannot read", self.stderr.getvalue())
        self.assertEqual(self.events(), before)
        self.grants.write_text(json.dumps({"grants": [grant(lastUsedAt="2026-12-22T10:00:00Z")]}))
        self.assertTrue(self.step())
        self.assertEqual(len([e for e in self.events() if e["action"] == "grant-used"]), 1)

    def run_main(self):
        """The unit's own entry point, with stderr captured the way systemd captures it."""
        argv = [str(self.grants), str(self.revocations), str(self.users), str(self.out)]
        with contextlib.redirect_stderr(self.stderr):
            return access_grants.main(argv)

    def test_an_absent_user_file_is_reported_and_the_unit_does_not_fail(self):
        # The user file is a site value the installer never creates (handoff-001), so on a fresh
        # appliance openwaf-access-adapter.timer runs this unit every five minutes with no user
        # file. It must report the absence and stay successful; a permanently failed unit hides
        # real failures behind one that is expected until the site supplies the file.
        self.users.unlink()
        self.assertEqual(self.run_main(), 0)
        self.assertIn("cannot read records", self.stderr.getvalue())
        self.assertEqual(self.events(), [])

    def test_an_absent_grant_store_is_reported_and_the_unit_does_not_fail(self):
        # The installer creates the grant store only where absent; a restored or moved identity
        # folder can leave it missing. Same contract as the absent user file.
        self.grants.unlink()
        self.assertEqual(self.run_main(), 0)
        self.assertIn("cannot read records", self.stderr.getvalue())

    def test_a_corrupt_grant_store_still_fails_the_unit(self):
        # The positive control: a present but unreadable store is a real failure, not an absent
        # site value. It must keep exiting 2 so systemd reports the unit as failed.
        self.grants.write_text("{not json")
        self.assertEqual(self.run_main(), 2)
        self.assertIn("cannot read records", self.stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
