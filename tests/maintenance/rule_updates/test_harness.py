"""T004: the isolated deployment harness and its observers.

ObserverUnit needs no Docker. Proof runs the real gateway and synthetic origins through the 002
rig (read only) and must observe 1, 0, 1 receipts, with the deliberately wrong expectation
reported as Failed.
"""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE / "harness"))
import observer  # noqa: E402

FIXTURE = ROOT / "tests/fixtures/rule-updates/receipts/baseline-1-0-1.json"
EXPECTED = json.loads(FIXTURE.read_text())
STEPS = {step["step"]: step for step in EXPECTED["steps"]}
DENIED = {"status": 403, "dispatched": False, "originReceipts": 0, "rules": [100001]}


class ObserverUnit(unittest.TestCase):
    def test_observer_detects_deliberately_wrong_expectation(self):
        wrong = EXPECTED["deliberatelyWrong"]["expect"]
        result, mismatches = observer.verdict(DENIED, wrong)
        self.assertEqual(result, observer.FAILED)
        self.assertTrue(any("originReceipts" in m for m in mismatches), mismatches)

    def test_correct_expectation_passes(self):
        result, mismatches = observer.verdict(DENIED, STEPS["denied-write"]["expect"])
        self.assertEqual((result, mismatches), (observer.PASSED, []))

    def test_missing_observation_is_inconclusive_not_a_pass(self):
        result, _ = observer.verdict(None, STEPS["denied-write"]["expect"])
        self.assertEqual(result, observer.INCONCLUSIVE)

    def test_partial_observation_is_inconclusive(self):
        result, _ = observer.verdict({"status": 403}, STEPS["denied-write"]["expect"])
        self.assertEqual(result, observer.INCONCLUSIVE)


class Proof(unittest.TestCase):
    """Real gateway, synthetic origins, Docker. Errors are reported, never skipped."""

    @classmethod
    def setUpClass(cls):
        from baseline import Baseline
        cls.baseline = Baseline()
        cls.addClassCleanup(cls.baseline.stop)
        cls.baseline.start()

    def test_baseline_observes_one_zero_one(self):
        for name, step in STEPS.items():
            with self.subTest(step=name):
                observed = self.baseline.observe(name, step["marked"])
                result, mismatches = observer.verdict(observed, step["expect"])
                self.assertEqual((result, mismatches), (observer.PASSED, []), observed)

    def test_deliberately_wrong_expectation_is_reported(self):
        observed = self.baseline.observe("denied-write", True)
        result, mismatches = observer.verdict(observed, EXPECTED["deliberatelyWrong"]["expect"])
        self.assertEqual(result, observer.FAILED, observed)
        self.assertTrue(mismatches)


if __name__ == "__main__":
    unittest.main()
