"""US3: private metrics, provisioned alerts and a synthetic recipient (FR-004-05, FR-004-06; MON-01, MON-03)."""
import json
import os
import sys
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "deploy/appliance")]
import compose_policy  # noqa: E402
import rig  # noqa: E402

VALID = (HERE / "fixtures/valid/producer.jsonl").read_text()


def status(r, url):
    return r.exec("sink", "python3", "-I", "-c",
                  "import sys,urllib.request as u,urllib.error as e\n"
                  "try: print(u.urlopen(sys.argv[1],timeout=5).status)\n"
                  "except e.HTTPError as x: print(x.code)\n"
                  "except OSError: print('unreachable')", url).stdout.strip()


class Fragment(unittest.TestCase):
    def test_the_fragment_passes_the_appliance_composition_policy(self):
        r = rig.Rig("openwaf-004-policy")
        self.addCleanup(r.stop)
        env = {k: v for k, v in r.env.items() if k not in ("OPENWAF_SITE", "OPENWAF_ROOT", "PRODUCER_LOGS", "GATEWAY_LOGS", "GATEWAY_EVENTS")}
        env["OPENWAF_RSYSLOG_IMAGE"] = "openwaf/rsyslog@sha256:" + "a" * 64  # supplied by a release
        rendered = rig.run("docker", "compose", "-f", str(rig.DEPLOY / "compose.yaml"), "config",
                           "--format", "json", env=env).stdout
        self.assertEqual(compose_policy.check(json.loads(rendered), set()), [])


class Alerts(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig = rig.Rig("openwaf-004-us3", sources="gateway,identity,absent-source")
        cls.addClassCleanup(cls.rig.stop)
        cls.rig.start()
        # Change alerts count increases, so the baseline must be scraped first.
        rig.wait_for(lambda: status(cls.rig, "http://grafana:3000/api/health") == "200", what="grafana")
        time.sleep(15)
        cls.rig.emit(VALID)

    def test_1_alerts_reach_the_synthetic_recipient_as_distinct_observations(self):
        wanted = {"Expected log source is silent", "Enforcement has not been independently verified",
                  "Repeated failed authentication", "Privilege change recorded", "Execution was refused"}
        try:
            rig.wait_for(lambda: wanted <= self.rig.alerts(), seconds=150, what="alerts")
        except AssertionError:
            self.fail(f"alerts not received: {sorted(wanted - self.rig.alerts())}")
        self.assertNotIn("Failed to evaluate rule", self.rig.compose("logs", "grafana").stdout)
        # The collector and scrape are healthy, so those alerts must be absent.
        self.assertNotIn("Delivery to the collector has stalled", self.rig.alerts())
        self.assertNotIn("Collector cannot be reached or verified", self.rig.alerts())
        self.assertNotIn("Monitoring source is not being scraped", self.rig.alerts())

    def test_2_collector_loss_and_metrics_loss_raise_their_own_alerts(self):
        self.rig.compose("stop", "collector")
        self.rig.emit(VALID.replace('-1"', '-2"'))
        rig.wait_for(lambda: "Collector cannot be reached or verified" in self.rig.alerts(), seconds=120,
                     what="delivery alert")
        self.rig.compose("stop", "exporter")
        rig.wait_for(lambda: "Monitoring source is not being scraped" in self.rig.alerts(), seconds=120,
                     what="scrape alert")

    def test_3_grafana_refuses_anonymous_and_password_access(self):
        rig.wait_for(lambda: status(self.rig, "http://grafana:3000/api/health") == "200", what="grafana")
        for path in ("/api/dashboards/uid/openwaf", "/api/datasources"):
            self.assertEqual(status(self.rig, "http://grafana:3000" + path), "401", path)
        basic = self.rig.exec("sink", "python3", "-I", "-c",
                              "import urllib.request as u,urllib.error as e\n"
                              "r=u.Request('http://grafana:3000/api/datasources',headers={'Authorization':'Basic YWRtaW46YWRtaW4='})\n"
                              "try: print(u.urlopen(r).status)\n"
                              "except e.HTTPError as x: print(x.code)").stdout.strip()
        self.assertEqual(basic, "401")

    def test_0_no_port_is_published_and_prometheus_admin_is_off(self):
        containers = [json.loads(l) for l in self.rig.compose("ps", "-a", "--format", "json").stdout.splitlines()]
        self.assertEqual([p for c in containers for p in c["Publishers"] or [] if p["PublishedPort"]], [])
        # The notification network cannot reach Prometheus. Ask by address: a bare
        # name could be answered by the host's own DNS search domain.
        ident = self.rig.compose("ps", "-q", "prometheus").stdout.strip()
        address = rig.run("docker", "inspect", "-f", "{{range .NetworkSettings.Networks}}{{.IPAddress}}{{end}}",
                          ident).stdout.strip()
        self.assertEqual(status(self.rig, f"http://{address}:9090/-/ready"), "unreachable")
        answer = self.rig.exec("exporter", "python3", "-I", "-c",
                               "import urllib.request as u,urllib.error as e\n"
                               "for p in ('/api/v1/admin/tsdb/snapshot','/-/quit'):\n"
                               " try: print(u.urlopen(u.Request('http://prometheus:9090'+p,method='POST'),timeout=5).status)\n"
                               " except e.HTTPError as x: print(x.code, x.read().decode())").stdout
        self.assertIn("admin APIs disabled", answer)
        self.assertIn("Lifecycle API is not enabled", answer)


if __name__ == "__main__":
    unittest.main()
