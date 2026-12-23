"""T020 (RULE-08, FR-008-08): replica gate for a candidate before promotion.

Expectations are hand-written from spec.md RULE-08 and the plan's replica step. Evidence is a
synthetic record of 002 configuration checks, a pinned go-ftw regression run, and independent
application tests on a disposable replica. Publication requires every mandatory item to pass.
Unsupported cases are disclosed and never counted as passing.
"""
import copy
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/rule_updates"))
import replica  # noqa: E402

CASE_ALLOW = {"id": "REG-0001", "expected": "allow", "actual": "allow", "ruleIds": [], "originReceipts": 1, "supported": True}
CASE_DENY = {"id": "REG-0002", "expected": "deny", "actual": "deny", "ruleIds": [100001], "originReceipts": 0, "supported": True}
CASE_UNSUPPORTED = {"id": "REG-0003", "expected": "allow", "actual": None, "ruleIds": [], "originReceipts": None, "supported": False}

GOOD = {
    "candidate": {"digest": "sha256:" + "a" * 64},
    "config": {"status": "passed", "checks": ["syntax", "engine", "exclusions"]},
    "regression": {"tool": "go-ftw", "version": "pinned-synthetic", "cases": [CASE_ALLOW, CASE_DENY, CASE_UNSUPPORTED]},
    "application": {"status": "passed", "tests": ["checkout", "login"]},
}


def with_changes(**changes):
    evidence = copy.deepcopy(GOOD)
    for key, value in changes.items():
        evidence[key] = value
    return evidence


class Replica(unittest.TestCase):
    def test_positive_control_complete_passing_evidence_publishes(self):
        result = replica.evaluate(copy.deepcopy(GOOD))
        self.assertTrue(result["published"], result)
        self.assertEqual(result["reasons"], [])

    def test_invalid_configuration_prevents_publication(self):
        evidence = with_changes(config={"status": "failed", "checks": ["syntax"]})
        result = replica.evaluate(evidence)
        self.assertFalse(result["published"])
        self.assertIn("CONFIG_INVALID", result["reasons"])

    def test_harmless_workflow_newly_blocked_prevents_publication(self):
        allow_blocked = dict(CASE_ALLOW, actual="deny", ruleIds=[100001], originReceipts=0)
        evidence = with_changes(regression={"tool": "go-ftw", "version": "pinned-synthetic", "cases": [allow_blocked]})
        result = replica.evaluate(evidence)
        self.assertFalse(result["published"])
        self.assertIn("REGRESSION_NEWLY_BLOCKED", result["reasons"])
        self.assertEqual(result["newlyBlocked"], ["REG-0001"])

    def test_missing_regression_evidence_prevents_publication(self):
        evidence = with_changes()
        del evidence["regression"]
        result = replica.evaluate(evidence)
        self.assertFalse(result["published"])
        self.assertIn("EVIDENCE_MISSING", result["reasons"])

    def test_missing_application_tests_prevent_publication(self):
        evidence = with_changes(application={"status": "missing", "tests": []})
        result = replica.evaluate(evidence)
        self.assertFalse(result["published"])
        self.assertIn("EVIDENCE_MISSING", result["reasons"])

    def test_unsupported_case_is_disclosed_not_passed(self):
        result = replica.evaluate(copy.deepcopy(GOOD))
        self.assertIn("REG-0003", result["unsupported"])
        self.assertNotIn("REG-0003", result["observed"])

    def test_observed_actions_and_receipts_are_reported(self):
        result = replica.evaluate(copy.deepcopy(GOOD))
        self.assertEqual(result["observed"]["REG-0001"], {"actual": "allow", "originReceipts": 1})
        self.assertEqual(result["observed"]["REG-0002"], {"actual": "deny", "ruleIds": [100001], "originReceipts": 0})


if __name__ == "__main__":
    unittest.main()
