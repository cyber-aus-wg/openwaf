"""US1: groups that monitoring maps are defined by 003 and grant nothing by themselves.

FR-003-03 (only a current grant makes an administrator); review H-16 (Grafana sign-in
stays withheld until revocation ends its session). A group named here is a label, not
an access right: it must have no access rule, no grant path and no OIDC client.
"""
import re
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
IDENTITY = ROOT / "deploy/identity"
CATALOGUE = IDENTITY / "groups.yml"
MAPPED = {"openwaf-analyst", "openwaf-monitoring-admin"}


class Groups(unittest.TestCase):
    def catalogue(self):
        self.assertTrue(CATALOGUE.exists(), "deploy/identity/groups.yml must define the mapped groups")
        return yaml.safe_load(CATALOGUE.read_text(encoding="utf-8"))["groups"]

    def test_each_mapped_group_is_defined_and_grants_nothing(self):
        groups = {g["name"]: g for g in self.catalogue()}
        self.assertEqual(MAPPED - set(groups), set())
        for name in MAPPED:
            with self.subTest(name):
                self.assertEqual(groups[name]["grants"], [])
                self.assertEqual(groups[name]["signIn"], "withheld")

    def test_no_access_rule_names_a_mapped_group(self):
        configuration = yaml.safe_load((IDENTITY / "configuration.yml").read_text(encoding="utf-8"))
        subjects = [rule.get("subject", "") for rule in configuration["access_control"]["rules"]]
        for name in MAPPED:
            self.assertFalse(any(name in str(s) for s in subjects), name)

    def test_the_identity_service_has_no_oidc_client(self):
        configuration = yaml.safe_load((IDENTITY / "configuration.yml").read_text(encoding="utf-8"))
        self.assertNotIn("identity_providers", configuration)

    def test_only_the_administrator_group_is_granted_by_the_grant_tool(self):
        source = (IDENTITY / "grants.py").read_text(encoding="utf-8")
        self.assertEqual(re.findall(r'^GROUP = "([^"]+)"', source, re.M), ["openwaf-admins"])
        for name in MAPPED:
            self.assertNotIn(name, source)


if __name__ == "__main__":
    unittest.main()
