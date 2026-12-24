"""T043 (RULE-16, FR-008-16): a rule update never stands in for scan, host or patch evidence.

Expectations are hand-written from spec.md RULE-16. Evidence records, scans, inventory and the
advisory are synthetic. The deadline is the 005 rule for an exposed online service with a critical
flaw: 48 hours from the vendor release, so 2026-12-22T00:00:00Z gives 2026-12-24T00:00:00Z.
"""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/rule_updates"))
import assurance  # noqa: E402

DIGEST, OTHER = "sha256:" + "a" * 64, "sha256:" + "f" * 64
BEFORE, DUE, AFTER = "2026-12-23T23:59:59Z", "2026-12-24T00:00:00Z", "2026-12-24T00:00:01Z"
BOUND = {"build": "build-1", "configuration": "config-1", "ruleDigest": DIGEST}


def gate():
    record = lambda side: {"statement": "E8-ML2-APP-01", "side": side, "outcome": "Passed",
                           "expiresAt": "2027-01-01T00:00:00Z", **BOUND}
    return {"profile": "managed-debian", "implementer": "agent-a",
            "expected": {"E8-ML2-APP-01": ["product", "site"]}, "tasks": {"E8-ML2-APP-01": "T044"},
            "knownTasks": ["T044"], "bound": BOUND, "records": [record("product"), record("site")],
            "exclusions": [], "assets": {"gateway": []}, "platforms": {"linux/amd64": DIGEST},
            "scans": [{"platform": "linux/amd64", "digest": DIGEST, "status": "ok", "packages": 10,
                       "unreviewed": 0, "feedAt": "2026-12-23T20:00:00Z"}],
            "findings": [], "priorFindings": [], "exceptions": [], "installed": {"linux/amd64": DIGEST}}


ADVISORY = {"id": "CVE-synthetic-1", "component": "shop-app", "affected": ["1.0"],
            "releasedAt": "2026-12-22T00:00:00Z", "severity": "critical", "exploit": True, "fixAvailable": True}


def app(running="1.0"):
    return [{"assetId": "app-server", "component": "shop-app", "installed": running, "running": running,
             "classes": ["online-service"]}]


class Assurance(unittest.TestCase):
    def assess(self, now=BEFORE, document=None, inventory=None, previous=(), mitigations=()):
        return assurance.assess(document or gate(), [ADVISORY], app("1.1") if inventory is None else inventory,
                                list(previous), list(mitigations), now)

    def test_positive_control_current_evidence_passes_both_decisions(self):
        result = self.assess()
        self.assertEqual((result["promote"], result["site"], result["reasons"]), (True, "passed", []))

    def test_stale_scanner_data_blocks_promotion(self):
        document = gate()
        document["scans"][0]["feedAt"] = "2026-12-22T23:59:58Z"
        result = self.assess(document=document)
        self.assertFalse(result["promote"])
        self.assertIn("STALE_FEED:linux/amd64", result["reasons"])

    def test_a_changed_candidate_cannot_use_the_old_evidence(self):
        document = gate()
        document["platforms"]["linux/amd64"] = OTHER
        document["installed"]["linux/amd64"] = OTHER
        document["bound"] = {**BOUND, "ruleDigest": OTHER}
        result = self.assess(document=document)
        self.assertFalse(result["promote"])
        self.assertIn("CHANGED_DIGEST:linux/amd64", result["reasons"])
        self.assertIn("MISMATCHED_EVIDENCE:E8-ML2-APP-01/product", result["reasons"])

    def test_missing_host_evidence_blocks_the_site_decision_only(self):
        document = gate()
        document["records"] = document["records"][:1]
        result = self.assess(document=document)
        self.assertEqual((result["promote"], result["site"]), (True, "blocked"))
        self.assertIn("MISSING_RECORD:E8-ML2-APP-01/site", result["reasons"])

    def test_an_unpatched_application_stays_open_behind_an_updated_gateway(self):
        first = self.assess(inventory=app())
        rule = [{"finding": "CVE-synthetic-1/app-server", "ruleId": 942100}]
        after_rule = self.assess(inventory=app(), previous=first["findings"], mitigations=rule)
        finding, = after_rule["findings"]
        self.assertEqual((finding["state"], finding["dueAt"], finding["mitigations"]), ("open", DUE, [942100]))
        self.assertEqual((after_rule["promote"], after_rule["site"]), (True, "blocked"))
        self.assertIn("OPEN_FINDING:CVE-synthetic-1/app-server", after_rule["reasons"])

    def test_the_original_deadline_is_kept_and_breached_one_second_after(self):
        first = self.assess(inventory=app())
        later_advisory = self.assess(now=DUE, inventory=app(None), previous=first["findings"])
        self.assertEqual(later_advisory["findings"][0]["dueAt"], DUE)
        self.assertNotIn("DEADLINE_MISSED:CVE-synthetic-1/app-server", later_advisory["reasons"])
        late = self.assess(now=AFTER, inventory=app(), previous=first["findings"],
                           mitigations=[{"finding": "CVE-synthetic-1/app-server", "ruleId": 942100}])
        self.assertIn("DEADLINE_MISSED:CVE-synthetic-1/app-server", late["reasons"])

    def test_only_an_observed_fixed_version_closes_the_finding(self):
        first = self.assess(inventory=app())
        closed = self.assess(inventory=app("1.1"), previous=first["findings"])
        self.assertEqual((closed["findings"][0]["state"], closed["site"]), ("closed", "passed"))

    def test_a_missing_inventory_does_not_close_it(self):
        first = self.assess(inventory=app())
        result = self.assess(inventory=[], previous=first["findings"])
        self.assertEqual((result["findings"][0]["state"], result["site"]), ("open", "blocked"))

    def test_the_inputs_are_not_altered(self):
        document = gate()
        original = copy.deepcopy(document)
        self.assess(document=document, inventory=app())
        self.assertEqual(document, original)


if __name__ == "__main__":
    unittest.main()
