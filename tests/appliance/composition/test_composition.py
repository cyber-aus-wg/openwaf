"""001 T007: the assembled project passes host policy and matches the firewall rules.

Needs the Docker CLI with Compose; renders only, starts nothing.
"""
import json
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "deploy/appliance"))

import compose_policy  # noqa: E402

PUBLIC, PRIVATE = "192.0.2.10", "198.51.100.10"
ENVIRONMENT = dict(line.split("=", 1) for line in
                   (Path(__file__).with_name("synthetic.env")).read_text().splitlines()
                   if line and not line.startswith("#"))


def render(environment):
    return subprocess.run(
        ["docker", "compose", "--env-file", "/dev/null", "-f", str(ROOT / "compose.yaml"),
         "config", "--format", "json"],
        capture_output=True, text=True, timeout=60,
        env={"PATH": "/usr/bin:/bin:/usr/local/bin", "HOME": "/nonexistent", **environment})


class Composition(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        done = render(ENVIRONMENT)
        if done.returncode:
            raise AssertionError(done.stderr)
        cls.project = json.loads(done.stdout)

    def test_passes_host_policy_with_only_the_two_approved_ports(self):
        approved = {(PUBLIC, "443", "tcp"), (PRIVATE, "443", "tcp")}
        self.assertEqual(compose_policy.check(self.project, approved), [])
        published = {(p["host_ip"], str(p["published"]), p["protocol"])
                     for s in self.project["services"].values() for p in s.get("ports", [])}
        self.assertEqual(published, approved)

    def test_every_bridge_is_one_the_firewall_rules_recognise(self):
        names = [n.get("driver_opts", {}).get("com.docker.network.bridge.name", "")
                 for n in self.project["networks"].values()]
        for name in names:
            self.assertTrue(name.startswith("owaf") and len(name) <= 15, names)
        self.assertEqual(len(names), len(set(names)))

    def test_all_three_features_are_assembled(self):
        self.assertLessEqual({"gateway", "management", "identity", "logging", "prometheus", "grafana"},
                             set(self.project["services"]))

    def test_a_missing_binding_refuses_to_render(self):
        for name in ("OPENWAF_PUBLIC_IP", "OPENWAF_MANAGEMENT_ADDRESS"):
            environment = {k: v for k, v in ENVIRONMENT.items() if k != name}
            self.assertNotEqual(render(environment).returncode, 0, name)


if __name__ == "__main__":
    unittest.main()
