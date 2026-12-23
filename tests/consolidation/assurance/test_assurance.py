"""Assurance decision tests (FR-009-17, CON-17; T049 RED, T050 GREEN).

Expected result: removing an endpoint report, changing a digest, substituting
stale scan data and leaving an underlying application unpatched each block the
affected decision. Owner, evidence gap and original deadline are preserved, and
an Alpine image or rule change cannot close an unrelated patch finding.
"""
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "tools" / "consolidation"))
import assurance  # noqa: E402

FIXTURE = json.loads((HERE / "fixtures" / "decisions.json").read_text())
MAX_SCAN_AGE_HOURS = 24


def run(decisions):
    return {r["id"]: r for r in assurance.evaluate(decisions, FIXTURE["release"], FIXTURE["now"])}


def copy_with(decision_id, **changes):
    decisions = json.loads(json.dumps(FIXTURE["decisions"]))
    for d in decisions:
        if d["id"] == decision_id:
            d["evidence"].update(changes)
    return decisions


class AssuranceTests(unittest.TestCase):

    def test_clean_fixture_blocks_only_the_expected_decisions(self):
        results = run(FIXTURE["decisions"])
        self.assertEqual(sorted(FIXTURE["expectedBlocked"]), sorted(k for k, v in results.items() if v["blocked"]))

    def test_removed_endpoint_report_blocks_its_decision(self):
        decisions = copy_with("D-ENDPOINT-01", endpointReport="absent")
        result = run(decisions)["D-ENDPOINT-01"]
        self.assertTrue(result["blocked"])
        self.assertIn("endpoint", (result["evidenceGap"] or "").lower())

    def test_changed_digest_blocks_the_decision(self):
        decisions = copy_with("D-DIGEST-02", releaseDigest="sha256:aaaa000000000000000000000000000000000000000000000000000000000008")
        self.assertTrue(run(decisions)["D-DIGEST-02"]["blocked"])

    def test_stale_scan_data_blocks_the_decision(self):
        decisions = copy_with("D-ENDPOINT-01", scanAt="2026-11-01T09:00:00Z")
        result = run(decisions)["D-ENDPOINT-01"]
        self.assertTrue(result["blocked"])
        self.assertIn("stale", (result["evidenceGap"] or "").lower())

    def test_unpatched_application_is_not_closed_by_image_change(self):
        result = run(FIXTURE["decisions"])["D-PATCH-04"]
        self.assertTrue(result["blocked"], "an Alpine image or rule change closed an unrelated patch finding")

    def test_owner_gap_and_deadline_are_preserved(self):
        results = run(FIXTURE["decisions"])
        for d in FIXTURE["decisions"]:
            r = results[d["id"]]
            self.assertEqual(d["owner"], r["owner"])
            self.assertEqual(d["originalDeadline"], r["originalDeadline"])
            if r["blocked"]:
                self.assertTrue(r["evidenceGap"], d["id"] + " has no recorded evidence gap")


if __name__ == "__main__":
    unittest.main()
