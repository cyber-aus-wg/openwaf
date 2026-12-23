"""INV-11 / TEST-INV-11 (FR-001-01): the support status check runs daily from an installed host.

The unit files are the installed form of the check; these assertions read the shipped files so the
schedule cannot drift from the status command the procedure in policies/retire.md names.
"""
import configparser
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SYSTEMD = ROOT / "deploy/debian/systemd"
sys.path.insert(0, str(ROOT / "deploy/debian"))

import install_appliance as installer  # noqa: E402

SERVICE = "openwaf-support.service"
TIMER = "openwaf-support.timer"
LIVE = "/srv/openwaf/inventory/live.json"
RECOVERY = "/srv/openwaf/inventory/recovery.json"
OUTPUT = "/srv/openwaf/evidence/support-status.json"


def unit(name):
    parser = configparser.ConfigParser(strict=False, interpolation=None)
    parser.optionxform = str
    parser.read_string((SYSTEMD / name).read_text())
    return parser


class SupportSchedule(unittest.TestCase):
    def test_service_runs_the_status_check_on_live_and_recovery_inventories(self):
        command = unit(SERVICE)["Service"]["ExecStart"]
        self.assertIn("support.py status", command)
        self.assertIn("/opt/openwaf/policies/support.json", command)
        self.assertIn(LIVE, command)
        self.assertIn(RECOVERY, command)

    def test_service_replaces_the_saved_status_only_after_a_complete_run(self):
        command = unit(SERVICE)["Service"]["ExecStart"]
        # The check writes a temporary file and renames it, so a failed run keeps the last status.
        self.assertIn(f"{OUTPUT}.new", command)
        self.assertIn(f"mv {OUTPUT}.new {OUTPUT}", command)

    def test_service_is_a_oneshot_that_can_run_unprivileged_paths_only(self):
        service = unit(SERVICE)["Service"]
        self.assertEqual(service["Type"], "oneshot")
        self.assertNotIn("sudo", service["ExecStart"])

    def test_timer_runs_daily_and_catches_up_after_downtime(self):
        timer = unit(TIMER)["Timer"]
        self.assertEqual(timer["OnCalendar"], "daily")
        self.assertEqual(timer["Persistent"], "true")
        self.assertEqual(unit(TIMER)["Install"]["WantedBy"], "timers.target")

    def test_installer_installs_and_enables_the_schedule(self):
        self.assertIn(SERVICE, installer.ALWAYS_UNITS)
        self.assertIn(TIMER, installer.ALWAYS_UNITS)
        self.assertIn(TIMER, installer.ENABLE_UNITS)

    def test_both_units_are_present_in_the_shipped_source(self):
        self.assertTrue((SYSTEMD / SERVICE).is_file())
        self.assertTrue((SYSTEMD / TIMER).is_file())


if __name__ == "__main__":
    unittest.main()
