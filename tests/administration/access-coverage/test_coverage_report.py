"""TEST-IAM-10 (T021): the coverage report is saved, not just checked.

One entry per applicable user class and service combination, including
ordinary users on the private path. Open paths (host console, provider
logins, ...) are reported uncovered with their owner, never as covered.
"""
import copy
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "deploy/identity"))
import coverage  # noqa: E402

REGISTER = yaml.safe_load((ROOT / "deploy/identity/access-paths.yaml").read_text())
PROXY = (ROOT / "deploy/management/nginx.conf.template").read_text()
TOOL = ROOT / "deploy/identity/coverage.py"


class CoverageReport(unittest.TestCase):
    def test_one_entry_per_user_class_and_service(self):
        report = coverage.build(REGISTER, PROXY)
        combinations = {(e["userClass"], e["kind"]) for e in report["entries"]}
        self.assertEqual(combinations, {
            ("administrator", "ui"), ("administrator", "api"),
            ("anyone on the private path", "api"), ("the proxy itself", "api")})
        self.assertTrue(all(e["covered"] for e in report["entries"]), report["entries"])
        self.assertEqual(report["findings"], [])

    def test_open_paths_are_reported_uncovered_with_an_owner(self):
        report = coverage.build(REGISTER, PROXY)
        self.assertEqual({(o["id"], o["covered"]) for o in report["open"]},
                         {(o["id"], False) for o in REGISTER["open"]})
        self.assertTrue(all(o["owner"] for o in report["open"]))

    def test_a_login_without_a_policy_is_uncovered_in_the_report(self):
        register = copy.deepcopy(REGISTER)
        register["paths"].append({"id": "local-login", "kind": "console", "userClass": "administrator",
                                  "routes": [], "dataSensitivity": "sensitive", "provider": "local"})
        report = coverage.build(register, PROXY)
        entry = next(e for e in report["entries"] if e["id"] == "local-login")
        self.assertFalse(entry["covered"])
        self.assertIn("NO_POLICY local-login", report["findings"])

    def test_the_cli_writes_the_saved_report(self):
        with tempfile.TemporaryDirectory() as folder:
            out = Path(folder) / "authentication-coverage.json"
            done = subprocess.run([sys.executable, str(TOOL), "--register",
                                   str(ROOT / "deploy/identity/access-paths.yaml"),
                                   "--proxy", str(ROOT / "deploy/management/nginx.conf.template"),
                                   "--output", str(out)], capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
            saved = json.loads(out.read_text())
            self.assertEqual(saved["entries"], coverage.build(REGISTER, PROXY)["entries"])


if __name__ == "__main__":
    unittest.main()
