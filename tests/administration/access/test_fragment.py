"""The management and identity Compose fragment, judged as 001 will judge it.

FR-003-01, FR-003-02; static part of PORT-03. Needs Docker Compose to render.
"""
import json
import os
import subprocess
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FRAGMENT = ROOT / "deploy/management/compose.yaml"
sys.path.insert(0, str(ROOT / "deploy/appliance"))
import compose_policy  # noqa: E402

SITE = {"OPENWAF_PORTAL_HOST": "portal.openwaf.test", "OPENWAF_PORTAL_URL": "https://portal.openwaf.test:8443",
        "OPENWAF_MANAGEMENT_ADDRESS": "127.0.0.1", "OPENWAF_SMTP_ADDRESS": "submission://smtp.openwaf.test:587",
        "OPENWAF_SMTP_SENDER": "openwaf@openwaf.test", "OPENWAF_SMTP_USERNAME": "openwaf",
        "OPENWAF_NTP_ADDRESS": "udp://time.openwaf.test:123",
        # Supplied by a release; rendering needs only the form of a reference.
        "OPENWAF_MANAGEMENT_IMAGE": "registry.example.test/management@sha256:" + "a" * 64,
        "OPENWAF_IDENTITY_IMAGE": "registry.example.test/identity@sha256:" + "b" * 64}


def render(**changes):
    env = {k: v for k, v in os.environ.items() if not k.startswith("OPENWAF_")}
    env.update(SITE)
    env.update(changes)
    env = {k: v for k, v in env.items() if v is not None}
    return subprocess.run(["docker", "compose", "-f", str(FRAGMENT), "config", "--format", "json"],
                          capture_output=True, text=True, env=env, timeout=120)


class Fragment(unittest.TestCase):
    def setUp(self):
        done = render()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.candidate = json.loads(done.stdout)

    def test_the_appliance_policy_accepts_it(self):
        approved = {("127.0.0.1", "8443", "tcp")}
        self.assertEqual(compose_policy.check(self.candidate, approved), [])

    def test_only_the_management_proxy_publishes_and_only_privately(self):
        services = self.candidate["services"]
        self.assertEqual(sorted(services), ["identity", "management"])
        self.assertNotIn("ports", services["identity"])
        self.assertEqual([p["host_ip"] for p in services["management"]["ports"]], ["127.0.0.1"])

    def test_no_address_means_no_deployment(self):
        done = render(OPENWAF_MANAGEMENT_ADDRESS=None)
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("OPENWAF_MANAGEMENT_ADDRESS", done.stderr)

    def test_identity_accepts_no_weaker_sign_in(self):
        text = (ROOT / "deploy/identity/configuration.yml").read_text()
        for required in ("default_policy: 'deny'", "user_verification: 'required'", "policy: 'two_factor'",
                         "subject: 'group:openwaf-admins'", "enable_passkey_login: false", "remember_me: -1"):
            self.assertIn(required, text)
        self.assertNotIn("one_factor", text)
        self.assertNotIn("bypass", text)


if __name__ == "__main__":
    unittest.main()
