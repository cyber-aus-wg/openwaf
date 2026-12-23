"""H-08: coverage, freshness, fixable and carried-findings gates for the scan of the exact candidate.

Synthetic scan sets only. Each test changes one input of a complete positive fixture.
"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/release"))
import scan_gate  # noqa: E402

NOW = "2026-12-23T12:00:00Z"
DIGEST = "sha256:" + "f" * 64
REF = "ghcr.io/example/app@" + DIGEST


def positive():
    return {
        "implementer": "agent-a",
        "inventory": {"targets": [{"name": "gateway", "ref": REF}], "references": [REF]},
        "scan": {"database": {"updatedAt": "2026-12-23T06:00:00Z", "version": "0.77.0"},
                 "results": [{"name": "gateway", "ref": REF, "status": "ok", "supported": True,
                              "packages": 172, "findings": []}]},
        "priorRegister": [],
        "exceptions": [],
        "causes": {},
    }


def finding(id="CVE-2026-0001", component="libxml2", severity="critical", fix=False):
    return {"id": id, "component": component, "installed": "1.0", "severity": severity,
            "fixAvailable": fix, "class": "os-pkgs", "fixedVersion": "1.1" if fix else ""}


class Gate(unittest.TestCase):
    def check(self, change, code=None, promote=False):
        doc = positive()
        change(doc)
        result = scan_gate.evaluate(doc, NOW)
        self.assertEqual(result["promote"], promote, result)
        if code:
            self.assertIn(code, [r.split(":")[0] for r in result["reasons"]], result)
        return result

    def test_complete_candidate_passes(self):
        result = self.check(lambda d: None, promote=True)
        self.assertEqual(result["reasons"], [])
        self.assertEqual(result["register"], [])

    # Coverage gate
    def test_reference_missing_from_inventory_fails(self):
        self.check(lambda d: d["inventory"]["targets"].clear(), "MISSING_FROM_INVENTORY")

    def test_unresolved_variable_reference_fails(self):
        def variable(d):
            d["inventory"]["references"].append("${OPENWAF_EXPORTER_IMAGE}")
        self.check(variable, "UNRESOLVED_REFERENCE")

    def test_variable_reference_resolved_by_a_binding_is_covered(self):
        def bound(d):
            d["inventory"]["references"].append("${OPENWAF_EXPORTER_IMAGE:?release image reference}")
            d["inventory"]["bindings"] = {"OPENWAF_EXPORTER_IMAGE": REF}
        self.check(bound, promote=True)

    def test_binding_to_an_uninventoried_image_fails(self):
        def bound(d):
            d["inventory"]["references"].append("${OPENWAF_EXPORTER_IMAGE}")
            d["inventory"]["bindings"] = {"OPENWAF_EXPORTER_IMAGE": "openwaf/other@sha256:" + "e" * 64}
        self.check(bound, "MISSING_FROM_INVENTORY")

    def test_target_without_any_scan_fails(self):
        self.check(lambda d: d["scan"]["results"].clear(), "MISSING_SCAN")

    # Freshness gate
    def test_database_older_than_24_hours_is_stale(self):
        self.check(lambda d: d["scan"]["database"].update(updatedAt="2026-12-22T11:59:59Z"), "STALE_DB")

    def test_database_exactly_24_hours_old_is_fresh(self):
        self.check(lambda d: d["scan"]["database"].update(updatedAt="2026-12-22T12:00:00Z"), promote=True)

    def test_scanner_error_is_incomplete_never_clean(self):
        self.check(lambda d: d["scan"]["results"][0].update(status="failed", reason="SCANNER_ERROR",
                                                            findings=[]), "SCAN_ERROR")

    def test_empty_or_unsupported_scan_fails(self):
        self.check(lambda d: d["scan"]["results"][0].update(packages=0), "EMPTY_SCAN")
        self.check(lambda d: d["scan"]["results"][0].update(supported=False), "UNSUPPORTED_SCAN")

    def test_missing_database_date_fails(self):
        self.check(lambda d: d["scan"].update(database={}), "STALE_DB")

    # Fixable gate
    def test_any_finding_with_a_fix_fails_at_every_severity(self):
        for severity in ("critical", "high", "medium", "low", None):
            self.check(lambda d: d["scan"]["results"][0].update(findings=[finding(severity=severity, fix=True)]),
                       "FIXABLE", promote=False)

    # Carried findings and exceptions
    def test_unfixable_finding_blocks_without_an_exception(self):
        result = self.check(lambda d: d["scan"]["results"][0].update(findings=[finding()]), "UNEXCEPTED")
        self.assertEqual(result["register"][0]["key"], "gateway|libxml2|CVE-2026-0001")

    def test_accepted_exception_promotes_but_keeps_the_finding_visible(self):
        def accepted(d):
            d["scan"]["results"][0]["findings"] = [finding()]
            d["exceptions"] = [{"key": "gateway|libxml2|CVE-2026-0001", "approver": "owner-1",
                                "scope": "gateway", "expiresAt": "2027-03-31T00:00:00Z"}]
        result = self.check(accepted, promote=True)
        self.assertEqual([row["key"] for row in result["register"]], ["gateway|libxml2|CVE-2026-0001"])

    def test_agent_or_implementer_cannot_accept(self):
        def self_approved(d):
            d["scan"]["results"][0]["findings"] = [finding()]
            d["exceptions"] = [{"key": "gateway|libxml2|CVE-2026-0001", "approver": "agent-a",
                                "scope": "gateway", "expiresAt": "2027-03-31T00:00:00Z"}]
        self.check(self_approved, "SELF_APPROVED_EXCEPTION")

    def test_expired_exception_does_not_count(self):
        def expired(d):
            d["scan"]["results"][0]["findings"] = [finding()]
            d["exceptions"] = [{"key": "gateway|libxml2|CVE-2026-0001", "approver": "owner-1",
                                "scope": "gateway", "expiresAt": "2026-12-01T00:00:00Z"}]
        self.check(expired, "UNEXCEPTED")

    def test_exception_for_another_finding_does_not_count(self):
        def other(d):
            d["scan"]["results"][0]["findings"] = [finding()]
            d["exceptions"] = [{"key": "gateway|libxml2|CVE-2026-9999", "approver": "owner-1",
                                "scope": "gateway", "expiresAt": "2027-03-31T00:00:00Z"}]
        self.check(other, "UNEXCEPTED")

    def test_a_carried_finding_that_disappears_without_a_cause_fails(self):
        def dropped(d):
            d["priorRegister"] = [{"key": "gateway|libxml2|CVE-2026-0001", "firstSeen": "2026-12-22T00:00:00Z"}]
        self.check(dropped, "CARRIED_DISAPPEARED")

    def test_a_carried_finding_with_a_recorded_cause_may_leave(self):
        def dropped(d):
            d["priorRegister"] = [{"key": "gateway|libxml2|CVE-2026-0001", "firstSeen": "2026-12-22T00:00:00Z"}]
            d["causes"] = {"gateway|libxml2|CVE-2026-0001": "component removed in rebuild r2, rescanned"}
        self.check(dropped, promote=True)

    def test_first_seen_is_kept_from_the_prior_register(self):
        def carried(d):
            d["scan"]["results"][0]["findings"] = [finding()]
            d["priorRegister"] = [{"key": "gateway|libxml2|CVE-2026-0001", "firstSeen": "2026-12-01T00:00:00Z"}]
            d["exceptions"] = [{"key": "gateway|libxml2|CVE-2026-0001", "approver": "owner-1",
                                "scope": "gateway", "expiresAt": "2027-03-31T00:00:00Z"}]
        result = self.check(carried, promote=True)
        self.assertEqual(result["register"][0]["firstSeen"], "2026-12-01T00:00:00Z")

    # Counts: one raw result, both bases printed
    def test_occurrences_and_unique_pairs_come_from_the_same_result(self):
        def repeated(d):
            d["scan"]["results"][0]["findings"] = [finding(), finding(), finding(id="CVE-2026-0002", severity="high")]
        result = self.check(repeated)
        self.assertEqual(result["counts"]["occurrences"], {"critical": 2, "high": 1})
        self.assertEqual(result["counts"]["uniquePairs"], {"critical": 1, "high": 1})
        self.assertEqual(result["counts"]["database"], "2026-12-23T06:00:00Z")

    def test_the_register_has_one_row_per_finding_key(self):
        def twice(d):
            d["scan"]["results"][0]["findings"] = [finding(), finding()]
            d["exceptions"] = [{"key": "gateway|libxml2|CVE-2026-0001", "approver": "owner-1",
                                "scope": "gateway", "expiresAt": "2027-03-31T00:00:00Z"}]
        result = self.check(twice, promote=True)
        self.assertEqual(len(result["register"]), 1)
        self.assertEqual(result["counts"]["occurrences"], {"critical": 2})

    def test_an_unknown_severity_is_counted_not_dropped(self):
        result = self.check(lambda d: d["scan"]["results"][0].update(findings=[finding(severity=None)]), "UNEXCEPTED")
        self.assertEqual(result["counts"]["occurrences"], {"unknown": 1})

    def test_bad_input_is_an_error_not_a_pass(self):
        with self.assertRaises((KeyError, TypeError)):
            scan_gate.evaluate({"inventory": {}}, NOW)

    def test_command_line_exit_codes(self):
        script = str(ROOT / "tools/release/scan_gate.py")
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "input.json"

            def run():
                return subprocess.run([sys.executable, "-I", script, str(path), "--now", NOW],
                                      capture_output=True, text=True).returncode

            path.write_text(json.dumps(positive()))
            self.assertEqual(run(), 0)
            blocked = positive()
            blocked["scan"]["results"][0]["findings"] = [finding(fix=True)]
            path.write_text(json.dumps(blocked))
            self.assertEqual(run(), 1)
            path.write_text("{")
            self.assertEqual(run(), 2)


class Collect(unittest.TestCase):
    """collect_scan builds the scan part from Trivy output; the scanner is replaced by a fake here."""

    def test_fake_trivy_output_becomes_a_scan_result(self):
        import collect_scan

        version = json.dumps({"Version": "0.77.0", "VulnerabilityDB": {"UpdatedAt": "2026-12-23T06:00:00Z"}})
        report = json.dumps({"Metadata": {"OS": {"Family": "debian", "Name": "13.1"},
                                          "RepoDigests": [REF]},
                             "Results": [{"Class": "os-pkgs", "Target": "x", "Packages": [{"Name": "a"}],
                                          "Vulnerabilities": [{"VulnerabilityID": "CVE-1", "PkgName": "a",
                                                               "InstalledVersion": "1", "FixedVersion": "",
                                                               "Severity": "HIGH"},
                                                              {"VulnerabilityID": "CVE-2", "PkgName": "a",
                                                               "InstalledVersion": "1", "FixedVersion": "2",
                                                               "Severity": "UNKNOWN"}]}]})

        def execute(command):
            return version if command[1] == "--version" else report

        result = collect_scan.collect_target({"name": "gateway", "ref": REF}, execute, NOW)
        self.assertEqual(result["status"], "ok")
        self.assertEqual(result["packages"], 1)
        self.assertEqual([f["severity"] for f in result["findings"]], ["high", None])
        self.assertEqual([f["fixAvailable"] for f in result["findings"]], [False, True])

    def test_a_failing_scanner_is_recorded_as_failed(self):
        import collect_scan

        def broken(command):
            raise subprocess.CalledProcessError(1, command)

        result = collect_scan.collect_target({"name": "gateway", "ref": REF}, broken, NOW)
        self.assertEqual((result["status"], result["reason"]), ("failed", "SCANNER_ERROR"))
        self.assertEqual(result["findings"], [])


if __name__ == "__main__":
    unittest.main()
