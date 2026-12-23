"""US1: only a currently approved grant makes an administrator.

FR-003-03 (approval, active role, target, expiry, revocation); thresholds from
the constitution (45 days idle, 12 months revalidation, shorter grants first).
A fake clock is passed to every decision. Needs PyYAML and jsonschema.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
TOOL = ROOT / "deploy/identity/grants.py"
FIXTURES = ROOT / "tests/administration/fixtures"
ADMINS = "openwaf-admins"
SECOND = timedelta(seconds=1)


def stamp(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def at(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def grant(**changes):
    base = json.loads((FIXTURES / "valid/grant-current.json").read_text())
    return {**base, **changes}


class Grants(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.folder = Path(folder.name)
        self.users = self.folder / "users.yml"
        self.store = self.folder / "grants.json"
        self.revocations = self.folder / "revocations.json"
        self.revocations.write_text("[]")
        self.write_users(**{"admin-a": [ADMINS, "staff"], "user-a": ["staff"]})

    def write_users(self, **groups):
        self.users.write_text(yaml.safe_dump({"users": {
            name: {"disabled": False, "displayname": name, "password": "$argon2id$synthetic",
                   "email": f"{name}@openwaf.test", "groups": member} for name, member in groups.items()}}))

    def groups(self, name):
        return yaml.safe_load(self.users.read_text())["users"][name]["groups"]

    def run_tool(self, *action, now="2026-12-22T00:00:00Z", grants=None):
        if grants is not None:
            self.store.write_text(json.dumps({"grants": grants}))
        return subprocess.run([sys.executable, str(TOOL), *action, "--grants", str(self.store),
                               "--revocations", str(self.revocations), "--users", str(self.users),
                               "--now", now], capture_output=True, text=True, timeout=60)

    def admins(self, now="2026-12-22T00:00:00Z", grants=None):
        done = self.run_tool("reconcile", now=now, grants=grants)
        self.assertEqual(done.returncode, 0, done.stderr)
        report = json.loads(done.stdout)
        self.assertEqual([n for n in ("admin-a", "user-a") if ADMINS in self.groups(n)], report["admins"])
        return report

    def test_a_current_grant_makes_an_administrator_and_keeps_other_groups(self):
        self.write_users(**{"admin-a": ["staff"], "user-a": ["staff"]})
        self.assertEqual(self.admins(grants=[grant()])["admins"], ["admin-a"])
        self.assertEqual(self.groups("admin-a"), ["staff", ADMINS])

    def test_a_group_without_a_grant_is_withdrawn(self):
        self.assertEqual(self.admins(grants=[])["admins"], [])
        self.assertEqual(self.groups("admin-a"), ["staff"])

    def test_each_limit_one_second_before_on_and_after(self):
        start = at("2026-01-10T00:00:00Z")
        far = stamp(start + timedelta(days=900))
        cases = {
            "EXPIRED": (dict(expiresAt="2026-12-30T00:00:00Z", lastUsedAt="2026-12-20T00:00:00Z"),
                        at("2026-12-30T00:00:00Z")),
            "IDLE": (dict(lastUsedAt="2026-12-20T00:00:00Z"), at("2027-02-03T00:00:00Z")),
            "REVALIDATION_OVERDUE": (dict(approvedAt=stamp(start), revalidatedAt=stamp(start),
                                          lastUsedAt="2027-01-09T00:00:00Z", expiresAt=far),
                                     at("2027-01-10T00:00:00Z")),
        }
        for code, (changes, limit) in cases.items():
            with self.subTest(code):
                self.assertEqual(self.admins(stamp(limit - SECOND), [grant(**changes)])["admins"], ["admin-a"])
                for moment in (limit, limit + SECOND):
                    report = self.admins(stamp(moment), [grant(**changes)])
                    self.assertEqual(report["admins"], [])
                    self.assertIn(code, report["refused"]["grant-a"])

    def test_unused_grants_idle_from_their_approval(self):
        changes = dict(approvedAt="2026-12-01T00:00:00Z", lastUsedAt="2026-01-01T00:00:00Z")
        self.assertEqual(self.admins("2027-01-14T23:59:59Z", [grant(**changes)])["admins"], ["admin-a"])
        self.assertEqual(self.admins("2027-01-15T00:00:00Z", [grant(**changes)])["admins"], [])

    def test_unapproved_wrong_target_and_lesser_roles_are_refused(self):
        for code, changes in (("SELF_APPROVED", dict(approver="admin-a")),
                              ("NOT_YET_APPROVED", dict(approvedAt="2026-12-22T00:00:01Z")),
                              ("WRONG_TARGET", dict(target="grafana")),
                              ("WRONG_SCOPE", dict(scope="viewer"))):
            with self.subTest(code):
                report = self.admins(grants=[grant(**changes)])
                self.assertEqual(report["admins"], [])
                self.assertIn(code, report["refused"]["grant-a"])

    def test_the_next_deadline_is_the_earliest_limit_of_a_current_grant(self):
        report = self.admins(grants=[grant(expiresAt="2026-12-22T00:10:00Z")])
        self.assertEqual(report["nextDeadline"], "2026-12-22T00:10:00Z")

    def test_revocation_survives_a_restored_grant_store_and_user_file(self):
        self.admins(grants=[grant()])
        saved = self.users.read_text(), self.store.read_text()
        done = self.run_tool("revoke", "grant-a")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.groups("admin-a"), ["staff"])
        self.users.write_text(saved[0])
        self.store.write_text(saved[1])
        report = self.admins()
        self.assertEqual(report["admins"], [])
        self.assertIn("REVOKED", report["refused"]["grant-a"])

    def test_unusable_records_withdraw_every_administrator(self):
        good = json.dumps({"grants": [grant()]})
        for name, store, revocations in (("malformed", "{", "[]"),
                                         ("unknown field", json.dumps({"grants": [grant(extra=1)]}), "[]"),
                                         ("duplicate", json.dumps({"grants": [grant(), grant()]}), "[]"),
                                         ("no revocation list", good, None),
                                         ("bad revocation list", good, "{}")):
            with self.subTest(name):
                self.write_users(**{"admin-a": [ADMINS], "user-a": ["staff"]})
                self.store.write_text(store)
                self.revocations.unlink(missing_ok=True)
                if revocations is not None:
                    self.revocations.write_text(revocations)
                done = self.run_tool("reconcile")
                self.assertEqual(done.returncode, 2, done.stdout)
                self.assertEqual(self.groups("admin-a"), [])


if __name__ == "__main__":
    unittest.main()
