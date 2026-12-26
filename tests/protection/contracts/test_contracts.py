"""T001: the recorded contract versions must match the schemas and pins in use.

This checks the record against the repository. The independent-review gate
was removed by constitution 5.0.0 (2026-12-24); the record carries the
repository owner's confirmation instead.
"""
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
for folder in ("deploy/gateway/validation", "deploy/gateway/upstream", "tools"):
    sys.path.insert(0, str(ROOT / folder))

import bundle  # noqa: E402
import stage  # noqa: E402


class Wave0(unittest.TestCase):
    def setUp(self):
        self.record = json.loads((HERE / "wave0.json").read_text())

    def test_each_interface_names_a_supplier_and_the_current_schema_version(self):
        self.assertEqual({i["schema"] for i in self.record["interfaces"]},
                         {"site", "waf-policy", "policy-validation", "event", "verification-result"})
        for item in self.record["interfaces"]:
            schema = json.loads((ROOT / f"schemas/{item['schema']}.schema.json").read_text())
            self.assertEqual(item["version"], schema["properties"]["schemaVersion"]["const"], item["schema"])
            self.assertTrue(item["supplier"] and item["consumer"] and item["state"] in ("real", "stand-in"))

    def test_the_packaged_image_and_rule_set_match_the_pins(self):
        packaged = self.record["package"]
        self.assertEqual(packaged["image"], stage.IMAGE)
        self.assertEqual((packaged["crs"], bundle.CRS_VERSION), (stage.CRS_VERSION,) * 2)
        for fragment in ("deploy/gateway/compose.yaml", "tests/protection/packaged/compose.yaml"):
            self.assertIn(f"image: {stage.IMAGE}\n", (ROOT / fragment).read_text(), fragment)

    def test_assumptions_are_listed_and_owner_confirmation_is_recorded(self):
        self.assertTrue(self.record["assumptions"])
        self.assertIn("constitution 5.0.0", self.record["independentReview"])
        self.assertIn("Maryanne Lynch", self.record["recordedBy"])


if __name__ == "__main__":
    unittest.main()
