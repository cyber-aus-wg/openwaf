"""US3: per-asset application hardening evidence.

FR-003-09; ENDPOINT-01 on synthetic records. Importing a record shows nothing
about a real endpoint; the site obligation stays with its owner.
"""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
TOOL = ROOT / "portal/endpoint.py"
BEFORE, AFTER = "sha256:" + "a" * 64, "sha256:" + "b" * 64


def installed(evidence="policy-export-1", digest=BEFORE):
    return {"state": "installed", "evidence": evidence, "softwareDigest": digest}


def absent(digest=BEFORE):
    return {"state": "absent", "evidence": "package-list-1", "softwareDigest": digest}


def asset(name, software=BEFORE, **capabilities):
    return {"assetId": name, "softwareDigest": software, "capabilities": capabilities}


class Endpoint(unittest.TestCase):
    def check(self, *assets):
        with tempfile.TemporaryDirectory() as folder:
            record = Path(folder) / "assets.json"
            record.write_text(json.dumps({"assets": list(assets)}))
            done = subprocess.run([sys.executable, str(TOOL), str(record)], capture_output=True, text=True, timeout=60)
        return done.returncode, json.loads(done.stdout) if done.stdout else done.stderr

    def test_the_three_fixture_assets(self):
        code, report = self.check(
            asset("workstation-a", browser=installed(), office=installed(), pdf=installed()),
            asset("appliance", browser=absent(), office=absent(), pdf=absent()),
            asset("workstation-b", office=installed(), pdf=installed(), browser=installed(evidence=None)))
        self.assertEqual(code, 1)
        self.assertEqual(report["gaps"], [{"assetId": "workstation-b", "capability": "browser",
                                           "reason": "MISSING_POLICY_EVIDENCE"}])

    def test_adding_an_application_invalidates_the_absence_claim(self):
        claim = dict(browser=absent(), office=absent(), pdf=absent())
        self.assertEqual(self.check(asset("appliance", **claim))[0], 0)
        code, report = self.check(asset("appliance", software=AFTER, **claim))
        self.assertEqual(code, 1)
        self.assertEqual({g["reason"] for g in report["gaps"]}, {"STALE_EVIDENCE"})
        self.assertEqual(len(report["gaps"]), 3)

    def test_unknown_unstated_or_unsupported_never_passes(self):
        others = dict(office=installed(), pdf=installed())
        for name, browser in (("unknown", {"state": "unknown"}), ("unstated", None),
                              ("no evidence of absence", {**absent(), "evidence": ""}),
                              ("unrecognised", {**installed(), "state": "waived"})):
            with self.subTest(name):
                capabilities = others if browser is None else {**others, "browser": browser}
                code, report = self.check(asset("a", **capabilities))
                self.assertEqual(code, 1)
                self.assertEqual([g["capability"] for g in report["gaps"]], ["browser"])

    def test_no_assets_or_an_unreadable_record_is_an_error(self):
        self.assertEqual(self.check()[0], 2)
        self.assertEqual(self.check({"assetId": "a"})[0], 2)


if __name__ == "__main__":
    unittest.main()
