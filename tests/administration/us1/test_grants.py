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
        done = self.run_tool("revoke", "grant-a", "--approver", "owner-a")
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


    def stored(self):
        return json.loads(self.store.read_text())["grants"][0]

    def test_recorded_use_keeps_an_active_grant_past_45_days_from_approval(self):
        # Approved 1 December 2026, used on day 40. Without the use it ends on day 45 (15 January).
        approved = dict(approvedAt="2026-12-01T00:00:00Z", lastUsedAt="2026-12-01T00:00:00Z")
        done = self.run_tool("use", "grant-a", now="2027-01-10T00:00:00Z", grants=[grant(**approved)])
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.stored()["lastUsedAt"], "2027-01-10T00:00:00Z")
        self.assertEqual(self.admins("2027-01-20T00:00:00Z")["admins"], ["admin-a"])
        # The idle limit now runs 45 days from the recorded use, and the grant still expires on its own date.
        self.assertEqual(self.admins("2027-02-23T23:59:59Z")["admins"], ["admin-a"])
        report = self.admins("2027-02-24T00:00:00Z")
        self.assertEqual(report["admins"], [])
        self.assertIn("IDLE", report["refused"]["grant-a"])

    def test_a_use_that_is_refused_records_nothing_and_revives_nothing(self):
        approved = dict(approvedAt="2026-12-01T00:00:00Z", lastUsedAt="2026-12-01T00:00:00Z")
        done = self.run_tool("use", "grant-a", now="2027-01-15T00:00:00Z", grants=[grant(**approved)])
        self.assertEqual(done.returncode, 2, done.stdout)
        self.assertIn("IDLE", done.stderr)
        self.assertEqual(self.stored()["lastUsedAt"], "2026-12-01T00:00:00Z")
        self.assertEqual(self.admins("2027-01-15T00:00:00Z")["admins"], [])

    def test_a_revoked_or_unknown_grant_cannot_be_used(self):
        self.admins(grants=[grant()])
        self.assertEqual(self.run_tool("revoke", "grant-a", "--approver", "owner-a").returncode, 0)
        done = self.run_tool("use", "grant-a", now="2026-12-22T00:00:00Z")
        self.assertEqual(done.returncode, 2, done.stdout)
        self.assertIn("REVOKED", done.stderr)
        self.assertEqual(self.stored()["lastUsedAt"], "2026-12-20T00:00:00Z")
        done = self.run_tool("use", "grant-zz", now="2026-12-22T00:00:00Z", grants=[grant()])
        self.assertEqual(done.returncode, 2, done.stdout)
        self.assertIn("UNKNOWN", done.stderr)

    def test_an_earlier_use_never_moves_the_recorded_use_back(self):
        done = self.run_tool("use", "grant-a", now="2026-12-10T00:00:00Z", grants=[grant()])
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(self.stored()["lastUsedAt"], "2026-12-20T00:00:00Z")

    def test_sign_in_alone_does_not_record_use(self):
        # Only the privileged-use action writes lastUsedAt; reconciling after a login does not.
        self.admins("2026-12-22T00:00:00Z", grants=[grant(lastUsedAt="2026-12-01T00:00:00Z",
                                                          approvedAt="2026-12-01T00:00:00Z")])
        self.assertEqual(self.stored()["lastUsedAt"], "2026-12-01T00:00:00Z")

    def journal(self):
        path = self.folder / "grant-changes.jsonl"
        if not path.exists():
            return []
        return [json.loads(line) for line in path.read_text().splitlines()]

    def test_revoking_without_an_approver_is_refused_and_changes_nothing(self):
        self.admins(grants=[grant()])
        done = subprocess.run([sys.executable, str(TOOL), "revoke", "grant-a", "--grants", str(self.store),
                               "--revocations", str(self.revocations), "--users", str(self.users)],
                              capture_output=True, text=True, timeout=60)
        self.assertEqual(done.returncode, 2, done.stdout)
        self.assertEqual(json.loads(self.revocations.read_text()), [])
        self.assertEqual(self.journal(), [])

    def test_a_revocation_records_who_approved_it(self):
        self.admins(grants=[grant()])
        done = self.run_tool("revoke", "grant-a", "--approver", "owner-b")
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertEqual(json.loads(self.revocations.read_text()), ["grant-a"])
        revoked = [e for e in self.journal() if e["action"] == "revoked"]
        self.assertEqual([(e["grant"], e["approver"]) for e in revoked], [("grant-a", "owner-b")])
        self.assertEqual(sorted(revoked[0]), ["action", "approver", "at", "grant"])
        # The withdrawal that follows names the governing grant and the cause.
        withdrawn = [e for e in self.journal() if e["action"] == "admin-withdrawn"]
        self.assertEqual([(e["user"], e["grant"], e["cause"]) for e in withdrawn],
                         [("admin-a", "grant-a", "REVOKED")])

    def test_granting_and_withdrawing_administration_records_the_grant_approver(self):
        self.write_users(**{"admin-a": ["staff"], "user-a": ["staff"]})
        self.assertEqual(self.admins(grants=[grant()])["admins"], ["admin-a"])
        self.assertEqual(self.admins(grants=[])["admins"], [])
        self.assertEqual([(e["action"], e["user"], e["grant"], e["approver"]) for e in self.journal()],
                         [("admin-granted", "admin-a", "grant-a", "owner-a"),
                          ("admin-withdrawn", "admin-a", None, "unrecorded")])

    def test_an_unchanged_reconciliation_adds_no_journal_entries(self):
        self.write_users(**{"admin-a": ["staff"], "user-a": ["staff"]})
        self.admins(grants=[grant()])
        self.admins(grants=[grant()], now="2026-12-23T00:00:00Z")
        self.assertEqual([e["action"] for e in self.journal()], ["admin-granted"])

    def test_the_journal_keeps_earlier_entries_when_a_later_change_is_made(self):
        self.write_users(**{"admin-a": ["staff"], "user-a": ["staff"]})
        self.admins(grants=[grant()])
        before = (self.folder / "grant-changes.jsonl").read_text()
        self.run_tool("revoke", "grant-a", "--approver", "owner-b")
        self.run_tool("revoke", "grant-zz", "--approver", "owner-c")
        self.assertTrue((self.folder / "grant-changes.jsonl").read_text().startswith(before))
        self.assertEqual([e["action"] for e in self.journal()],
                         ["admin-granted", "revoked", "admin-withdrawn", "revoked"])


if __name__ == "__main__":
    unittest.main()
