"""T008: the installer runs the handoff order, refuses before writing and fails closed (FR-001-06, FR-001-09)."""
import json
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "deploy/debian"))

import install_appliance as installer  # noqa: E402

ORDER = ["preflight", "release", "site-files", "packages", "upstream-rules", "gateway-activate", "stage", "units",
         "environment", "start", "activate", "adapter-job"]


class Fixture(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.tmp = Path(holder.name)
        self.host = self.tmp / "host"
        self.inputs = self.tmp / "inputs"
        self.inputs.mkdir()
        self.network = self.inputs / "network.json"
        self.network.write_text(json.dumps({"approvedRevision": "site-r1", "families": {}}))
        self.environment = self.inputs / "site.env"
        self.environment.write_text("OPENWAF_PUBLIC_IP=192.0.2.10\n")
        self.site = self.inputs / "site.json"
        self.site.write_text("{}")
        self.bundle = self.inputs / "bundle"
        self.bundle.mkdir()
        self.secrets = self.inputs / "secrets"
        self.secrets.mkdir()
        self.key = self.inputs / "sign.pub"
        self.key.write_text("public")
        self.calls = []
        self.failing = None

    def options(self, **changes):
        values = dict(source=ROOT, root=self.host, network=self.network, environment=self.environment,
                      gateway_site=self.site, gateway_bundle=[self.bundle], gateway_secrets=self.secrets,
                      policy_key=self.key, expected="none", services=[], wizard_env=None,
                      allow_test_rules=False, privileged=True, existing=lambda: [])
        values.update(changes)
        return installer.Options(**values)

    def runner(self, argv, env=None):
        self.calls.append(list(argv))
        if self.failing and self.failing in " ".join(argv):
            return 1
        return 0

    def apply(self, **changes):
        return installer.Installer(self.options(**changes), runner=self.runner).apply()


class SingleInstallation(Fixture):
    """H-14: one OpenWAF installation per host; refused before anything is written."""

    def test_refuses_when_an_appliance_bridge_already_exists(self):
        with self.assertRaisesRegex(installer.Refused, "already exists"):
            self.apply(existing=lambda: ["owaf-back"])
        self.assertEqual(self.calls, [])
        self.assertFalse((self.host / "opt/openwaf").exists())

    def test_refuses_when_the_compose_project_already_exists(self):
        with self.assertRaisesRegex(installer.Refused, "already exists"):
            self.apply(existing=lambda: ["openwaf_back"])
        self.assertEqual(self.calls, [])
        self.assertFalse((self.host / "etc/openwaf").exists())

    def test_a_core_installation_beside_the_appliance_is_refused(self):
        with self.assertRaisesRegex(installer.Refused, "already exists"):
            self.apply(existing=lambda: ["openwaf-core_default"])
        self.assertEqual(self.calls, [])

    def test_a_probe_that_cannot_run_refuses_rather_than_assuming_nothing_exists(self):
        from unittest import mock
        with mock.patch.object(installer.subprocess, "run", side_effect=FileNotFoundError("docker")):
            with self.assertRaisesRegex(installer.Refused, "cannot check"):
                installer.Installer(self.options(existing=None), runner=self.runner).apply()
        self.assertEqual(self.calls, [])

    def test_without_docker_there_are_no_compose_networks_and_the_later_check_names_docker(self):
        from unittest import mock
        real = installer.subprocess.run

        def without_docker(argv, **kwargs):
            if argv[0] == "docker":
                raise FileNotFoundError("docker")
            return real(argv, **kwargs) if argv[0] != "ip" else mock.Mock(stdout="")

        with mock.patch.object(installer.subprocess, "run", side_effect=without_docker):
            self.assertEqual(installer.existing_installation(), [])

    def test_proceeds_when_nothing_exists(self):
        report = self.apply()
        self.assertEqual(report["completed"], ORDER)

    def test_the_default_probe_reads_the_host_bridges_and_compose_networks(self):
        from unittest import mock
        links = "1: lo: <LOOPBACK>\n3: owaf-back: <BROADCAST>\n4: eth0@if5: <BROADCAST>\n"
        networks = "bridge\nopenwaf_back\nother\n"

        def fake(argv, **_):
            text = links if argv[:2] == ["ip", "-o"] else networks
            return mock.Mock(stdout=text)

        with mock.patch.object(installer.subprocess, "run", side_effect=fake):
            self.assertEqual(installer.existing_installation(), ["openwaf_back", "owaf-back"])


class Order(Fixture):
    def test_steps_run_in_the_handoff_order(self):
        report = self.apply()
        self.assertEqual(ORDER, report["completed"])

    def test_gateway_is_activated_before_routes_are_staged_and_staged_before_start(self):
        self.apply()
        joined = [" ".join(c) for c in self.calls]
        index = {name: next(i for i, c in enumerate(joined) if needle in c) for name, needle in (
            ("gateway", "gateway/validation/activate.py"), ("stage", " stage "),
            ("start", "up -d"), ("activate", " activate")) }
        self.assertLess(index["gateway"], index["stage"])
        self.assertLess(index["stage"], index["start"])
        self.assertLess(index["start"], index["activate"])

    def test_start_waits_for_health_and_activation_follows_it(self):
        self.apply()
        start = next(c for c in self.calls if "up" in c and "-d" in c)
        self.assertIn("--wait", start)


class Refusals(Fixture):
    def test_refuses_without_root_and_writes_nothing(self):
        with self.assertRaises(installer.Refused):
            self.apply(privileged=False)
        self.assertFalse(self.host.exists())
        self.assertEqual([], self.calls)

    def test_refuses_a_missing_input_before_writing(self):
        self.site.unlink()
        with self.assertRaises(installer.Refused):
            self.apply()
        self.assertFalse(self.host.exists())
        self.assertEqual([], self.calls)

    def test_refuses_a_network_file_without_an_approved_revision(self):
        self.network.write_text(json.dumps({"families": {}}))
        with self.assertRaises(installer.Refused):
            self.apply()
        self.assertEqual([], self.calls)

    def test_refuses_an_environment_that_names_another_producer_directory(self):
        self.environment.write_text("PRODUCER_LOGS=/var/tmp/elsewhere\n")
        with self.assertRaises(installer.Refused):
            self.apply()
        self.assertEqual([], self.calls)

    def test_an_unknown_expected_revision_form_is_refused(self):
        with self.assertRaises(installer.Refused):
            self.apply(expected="")


class FailClosed(Fixture):
    def test_a_failed_stage_never_activates_or_starts(self):
        self.failing = " stage "
        with self.assertRaises(installer.Refused) as caught:
            self.apply()
        self.assertIn("stage", str(caught.exception))
        joined = [" ".join(c) for c in self.calls]
        self.assertFalse(any(" up -d" in c for c in joined))
        self.assertFalse(any(c.endswith(" activate") for c in joined))

    def test_a_failed_start_never_activates(self):
        self.failing = "up -d"
        with self.assertRaises(installer.Refused):
            self.apply()
        self.assertFalse(any(c.endswith(" activate") for c in (" ".join(x) for x in self.calls)))


class Release(Fixture):
    def test_release_and_site_files_are_copied_without_caches(self):
        self.apply()
        self.assertTrue((self.host / "opt/openwaf/compose.yaml").is_file())
        self.assertTrue((self.host / "opt/openwaf/deploy/appliance/activation/activate.py").is_file())
        self.assertEqual([], list((self.host / "opt/openwaf").rglob("__pycache__")))

    def test_the_setup_api_folders_exist_and_are_its_own_before_the_start(self):
        # Without the wizard step the composition still mounts them; Docker must not create them as root.
        self.apply()
        for name in ("requests", "candidates"):
            folder = self.host / "srv/openwaf/activation" / name
            self.assertTrue(folder.is_dir(), name)
            self.assertEqual(0o700, folder.stat().st_mode & 0o777)
        commands = [" ".join(argv) for argv in self.calls]
        owned = next(i for i, line in enumerate(commands)
                     if line.startswith("chown 8060:8060 /srv/openwaf/activation/requests"))
        self.assertLess(owned, next(i for i, line in enumerate(commands) if " up -d " in line))

    def test_the_adapter_is_copied_to_the_site(self):
        self.apply()
        self.assertTrue((self.host / "srv/openwaf/monitoring/adapter/activation.py").is_file())

    def test_the_site_environment_gets_the_host_values_the_jobs_depend_on(self):
        self.apply()
        env = (self.host / "etc/openwaf/compose.env").read_text().splitlines()
        self.assertIn("OPENWAF_GID=101", env)
        self.assertIn("PRODUCER_LOGS=/srv/openwaf/producer-logs", env)
        self.assertEqual(0o600, (self.host / "etc/openwaf/compose.env").stat().st_mode & 0o777)


class MountedReleaseFiles(Fixture):
    """Every shipped folder the composition mounts from the site folder is placed there; Docker would
    otherwise create it empty and the service would start without its configuration."""

    def mounted(self):
        text = (ROOT / "deploy/monitoring/compose.yaml").read_text()
        names = set(re.findall(r"\$\{OPENWAF_SITE:-/srv/openwaf\}/monitoring/([a-z]+)", text))
        return sorted(n for n in names if (ROOT / "deploy/monitoring" / n).is_dir())

    def test_the_fragment_still_mounts_the_folders_this_case_reads(self):
        self.assertEqual(["adapter", "exporter", "grafana", "prometheus"], self.mounted())

    def test_each_mounted_release_folder_is_placed_with_the_same_files(self):
        self.apply()
        for name in self.mounted():
            source = ROOT / "deploy/monitoring" / name
            expected = {p.relative_to(source): p.read_bytes() for p in source.rglob("*")
                        if p.is_file() and "__pycache__" not in p.parts}
            placed = self.host / "srv/openwaf/monitoring" / name
            with self.subTest(folder=name):
                self.assertEqual(expected, {p.relative_to(placed): p.read_bytes()
                                            for p in placed.rglob("*") if p.is_file()})


class Units(Fixture):
    def test_isolation_admission_assessment_and_adapter_are_enabled(self):
        self.apply()
        enabled = [c for c in self.calls if c[:2] == ["systemctl", "enable"]]
        flat = " ".join(" ".join(c) for c in enabled)
        for unit in ("openwaf-isolate.service", "openwaf-admit.service", "openwaf-assess.timer",
                     "openwaf-activation-adapter.path"):
            self.assertIn(unit, flat)

    def test_the_wizard_units_are_not_enabled_without_its_environment(self):
        self.apply()
        flat = " ".join(" ".join(c) for c in self.calls if c[:2] == ["systemctl", "enable"])
        self.assertNotIn("openwaf-activation.path", flat)
        self.assertFalse((self.host / "etc/openwaf/activation-requests.env").exists())

    def test_the_wizard_volume_and_units_are_installed_when_it_may_activate(self):
        wizard = self.inputs / "activation-requests.env"
        wizard.write_text("OPENWAF_STATE=/var/lib/openwaf-gateway\n")
        self.apply(wizard_env=wizard)
        flat = " ".join(" ".join(c) for c in self.calls)
        self.assertIn("openwaf-activation.path", flat)
        self.assertTrue((self.host / "etc/openwaf/activation-requests.env").is_file())
        self.assertIn("systemd-tmpfiles --create", flat)


class UpstreamRules(Fixture):
    """Handoff 002: activation refuses UPSTREAM_MISSING unless 001 stages the Core Rule Set first."""

    def commands(self):
        return [" ".join(c) for c in self.calls]

    def staging(self):
        return [c for c in self.commands() if "gateway/upstream/stage.py" in c]

    def test_the_rules_are_staged_into_the_gateway_mount_before_the_gateway_is_activated(self):
        self.apply()
        self.assertEqual(["python3 -I /opt/openwaf/deploy/gateway/upstream/stage.py /srv/openwaf/upstream"],
                         self.staging())
        joined = self.commands()
        activation = next(i for i, c in enumerate(joined) if "gateway/validation/activate.py" in c)
        self.assertLess(joined.index(self.staging()[0]), activation)

    def test_an_already_staged_set_is_kept_and_left_to_activation_to_verify(self):
        staged = self.host / "srv/openwaf/upstream"
        staged.mkdir(parents=True)
        (staged / "MANIFEST.json").write_text("{}")
        self.apply()
        self.assertEqual([], self.staging())
        self.assertTrue((staged / "MANIFEST.json").is_file())

    def test_a_failed_staging_stops_before_activation(self):
        self.failing = "stage.py"
        with self.assertRaisesRegex(installer.Refused, "upstream-rules"):
            self.apply()
        self.assertFalse(any("gateway/validation/activate.py" in c for c in self.commands()))

    def test_an_environment_that_mounts_another_rules_folder_is_refused_before_writing(self):
        self.environment.write_text("OPENWAF_UPSTREAM_RULES=/var/tmp/elsewhere\n")
        with self.assertRaisesRegex(installer.Refused, "OPENWAF_UPSTREAM_RULES"):
            self.apply()
        self.assertEqual([], self.calls)
        self.assertFalse(self.host.exists())


class AdapterJob(Fixture):
    def test_the_adapter_reads_results_and_writes_producer_logs_without_network(self):
        self.apply()
        service = (self.host / "etc/systemd/system/openwaf-activation-adapter.service").read_text()
        self.assertIn("/usr/bin/python3 -I /srv/openwaf/monitoring/adapter/activation.py "
                      "/srv/openwaf/activation/results /srv/openwaf/producer-logs", service)
        self.assertIn("PrivateNetwork=yes", service)
        self.assertIn("StartLimitIntervalSec=0", service)
        path = (self.host / "etc/systemd/system/openwaf-activation-adapter.path").read_text()
        self.assertIn("PathChanged=/srv/openwaf/activation/results", path)

    def test_the_producer_directory_exists_for_the_adapter_to_write(self):
        self.apply()
        self.assertTrue((self.host / "srv/openwaf/producer-logs").is_dir())


class HostFolders(Fixture):
    """The shipped units read and write folders the installer must place. A folder that is absent
    makes its unit fail on every run (openwaf-support.service cannot save its status; the
    maintenance adapter has no state directory to read)."""

    def test_the_evidence_folder_exists_for_the_support_status_to_be_saved(self):
        self.apply()
        self.assertTrue((self.host / "srv/openwaf/evidence").is_dir())

    def test_the_inventory_folder_exists_for_the_live_and_recovery_inventories(self):
        self.apply()
        self.assertTrue((self.host / "srv/openwaf/inventory").is_dir())

    def test_the_maintenance_state_folder_exists_for_the_maintenance_adapter_to_read(self):
        self.apply()
        self.assertTrue((self.host / "var/lib/openwaf/maintenance").is_dir())


if __name__ == "__main__":
    unittest.main()
