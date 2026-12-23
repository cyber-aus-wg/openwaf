"""H-23: the acceptance ledger has one verdict per case, for the exact candidate, and never invents a pass."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/release"))
import ledger  # noqa: E402

NOW = "2026-12-23T12:00:00Z"
CANDIDATE = "a8f7b88+tree:" + "c" * 64
ACCEPTANCE = """# Acceptance

| ID | Owner | Scope |
| --- | --- | --- |
| PATH-01 | 002 | Public client |
| PATH-02 | 001 | Redirect |
| GATE-01 | 005 | Exact set |
| not a case | x | y |

| Name | Value |
| --- | --- |
| SC-005-01 | not in the first column pattern of a case row |
"""


def record(case, **changes):
    base = {"case": case, "candidate": CANDIDATE, "outcome": "Passed", "implementer": "agent-a",
            "verifier": "runner-b", "recordedAt": "2026-12-23T10:00:00Z", "expiresAt": "2027-01-31T00:00:00Z",
            "evidence": "evidence/maintenance/x/" + case + ".txt"}
    base.update(changes)
    return base


class Cases(unittest.TestCase):
    def test_only_case_rows_are_cases(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "acceptance.md"
            path.write_text(ACCEPTANCE)
            self.assertEqual(ledger.cases(path), ["PATH-01", "PATH-02", "GATE-01"])

    def test_the_shared_acceptance_file_yields_every_path_and_gate_case(self):
        found = ledger.cases(ROOT / "specs/acceptance.md")
        self.assertEqual(len(found), 36)
        self.assertIn("PATH-30", found)
        self.assertIn("GATE-06", found)


class Verdicts(unittest.TestCase):
    CASES = ["PATH-01", "PATH-02"]

    def verdicts(self, records, candidate=CANDIDATE):
        result = ledger.build(self.CASES, records, candidate, NOW)
        return {row["case"]: row for row in result["cases"]}, result

    def test_no_record_is_inconclusive(self):
        rows, _ = self.verdicts([record("PATH-01")])
        self.assertEqual((rows["PATH-02"]["verdict"], rows["PATH-02"]["reasons"]), ("Inconclusive", ["NO_RECORD"]))

    def test_a_pass_for_this_candidate_is_passed(self):
        rows, _ = self.verdicts([record("PATH-01"), record("PATH-02")])
        self.assertEqual(rows["PATH-01"]["verdict"], "Passed")

    def test_a_record_for_another_candidate_never_counts(self):
        rows, _ = self.verdicts([record("PATH-01", candidate="other+tree:" + "d" * 64), record("PATH-02")])
        self.assertEqual((rows["PATH-01"]["verdict"], rows["PATH-01"]["reasons"]),
                         ("Inconclusive", ["OTHER_CANDIDATE_ONLY"]))

    def test_each_non_pass_outcome_is_not_a_pass(self):
        for outcome in ("Skipped", "Inconclusive", "Error", "Failed", "NotApplicable", "Expired"):
            rows, _ = self.verdicts([record("PATH-01", outcome=outcome), record("PATH-02")])
            self.assertNotEqual(rows["PATH-01"]["verdict"], "Passed", outcome)

    def test_an_expired_pass_does_not_count(self):
        rows, _ = self.verdicts([record("PATH-01", expiresAt="2026-12-01T00:00:00Z"), record("PATH-02")])
        self.assertEqual((rows["PATH-01"]["verdict"], rows["PATH-01"]["reasons"]), ("Expired", ["EXPIRED"]))

    def test_a_failure_followed_by_a_pass_is_a_flake_until_a_cause_is_recorded(self):
        flaky = [record("PATH-01", outcome="Failed", recordedAt="2026-12-23T09:00:00Z"),
                 record("PATH-01", recordedAt="2026-12-23T10:00:00Z"), record("PATH-02")]
        rows, _ = self.verdicts(flaky)
        self.assertEqual((rows["PATH-01"]["verdict"], rows["PATH-01"]["reasons"]), ("Failed", ["FLAKE_UNEXPLAINED"]))
        explained = flaky[:1] + [record("PATH-01", recordedAt="2026-12-23T10:00:00Z", cause="restarted browser"),
                                 record("PATH-02")]
        rows, _ = self.verdicts(explained)
        self.assertEqual(rows["PATH-01"]["verdict"], "Passed")

    def test_a_verifier_that_is_the_implementer_is_not_independent(self):
        rows, _ = self.verdicts([record("PATH-01", verifier="agent-a"), record("PATH-02")])
        self.assertEqual((rows["PATH-01"]["verdict"], rows["PATH-01"]["reasons"]),
                         ("Inconclusive", ["NOT_INDEPENDENT"]))

    def test_a_record_without_evidence_is_not_a_pass(self):
        rows, _ = self.verdicts([record("PATH-01", evidence=""), record("PATH-02")])
        self.assertEqual(rows["PATH-01"]["verdict"], "Inconclusive")

    def test_unknown_case_records_are_reported_not_ignored(self):
        _, result = self.verdicts([record("PATH-01"), record("PATH-02"), record("PATH-99")])
        self.assertEqual(result["unknownRecords"], ["PATH-99"])
        self.assertTrue(result["allPassed"])
        self.assertFalse(result["ok"], "an unknown record must stop the ledger")

    def test_summary_lists_the_passing_set(self):
        _, result = self.verdicts([record("PATH-01"), record("PATH-02")])
        self.assertEqual(result["passingSet"], ["PATH-01", "PATH-02"])
        self.assertTrue(result["allPassed"])
        self.assertTrue(result["ok"])


class Command(unittest.TestCase):
    def test_exit_codes_and_input_errors(self):
        script = str(ROOT / "tools/release/ledger.py")
        with tempfile.TemporaryDirectory() as folder:
            acceptance = Path(folder) / "acceptance.md"
            acceptance.write_text(ACCEPTANCE)
            records = Path(folder) / "records.jsonl"
            records.write_text("\n".join(json.dumps(r) for r in [record("PATH-01"), record("PATH-02"),
                                                                 record("GATE-01")]) + "\n")
            run = lambda *extra: subprocess.run(
                [sys.executable, "-I", script, "--acceptance", str(acceptance), "--records", str(records),
                 "--candidate", CANDIDATE, "--now", NOW, *extra], capture_output=True, text=True)
            self.assertEqual(run().returncode, 0, run().stderr)
            records.write_text(json.dumps(record("PATH-01")) + "\n")
            self.assertEqual(run().returncode, 1)
            records.write_text("{not json\n")
            self.assertEqual(run().returncode, 2)


if __name__ == "__main__":
    unittest.main()
