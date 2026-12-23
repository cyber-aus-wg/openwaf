"""US1: FR-005-01, FR-005-02. MAINT-01, MAINT-04, SEC-03; TEST-VUL-10, TEST-VUL-12."""
import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/assessment"))
import assessment as a  # noqa: E402

FIX = ROOT / "tests/maintenance/fixtures"
load = lambda name: json.loads((FIX / name).read_text())


def item(**changes):
    return {"classes": ["online-service"], "severity": "critical", "exploit": False,
            "releasedAt": "2026-03-01T09:00:00Z", "discoveredAt": "2026-03-02T04:00:00Z", **changes}


class Deadlines(unittest.TestCase):
    def due(self, previous=None, **changes):
        return a.deadline(item(**changes), previous)["dueAt"]

    def test_count_from_vendor_release_not_discovery(self):
        self.assertEqual(self.due(), "2026-03-03T09:00:00Z")

    def test_each_urgent_trigger_independently(self):
        self.assertEqual(self.due(severity="low", exploit=True), "2026-03-03T09:00:00Z")
        self.assertEqual(self.due(severity="low", exploit=False), "2026-03-15T09:00:00Z")

    def test_classes(self):
        self.assertEqual(self.due(classes=["browser"]), "2026-03-15T09:00:00Z")
        self.assertEqual(self.due(classes=["workstation-os"]), "2026-04-01T09:00:00Z")

    def test_calendar_month_clamps_including_leap_years(self):
        for released, due in (("2026-01-31T00:00:00Z", "2026-02-28T00:00:00Z"),
                              ("2028-01-31T00:00:00Z", "2028-02-29T00:00:00Z"),
                              ("2026-12-31T00:00:00Z", "2027-01-31T00:00:00Z")):
            self.assertEqual(self.due(classes=["other-application"], releasedAt=released), due)

    def test_overlap_takes_the_earliest(self):
        self.assertEqual(self.due(classes=["workstation-os", "browser", "online-service"]), "2026-03-03T09:00:00Z")

    def test_unknowns_never_lengthen_and_escalate(self):
        for change in ({"severity": None, "exploit": False}, {"exploit": None, "severity": "low"},
                       {"classes": ["mystery"]}, {"classes": []}):
            result = a.deadline(item(**change), None)
            self.assertEqual(result["dueAt"], "2026-03-03T09:00:00Z", change)
            self.assertTrue(result["escalate"], change)
        unknown = a.deadline(item(releasedAt=None), None)
        self.assertEqual((unknown["dueAt"], unknown["escalate"]), ("2026-03-02T04:00:00Z", ["UNKNOWN_RELEASE_TIME"]))

    def test_a_publication_date_only_ever_shortens(self):
        discovered = "2026-03-02T04:00:00Z"
        for released, classes, due in (
                ("2026-03-01T09:00:00Z", ["online-service"], discovered),
                ("2026-03-02T04:00:00Z", ["other-application"], discovered),
                ("2026-02-01T00:00:00Z", ["online-service"], "2026-02-03T00:00:00Z"),
                ("2026-02-01T00:00:00Z", ["other-application"], "2026-03-01T00:00:00Z")):
            self.assertEqual(self.due(releasedAt=released, classes=classes, releaseSource="scanner-publication"),
                             due, (released, classes))

    def test_reclassification_and_retry_never_reset_the_clock(self):
        first = self.due(severity="low")
        raised = self.due(previous=first, severity="critical")
        self.assertEqual(raised, "2026-03-03T09:00:00Z")
        self.assertEqual(self.due(previous=raised, severity="low"), raised)

    def test_breach_boundary_and_alerts(self):
        due = "2026-03-03T09:00:00Z"
        state = lambda now, verified=None: a.status("2026-03-01T09:00:00Z", due, now, verified)
        self.assertEqual(state("2026-03-02T00:00:00Z"), "open")
        self.assertEqual(state("2026-03-02T21:00:00Z"), "warning")
        self.assertEqual(state("2026-03-04T00:00:00Z", due), "closed")
        self.assertEqual(state("2026-03-04T00:00:00Z", "2026-03-03T09:00:01Z"), "closed-breached")
        self.assertEqual(state("2026-03-03T09:00:01Z"), "breached")


