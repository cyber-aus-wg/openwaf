"""INV-11 (FR-001-01): support end dates against a controlled clock."""
import json
import sys
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/inventory"))

import support  # noqa: E402

POLICY = {"products": [{"component": "fixture-os", "version": "13", "supportEnds": "2027-06-30",
                        "source": "https://vendor.example.test/support", "checked": "2026-12-22"}]}
ITEM = {"id": "fixture-os", "version": "13.8"}


class Support(unittest.TestCase):
    def state(self, today, item=ITEM):
        return support.assess(POLICY, [item], date.fromisoformat(today))[0]["state"]

    def test_warns_at_90_and_30_days_then_rejects(self):
        for today, state in (("2027-03-31", "supported"), ("2027-04-01", "warn-90"),
                             ("2027-05-31", "warn-30"), ("2027-06-30", "warn-30"),
                             ("2027-07-01", "unsupported")):
            self.assertEqual(self.state(today), state, today)

    def test_unknown_product_or_version_needs_review(self):
        for item in ({"id": "other", "version": "1"}, {"id": "fixture-os", "version": "130"}):
            self.assertEqual(self.state("2027-01-01", item), "review")

    def test_only_supported_or_warned_items_may_be_promoted_or_restored(self):
        for today, blocked in (("2027-06-30", []), ("2027-07-01", ["fixture-os"])):
            results = support.assess(POLICY, [ITEM], date.fromisoformat(today))
            self.assertEqual(support.blocking(results), blocked)
        unknown = support.assess(POLICY, [{"id": "x", "version": "1"}], date(2027, 1, 1))
        self.assertEqual(support.blocking(unknown), ["x"])

    def test_tracked_policy_states_a_source_for_every_date(self):
        policy = json.loads((ROOT / "policies/support.json").read_text())
        self.assertTrue(policy["products"])
        for product in policy["products"]:
            self.assertTrue(product["source"].startswith("https://"), product)
            date.fromisoformat(product["supportEnds"])
            date.fromisoformat(product["checked"])


class Retirement(unittest.TestCase):
    """INV-11 / TEST-INV-11: expiry on a controlled clock blocks promotion, opens a ticket and
    removes the component from the live and recovery inventories."""

    LIVE = {"components": [{"id": "fixture-os", "version": "13.8"}, {"id": "other", "version": "1"}]}
    RECOVERY = {"components": [{"id": "fixture-os", "version": "13.8"}]}

    def run_status(self, today):
        return support.status(POLICY, self.LIVE, self.RECOVERY, date.fromisoformat(today))

    def test_expired_component_blocks_promotion_and_opens_a_retirement_ticket(self):
        result = self.run_status("2027-07-01")
        self.assertEqual(result["blocked"], ["fixture-os", "other", "fixture-os"])  # "other" has no recorded date
        self.assertIn("RETIRE-fixture-os-13.8", [t["id"] for t in result["tickets"]])
        ticket = next(t for t in result["tickets"] if t["id"] == "RETIRE-fixture-os-13.8")
        self.assertEqual(ticket["action"], "retire")
        self.assertEqual(ticket["due"], "2027-06-30")

    def test_expired_component_is_removed_from_live_and_recovery_inventories(self):
        result = self.run_status("2027-07-01")
        self.assertEqual([c["id"] for c in result["live"]["components"]], ["other"])
        self.assertEqual(result["recovery"]["components"], [])

    def test_unknown_support_date_needs_review_and_is_kept(self):
        result = self.run_status("2027-01-01")
        self.assertEqual(result["blocked"], ["other"])
        ticket = next(t for t in result["tickets"] if t["component"] == "other")
        self.assertEqual(ticket["action"], "review")
        self.assertEqual([c["id"] for c in result["live"]["components"]], ["fixture-os", "other"])

    def test_warning_window_opens_a_replacement_ticket_without_removal(self):
        result = self.run_status("2027-04-01")
        self.assertEqual(result["blocked"], ["other"])  # only the undated component is blocked
        ticket = next(t for t in result["tickets"] if t["component"] == "fixture-os")
        self.assertEqual((ticket["action"], ticket["state"]), ("replace", "warn-90"))
        self.assertEqual(len(result["live"]["components"]), 2)

    def test_status_document_has_the_saved_shape(self):
        document = support.status(POLICY, self.LIVE, self.RECOVERY, date(2027, 7, 1))
        self.assertEqual(set(document), {"date", "live", "recovery", "results", "blocked", "tickets", "retired"})
        self.assertEqual(document["retired"], ["fixture-os"])
        json.dumps(document)

if __name__ == "__main__":
    unittest.main()
