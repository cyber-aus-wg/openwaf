"""H-16 and handoff-004: the grants watcher and the host adapters are installed and supervised (FR-001-09, FR-003-03)."""
import configparser
import sys
import unittest
from pathlib import Path
from unittest import mock

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(ROOT / "deploy/debian"))

import install_appliance as installer  # noqa: E402
from test_appliance_installer import Fixture  # noqa: E402

SYSTEMD = ROOT / "deploy/debian/systemd"
GRANTS = "/srv/openwaf/identity/grants.json"
REVOCATIONS = "/srv/openwaf/identity/revocations.json"
USERS = "/srv/openwaf/identity/users/users.yml"
NEW_UNITS = ("openwaf-grants.service", "openwaf-maintenance-adapter.service", "openwaf-maintenance-adapter.timer",
             "openwaf-access-adapter.service", "openwaf-access-adapter.timer")


def unit(name):
    parser = configparser.ConfigParser(strict=False, interpolation=None)
    parser.optionxform = str
    parser.read_string((SYSTEMD / name).read_text())
    return parser


class UnitFiles(unittest.TestCase):
    def test_every_new_unit_exists(self):
        for name in NEW_UNITS:
            self.assertTrue((SYSTEMD / name).is_file(), name)

    def test_the_installer_copies_and_enables_them(self):
        for name in NEW_UNITS:
            self.assertIn(name, installer.ALWAYS_UNITS)
        for name in ("openwaf-grants.service", "openwaf-maintenance-adapter.timer", "openwaf-access-adapter.timer"):
            self.assertIn(name, installer.SUPERVISED_UNITS)

    def test_the_watcher_follows_the_grants_and_restarts_on_failure(self):
        service = unit("openwaf-grants.service")["Service"]
        self.assertEqual(
            service["ExecStart"],
            f"/usr/bin/python3 -I /opt/openwaf/deploy/identity/grants.py watch --grants {GRANTS} "
            f"--revocations {REVOCATIONS} --users {USERS}")
        self.assertEqual(service["Restart"], "always")
        self.assertEqual(service["NoNewPrivileges"], "yes")

    def test_the_maintenance_adapter_reads_job_state_and_writes_producer_logs_without_network(self):
        service = unit("openwaf-maintenance-adapter.service")["Service"]
        self.assertEqual(
            service["ExecStart"],
            "/usr/bin/python3 -I /srv/openwaf/monitoring/adapter/maintenance_jobs.py "
            "/var/lib/openwaf/maintenance /srv/openwaf/producer-logs")
        self.assertEqual(service["PrivateNetwork"], "yes")
        self.assertEqual(service["ReadWritePaths"], "/srv/openwaf/producer-logs")
        self.assertIn("/var/lib/openwaf/maintenance", service["ReadOnlyPaths"])

    def test_the_access_adapter_reads_three_identity_files_and_writes_producer_logs(self):
        service = unit("openwaf-access-adapter.service")["Service"]
        self.assertEqual(
            service["ExecStart"],
            f"/usr/bin/python3 -I /srv/openwaf/monitoring/adapter/access_grants.py {GRANTS} {REVOCATIONS} "
            f"{USERS} /srv/openwaf/producer-logs")
        self.assertEqual(service["PrivateNetwork"], "yes")
        self.assertEqual(service["ReadWritePaths"], "/srv/openwaf/producer-logs")
        self.assertIn("/srv/openwaf/identity", service["ReadOnlyPaths"].split())

    def test_adapter_timers_run_periodically(self):
        for name in ("openwaf-maintenance-adapter.timer", "openwaf-access-adapter.timer"):
            self.assertEqual(unit(name)["Timer"]["OnUnitActiveSec"], "5min", name)


class Installation(Fixture):
    def test_the_watcher_and_adapter_timers_are_started_and_python_yaml_installed(self):
        self.apply()
        self.assertIn(["systemctl", "enable", "--now", "openwaf-grants.service",
                       "openwaf-maintenance-adapter.timer", "openwaf-access-adapter.timer"], self.calls)
        installs = [c for c in self.calls if c[:2] == ["apt-get", "install"]]
        self.assertTrue(installs and "python3-yaml" in installs[0])

    def test_units_are_copied_to_the_host(self):
        self.apply()
        for name in NEW_UNITS:
            self.assertTrue((self.host / "etc/systemd/system" / name).is_file(), name)

    def test_empty_grant_store_and_revocation_list_are_created_but_never_overwritten(self):
        identity = self.host / "srv/openwaf/identity"
        identity.mkdir(parents=True)
        (identity / "revocations.json").write_text('["kept"]\n')
        self.apply()
        self.assertEqual((identity / "grants.json").read_text().strip(), '{"grants": []}')
        self.assertEqual((identity / "revocations.json").read_text(), '["kept"]\n')

    def test_management_is_reported_not_ready_without_the_user_file(self):
        report = self.apply()
        self.assertIn("not ready", report["management"])
        self.assertIn("users.yml", report["management"])

    def test_management_is_ready_only_with_users_secrets_and_a_running_watcher(self):
        users = self.host / "srv/openwaf/identity/users"
        users.mkdir(parents=True)
        (users / "users.yml").write_text("users: {}\n")
        secrets = self.host / "srv/openwaf/identity/secrets"
        secrets.mkdir(parents=True)
        for name in ("session_secret", "storage_key", "reset_secret"):
            (secrets / name).write_text("x" * 64)
        self.assertEqual(self.apply()["management"], "ready")

    def test_a_failed_watcher_start_is_not_hidden(self):
        self.failing = "openwaf-grants.service"
        with self.assertRaisesRegex(installer.Refused, "openwaf-grants"):
            self.apply()


if __name__ == "__main__":
    unittest.main()
