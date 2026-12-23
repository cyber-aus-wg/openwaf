"""US4: FR-005-09 to FR-005-11. GATE-01 to GATE-06, SEC-06 gate fixtures. Both profiles."""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/maintenance/release"))
import decide  # noqa: E402

D = "sha256:" + "a" * 64
NOW = "2026-12-22T00:00:00Z"
BOUND = {"build": "build-1", "configuration": "config-1", "ruleDigest": D, "testVersion": "1", "scope": "fixture-a"}


def candidate(profile):
    record = lambda s, side: {"statement": s, "side": side, "outcome": "Passed",
                              "expiresAt": "2027-01-01T00:00:00Z", **BOUND}
    return {"profile": profile, "implementer": "agent-a", "expected": {"E8-ML2-APP-01": ["product", "site"],
                                                                      "E8-ML2-OS-01": ["product"]},
            "tasks": {"E8-ML2-APP-01": "T016", "E8-ML2-OS-01": "T016"}, "knownTasks": ["T016"], "bound": BOUND,
            "records": [record("E8-ML2-APP-01", "product"), record("E8-ML2-APP-01", "site"),
                        record("E8-ML2-OS-01", "product")],
            "exclusions": [{"asset": "gateway", "capability": "office"}],
            "assets": {"gateway": [], "workstation": ["office"]},
            "platforms": {"linux/amd64": D},
            "scans": [{"platform": "linux/amd64", "digest": D, "status": "ok", "packages": 10,
                       "unreviewed": 0, "feedAt": "2026-12-21T20:00:00Z"}],
            "findings": [], "priorFindings": [], "exceptions": [], "installed": {"linux/amd64": D}}


class Gates(unittest.TestCase):
    PROFILES = ("managed-debian", "customer-host")

    def mutate(self, change):
        results = []
        for profile in self.PROFILES:
            doc = candidate(profile)
            change(doc)
            results.append(decide.decide(doc, NOW))
        self.assertEqual(results[0], results[1])
        return results[0]

    def assert_blocked(self, change, code, promote=False):
        result = self.mutate(change)
        self.assertEqual(result["promote"], promote, result)
        self.assertIn(code, [r.split(":")[0] for r in result["reasons"]], result)
        return result

    def test_complete_candidate_passes(self):
        self.assertEqual(self.mutate(lambda d: None),
                         {"promote": True, "product": "passed", "deployment": "passed", "reasons": []})

    def test_gate_01_exact_set(self):
        def swap(d):
            d["records"][2] = copy.deepcopy(d["records"][0])
        result = self.assert_blocked(swap, "MISSING_RECORD")
        self.assertIn("DUPLICATE_RECORD:E8-ML2-APP-01/product", result["reasons"])
        self.assert_blocked(lambda d: d["records"].append({**d["records"][0], "statement": "E8-ML2-APP-99"}),
                            "UNKNOWN_STATEMENT")
        self.assert_blocked(lambda d: d["tasks"].update({"E8-ML2-OS-01": "T999"}), "BROKEN_TASK_LINK")
        self.assert_blocked(lambda d: d.update(expected={}, records=[]), "EMPTY_EXPECTATION")

    def test_gate_02_missing_site_record_keeps_product_result(self):
        result = self.assert_blocked(lambda d: d["records"].pop(1), "MISSING_RECORD", promote=True)
        self.assertEqual((result["product"], result["deployment"]), ("passed", "blocked"))

    def test_gate_03_evidence_for_something_else(self):
        for field in BOUND:
            self.assert_blocked(lambda d: d["records"][0].update({field: "other"}), "MISMATCHED_EVIDENCE")

    def test_gate_04_expired_skipped_missing(self):
        self.assert_blocked(lambda d: d["records"][0].update(expiresAt="2026-12-01T00:00:00Z"), "EXPIRED")
        for outcome in ("Skipped", "Inconclusive", "Error", "Failed", "NotApplicable"):
            self.assert_blocked(lambda d: d["records"][0].update(outcome=outcome), "NOT_PASSED")

    def test_gate_05_exclusion_ends_when_installed(self):
        self.assert_blocked(lambda d: d["assets"]["gateway"].append("office"), "INVALID_EXCLUSION")
        self.assert_blocked(lambda d: d["assets"].pop("gateway"), "INVALID_EXCLUSION")

    def test_gate_06_scan_defects(self):
        scan = lambda **k: (lambda d: d["scans"][0].update(k))
        self.assert_blocked(lambda d: d.update(scans=[]), "PLATFORM_NOT_SCANNED")
        self.assert_blocked(scan(packages=0), "EMPTY_SCAN")
        self.assert_blocked(scan(status="failed"), "SCAN_FAILED")
        self.assert_blocked(scan(feedAt="2026-12-20T00:00:00Z"), "STALE_FEED")
        self.assert_blocked(lambda d: d["platforms"].update({"linux/arm64": D}), "PLATFORM_NOT_SCANNED")
        self.assert_blocked(scan(unreviewed=1), "UNREVIEWED_PACKAGE")
        self.assert_blocked(scan(digest="sha256:" + "b" * 64), "CHANGED_DIGEST")
        self.assert_blocked(lambda d: d.update(platforms={}, scans=[]), "EMPTY_EXPECTATION")
        for finding in ({"state": "open", "fixAvailable": True}, {"state": "suppressed", "fixAvailable": True},
                        {"state": "open", "fixAvailable": False}, {"state": "accepted", "fixAvailable": False}):
            self.assert_blocked(lambda d: d["findings"].append({"id": "CVE-fixture", **finding}), "OPEN_FINDING")

    def test_installed_identity_must_match_what_was_approved(self):
        self.assert_blocked(lambda d: d["installed"].update({"linux/amd64": "sha256:" + "b" * 64}),
                            "INSTALLED_DIGEST_DIFFERS")
        self.assert_blocked(lambda d: d["installed"].update({"linux/riscv64": D}), "INSTALLED_DIGEST_DIFFERS")

    def test_a_waiver_never_promotes_automatically(self):
        def self_approved(d):
            d["findings"].append({"id": "F-1", "state": "accepted", "fixAvailable": False})
            d["exceptions"].append({"finding": "F-1", "approver": "agent-a", "expiresAt": "2027-01-01T00:00:00Z"})
        self.assert_blocked(self_approved, "SELF_APPROVED_EXCEPTION")

    def test_fixed_finding_needs_lineage(self):
        self.assert_blocked(lambda d: d["findings"].append({"id": "F-2", "state": "fixed", "fixAvailable": True}),
                            "NO_CORRECTION_LINEAGE")

    def test_command_line_gives_the_same_verdict(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "c.json"
            script = str(ROOT / "tools/maintenance/release/decide.py")
            run = lambda: subprocess.run([sys.executable, script, str(path), "--now", NOW],
                                         capture_output=True).returncode
            path.write_text(json.dumps(candidate("customer-host")))
            self.assertEqual(run(), 0)
            path.write_text("{}")
            self.assertEqual(run(), 2)


if __name__ == "__main__":
    unittest.main()
