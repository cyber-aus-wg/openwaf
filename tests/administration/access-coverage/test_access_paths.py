"""IAM-10, TEST-IAM-10: every declared way in has a policy and every route is declared.

FR-003-01. Covers what feature 003 ships. Site, provider and host logins are
listed as open until their owners supply them; they are not covered by this.
Needs PyYAML.
"""
import copy
import sys
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "deploy/identity"))
import access_paths  # noqa: E402

REGISTER = yaml.safe_load((ROOT / "deploy/identity/access-paths.yaml").read_text())
PROXY = (ROOT / "deploy/management/nginx.conf.template").read_text()


class Coverage(unittest.TestCase):
    def findings(self, register=REGISTER, proxy=PROXY):
        return access_paths.check(register, proxy)

    def test_the_shipped_routes_and_register_agree(self):
        self.assertEqual(self.findings(), [])

    def test_a_login_without_a_policy_fails(self):
        register = copy.deepcopy(REGISTER)
        register["paths"].append({"id": "local-login", "kind": "console", "userClass": "administrator",
                                  "routes": [], "dataSensitivity": "sensitive", "provider": "local"})
        self.assertIn("NO_POLICY local-login", self.findings(register))

    def test_an_undeclared_api_route_fails(self):
        proxy = PROXY.replace("    location /auth/ {", "    location /api/ { try_files $uri =404; }\n    location /auth/ {")
        self.assertIn("UNDECLARED_ROUTE /api/", self.findings(proxy=proxy))

    def test_a_route_that_skips_authentication_unannounced_fails(self):
        proxy = PROXY.replace("location /docs/     {", "location /docs/ { auth_request off;")
        self.assertIn("UNPROTECTED_ROUTE /docs/", self.findings(proxy=proxy))

    def test_a_removed_route_leaves_a_stale_entry(self):
        proxy = PROXY.replace("location /data/", "location /other/")
        self.assertIn("MISSING_ROUTE /data/", self.findings(proxy=proxy))

    def test_a_human_path_without_two_factors_fails(self):
        register = copy.deepcopy(REGISTER)
        register["paths"][0].update(mfa="password", assurance="one_factor")
        self.assertIn(f"WEAK_ASSURANCE {register['paths'][0]['id']}", self.findings(register))


if __name__ == "__main__":
    unittest.main()
