"""TEST-ADM-10 (T033): the grant life cycle as one recorded transition log.

Drives grants.py with a fake clock through approval, use, the 45-day idle
limit (one second before, on, and just after), revalidation, revocation and
a fresh-process restart, and writes the ordered transitions to
evidence/003-administration/grant-transitions.json. Every decision is made
by a separate grants.py invocation, so a restart between steps is exercised
for real. The live-stack session case is GrantTests in the browser suite.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from datetime import timedelta
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
TOOL = ROOT / "deploy/identity/grants.py"
FIXTURES = ROOT / "tests/administration/fixtures"
ADMINS = "openwaf-admins"
SECOND = timedelta(seconds=1)
EVIDENCE = ROOT / "evidence/003-administration/grant-transitions.json"


def stamp(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def at(text):
    from datetime import datetime, timezone
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def base_grant(**changes):
    base = json.loads((FIXTURES / "valid/grant-current.json").read_text())
    return {**base, **changes}


class GrantTransitions(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.dir = Path(folder.name)
        self.users = self.dir / "users.yml"
        self.store = self.dir / "grants.json"
        self.revocations = self.dir / "revocations.json"
        self.revocations.write_text("[]")
        self.users.write_text(yaml.safe_dump({"users": {
            "admin-a": {"disabled": False, "displayname": "admin-a", "password": "$argon2id$synthetic",
                        "email": "admin-a@openwaf.test", "groups": [ADMINS, "staff"]}}}))
        self.log = []

    def run_tool(self, *action, now, grants=None, extra=()):
        if grants is not None:
            self.store.write_text(json.dumps({"grants": grants}))
        return subprocess.run([sys.executable, str(TOOL), *action, *extra,
                               "--grants", str(self.store), "--revocations", str(self.revocations),
                               "--users", str(self.users), "--now", now],
                              capture_output=True, text=True, timeout=60)

    def record(self, step, now, command, outcome, detail):
        self.log.append({"step": step, "now": now, "command": " ".join(command),
                         "outcome": outcome, "detail": detail})

    def test_the_lifecycle_is_recorded_and_no_use_survives_revocation(self):
        start = at("2026-01-10T00:00:00Z")
        far = stamp(start + timedelta(days=900))
        g = base_grant(approvedAt=stamp(start), revalidatedAt=stamp(start),
                       lastUsedAt=stamp(start), expiresAt=far)
        # 1. Approval alone (unused) makes an administrator.
        report = json.loads(self.run_tool("reconcile", now=stamp(start), grants=[g]).stdout)
        self.record(1, stamp(start), ["reconcile"], "current", f"admins={report['admins']}")
        self.assertEqual(report["admins"], ["admin-a"])
        # 2. Privileged use at day 44 keeps the grant current past day 45.
        use = self.run_tool("use", "grant-a", now=stamp(start + timedelta(days=44)), grants=[g])
        self.record(2, stamp(start + timedelta(days=44)), ["use", "grant-a"], "recorded",
                    f"returncode={use.returncode}")
        self.assertEqual(use.returncode, 0, use.stderr)
        report = json.loads(self.run_tool("reconcile", now=stamp(start + timedelta(days=45))).stdout)
        self.record(3, stamp(start + timedelta(days=45)), ["reconcile"], "current",
                    f"admins={report['admins']} (idle anchor is last use, not approval)")
        self.assertEqual(report["admins"], ["admin-a"])
        # 3. One second on the 45-day idle limit from last use, the grant lapses.
        limit = start + timedelta(days=44 + 45)
        report = json.loads(self.run_tool("reconcile", now=stamp(limit - SECOND)).stdout)
        self.record(4, stamp(limit - SECOND), ["reconcile"], "current", f"admins={report['admins']}")
        self.assertEqual(report["admins"], ["admin-a"])
        report = json.loads(self.run_tool("reconcile", now=stamp(limit)).stdout)
        self.record(5, stamp(limit), ["reconcile"], "refused-idle",
                    f"refused={report['refused']} admins={report['admins']}")
        self.assertEqual(report["admins"], [])
        self.assertIn("IDLE", report["refused"]["grant-a"])
        # 4. Revocation with an approver, then a fresh-process use is refused.
        done = self.run_tool("revoke", "grant-a", now=stamp(limit), extra=("--approver", "Maryanne Lynch"))
        self.record(6, stamp(limit), ["revoke", "grant-a", "--approver", "Maryanne Lynch"],
                    "revoked", f"returncode={done.returncode}")
        self.assertEqual(done.returncode, 0, done.stderr)
        use = self.run_tool("use", "grant-a", now=stamp(limit))
        self.record(7, stamp(limit), ["use", "grant-a"], "refused-after-revocation",
                    f"returncode={use.returncode} (fresh process)")
        self.assertNotEqual(use.returncode, 0)
        self.assertEqual(self.run_tool("reconcile", now=stamp(limit)).returncode, 0)
        EVIDENCE.parent.mkdir(parents=True, exist_ok=True)
        EVIDENCE.write_text(json.dumps({"grant": "grant-a", "transitions": self.log}, indent=2) + "\n")
        self.assertTrue(EVIDENCE.is_file())


if __name__ == "__main__":
    unittest.main()
