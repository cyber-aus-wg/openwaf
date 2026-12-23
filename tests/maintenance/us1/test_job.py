"""US1 scheduled job: skipped runs, lock, retry limit and last success (TEST-VUL-10)."""
import fcntl
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/assessment"))
import job  # noqa: E402


class Job(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.state = Path(tmp.name) / "job.json"
        self.calls = 0

    def run_job(self, now, failures=0):
        def work():
            self.calls += 1
            if self.calls <= failures:
                raise OSError("synthetic")
        return job.run(self.state, work, now, interval_hours=6, retries=2)

    def test_success_records_time(self):
        self.assertEqual(self.run_job("2026-12-22T00:00:00Z")["lastSuccessAt"], "2026-12-22T00:00:00Z")

    def test_retries_are_bounded_and_failure_keeps_last_success(self):
        self.run_job("2026-12-22T00:00:00Z")
        self.calls = 0
        result = self.run_job("2026-12-22T06:00:00Z", failures=99)
        self.assertEqual((self.calls, result["result"], result["lastSuccessAt"]),
                         (3, "failed", "2026-12-22T00:00:00Z"))
        self.calls = 0
        self.assertEqual(self.run_job("2026-12-22T12:00:00Z", failures=2)["result"], "ok")

    def test_skipped_runs_are_recorded(self):
        self.run_job("2026-12-22T00:00:00Z")
        self.assertEqual(self.run_job("2026-12-23T01:00:00Z")["skippedRuns"], 3)

    def test_a_held_lock_does_not_run_the_work(self):
        with open(f"{self.state}.lock", "w") as handle:
            fcntl.flock(handle, fcntl.LOCK_EX)
            self.assertEqual(self.run_job("2026-12-22T00:00:00Z")["result"], "locked")
        self.assertEqual(self.calls, 0)
        self.assertEqual(Path(f"{self.state}.locked").read_text(), "2026-12-22T00:00:00Z\n")

    def test_command_line_as_the_timer_runs_it(self):
        done = subprocess.run([sys.executable, "-I", job.__file__, str(self.state), "--interval-hours", "6",
                               "--retries", "0", "--", sys.executable, "-I", "-c", "pass"],
                              capture_output=True, text=True)
        self.assertEqual((done.returncode, json.loads(done.stdout)["result"]), (0, "ok"), done.stderr)


if __name__ == "__main__":
    unittest.main()
