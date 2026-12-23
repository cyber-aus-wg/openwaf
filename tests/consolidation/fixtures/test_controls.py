"""Control fixtures for 009 comparisons: deliberately wrong observations must not pass.

FR-009-01, CON-01, and constitution I and VI: a comparison that accepts a wrong
observation is itself defective. Every wrong case in controls.json must return a
verdict other than Passed, and the good case must return Passed.
"""
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
from control_compare import compare  # noqa: E402

CASES = json.loads((HERE / "controls.json").read_text(encoding="utf-8"))


class ControlFixtureTests(unittest.TestCase):
    def test_every_control_returns_its_expected_verdict(self):
        for case in CASES["cases"]:
            with self.subTest(case=case["id"]):
                result = compare(CASES["expected"], case["observed"])
                self.assertEqual(result["verdict"], case["expectedVerdict"],
                                 f"{case['id']}: got {result}")

    def test_wrong_observations_never_pass(self):
        for case in CASES["cases"]:
            if case["expectedVerdict"] == "Passed":
                continue
            with self.subTest(case=case["id"]):
                result = compare(CASES["expected"], case["observed"])
                self.assertNotEqual(result["verdict"], "Passed",
                                    f"{case['id']} was accepted: {result}")

    def test_failure_names_the_entry_that_changed(self):
        for case in CASES["cases"]:
            needle = case.get("expectedFindingContains")
            if not needle:
                continue
            with self.subTest(case=case["id"]):
                result = compare(CASES["expected"], case["observed"])
                self.assertTrue(any(needle in finding for finding in result["findings"]),
                                f"{case['id']}: no finding names {needle!r}: {result['findings']}")

    def test_good_control_passes(self):
        good = next(c for c in CASES["cases"] if c["id"] == "good-exact-match")
        result = compare(CASES["expected"], good["observed"])
        self.assertEqual(result, {"verdict": "Passed", "findings": []})


if __name__ == "__main__":
    unittest.main()