class Ingestion(unittest.TestCase):
    """MAINT-04, SEC-03: findings follow the running version, on both profiles."""
    ADVISORY = {"id": "ADV-1", "component": "linux-image", "affected": ["6.1.0-1"], "severity": "critical",
                "exploit": False, "releasedAt": "2026-03-01T09:00:00Z", "fixAvailable": True}

    def inventory(self, running, installed="6.1.0-2", profile="managed-debian"):
        return [{"assetId": "host", "profile": profile, "component": "linux-image",
                 "classes": ["exposed-server-os"], "installed": installed, "running": running}]

    def ingest(self, inventory, previous=(), now="2026-03-02T04:00:00Z"):
        return a.ingest([self.ADVISORY], inventory, list(previous), now)

    def test_installed_but_not_running_stays_open(self):
        for profile in ("managed-debian", "customer-host"):
            finding, = self.ingest(self.inventory("6.1.0-1", profile=profile))
            self.assertEqual((finding["state"], finding["dueAt"]), ("open", "2026-03-03T09:00:00Z"))

    def test_unknown_running_version_stays_open(self):
        first = self.ingest(self.inventory("6.1.0-1"))
        self.assertEqual(self.ingest(self.inventory(None), first)[0]["state"], "open")
        self.assertEqual(self.ingest([], first)[0]["state"], "open")

    def test_close_then_rollback_reopens_with_the_original_deadline(self):
        first = self.ingest(self.inventory("6.1.0-1"))
        closed = self.ingest(self.inventory("6.1.0-2"), first, "2026-03-02T10:00:00Z")
        self.assertEqual((closed[0]["state"], closed[0]["verifiedAt"]), ("closed", "2026-03-02T10:00:00Z"))
        reopened, = self.ingest(self.inventory("6.1.0-1"), closed, "2026-03-10T00:00:00Z")
        self.assertEqual((reopened["state"], reopened["verifiedAt"], reopened["dueAt"], reopened["discoveredAt"]),
                         ("open", None, "2026-03-03T09:00:00Z", "2026-03-02T04:00:00Z"))


class Escalation(unittest.TestCase):
    def test_owner_is_told_before_and_after_the_deadline(self):
        finding = {"id": "F-1", "releasedAt": "2026-03-01T09:00:00Z", "dueAt": "2026-03-03T09:00:00Z",
                   "verifiedAt": None, "fixAvailable": True, "escalate": []}
        reasons = lambda now, window=None, **k: [x["reason"] for x in a.alerts([{**finding, **k}], now, "owner", window)]
        self.assertEqual(reasons("2026-03-01T10:00:00Z"), [])
        self.assertEqual(reasons("2026-03-02T22:00:00Z"), ["DEADLINE_WARNING"])
        self.assertEqual(reasons("2026-03-04T00:00:00Z"), ["DEADLINE_MISSED"])
        self.assertEqual(reasons("2026-03-01T10:00:00Z", fixAvailable=False), ["NO_FIX"])
        self.assertEqual(reasons("2026-03-01T10:00:00Z", window="2026-03-05T00:00:00Z"), ["WINDOW_TOO_LATE"])
        self.assertEqual(reasons("2026-03-01T10:00:00Z", escalate=["UNKNOWN_SEVERITY"]), ["UNKNOWN_SEVERITY"])
        with self.assertRaises(ValueError):
            a.alerts([finding], "2026-03-01T10:00:00Z", "", None)


