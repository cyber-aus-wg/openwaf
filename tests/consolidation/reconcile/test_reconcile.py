"""Essential Eight reconciliation against specs/control-matrix.json (T053, FR-009-17).

Synthetic assets, owners and digests only. The expected obligations are derived here, not taken
from the tool: a Shared assignment needs a product and an operator record, an External one needs
an operator record. Every mutation must fail before any real evidence is considered.
"""
import copy
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "tools" / "consolidation"))
import reconcile_matrix  # noqa: E402

MATRIX = json.loads((ROOT / "specs" / "control-matrix.json").read_text())
NOW = "2026-12-24T10:00:00Z"
DIGEST = "sha256:" + "a" * 64
STRATEGIES = 8


def synthetic():
    assets, records = [], []
    for profile, classes in MATRIX["assignments"].items():
        for asset_class, assigned in classes.items():
            asset = {"profile": profile, "assetClass": asset_class, "assetId": f"test-{asset_class}",
                     "owner": f"test-owner-{asset_class}", "digest": DIGEST}
            assets.append(asset)
            for statement, responsibility in assigned.items():
                for party in (["product", "operator"] if responsibility == "Shared" else ["operator"]):
                    records.append(dict(asset, statement=statement, party=party, result="Passed",
                                        observedAt="2026-12-24T08:00:00Z", reviewDue="2027-01-24T00:00:00Z",
                                        evidenceRef="evidence:test-only"))
    return assets, records


class ReconciliationTests(unittest.TestCase):
    def setUp(self):
        self.assets, self.records = synthetic()

    def run_it(self, matrix=MATRIX, now=NOW, assets=None, records=None):
        return reconcile_matrix.reconcile(matrix, self.assets if assets is None else assets,
                                          self.records if records is None else records, now)

    def test_complete_synthetic_set_covers_every_profile_asset_and_strategy(self):
        result = self.run_it()
        self.assertEqual((True, []), (result["accepted"], result["findings"]))
        for row in result["assets"]:
            self.assertEqual(STRATEGIES, len(row["strategies"]), row["assetId"])
        self.assertEqual(len(self.assets), len(result["assets"]))

    def assert_refused(self, result, code):
        self.assertFalse(result["accepted"], code)
        self.assertTrue(any(f.startswith(code) for f in result["findings"]), (code, result["findings"][:5]))

    def test_changed_id_sets_are_refused(self):
        fewer = copy.deepcopy(MATRIX)
        del fewer["statements"][next(iter(fewer["statements"]))]
        self.assert_refused(self.run_it(matrix=fewer), "MATRIX_STATEMENTS")
        short = copy.deepcopy(MATRIX)
        del short["workOrders"][next(iter(short["workOrders"]))]
        self.assert_refused(self.run_it(matrix=short), "MATRIX_WORK_ORDERS")
        self.assert_refused(self.run_it(records=self.records[1:]), "MISSING")
        self.assert_refused(self.run_it(records=self.records + [self.records[0]]), "DUPLICATE")
        swapped = [dict(self.records[0], statement="E8-ML2-APP-99")] + self.records[1:]
        self.assert_refused(self.run_it(records=swapped), "UNKNOWN_RECORD")

    def test_an_omitted_asset_class_is_not_an_exclusion(self):
        kept = [a for a in self.assets if a["assetClass"] != "workstation"]
        records = [r for r in self.records if r["assetClass"] != "workstation"]
        self.assert_refused(self.run_it(assets=kept, records=records), "NO_ASSET")

    def test_endpoint_and_operator_obligations_are_not_met_by_the_product(self):
        only_product = [r for r in self.records if not (r["assetClass"] == "workstation" and r["party"] == "operator")]
        self.assert_refused(self.run_it(records=only_product), "MISSING")

    def test_clock_owner_digest_freshness_and_result_mutations_are_refused(self):
        for code, change, now in (
                ("EXPIRED", {}, "2027-01-24T00:00:00Z"),
                ("FUTURE", {"observedAt": "2026-12-25T00:00:00Z"}, NOW),
                ("STALE", {"observedAt": "2026-12-23T09:59:59Z"}, NOW),
                ("OWNER", {"owner": "test-owner-other"}, NOW),
                ("DIGEST", {"digest": "sha256:" + "b" * 64}, NOW),
                ("NOT_PASSED", {"result": "Inconclusive"}, NOW),
                ("NO_EVIDENCE", {"evidenceRef": ""}, NOW)):
            with self.subTest(code=code):
                records = [dict(self.records[0], **change)] + self.records[1:]
                self.assert_refused(self.run_it(now=now, records=records), code)

    def test_no_evidence_at_all_accepts_nothing(self):
        result = self.run_it(assets=[], records=[])
        self.assertFalse(result["accepted"])
        self.assertEqual(28, sum(f.startswith("NO_ASSET") for f in result["findings"]))


if __name__ == "__main__":
    unittest.main()
