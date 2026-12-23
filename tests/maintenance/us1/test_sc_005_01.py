"""SC-005-01 (T008): exact UTC deadlines, leap years, overdue and unknown inputs,
and every missing asset or source reported. Synthetic data only.

Requirements: FR-005-01, FR-005-02. Cases: MAINT-01, SEC-03, MAINT-04.
"""
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/assessment"))
sys.path.insert(0, str(ROOT / "tests/maintenance/us1"))
import assessment as a  # noqa: E402
import assess  # noqa: E402
from test_assess import FEED, GATEWAY, NOW, runner, trivy_output  # noqa: E402


def item(**changes):
    return {"classes": ["online-service"], "severity": "critical", "exploit": False,
            "releasedAt": "2026-03-01T09:00:00Z", "discoveredAt": "2026-03-02T04:00:00Z", **changes}


class ExactDeadlines(unittest.TestCase):
    """Table of UTC expectations, each row computed from its vendor release time."""

    CASES = (
        # overlapping classes: the earliest applicable deadline wins
        (dict(classes=["workstation-os", "browser", "online-service"]), "2026-03-03T09:00:00Z"),
        (dict(classes=["other-application", "browser"]), "2026-03-15T09:00:00Z"),
        # overdue on arrival: due is still the original release plus the period
        (dict(releasedAt="2026-01-01T00:00:00Z", classes=["online-service"]), "2026-01-03T00:00:00Z"),
        # leap years: 31 January clamps to 29 February only in a leap year
        (dict(releasedAt="2028-01-31T00:00:00Z", classes=["other-application"]), "2028-02-29T00:00:00Z"),
        (dict(releasedAt="2027-01-31T00:00:00Z", classes=["other-application"]), "2027-02-28T00:00:00Z"),
        (dict(releasedAt="2100-01-31T00:00:00Z", classes=["other-application"]), "2100-02-28T00:00:00Z"),
        (dict(releasedAt="2000-01-31T00:00:00Z", classes=["other-application"]), "2000-02-29T00:00:00Z"),
        # unknown inputs never lengthen the deadline
        (dict(severity=None, exploit=False), "2026-03-03T09:00:00Z"),
        (dict(classes=["mystery"]), "2026-03-03T09:00:00Z"),
    )

    def test_exact_utc_deadlines(self):
        for changes, due in self.CASES:
            with self.subTest(changes=changes):
                self.assertEqual(a.deadline(item(**changes), None)["dueAt"], due)

    def test_unknown_inputs_are_escalated(self):
        for changes in ({"severity": None}, {"classes": ["mystery"]}, {"classes": []}):
            with self.subTest(changes=changes):
                self.assertTrue(a.deadline(item(**changes), None)["escalate"])

    def test_overdue_item_reports_breached_once_past_due(self):
        due = a.deadline(item(releasedAt="2026-01-01T00:00:00Z"), None)["dueAt"]
        self.assertEqual(a.status("2026-01-01T00:00:00Z", due, "2026-01-04T00:00:00Z", None), "breached")


class MissingSources(unittest.TestCase):
    """Every missing asset and source is named, not only the first."""

    def run_once(self, **k):
        return assess.assess(k.pop("inventory"), k.pop("feeds"), k.pop("required"), [], NOW,
                             runner(trivy_output()), owner="on-call", **k)

    def test_every_missing_asset_is_reported(self):
        # vendor reports that were never delivered: both are absent, not merely one
        second = {"assetId": "host", "classes": ["exposed-server-os"], "kind": "vendor",
                  "target": "/nonexistent/host.json"}
        third = {"assetId": "switch", "classes": ["exposed-device-os"], "kind": "vendor",
                 "target": "/nonexistent/switch.json"}
        report = self.run_once(inventory=[GATEWAY, second, third], feeds=[(FEED, [])],
                               required=["fixture-advisories"])
        self.assertIn("host:NO_REPORT", report["gaps"])
        self.assertIn("switch:NO_REPORT", report["gaps"])
        self.assertEqual({x["assetId"]: x["covered"] for x in report["assets"]},
                         {"gateway": True, "host": False, "switch": False})
        self.assertFalse(report["complete"])

    def test_every_missing_source_is_reported(self):
        report = self.run_once(inventory=[GATEWAY], feeds=[], required=["fixture-advisories", "vendor-feed"])
        named = [g for g in report["gaps"] if "fixture-advisories" in g or "vendor-feed" in g]
        self.assertEqual(len(named), 2, report["gaps"])
        self.assertFalse(report["complete"])
        self.assertFalse(report["clean"])


if __name__ == "__main__":
    unittest.main()
