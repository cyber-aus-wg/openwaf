"""T003: the rule-update fixture corpus is independent, synthetic and self-consistent.

OPENWAF_RULE_FIXTURES may point at another copy of the corpus; the red run uses a deliberately
broken copy to show that these checks detect a wrong expectation.
"""
import hashlib
import json
import os
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import fixturegen  # noqa: E402

CORPUS = Path(os.environ.get("OPENWAF_RULE_FIXTURES", fixturegen.FIXTURES))


def load(relative):
    return json.loads((CORPUS / relative).read_text(encoding="utf-8"))


class Corpus(unittest.TestCase):
    def test_every_json_document_parses(self):
        documents = list(CORPUS.rglob("*.json"))
        self.assertGreater(len(documents), 15)
        for path in documents:
            with self.subTest(path=str(path.relative_to(CORPUS))):
                json.loads(path.read_text(encoding="utf-8"))

    def test_no_key_signature_or_archive_is_committed(self):
        found = [p.name for p in CORPUS.rglob("*") if p.suffix in {".key", ".pem", ".sig", ".gz", ".tar", ".tgz", ".pub"}]
        self.assertEqual(found, [])

    def test_archive_digest_matches_the_independent_expectation(self):
        expected = load("archive/expected.json")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "archive.tar.gz"
            digest = fixturegen.build_archive(path)
            data = path.read_bytes()
        self.assertEqual(digest, expected["sha256"])
        self.assertEqual("sha256:" + hashlib.sha256(data).hexdigest(), expected["sha256"])
        self.assertEqual(len(data), expected["bytes"])
        self.assertEqual(sorted(fixturegen.MEMBERS), expected["members"])

    def test_clock_counts_match_the_hand_computed_values(self):
        timeline, expected = load("clock/timeline.json"), load("clock/expected.json")
        self.assertEqual(timeline["horizonHours"] * 60 // timeline["policyCheckMinutes"], expected["policyChecksIn24Hours"])
        self.assertEqual(timeline["horizonHours"] // timeline["catalogueRefreshHours"], expected["catalogueRefreshesIn24Hours"])
        self.assertEqual(timeline["start"], expected["firstDueAt"]["policyCheck"])

    def test_two_sites_hold_distinct_exclusions_and_one_is_expired(self):
        a, b = load("sites/site-a.json"), load("sites/site-b.json")
        self.assertNotEqual(a["hostname"], b["hostname"])
        self.assertTrue({e["id"] for e in a["exclusions"]}.isdisjoint({e["id"] for e in b["exclusions"]}))
        self.assertTrue({e["ruleId"] for e in a["exclusions"]}.isdisjoint({e["ruleId"] for e in b["exclusions"]}))
        listed = load("catalogue/owasp-crs.json")["listedAt"]
        self.assertLess(b["exclusions"][0]["expiresAt"], listed)
        self.assertGreater(a["exclusions"][0]["expiresAt"], listed)

    def test_baseline_receipts_are_one_zero_one(self):
        baseline = load("receipts/baseline-1-0-1.json")
        steps = {s["step"]: s["expect"] for s in baseline["steps"]}
        self.assertEqual(steps["control-write-1"]["originReceipts"], 1)
        self.assertEqual(steps["denied-write"]["originReceipts"], 0)
        self.assertEqual(steps["control-write-2"]["originReceipts"], 1)
        self.assertFalse(steps["denied-write"]["dispatched"])
        wrong = baseline["deliberatelyWrong"]
        self.assertNotEqual(wrong["expect"], steps[wrong["step"]], "the deliberately wrong expectation must differ")


if __name__ == "__main__":
    unittest.main()
