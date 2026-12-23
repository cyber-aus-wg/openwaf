"""Tests for the independent verifier runner. No model is launched: every run uses a stub launcher.

The runner refuses a brief that carries a handoff or checklist verdict, refuses a verifier model that
equals an implementer model, and records Inconclusive when a condition of the constitution's
"Independent verification" rule is missing. Limits the runner cannot enforce are listed in
verifier.LIMITATIONS and copied into every record.
"""
import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent))

import verifier  # noqa: E402

REQUIREMENT = "FR-001-01: An authorised write reaches the healthy origin exactly once."
CANDIDATE = {"commit": "0123abcd", "images": {"gateway": "sha256:" + "a" * 64}}
INPUTS = ["policies/gateway/baseline/policy.json", "tests/protection/us2/README.md"]
GOOD_EXPECTATIONS = {"expectations": [
    {"id": "CTRL-POS-1", "kind": "positive", "expect": "pass"},
    {"id": "CTRL-NEG-1", "kind": "negative", "expect": "fail"},
]}


class StubLauncher:
    """Stands in for a verifier session. Returns what it is told to return; never starts a model."""

    def __init__(self, report=None, error=None):
        self.report = report
        self.error = error
        self.calls = []

    def __call__(self, brief):
        self.calls.append(brief)
        if self.error:
            raise self.error
        return dict(self.report)


def good_report(**overrides):
    report = {
        "model": "verifier-model-b",
        "session": "session-7",
        "holds_implementer_context": False,
        "commands": ["check --id CTRL-POS-1", "check --id CTRL-NEG-1"],
        "tool_versions": {"docker": "27.0.1", "python": "3.13.1"},
        "results": {"CTRL-POS-1": "pass", "CTRL-NEG-1": "fail"},
    }
    report.update(overrides)
    return report


