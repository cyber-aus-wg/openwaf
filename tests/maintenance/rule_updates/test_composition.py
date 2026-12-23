"""T016 (RULE-06, FR-008-06): composition of an upstream collection with two sites' local policy.

Expectations are hand-written from spec.md RULE-06 and tests/fixtures/rule-updates/sites/*.json.
Local content is the site document plus its local rules. Its digest must be identical before and
after a provider collection is replaced, because local content is not provider content.
"""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/rule_updates"))
import composition  # noqa: E402

FIX = ROOT / "tests/fixtures/rule-updates"
COLLECTIONS = json.loads((FIX / "composition/collections.json").read_text())
SITE_A = json.loads((FIX / "sites/site-a.json").read_text())
SITE_B = json.loads((FIX / "sites/site-b.json").read_text())
NOW = "2026-12-23T12:00:00Z"
LOCAL_A = [{"id": 100010, "text": 'SecRule ARGS:q "@contains synthetic" "id:100010,phase:2,deny,status:403"'}]
LOCAL_B = [{"id": 100020, "text": 'SecRule ARGS:u "@contains synthetic" "id:100020,phase:2,deny,status:403"'}]


def sites(site_a=None, site_b=None, local_a=None, local_b=None):
    return [
        {"doc": copy.deepcopy(site_a or SITE_A), "localRules": copy.deepcopy(LOCAL_A if local_a is None else local_a)},
        {"doc": copy.deepcopy(site_b or SITE_B), "localRules": copy.deepcopy(LOCAL_B if local_b is None else local_b)},
    ]


def collection(name):
    return copy.deepcopy(COLLECTIONS[name])


class Composition(unittest.TestCase):
    def test_positive_control_two_sites_compose_with_the_previous_collection(self):
        result = composition.compose(collection("previous"), sites(), NOW)
        self.assertTrue(result["ok"], result)
        self.assertEqual(result["reasons"], [])
        self.assertEqual(sorted(result["sites"]), ["site-a", "site-b"])

    def test_replacing_the_collection_leaves_local_content_identical(self):
        before = composition.compose(collection("previous"), sites(), NOW)
        after = composition.compose(collection("replacement"), sites(), NOW)
        self.assertTrue(after["ok"], after)
        for site in ("site-a", "site-b"):
            self.assertEqual(before["sites"][site]["localDigest"], after["sites"][site]["localDigest"])

    def test_unrelated_content_stays_identical_after_the_collection_changes(self):
        before = composition.compose(collection("previous"), sites(), NOW)
        after = composition.compose(collection("replacement"), sites(), NOW)
        for site in ("site-a", "site-b"):
            self.assertEqual(before["sites"][site]["local"], after["sites"][site]["local"])

    def test_an_orphaned_exclusion_after_a_collection_change_is_rejected(self):
        result = composition.compose(collection("replacementWithoutSiteBRule"), sites(), NOW)
        self.assertFalse(result["ok"])
        self.assertIn("ORPHANED_EXCLUSION", result["reasons"])

    def test_an_id_collision_between_a_local_rule_and_upstream_is_rejected(self):
        colliding = [{"id": 942100, "text": 'SecRule ARGS "@contains x" "id:942100,phase:2,deny"'}]
        result = composition.compose(collection("previous"), sites(local_a=colliding), NOW)
        self.assertFalse(result["ok"])
        self.assertIn("COLLISION", result["reasons"])

    def test_an_expired_exception_stays_expired_and_is_reported(self):
        result = composition.compose(collection("previous"), sites(site_b={**SITE_B, "exclusions": [
            {**SITE_B["exclusions"][0], "expiresAt": "2026-12-01T00:00:00Z"}]}), NOW)
        self.assertTrue(result["ok"], "an expired exclusion is reported, it does not block unrelated sites")
        self.assertIn("EXCLUSION_EXPIRED:excl-b-1", result["notices"])
        self.assertIn("2026-12-01T00:00:00Z", result["sites"]["site-b"]["local"])
        self.assertIn("ctl:ruleRemoveById=942200", result["sites"]["site-b"]["local"])

    def test_an_exclusion_for_mandatory_blocking_is_refused(self):
        bad = {**SITE_A, "exclusions": [{**SITE_A["exclusions"][0], "ruleId": 949110}]}
        result = composition.compose(collection("previous"), sites(site_a=bad), NOW)
        self.assertFalse(result["ok"])
        self.assertIn("BLOCKING_PROTECTED", result["reasons"])

    def test_a_local_rule_that_disables_the_engine_is_refused(self):
        weak = [{"id": 100010, "text": "SecRuleEngine DetectionOnly"}]
        result = composition.compose(collection("previous"), sites(local_a=weak), NOW)
        self.assertFalse(result["ok"])
        self.assertIn("UNSUPPORTED_DIRECTIVE", result["reasons"])

    def test_a_collection_that_drops_the_blocking_rule_is_refused(self):
        result = composition.compose(collection("replacementWithoutBlocking"), sites(), NOW)
        self.assertFalse(result["ok"])
        self.assertIn("BLOCKING_MISSING", result["reasons"])

    def test_a_refused_composition_returns_no_site_text_to_activate(self):
        result = composition.compose(collection("replacementWithoutSiteBRule"), sites(), NOW)
        self.assertEqual(result.get("sites", {}), {})


if __name__ == "__main__":
    unittest.main()
