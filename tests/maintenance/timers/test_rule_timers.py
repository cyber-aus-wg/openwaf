"""Host timers for the 005 policy availability check and the 008 catalogue refresh (FR-005-06, FR-008-03, T010).

Cadence: policy availability every 15 minutes online; full source catalogue refresh every six hours.
Units live in deploy/debian/systemd beside the 001 units. Nothing is installed, enabled or started here.
The 005 policy entrypoint does not exist yet (005 T024 work). The static and systemd-analyze checks
below do not claim that either job runs under systemd.
"""
import configparser
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SYSTEMD = ROOT / "deploy" / "debian" / "systemd"
POLICY = "openwaf-policy-check"
REFRESH = "openwaf-rules-refresh"
NEW_UNITS = [f"{POLICY}.timer", f"{POLICY}.service", f"{REFRESH}.timer", f"{REFRESH}.service"]


def parse(name):
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.optionxform = str
    parser.read_string((SYSTEMD / name).read_text())
    return parser


class PolicyCheckTimer(unittest.TestCase):
    def test_timer_runs_every_fifteen_minutes_and_catches_up(self):
        timer = parse(f"{POLICY}.timer")["Timer"]
        self.assertEqual(timer["OnUnitActiveSec"], "15min")
        self.assertIn("OnBootSec", timer)

    def test_service_is_a_oneshot_that_checks_the_manifest_and_writes_no_active_state(self):
        service = parse(f"{POLICY}.service")["Service"]
        self.assertEqual(service["Type"], "oneshot")
        self.assertIn("policy", service["ExecStart"])
        self.assertIn("check", service["ExecStart"].split())
        self.assertNotIn("activate", service["ExecStart"])

    def test_service_entrypoint_exists(self):
        program = parse(f"{POLICY}.service")["Service"]["ExecStart"].split()[2]
        self.assertTrue((ROOT / program.removeprefix("/opt/openwaf/")).is_file(), program)


class RuleRefreshTimer(unittest.TestCase):
    def test_timer_refreshes_the_catalogue_every_six_hours(self):
        timer = parse(f"{REFRESH}.timer")["Timer"]
        self.assertEqual(timer["OnUnitActiveSec"], "6h")
        self.assertIn("OnBootSec", timer)

    def test_service_is_a_oneshot_refresh_with_no_activation(self):
        service = parse(f"{REFRESH}.service")["Service"]
        self.assertEqual(service["Type"], "oneshot")
        self.assertIn("refresh", service["ExecStart"].split())
        self.assertNotIn("activate", service["ExecStart"])

    def test_service_runs_unprivileged_with_no_second_scheduler(self):
        service = parse(f"{REFRESH}.service")["Service"]
        self.assertEqual(service.get("NoNewPrivileges"), "yes")
        self.assertNotIn("Restart", service)


    def test_service_stages_under_a_transient_unprivileged_identity(self):
        # FR-008-05. /var/lib/openwaf is root-only (001), so the state has its own folder.
        service = parse(f"{REFRESH}.service")["Service"]
        self.assertEqual(service.get("DynamicUser"), "yes")
        self.assertEqual(service.get("StateDirectory"), "openwaf-rule-updates")
        self.assertTrue(service["ExecStart"].endswith(" /var/lib/openwaf-rule-updates"))

    def test_service_entrypoint_exists(self):
        program = parse(f"{REFRESH}.service")["Service"]["ExecStart"].split()[2]
        self.assertTrue((ROOT / program.removeprefix("/opt/openwaf/")).is_file(), program)


class UnitVerification(unittest.TestCase):
    def test_systemd_accepts_the_new_units(self):
        self.assertTrue(shutil.which("systemd-analyze"), "systemd-analyze is required")
        with tempfile.TemporaryDirectory() as folder:
            names = []
            for name in NEW_UNITS:
                copy = Path(folder) / name
                copy.write_text((SYSTEMD / name).read_text().replace("/opt/openwaf", str(ROOT)))
                names.append(str(copy))
            done = subprocess.run(["systemd-analyze", "verify", "--man=no", *names],
                                  capture_output=True, text=True)
            complaints = [line for line in done.stderr.splitlines() if folder in line]
            self.assertEqual((done.returncode, complaints), (0, []), done.stderr)


if __name__ == "__main__":
    unittest.main()
