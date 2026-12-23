"""T007 (RULE-02, FR-008-02): release selection from the approved catalogue.

Expectations come from tests/fixtures/rule-updates/catalogue/expected.json, written by hand.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/rule_updates"))
import selection  # noqa: E402

FIX = ROOT / "tests/fixtures/rule-updates"
EXPECTED = json.loads((FIX / "catalogue/expected.json").read_text())


def load(relative):
    return json.loads((FIX / relative).read_text(encoding="utf-8"))


def run(case):
    catalogue = load(case.get("catalogue", "catalogue/owasp-crs.json"))
    if "catalogueFilter" in case:
        catalogue["releases"] = [r for r in catalogue["releases"] if r["version"] in case["catalogueFilter"]]
    return selection.select(catalogue, load(case["settings"]), case.get("clock", EXPECTED["clock"]))


class Selection(unittest.TestCase):
    def test_each_expected_case(self):
        for case in EXPECTED["cases"]:
            with self.subTest(case=case["name"]):
                result = run(case)
                self.assertEqual(result["selected"], case["selected"], result)
                self.assertEqual(sorted(result["reasons"]), sorted(case["reasons"]), result)
                self.assertEqual(sorted(result["notices"]), sorted(case["notices"]), result)

    def test_every_excluded_release_has_its_expected_reason(self):
        case = EXPECTED["cases"][0]
        result = run(case)
        self.assertEqual(result["excluded"], case["excluded"], result)

    def test_identical_duplicate_is_selected_once_and_not_excluded(self):
        result = run(EXPECTED["cases"][0])
        self.assertNotIn("4.25.2", result["excluded"])
        self.assertEqual(result["selected"], "4.25.2")

    def test_a_preview_is_not_selected_even_when_newest(self):
        catalogue = load("catalogue/owasp-crs.json")
        catalogue["releases"] = [r for r in catalogue["releases"] if r["version"] in ("4.25.2", "4.25.3-rc1")]
        catalogue["releases"].reverse()  # the preview is listed first
        result = selection.select(catalogue, load("settings/default.json"), EXPECTED["clock"])
        self.assertEqual(result["selected"], "4.25.2", result)

    def test_selection_does_not_depend_on_listing_order(self):
        catalogue = load("catalogue/owasp-crs.json")
        catalogue["releases"] = list(reversed(catalogue["releases"]))
        result = selection.select(catalogue, load("settings/default.json"), EXPECTED["clock"])
        self.assertEqual(result["selected"], "4.25.2", result)


if __name__ == "__main__":
    unittest.main()
