"""LOG-10 (004 T021): the access adapter names the operator behind a change.

003's grant-changes journal (written by grants.py reconcile/revoke) names
the approver of each revocation and administrator change. The adapter
reads it, when present, instead of recording the actor as unrecorded. A
missing or corrupt journal never fails the unit: the actor stays
unrecorded, as before.
"""
import contextlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "deploy/monitoring/adapter"))
import access_grants  # noqa: E402

USERS = """users:
  admin-a:
    displayname: Synthetic Admin A
    password: $argon2id$synthetic
    groups: [openwaf-admins, staff]
"""


def grant(**changes):
    record = {"schemaVersion": "1.0.0", "grant": "grant-0001", "actor": "admin-a", "approver": "admin-b",
              "target": "management", "scope": "admin", "approvedAt": "2026-12-01T09:00:00Z",
              "lastUsedAt": "2026-12-20T09:00:00Z", "revalidatedAt": "2026-12-01T09:00:00Z",
              "expiresAt": "2027-06-01T00:00:00Z", "revokedAt": None}
    record.update(changes)
    return record


class AccessActors(unittest.TestCase):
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

    def step(self):
        with contextlib.redirect_stderr(io.StringIO()):
            return access_grants.step(self.grants, self.revocations, self.users, self.out)

    def events(self):
        path = self.out / "access.log"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    def journal(self, *entries):
        (self.revocations.parent / "grant-changes.jsonl").write_text(
            "".join(json.dumps(e) + "\n" for e in entries))

    def test_revocation_and_withdrawal_name_the_journal_approver(self):
        self.assertTrue(self.step())
        self.grants.write_text(json.dumps({"grants": [grant(revokedAt="2026-12-23T00:00:00Z")]}))
        self.revocations.write_text(json.dumps(["grant-0001"]) + "\n")
        self.users.write_text(USERS.replace("groups: [openwaf-admins, staff]", "groups: [staff]"))
        self.journal(
            {"at": "2026-12-23T00:00:00Z", "action": "revoked", "grant": "grant-0001",
             "approver": "test-admin"},
            {"at": "2026-12-23T00:00:00Z", "action": "admin-withdrawn", "user": "admin-a",
             "grant": "grant-0001", "approver": "admin-b", "cause": "IDLE"})
        self.assertTrue(self.step())
        by_action = {e["action"]: e for e in self.events()}
        self.assertEqual(by_action["grant-revoked"]["actor"], "test-admin")
        self.assertEqual(by_action["membership-removed"]["actor"], "admin-b")

    def test_without_a_journal_the_actor_stays_unrecorded(self):
        self.assertTrue(self.step())
        self.grants.write_text(json.dumps({"grants": [grant(revokedAt="2026-12-23T00:00:00Z")]}))
        self.revocations.write_text(json.dumps(["grant-0001"]) + "\n")
        self.assertTrue(self.step())
        self.assertEqual(next(e for e in self.events() if e["action"] == "grant-revoked")["actor"],
                         "unrecorded")

    def test_a_corrupt_journal_never_fails_the_unit(self):
        self.assertTrue(self.step())
        (self.revocations.parent / "grant-changes.jsonl").write_text("{not json\n")
        self.grants.write_text(json.dumps({"grants": [grant(lastUsedAt="2026-12-22T10:00:00Z")]}))
        self.assertTrue(self.step())


if __name__ == "__main__":
    unittest.main()
