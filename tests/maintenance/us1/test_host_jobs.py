"""US1 host units (T007, T028): schedule, persistence, lock and retry wrapper, event trigger.

Static checks and systemd-analyze on a copy pointed at this checkout. No unit is
installed or started.
"""
import configparser
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
UNITS = ROOT / "ops/systemd"


def unit(name):
    parser = configparser.ConfigParser(interpolation=None, strict=False)
    parser.optionxform = str
    parser.read_string((UNITS / name).read_text())
    return parser


class HostJobs(unittest.TestCase):
    def test_timers_keep_the_required_schedule_and_catch_up(self):
        for name, calendar in (("advisories.timer", "00/6:00:00"), ("assessment.timer", "00/12:00:00")):
            timer = unit(name)["Timer"]
            self.assertEqual((timer["OnCalendar"], timer["Persistent"]), (f"*-*-* {calendar}", "true"))

    def test_services_run_through_the_locked_retried_job(self):
        for name, hours in (("advisories.service", "6"), ("assessment.service", "12")):
            start = unit(name)["Service"]["ExecStart"]
            self.assertIn("/usr/bin/python3 -I /opt/openwaf/tools/maintenance/assessment/job.py ", start)
            self.assertIn(f"--interval-hours {hours} --retries 2 -- ", start)

    def test_assessment_also_runs_on_change(self):
        path = (UNITS / "assessment.path").read_text()
        for watched in ("assessment.json", "feeds", "release.json"):
            self.assertIn(watched, path)

    def test_fragment_for_001_lists_every_unit(self):
        fragment = json.loads((ROOT / "deploy/maintenance/host-jobs.json").read_text())
        self.assertEqual(sorted(fragment["units"]), sorted(p.name for p in UNITS.iterdir()))

    def test_the_listed_code_runs_the_jobs_from_an_installed_copy(self):
        fragment = json.loads((ROOT / "deploy/maintenance/host-jobs.json").read_text())
        with tempfile.TemporaryDirectory() as folder:
            installed = Path(folder) / "openwaf"
            for name in fragment["codePaths"]:
                source, target = ROOT / name, installed / name
                target.parent.mkdir(parents=True, exist_ok=True)
                if source.is_dir():
                    shutil.copytree(source, target, ignore=shutil.ignore_patterns("__pycache__"))
                else:
                    shutil.copyfile(source, target)
            config = Path(folder) / "assessment.json"
            config.write_text(json.dumps({"owner": None, "requiredSources": ["none"], "assets": []}))
            done = subprocess.run(
                [sys.executable, "-I", str(installed / "tools/maintenance/assessment/assess.py"), "run",
                 str(config), str(Path(folder) / "state")], capture_output=True, text=True)
            self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("python3-jsonschema", fragment["hostTools"])

    def test_systemd_accepts_the_units(self):
        with tempfile.TemporaryDirectory() as folder:
            names = []
            for source in UNITS.iterdir():
                copy = Path(folder) / source.name
                copy.write_text(source.read_text().replace("/opt/openwaf", str(ROOT)))
                names.append(str(copy))
            self.assertTrue(shutil.which("systemd-analyze"), "systemd-analyze is required")
            done = subprocess.run(["systemd-analyze", "verify", "--man=no", *names], capture_output=True, text=True)
            complaints = [line for line in done.stderr.splitlines() if folder in line]
            self.assertEqual((done.returncode, complaints), (0, []), done.stderr)


if __name__ == "__main__":
    unittest.main()