class Coverage(unittest.TestCase):
    NOW = "2026-12-22T01:00:00Z"

    def report(self, asset, classes, at="2026-12-22T00:30:00Z", **k):
        return {"assetId": asset, "assessedAt": at, "status": "ok", "supported": True,
                "feedSha256": load("valid/advisory-snapshot.json")["feedSha256"], **k}

    def assess(self, feed=None, reports=None, findings=(), assets=None, now=None, changed=None):
        assets = assets or {"gateway": ["online-service"], "host": ["exposed-server-os"]}
        if reports is None:
            reports = [self.report(k, v) for k, v in assets.items()]
        return a.coverage(assets, reports, feed or load("valid/advisory-snapshot.json"), list(findings),
                          now or self.NOW, changed or {})

    def test_a_report_older_than_a_material_change_is_a_gap(self):
        result = self.assess(changed={"host": "2026-12-22T00:45:00Z"})
        self.assertEqual(result["gaps"], ["host:REPORT_PREDATES_CHANGE"])

    def test_stale_status_clears_only_after_reassessment(self):
        newer = a.refresh(load("valid/advisory-snapshot.json"), self.NOW, data=b"newer", published=self.NOW,
                          expires="2026-12-29T00:00:00Z")
        self.assertEqual(self.assess(feed=newer)["gaps"],
                         ["gateway:REPORT_PREDATES_FEED", "host:REPORT_PREDATES_FEED"])
        reports = [self.report(k, [], feedSha256=newer["feedSha256"]) for k in ("gateway", "host")]
        self.assertTrue(self.assess(feed=newer, reports=reports)["clean"])

    def test_a_feed_that_never_refreshed_is_stale_not_an_error(self):
        never = {"lastSuccessAt": None, "lastError": "timeout", "newerUnprocessed": False,
                 "expiresAt": None, "feedSha256": None}
        self.assertEqual(self.assess(feed=never, reports=[])["gaps"][:3],
                         ["feed:FEED_ERROR", "feed:FEED_STALE", "feed:FEED_EXPIRED"])

    def test_current_and_complete_is_clean(self):
        self.assertEqual(self.assess(), {"complete": True, "clean": True, "gaps": []})

    def test_missing_failed_unsupported_and_old_reports_are_gaps(self):
        only_gateway = [self.report("gateway", [])]
        self.assertEqual(self.assess(reports=only_gateway)["gaps"], ["host:NO_REPORT"])
        for change, code in (({"status": "failed"}, "SCAN_FAILED"), ({"supported": False}, "UNSUPPORTED"),
                             ({"at": "2026-12-20T00:00:00Z"}, "REPORT_TOO_OLD")):
            reports = only_gateway + [self.report("host", [], **change)]
            self.assertEqual(self.assess(reports=reports)["gaps"], [f"host:{code}"])

    def test_feed_problems_prevent_a_clean_result(self):
        good = load("valid/advisory-snapshot.json")
        for change, code in ((load("invalid/stale-feed.json"), "FEED_STALE"),
                             ({**good, "lastError": "timeout"}, "FEED_ERROR"),
                             ({**good, "newerUnprocessed": True}, "FEED_UNPROCESSED"),
                             ({**good, "expiresAt": "2026-12-22T00:30:00Z"}, "FEED_EXPIRED")):
            result = self.assess(feed=change)
            self.assertEqual((result["clean"], result["gaps"]), (False, [f"feed:{code}"]))

    def test_failed_refresh_keeps_last_success_and_recovery_restores(self):
        good = load("valid/advisory-snapshot.json")
        failed = a.refresh(good, self.NOW, error="timeout")
        self.assertEqual((failed["lastSuccessAt"], failed["lastError"]), (good["lastSuccessAt"], "timeout"))
        self.assertFalse(self.assess(feed=failed)["clean"])
        fixed = a.refresh(failed, self.NOW, data=b"advisories", published=self.NOW,
                          expires="2026-12-29T00:00:00Z")
        self.assertEqual(self.assess(feed=fixed)["gaps"],
                         ["gateway:REPORT_PREDATES_FEED", "host:REPORT_PREDATES_FEED"])
        reports = [self.report(k, [], feedSha256=fixed["feedSha256"]) for k in ("gateway", "host")]
        self.assertTrue(self.assess(feed=fixed, reports=reports)["clean"])

    def test_open_findings_are_not_clean(self):
        result = self.assess(findings=[{"id": "F-1", "state": "open"}])
        self.assertEqual((result["complete"], result["clean"]), (True, False))


if __name__ == "__main__":
    unittest.main()
