"""US4 (T018, kept in tests/release so tools/test.sh runs it): FR-005-09 to FR-005-11, SC-005-04. Seeded faulty candidates against
the one promotion decision. A finding that the candidate drops, by shrinking scan
coverage or by omission, is never a closure: it must block promotion, and both
profiles must agree.

Synthetic data only. Cases: SEC-04, SEC-05, SEC-06.
"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/maintenance/release"))
sys.path.insert(0, str(Path(__file__).resolve().parent))
import decide  # noqa: E402
from test_gates import candidate, D, NOW  # noqa: E402

PRIOR = "CVE-0000-0001/gateway"
SCRIPT = str(ROOT / "tools/maintenance/release/decide.py")


def with_prior(profile):
    doc = candidate(profile)
    doc["priorFindings"] = [PRIOR]
    doc["findings"] = [{"id": PRIOR, "state": "fixed", "fixAvailable": True, "originalRef": "orig-1",
                        "regressionTest": "reg-1", "rebuiltDigest": D}]
    return doc


class ShrunkCoverage(unittest.TestCase):
    PROFILES = ("managed-debian", "customer-host")

    def verdicts(self, change):
        results = []
        for profile in self.PROFILES:
            doc = with_prior(profile)
            change(doc)
            results.append(decide.decide(doc, NOW))
        self.assertEqual(results[0], results[1])
        return results[0]

    def test_a_fixed_prior_finding_with_lineage_still_promotes(self):
        result = self.verdicts(lambda d: None)
        self.assertTrue(result["promote"], result)

    def test_a_prior_finding_dropped_from_the_candidate_blocks_promotion(self):
        # Shrinking coverage makes the scanner stop reporting the finding; that is not a fix.
        result = self.verdicts(lambda d: d.update(findings=[]))
        self.assertFalse(result["promote"], result)
        self.assertIn(f"FINDING_DROPPED:{PRIOR}", result["reasons"])

    def test_a_candidate_without_its_prior_list_is_refused(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "c.json"
            doc = with_prior("customer-host")
            del doc["priorFindings"]
            path.write_text(json.dumps(doc))
            run = subprocess.run([sys.executable, SCRIPT, str(path), "--now", NOW], capture_output=True)
            self.assertEqual(run.returncode, 2, run.stdout)

    def test_command_line_blocks_the_dropped_finding_for_both_profiles(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "c.json"
            outputs = []
            for profile in self.PROFILES:
                doc = with_prior(profile)
                doc["findings"] = []
                path.write_text(json.dumps(doc))
                run = subprocess.run([sys.executable, SCRIPT, str(path), "--now", NOW], capture_output=True)
                outputs.append((run.returncode, json.loads(run.stdout)["promote"]))
            self.assertEqual(outputs, [(1, False), (1, False)])


if __name__ == "__main__":
    unittest.main()
