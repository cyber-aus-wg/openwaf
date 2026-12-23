"""US1 assessment run: FR-005-01, FR-005-02. VUL-11, TEST-VUL-11, MAINT-04, SEC-03.

Trivy is replaced by canned reports in its JSON shape; no scanner database or
image is contacted.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/assessment"))
import assess  # noqa: E402
import scan  # noqa: E402

NOW = "2026-12-22T06:00:00Z"
DIGEST = "sha256:" + "a" * 64
IMAGE = "registry.invalid/gateway@" + DIGEST
FEED = {"source": "fixture-advisories", "lastSuccessAt": "2026-12-22T05:00:00Z", "lastError": None,
        "newerUnprocessed": False, "expiresAt": "2026-12-29T00:00:00Z", "feedSha256": "sha256:" + "f" * 64}
ADVISORY = {"id": "CVE-0000-0001", "component": "zlib", "affected": ["1.0"], "severity": "critical",
            "exploit": False, "releasedAt": "2026-12-21T00:00:00Z", "fixAvailable": True}


def vulnerability(identifier="CVE-0000-0001", **k):
    return {"VulnerabilityID": identifier, "PkgName": "zlib1g", "InstalledVersion": "1.0", "Severity": "LOW",
            "FixedVersion": "1.1", **k}


def trivy_output(*vulnerabilities, classes=("os-pkgs",), digest=IMAGE, eosl=False):
    return {"SchemaVersion": 2, "Metadata": {"OS": {"Family": "debian", "Name": "13", "EOSL": eosl},
                                             "RepoDigests": [digest]},
            "Results": [{"Class": c, "Packages": [{"Name": "zlib1g"}],
                         "Vulnerabilities": list(vulnerabilities) if i == 0 else []}
                        for i, c in enumerate(classes)]}


def runner(output, calls=None, updated="2026-12-22T00:00:00Z"):
    def run(command):
        if calls is not None:
            calls.append(command)
        if "--version" in command:
            return json.dumps({"Version": "0.77.0", "VulnerabilityDB": {"UpdatedAt": updated}})
        if isinstance(output, Exception):
            raise output
        return json.dumps(output)
    return run


GATEWAY = {"assetId": "gateway", "classes": ["online-service"], "kind": "image", "target": IMAGE}


class Trivy(unittest.TestCase):
    def scan(self, output, asset=GATEWAY, **k):
        return scan.scan(asset, runner(output, **k), NOW, FEED["feedSha256"])

    def test_report_carries_identity_and_findings(self):
        calls = []
        report = self.scan(trivy_output(vulnerability()), calls=calls)
        self.assertEqual((report["status"], report["supported"], report["scannerVersion"]), ("ok", True, "0.77.0"))
        self.assertEqual(report["findings"], [{"id": "CVE-0000-0001", "component": "zlib1g", "installed": "1.0",
                                               "severity": "low", "fixAvailable": True, "class": "os-pkgs",
                                               "publishedAt": None}])
        command = calls[-1]
        self.assertEqual((command[:2], command[-1]), (["trivy", "image"], IMAGE))
        self.assertIn("--skip-db-update", command)
        self.assertIn("--skip-java-db-update", command)

    def test_publication_date_is_read_as_utc_and_bad_dates_are_no_date(self):
        for given, expected in (("2026-12-20T11:30:00.263+10:00", "2026-12-20T01:30:00Z"),
                                ("2026-12-20T01:30:00Z", "2026-12-20T01:30:00Z"),
                                ("2026-12-20T01:30:00", None), ("yesterday", None), (None, None), (5, None)):
            report = self.scan(trivy_output(vulnerability(PublishedDate=given)))
            self.assertEqual(report["findings"][0]["publishedAt"], expected, given)

    def test_unpinned_wrong_or_broken_targets_are_failed_scans(self):
        for reason, asset, output in (
                ("UNPINNED_TARGET", {**GATEWAY, "target": "registry.invalid/gateway:latest"}, trivy_output()),
                ("WRONG_DIGEST", GATEWAY, trivy_output(digest="registry.invalid/gateway@sha256:" + "b" * 64)),
                ("SCANNER_ERROR", GATEWAY, subprocess.CalledProcessError(1, "trivy")),
                ("SCANNER_ERROR", GATEWAY, FileNotFoundError("trivy")),
                ("UNKNOWN_KIND", {**GATEWAY, "kind": "guess"}, trivy_output())):
            with self.subTest(reason):
                report = self.scan(output, asset)
                self.assertEqual((report["status"], report["reason"]), ("failed", reason))

    def test_partial_or_end_of_life_coverage_is_unsupported(self):
        for output in (trivy_output(classes=("lang-pkgs",)), trivy_output(eosl=True),
                       {"SchemaVersion": 2, "Metadata": {"RepoDigests": [IMAGE]}}):
            self.assertFalse(self.scan(output)["supported"])


class Vendor(unittest.TestCase):
    ASSET = {"assetId": "switch", "classes": ["exposed-device-os"], "kind": "vendor"}

    def read(self, document):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "switch.json"
            if document is not None:
                path.write_text(document if isinstance(document, str) else json.dumps(document))
            return scan.vendor({**self.ASSET, "target": str(path)}, NOW)

    def test_missing_is_no_report_and_bad_is_failed(self):
        good = {"assetId": "switch", "assessedAt": "2026-12-22T00:00:00Z", "supported": True, "findings": []}
        self.assertIsNone(self.read(None))
        self.assertEqual(self.read(good)["status"], "ok")
        self.assertFalse(self.read({**good, "supported": False})["supported"])
        for bad in ("not json", {**good, "assetId": "other"}, {**good, "assessedAt": "2027-01-01T00:00:00Z"},
                    {k: v for k, v in good.items() if k != "findings"}):
            self.assertEqual(self.read(bad)["status"], "failed", bad)


class Run(unittest.TestCase):
    """The whole assessment: coverage, deadlines and what survives between runs."""
    INVENTORY = [GATEWAY,
                 {"assetId": "host", "classes": ["exposed-server-os"], "kind": "rootfs", "target": "/"},
                 {"assetId": "switch", "classes": ["exposed-device-os"], "kind": "vendor",
                  "target": "/nonexistent/switch.json"}]

    def run_once(self, output, previous=(), now=NOW, inventory=None, feeds=None, required=None, owner="on-call"):
        return assess.assess(inventory or [GATEWAY], feeds if feeds is not None else [(FEED, [])],
                             required or ["fixture-advisories"], list(previous), now, runner(output), owner=owner)

    def test_current_container_missing_host_and_unsupported_firmware(self):
        with tempfile.TemporaryDirectory() as folder:
            firmware = Path(folder) / "switch.json"
            firmware.write_text(json.dumps({"assetId": "switch", "assessedAt": NOW, "supported": False,
                                            "findings": []}))
            host = {"assetId": "host", "classes": ["exposed-server-os"], "kind": "vendor",
                    "target": str(Path(folder) / "absent.json")}
            switch = {**self.INVENTORY[2], "target": str(firmware)}
            report = self.run_once(trivy_output(), inventory=[GATEWAY, host, switch])
        self.assertEqual(report["gaps"], ["host:NO_REPORT", "switch:UNSUPPORTED"])
        self.assertEqual((report["complete"], report["clean"]), (False, False))
        self.assertEqual({x["assetId"]: x["covered"] for x in report["assets"]},
                         {"gateway": True, "host": False, "switch": False})
        self.assertEqual(report["nextAssessmentDueAt"], "2026-12-22T18:00:00Z")

    def test_missing_and_unhealthy_sources_are_named(self):
        report = self.run_once(trivy_output(), required=["fixture-advisories", "vendor-list"],
                               feeds=[({**FEED, "lastError": "UNREACHABLE"}, [])])
        self.assertEqual(report["gaps"], ["feed:fixture-advisories:FEED_ERROR", "feed:vendor-list:NOT_CONFIGURED"])

    def test_an_old_scanner_database_is_not_current(self):
        report = assess.assess([GATEWAY], [(FEED, [])], ["fixture-advisories"], [], NOW,
                               runner(trivy_output(), updated="2026-12-20T00:00:00Z"), owner="on-call")
        self.assertEqual(report["gaps"], ["gateway:SCANNER_DATA_STALE"])

    def test_scanner_finding_takes_the_vendor_release_from_the_feed(self):
        finding, = self.run_once(trivy_output(vulnerability()), feeds=[(FEED, [ADVISORY])])["findings"]
        self.assertEqual((finding["id"], finding["severity"], finding["dueAt"], finding["state"]),
                         ("CVE-0000-0001/gateway", "critical", "2026-12-23T00:00:00Z", "open"))

    def test_unknown_release_time_is_due_at_discovery_and_escalated(self):
        report = self.run_once(trivy_output(vulnerability()), now=NOW)
        self.assertEqual(report["findings"][0]["dueAt"], NOW)
        self.assertIn("UNKNOWN_RELEASE_TIME", [x["reason"] for x in report["alerts"]])

    # R1 as corrected (NOTES.md): the publication date may only bring a deadline forward.
    def dated(self, published, previous=(), now=NOW, **k):
        hit = vulnerability(**({"PublishedDate": published} if published else {}))
        return self.run_once(trivy_output(hit), previous, now, **k)

    def test_a_recent_publication_date_never_moves_the_due_time_past_discovery(self):
        report = self.dated("2026-12-21T00:00:00Z")
        finding, = report["findings"]
        self.assertEqual((finding["releasedAt"], finding["dueAt"], finding["releaseSource"]),
                         ("2026-12-21T00:00:00Z", NOW, "scanner-publication"))
        reasons = [x["reason"] for x in report["alerts"]]
        self.assertIn("RELEASE_FROM_PUBLICATION", reasons)
        self.assertIn("UNKNOWN_RELEASE_TIME", reasons)

    def test_an_old_publication_is_already_missed(self):
        report = self.dated("2026-01-01T00:00:00Z")
        self.assertEqual(report["findings"][0]["dueAt"], "2026-01-03T00:00:00Z")
        self.assertEqual(report["missedUpdates"], ["CVE-0000-0001/gateway"])

    def test_no_date_or_a_future_date_is_due_at_discovery_and_flagged(self):
        for published in (None, "2026-12-30T00:00:00Z"):
            finding, = self.dated(published)["findings"]
            self.assertEqual((finding["releasedAt"], finding["dueAt"], finding["releaseSource"]),
                             (None, NOW, None))
            self.assertIn("UNKNOWN_RELEASE_TIME", finding["escalate"])

    def test_the_signed_feed_release_overrides_publication_without_lengthening(self):
        first = self.dated("2026-12-20T00:00:00Z")["findings"]
        finding, = self.dated("2026-12-20T00:00:00Z", first, feeds=[(FEED, [ADVISORY])])["findings"]
        self.assertEqual((finding["releasedAt"], finding["releaseSource"], finding["dueAt"]),
                         ("2026-12-21T00:00:00Z", "feed", "2026-12-22T00:00:00Z"))
        self.assertNotIn("RELEASE_FROM_PUBLICATION", finding["escalate"])

    def test_a_later_date_never_lengthens_an_undated_finding(self):
        first = self.dated(None)["findings"]
        finding, = self.dated("2026-12-22T00:00:00Z", first, "2026-12-22T18:00:00Z")["findings"]
        self.assertEqual(finding["dueAt"], NOW)

    def test_a_dated_finding_keeps_its_date_if_the_scanner_drops_it(self):
        first = self.dated("2026-12-21T00:00:00Z")["findings"]
        finding, = self.dated(None, first)["findings"]
        self.assertEqual((finding["releasedAt"], finding["releaseSource"]),
                         ("2026-12-21T00:00:00Z", "scanner-publication"))

    def test_inventory_and_scanner_make_one_finding_with_one_deadline(self):
        gateway = {**GATEWAY, "components": [{"component": "zlib", "installed": "1.1", "running": "1.1"}]}
        first = self.run_once(trivy_output(vulnerability()), feeds=[(FEED, [ADVISORY])],
                              inventory=[{**GATEWAY, "components": [
                                  {"component": "zlib", "installed": "1.0", "running": "1.0"}]}])
        self.assertEqual(len(first["findings"]), 1)
        still = self.run_once(trivy_output(vulnerability()), first["findings"], inventory=[gateway],
                              feeds=[(FEED, [ADVISORY])])
        self.assertEqual(still["findings"][0]["state"], "open")

    def test_only_a_successful_covering_scan_closes_a_finding(self):
        first = self.run_once(trivy_output(vulnerability(), classes=("os-pkgs",)))["findings"]
        later = "2026-12-22T18:00:00Z"
        for output in (subprocess.CalledProcessError(1, "trivy"), trivy_output(classes=("lang-pkgs",)),
                       trivy_output(eosl=True)):
            self.assertEqual(self.run_once(output, first, later)["findings"][0]["state"], "open")
        gone = self.run_once(trivy_output(), first, later, inventory=[self.INVENTORY[1]])
        self.assertEqual(gone["findings"][0]["state"], "open")
        fixed = self.run_once(trivy_output(), first, later)["findings"][0]
        self.assertEqual((fixed["state"], fixed["verifiedAt"]), ("closed", later))
        again, = self.run_once(trivy_output(vulnerability()), [fixed], "2026-12-23T00:00:00Z",
                               feeds=[({**FEED, "lastSuccessAt": "2026-12-22T23:00:00Z"}, [])])["findings"]
        self.assertEqual((again["state"], again["dueAt"], again["verifiedAt"]), ("open", first[0]["dueAt"], None))

    def test_missed_updates_and_missing_owner_are_reported(self):
        report = self.run_once(trivy_output(vulnerability()), feeds=[(FEED, [ADVISORY])],
                               now="2026-12-23T01:00:00Z", owner=None)
        self.assertEqual(report["missedUpdates"], ["CVE-0000-0001/gateway"])
        self.assertIn("escalation:NO_OWNER", report["gaps"])
        self.assertEqual({x["owner"] for x in report["alerts"]}, {"UNASSIGNED"})

    def test_an_outside_monitor_flags_a_stopped_timer(self):
        report = self.run_once(trivy_output())
        expected = ["gateway", "host"]
        self.assertEqual(assess.overdue(report, expected, "2026-12-22T18:00:00Z"), ["host"])
        self.assertEqual(assess.overdue(report, expected, "2026-12-22T18:00:01Z"), ["gateway", "host"])
        self.assertEqual(assess.overdue(None, expected, NOW), ["gateway", "host"])


class CommandLine(unittest.TestCase):
    def test_writes_coverage_keeps_findings_and_refuses_damaged_history(self):
        with tempfile.TemporaryDirectory() as folder:
            folder = Path(folder)
            state = folder / "state"
            state.mkdir()
            vendor = folder / "switch.json"
            vendor.write_text(json.dumps({"assetId": "switch", "assessedAt": "2026-01-01T00:00:00Z",
                                          "supported": True, "findings": []}))
            config = folder / "assessment.json"
            config.write_text(json.dumps({"owner": None, "requiredSources": ["absent-source"], "assets": [
                {"assetId": "switch", "classes": ["exposed-device-os"], "kind": "vendor", "target": str(vendor)}]}))
            run = lambda: subprocess.run([sys.executable, "-I", assess.__file__, "run", str(config), str(state)],
                                         capture_output=True, text=True)
            done = run()
            self.assertEqual(done.returncode, 0, done.stderr)
            written = json.loads((state / "scan-coverage.json").read_text())
            self.assertIn("feed:absent-source:NOT_CONFIGURED", written["gaps"])
            monitor = subprocess.run([sys.executable, "-I", assess.__file__, "overdue", str(config),
                                      str(state / "scan-coverage.json")], capture_output=True, text=True)
            self.assertEqual(monitor.returncode, 0, monitor.stderr)
            (state / "findings.json").write_text("damaged")
            self.assertEqual(run().returncode, 2)


if __name__ == "__main__":
    unittest.main()
