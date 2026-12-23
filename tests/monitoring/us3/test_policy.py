"""US3: Grafana sign-in roles and alert rules are as the specification states (FR-004-05, FR-004-06; MON-03, IR-10).

Static checks of the provisioned files. They do not show that a running Grafana sign-in
works: that is the T015 integration run against the 003 identity service.
"""
import configparser
import re
import unittest
from pathlib import Path

import yaml

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
MONITORING = ROOT / "deploy/monitoring"
ALERTS = yaml.safe_load((MONITORING / "grafana/provisioning/alerting/rules.yaml").read_text())["groups"][0]["rules"]
CONTACTS = yaml.safe_load((MONITORING / "grafana/provisioning/alerting/notify.yaml").read_text())
GRAFANA = configparser.ConfigParser(interpolation=None, strict=False)
GRAFANA.read_string((MONITORING / "grafana/grafana.ini").read_text())
ROLE_PATH = GRAFANA["auth.generic_oauth"]["role_attribute_path"]
MAPPED_GROUPS = set(re.findall(r"'(openwaf-[a-z-]+)'", ROLE_PATH))

# IR-10: each family the specification names must have a rule that routes a case.
FAMILIES = {
    "absent log source": "owaf-source-missing",
    "loss of monitoring signal": "owaf-collector-scrape",
    "unexpected privilege change": "owaf-privilege",
    "repeated failed authentication": "owaf-auth-failures",
    "unexpected software decision": "owaf-execution",
}


def role_for(groups):
    """The role Grafana would assign: the expression is evaluated by JMESPath, as Grafana does."""
    import jmespath  # noqa: PLC0415 - a test-only dependency; see the skip below
    try:
        value = jmespath.search(ROLE_PATH, {"groups": groups})
    except jmespath.exceptions.JMESPathError:
        return None  # Grafana refuses the sign-in when the mapping cannot be evaluated
    return value if isinstance(value, str) else None  # false or null: no role, so the sign-in is refused


class SignIn(unittest.TestCase):
    def test_only_the_identity_service_signs_people_in(self):
        self.assertEqual(GRAFANA["auth"]["disable_login_form"], "true")
        self.assertEqual(GRAFANA["auth.basic"]["enabled"], "false")
        self.assertEqual(GRAFANA["auth.anonymous"]["enabled"], "false")
        self.assertEqual(GRAFANA["users"]["allow_sign_up"], "false")
        self.assertEqual(GRAFANA["auth.generic_oauth"]["role_attribute_strict"], "true")
        self.assertEqual(GRAFANA["auth.generic_oauth"]["use_pkce"], "true")

    def test_the_mapped_roles_follow_the_groups(self):
        try:
            import jmespath  # noqa: F401
        except ImportError:
            self.skipTest("jmespath is not installed: the role mapping was not evaluated")
        self.assertEqual(role_for(["openwaf-analyst"]), "Viewer")
        self.assertEqual(role_for(["openwaf-monitoring-admin"]), "Editor")
        self.assertIsNone(role_for(["openwaf-admins"]), "an administrator of the appliance gets no monitoring role")
        self.assertIsNone(role_for([]), "an unmapped user is refused")
        self.assertIsNone(role_for(["staff"]), "an unmapped user is refused")

    def test_the_mapped_groups_are_defined_by_the_identity_service(self):
        """The group names must exist where 003 defines its groups. A name nowhere else is not a grant."""
        defined = set()
        for path in (ROOT / "deploy/identity").rglob("*"):
            if path.is_file():
                defined |= set(re.findall(r"openwaf-[a-z-]+", path.read_text(errors="ignore")))
        self.assertEqual(sorted(MAPPED_GROUPS - defined), [],
                         "Grafana maps groups that the identity service does not define (003 must confirm them)")


class Alerts(unittest.TestCase):
    def test_every_alert_names_an_owner_a_severity_and_a_single_contact_point(self):
        for rule in ALERTS:
            self.assertEqual(rule["labels"]["owner"], "$ALERT_OWNER", rule["uid"])
            self.assertIn(rule["labels"]["severity"], {"low", "medium", "high"}, rule["uid"])
        self.assertEqual([r["name"] for r in CONTACTS["contactPoints"]], ["response-owner"])
        self.assertEqual([p["receiver"] for p in CONTACTS["policies"]], ["response-owner"])

    def test_each_event_family_the_specification_names_has_a_rule(self):
        uids = {rule["uid"] for rule in ALERTS}
        for family, uid in FAMILIES.items():
            self.assertIn(uid, uids, family)

    def test_every_metric_an_alert_reads_is_exported(self):
        exporter = (MONITORING / "exporter/exporter.py").read_text()
        for rule in ALERTS:
            for query in rule["data"]:
                for name in re.findall(r"openwaf_[a-z_]+", query.get("model", {}).get("expr", "")):
                    if name.startswith("openwaf_config_"):
                        continue  # thresholds are exported under their own names by the exporter
                    self.assertIn(name, exporter, f"{rule['uid']} reads {name}, which is not exported")
        self.assertIn('f"openwaf_config_{name.lower()}', exporter)

    def test_a_source_that_has_never_reported_is_silent_and_alerts(self):
        """The exporter reports every expected source, with 0 until it has an event: silence is an alert."""
        exporter = (MONITORING / "exporter/exporter.py").read_text()
        self.assertIn("seen = {source: 0.0 for source in expected}", exporter)
        rule = next(r for r in ALERTS if r["uid"] == "owaf-source-missing")
        self.assertEqual(rule["execErrState"], "Alerting")


if __name__ == "__main__":
    unittest.main()
