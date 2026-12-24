"""T026 (BAK-10): PROPOSED default objectives and the outside check of the last complete set.

The defaults are proposals pending the custodian's sign-off. These tests show they
are internally consistent and cannot be mistaken for approved targets.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/recovery"))
OBJECTIVES = ROOT / "tools/recovery/proposed-objectives.json"
MONITOR = ROOT / "tools/recovery/backup_monitor.py"
TIERS = ("critical", "important", "standard")


class Proposed(unittest.TestCase):
    def test_marked_proposed_with_no_approval_and_a_reason_for_every_value(self):
        document = json.loads(OBJECTIVES.read_text())
        self.assertEqual(document["status"], "PROPOSED_DEFAULT_PENDING_CUSTODIAN_SIGN_OFF")
        self.assertEqual(document["defaultTier"], "critical")
        self.assertNotIn("approvedBy", json.dumps(document))
        for name in TIERS:
            tier = document["tiers"][name]
            for key in ("appliesTo", "reasonDataAge", "reasonRecoveryTime", "reasonRetention"):
                self.assertTrue(tier[key].strip(), (name, key))

    def test_the_schedule_and_alert_age_sit_inside_the_recovery_point(self):
        tiers = json.loads(OBJECTIVES.read_text())["tiers"]
        for name in TIERS:
            tier = tiers[name]
            with self.subTest(name):
                self.assertLessEqual(2 * tier["backupIntervalSeconds"], tier["dataAgeSeconds"])
                self.assertGreater(tier["maxAgeSeconds"], tier["backupIntervalSeconds"])
                self.assertLess(tier["maxAgeSeconds"], tier["dataAgeSeconds"])
        for key in ("dataAgeSeconds", "recoveryTimeSeconds", "backupIntervalSeconds"):
            self.assertEqual([tiers[n][key] for n in TIERS], sorted(tiers[n][key] for n in TIERS), key)

    def test_the_shipped_timer_follows_the_default_tier(self):
        tier = json.loads(OBJECTIVES.read_text())["tiers"]["critical"]
        timer = (ROOT / "deploy/debian/systemd/openwaf-backup.timer").read_text()
        self.assertIn(f"OnCalendar=*-*-* 00/{tier['backupIntervalSeconds'] // 3600}:00:00\n", timer)
        self.assertIn("Persistent=true", timer)

    def test_the_restore_job_reads_an_unsigned_tier_as_unapproved(self):
        tier = json.loads(OBJECTIVES.read_text())["tiers"]["critical"]
        self.assertFalse(tier.get("approvedBy") or tier.get("approvedAt"))


class OutsideMonitor(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.last = self.dir / "last-complete.json"

    def run_monitor(self, *extra, at="2026-12-24T00:00:00Z"):
        if at is not None:
            self.last.write_text(json.dumps({"snapshot": "s", "set": "set-a", "createdAt": at}))
        return subprocess.run([sys.executable, "-I", str(MONITOR), str(OBJECTIVES), str(self.last), *extra],
                              capture_output=True, text=True)

    def test_fresh_up_to_the_limit_then_stale(self):
        for now, code in (("2026-12-24T03:00:00Z", 0), ("2026-12-24T03:00:01Z", 1)):
            done = self.run_monitor("--now", now)
            self.assertEqual(done.returncode, code, done.stdout + done.stderr)
        self.assertEqual(json.loads(done.stdout), {"alert": "BACKUP_STALE", "ageSeconds": 10801, "tier": "critical",
                                                   "status": "PROPOSED_DEFAULT_PENDING_CUSTODIAN_SIGN_OFF"})
        self.assertEqual(self.run_monitor("--tier", "standard", "--now", "2026-12-25T00:00:00Z").returncode, 0)

    def test_missing_damaged_or_future_references_alert(self):
        done = self.run_monitor(at=None)
        self.assertEqual((done.returncode, json.loads(done.stdout)["alert"]), (1, "NO_COMPLETE_SET"))
        self.last.write_text("damaged")
        done = self.run_monitor(at=None)
        self.assertEqual((done.returncode, json.loads(done.stdout)["alert"]), (1, "NO_COMPLETE_SET"))
        done = self.run_monitor("--now", "2026-12-23T00:00:00Z")
        self.assertEqual((done.returncode, json.loads(done.stdout)["alert"]), (1, "CLOCK_ERROR"))

    def test_an_unknown_tier_cannot_start(self):
        self.assertEqual(self.run_monitor("--tier", "none").returncode, 2)


if __name__ == "__main__":
    unittest.main()