class VerifierTests(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.dir = Path(holder.name)
        self.expect_path = self.dir / "expectations.json"
        self.expect_path.write_text(json.dumps(GOOD_EXPECTATIONS), encoding="utf-8")
        self.digest = hashlib.sha256(self.expect_path.read_bytes()).hexdigest()
        self.record_path = self.dir / "records" / "verdict.json"

    def run_with(self, launcher=None, no_launcher=False, **overrides):
        args = dict(
            requirement=REQUIREMENT,
            candidate=CANDIDATE,
            inputs=INPUTS,
            verifier_model="verifier-model-b",
            implementer_models=["implementer-model-a"],
            expectations_path=self.expect_path,
            expectations_digest=self.digest,
            launcher=None if no_launcher else (launcher if launcher is not None else StubLauncher(good_report())),
            record_path=self.record_path,
            implementer_result=None,
        )
        args.update(overrides)
        return verifier.run_verification(**args)

    # Brief assembly ------------------------------------------------------------

    def test_brief_carries_requirement_candidate_and_input_paths(self):
        text, digest = verifier.assemble_brief(REQUIREMENT, CANDIDATE, INPUTS)
        self.assertEqual(64, len(digest))
        self.assertIn(REQUIREMENT, text)
        self.assertIn("0123abcd", text)
        self.assertIn("sha256:" + "a" * 64, text)
        for path in INPUTS:
            self.assertIn(path, text)

    def test_brief_refuses_a_handoff_input(self):
        with self.assertRaises(verifier.RefusedInput):
            verifier.assemble_brief(REQUIREMENT, CANDIDATE, ["specs/001-appliance/handoff-001.md"])

    def test_brief_refuses_a_checklist_input(self):
        with self.assertRaises(verifier.RefusedInput):
            verifier.assemble_brief(REQUIREMENT, CANDIDATE, ["specs/002-protection/checklist.md"])

    def test_brief_refuses_checklist_verdict_in_requirement_text(self):
        text = REQUIREMENT + "\n- [X] FR-001-01 verified on the test VM"
        with self.assertRaises(verifier.RefusedInput):
            verifier.assemble_brief(text, CANDIDATE, INPUTS)

    def test_brief_refuses_handoff_stopping_point_in_requirement_text(self):
        text = REQUIREMENT + "\n## Stopping point\nT005 is supported."
        with self.assertRaises(verifier.RefusedInput):
            verifier.assemble_brief(text, CANDIDATE, INPUTS)

    def test_brief_digest_changes_when_a_path_changes(self):
        first = verifier.assemble_brief(REQUIREMENT, CANDIDATE, INPUTS)[1]
        second = verifier.assemble_brief(REQUIREMENT, CANDIDATE, INPUTS[:1])[1]
        self.assertNotEqual(first, second)

    # Model separation ----------------------------------------------------------

    def test_verifier_model_equal_to_implementer_is_refused_without_launch(self):
        launcher = StubLauncher(good_report())
        with self.assertRaises(verifier.RefusedModel):
            self.run_with(launcher, verifier_model=" Implementer-Model-A ",
                          implementer_models=["implementer-model-a"])
        self.assertEqual([], launcher.calls)
        self.assertFalse(self.record_path.exists())

    def test_verifier_model_equal_to_any_implementer_is_refused(self):
        with self.assertRaises(verifier.RefusedModel):
            self.run_with(implementer_models=["implementer-model-c", "verifier-model-b"])

    # Expectations before execution ----------------------------------------------

    def test_missing_expectations_digest_is_inconclusive_and_nothing_launches(self):
        launcher = StubLauncher(good_report())
        record = self.run_with(launcher, expectations_digest=None)
        self.assertEqual("Inconclusive", record["verdict"])
        self.assertEqual([], launcher.calls)
        self.assertIn("expectations digest", " ".join(record["reasons"]))

    def test_wrong_expectations_digest_is_inconclusive_and_nothing_launches(self):
        launcher = StubLauncher(good_report())
        record = self.run_with(launcher, expectations_digest="0" * 64)
        self.assertEqual("Inconclusive", record["verdict"])
        self.assertEqual([], launcher.calls)

    def test_expectations_changed_after_digest_is_inconclusive(self):
        self.expect_path.write_text(json.dumps(GOOD_EXPECTATIONS) + " ", encoding="utf-8")
        launcher = StubLauncher(good_report())
        record = self.run_with(launcher)
        self.assertEqual("Inconclusive", record["verdict"])
        self.assertEqual([], launcher.calls)

    def test_missing_expectations_file_is_inconclusive(self):
        record = self.run_with(expectations_path=self.dir / "absent.json", expectations_digest=self.digest)
        self.assertEqual("Inconclusive", record["verdict"])

    def test_expectations_without_positive_control_is_inconclusive(self):
        only_negative = {"expectations": [{"id": "CTRL-NEG-1", "kind": "negative", "expect": "fail"}]}
        self.expect_path.write_text(json.dumps(only_negative), encoding="utf-8")
        digest = hashlib.sha256(self.expect_path.read_bytes()).hexdigest()
        record = self.run_with(expectations_digest=digest)
        self.assertEqual("Inconclusive", record["verdict"])
        self.assertIn("positive", " ".join(record["reasons"]))

    # Missing conditions ---------------------------------------------------------

    def test_no_launcher_is_inconclusive_and_nothing_launches(self):
        record = self.run_with(no_launcher=True)
        self.assertEqual("Inconclusive", record["verdict"])
        self.assertIn("launcher", " ".join(record["reasons"]))

    def test_missing_tool_version_is_inconclusive(self):
        report = good_report(tool_versions={})
        record = self.run_with(StubLauncher(report))
        self.assertEqual("Inconclusive", record["verdict"])
        self.assertIn("tool", " ".join(record["reasons"]))

    def test_missing_observation_is_inconclusive(self):
        report = good_report(results={"CTRL-POS-1": "pass"})
        record = self.run_with(StubLauncher(report))
        self.assertEqual("Inconclusive", record["verdict"])
        self.assertIn("CTRL-NEG-1", " ".join(record["reasons"]))

    def test_model_identity_not_matching_request_is_inconclusive(self):
        record = self.run_with(StubLauncher(good_report(model="some-other-model")))
        self.assertEqual("Inconclusive", record["verdict"])

    def test_session_holding_implementer_context_is_inconclusive(self):
        record = self.run_with(StubLauncher(good_report(holds_implementer_context=True)))
        self.assertEqual("Inconclusive", record["verdict"])

    def test_launcher_exception_is_inconclusive(self):
        record = self.run_with(StubLauncher(error=RuntimeError("tool crashed")))
        self.assertEqual("Inconclusive", record["verdict"])
        self.assertIn("tool crashed", " ".join(record["reasons"]))

    def test_positive_control_failure_is_inconclusive_not_fail(self):
        report = good_report(results={"CTRL-POS-1": "fail", "CTRL-NEG-1": "fail"})
        record = self.run_with(StubLauncher(report))
        self.assertEqual("Inconclusive", record["verdict"])

    def test_disagreement_with_implementer_result_is_inconclusive(self):
        record = self.run_with(implementer_result="Pass",
                               launcher=StubLauncher(good_report(results={"CTRL-POS-1": "pass",
                                                                         "CTRL-NEG-1": "pass"})))
        self.assertEqual("Inconclusive", record["verdict"])

    # Verdicts --------------------------------------------------------------------

    def test_all_expectations_met_is_pass(self):
        record = self.run_with()
        self.assertEqual("Pass", record["verdict"])

    def test_negative_expectation_not_met_is_fail(self):
        report = good_report(results={"CTRL-POS-1": "pass", "CTRL-NEG-1": "pass"})
        record = self.run_with(StubLauncher(report), implementer_result="Fail")
        self.assertEqual("Fail", record["verdict"])

    # Record ----------------------------------------------------------------------

    def test_record_is_written_with_identities_digests_and_limits(self):
        record = self.run_with()
        stored = json.loads(self.record_path.read_text(encoding="utf-8"))
        self.assertEqual(record, stored)
        self.assertEqual("verifier-model-b", stored["verifier_model"])
        self.assertEqual(["implementer-model-a"], stored["implementer_models"])
        self.assertEqual(self.digest, stored["expectations_digest"])
        self.assertEqual(64, len(stored["brief_digest"]))
        self.assertEqual("0123abcd", stored["candidate"]["commit"])
        self.assertTrue(stored["commands"])
        self.assertEqual({"docker": "27.0.1", "python": "3.13.1"}, stored["tool_versions"])
        self.assertEqual(verifier.LIMITATIONS, stored["limitations"])

    def test_record_written_for_inconclusive_verdict(self):
        self.run_with(expectations_digest=None)
        stored = json.loads(self.record_path.read_text(encoding="utf-8"))
        self.assertEqual("Inconclusive", stored["verdict"])

    def test_existing_record_is_never_overwritten(self):
        self.run_with()
        with self.assertRaises(FileExistsError):
            self.run_with()

    def test_runner_starts_no_process(self):
        real_run, real_popen = subprocess.run, subprocess.Popen

        def refuse(*args, **kwargs):
            raise AssertionError("runner started a process")

        subprocess.run = subprocess.Popen = refuse
        try:
            self.run_with()
        finally:
            subprocess.run, subprocess.Popen = real_run, real_popen

    def test_limitations_name_what_cannot_be_enforced(self):
        text = " ".join(verifier.LIMITATIONS).lower()
        for phrase in ("same host", "record", "self-report", "blind spot", "same os user"):
            self.assertIn(phrase, text)


if __name__ == "__main__":
    unittest.main()
