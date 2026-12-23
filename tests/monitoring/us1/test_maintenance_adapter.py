"""US1: maintenance job and feed state becomes release events (FR-004-01, FR-004-02, FR-004-06).

The job state comes from the real 005 job writer (tools/maintenance/assessment/job.py). The feed
state has the shape feed.py writes; its location carries a synthetic canary in a credential position.
"""
import io
import contextlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "tools/maintenance/assessment"),
                str(ROOT / "deploy/monitoring/adapter")]
import contracts  # noqa: E402
import job  # noqa: E402
import maintenance_jobs as maintenance  # noqa: E402

CANARY = "SECRETCANARY"


def boom():
    raise OSError("synthetic download refusal")


class Maintenance(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.state = Path(folder.name, "state")
        self.state.mkdir()
        (self.state / "feeds").mkdir()
        self.out = Path(folder.name, "out")
        self.out.mkdir()

    def run_job(self, now, work):
        job.run(str(self.state / "assessment.job.json"), work, now, 12, 0)

    def write_feed(self, attempt, error):
        feed = {"source": "scanner-db", "lastAttemptAt": attempt, "lastSuccessAt": None,
                "lastError": error, "publishedAt": None,
                "location": f"https://ci-user:{CANARY}@feeds.example.test/db.tar.gz"}
        (self.state / "feeds/scanner-db.json").write_text(json.dumps(feed))

    def step(self):
        stderr = io.StringIO()
        with contextlib.redirect_stderr(stderr):
            maintenance.step(self.state, self.out)
        return stderr.getvalue()

    def events(self):
        path = self.out / "maintenance.log"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    def test_each_run_and_feed_attempt_becomes_one_release_event(self):
        self.run_job("2026-12-23T00:00:00Z", boom)
        self.write_feed("2026-12-23T00:00:00Z", "DOWNLOAD_FAILED")
        self.assertEqual(self.step(), "")
        self.assertEqual([(e["target"], e["action"], e["result"], e["reason"]) for e in self.events()], [
            ("assessment", "assessment-run", "failed", "oserror"),
            ("scanner-db", "feed-refresh", "failed", "download_failed")])
        self.run_job("2026-12-23T12:00:00Z", lambda: None)
        self.assertEqual(self.step(), "")
        last = self.events()[-1]
        self.assertEqual((last["target"], last["result"], last["reason"], last["time"]),
                         ("assessment", "succeeded", "completed", "2026-12-23T12:00:00Z"))

    def test_events_are_valid_unique_and_free_of_the_feed_location_secret(self):
        self.run_job("2026-12-23T00:00:00Z", boom)
        self.write_feed("2026-12-23T00:00:00Z", "DOWNLOAD_FAILED")
        self.step()
        events = self.events()
        records = [{k: v for k, v in e.items() if k not in ("schemaVersion", "receivedAt")} for e in events]
        self.assertEqual(contracts.check("event", {"schemaVersion": "1.0.0", "events": records}, {}), [])
        self.assertEqual(len({e["eventId"] for e in events}), len(events))
        for event in events:
            self.assertEqual((event["source"], event["kind"], event["actor"]),
                             ("maintenance", "release", "maintenance-job"))
        self.assertNotIn(CANARY, json.dumps(events))

    def test_a_repeated_pass_with_no_new_attempt_emits_nothing(self):
        self.run_job("2026-12-23T00:00:00Z", boom)
        self.step()
        self.step()
        self.assertEqual(len(self.events()), 1)

    def test_an_unreadable_state_file_is_reported_and_skipped(self):
        self.run_job("2026-12-23T00:00:00Z", boom)
        (self.state / "feeds/broken.json").write_text("{not json")
        message = self.step()
        self.assertIn("unusable", message)
        self.assertEqual(len(self.events()), 1)


if __name__ == "__main__":
    unittest.main()
