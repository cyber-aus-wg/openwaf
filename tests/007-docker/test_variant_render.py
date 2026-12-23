"""007 T010 · DCK-04 (in part): the Monitored variant renders exactly its approved services.

Rendering tests, not integration tests: nothing is started. The variant is rendered
from the 001 root definition by the renderer; the test checks the service set, the
published ports and that operator values reach the output while inert values do
not, and that a missing monitoring value is refused before anything is activated or
written. Standard and Full stay blocked: their services (006 setup API, 005
coordination) are not in the 001 definition yet.

Needs Docker, Compose and OpenSSL; an absence is an error, never a skip.
Run: python3 -m unittest -v tests/007-docker/test_variant_render.py
"""
import json
import os
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import test_core_gateway as core  # noqa: E402  (shared harness: material, bundle, first run)
from test_core_gateway import PROJECT, ROOT, run  # noqa: E402

TOOL = ROOT / "deploy/docker/openwaf_docker.py"
MONITORED_SERVICES = {"gateway", "logging", "adapter", "exporter", "prometheus", "grafana"}
ZERO = "0" * 64
MONITORING_VALUES = {
    # Synthetic documentation names and digests. Never a real collector, webhook or registry.
    "COLLECTOR_HOST": "collector.example.test",
    "COLLECTOR_PORT": "6514",
    "COLLECTOR_NAME": "collector.example.test",
    "QUEUE_MESSAGES": "10000",
    "QUEUE_BYTES": "67108864",
    "EXPECTED_SOURCES": "openwaf-gateway",
    "SOURCE_STALE_SECONDS": "300",
    "VERIFICATION_STALE_SECONDS": "86400",
    "AUTH_FAILURE_THRESHOLD": "10",
    "GRAFANA_OIDC_ENABLED": "false",
    "OIDC_ISSUER": "https://sso.example.test",
    "ALERT_WEBHOOK_URL": "https://alerts.example.test/hook",
    "ALERT_OWNER": "operations.example.test",
    "OPENWAF_RSYSLOG_IMAGE": f"registry.example.test/rsyslog@sha256:{'1' * 64}",
    "OPENWAF_EXPORTER_IMAGE": f"registry.example.test/exporter@sha256:{'2' * 64}",
    "OPENWAF_PROMETHEUS_IMAGE": f"registry.example.test/prometheus@sha256:{'3' * 64}",
    "OPENWAF_GRAFANA_IMAGE": f"registry.example.test/grafana@sha256:{'4' * 64}",
}


class MonitoredRender(core.Harness):
    def write_values(self, values):
        path = self.dir / "monitoring.env"
        path.write_text("".join(f"{k}={v}\n" for k, v in values.items()))
        return path

    def render_monitored(self, values_file):
        command = ["python3", "-I", str(TOOL), "first-run", "--variant", "monitored",
                   "--site", str(self.site_declaration()), "--secrets", str(self.secrets),
                   "--public-key", str(self.pub), "--state", str(self.state),
                   "--out", str(self.out), "--public-ip", "127.0.0.1", "--gid", str(os.getgid()),
                   "--bundle", str(self.bundle)]
        if values_file is not None:
            command += ["--values", str(values_file)]
        return run(*command)

    def test_monitored_renders_exactly_its_approved_services_from_the_root_definition(self):
        done = self.render_monitored(self.write_values(MONITORING_VALUES))
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        rendered = json.loads((self.out / "compose.monitored.yaml").read_text())
        self.assertEqual(set(rendered["services"]), MONITORED_SERVICES,
                         "the rendered service set differs from the approved Monitored set")
        published = {name: service["ports"] for name, service in rendered["services"].items()
                     if service.get("ports")}
        self.assertEqual(set(published), {"gateway"}, "a service other than the gateway publishes a port")
        self.assertEqual(len(published["gateway"]), 1)
        self.assertEqual(published["gateway"][0]["published"], "443")
        self.assertEqual(published["gateway"][0]["host_ip"], "127.0.0.1")
        for name, value in MONITORING_VALUES.items():
            if name.startswith("OPENWAF_") and name.endswith("_IMAGE"):
                self.assertEqual(rendered["services"][{"OPENWAF_RSYSLOG_IMAGE": "logging",
                                                       "OPENWAF_EXPORTER_IMAGE": "exporter",
                                                       "OPENWAF_PROMETHEUS_IMAGE": "prometheus",
                                                       "OPENWAF_GRAFANA_IMAGE": "grafana"}
                                                      .get(name, "gateway")]["image"], value)
        text = (self.out / "compose.monitored.yaml").read_text()
        self.assertNotIn("inert", text, "inert placeholder values reached the Monitored output")
        self.assertNotIn("inert-not-used-by-variant", text)
        self.assertNotIn("identity", json.dumps(sorted(rendered["services"])),
                         "an identity service reached Monitored, which has no identity integration")

    def test_a_missing_monitoring_value_is_refused_before_any_activation_or_output(self):
        values = dict(MONITORING_VALUES)
        del values["ALERT_WEBHOOK_URL"]
        done = self.render_monitored(self.write_values(values))
        self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
        self.assertIn("ALERT_WEBHOOK_URL", done.stdout + done.stderr)
        self.assertFalse(self.state.exists(), "the site was activated before the values were checked")
        self.assertFalse((self.out / "compose.monitored.yaml").exists())

    def test_standard_and_full_are_refused_by_name_before_any_activation(self):
        # review.md H-15: until the 006 setup API, the portal and the 005 coordination service are in
        # the 001 definition, the renderer refuses these variants by name and writes nothing.
        for variant in ("standard", "full"):
            with self.subTest(variant=variant):
                done = run("python3", "-I", str(TOOL), "first-run", "--variant", variant,
                           "--site", str(self.site_declaration()), "--secrets", str(self.secrets),
                           "--public-key", str(self.pub), "--state", str(self.state),
                           "--out", str(self.out), "--public-ip", "127.0.0.1", "--gid", str(os.getgid()),
                           "--bundle", str(self.bundle))
                self.assertEqual(done.returncode, 2, done.stdout + done.stderr)
                self.assertIn(f"'{variant}'", done.stderr)
                self.assertFalse(self.state.exists(), "a refused variant activated a site")
                self.assertFalse((self.out / f"compose.{variant}.yaml").exists())


if __name__ == "__main__":
    unittest.main()
