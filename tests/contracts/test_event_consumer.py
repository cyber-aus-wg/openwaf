"""Consumer check for the event contract: what the 004 producers really emit is accepted.

The 005 job adapter and the 003 access adapter write the `unrecorded` revision. The
shared event schema accepts it only for those two sources, so both real producers must
still pass it, and a record with the same value from another source must not.
"""
import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "deploy/monitoring/adapter"))
import contracts  # noqa: E402
import access_grants  # noqa: E402
import maintenance_jobs  # noqa: E402


def wrap(lines):
    """Build the shared document from JSON lines.

    The producers write a `schemaVersion` on every line. The shared event item does not
    declare one (the version sits on the document), so the line's version is checked here
    and then removed. Whether the item should declare it is an open owner decision, recorded
    in the 004 handoff; until then this check does not pass the line through unchanged.
    """
    events = []
    for line in lines:
        record = json.loads(line)
        if record.pop("schemaVersion", None) != "1.0.0":
            raise AssertionError("producer line without the current version")
        events.append(record)
    return {"schemaVersion": "1.0.0", "events": events}


class MaintenanceProducer(unittest.TestCase):
    def test_job_adapter_output_is_accepted(self):
        with tempfile.TemporaryDirectory() as state, tempfile.TemporaryDirectory() as out:
            state, out = Path(state), Path(out)
            (state / "feeds").mkdir()
            (state / "rules.job.json").write_text(json.dumps(
                {"lastAttemptAt": "2026-12-22T00:00:00Z", "result": "ok"}))
            (state / "feeds/rules-feed.json").write_text(json.dumps(
                {"source": "rules-feed", "lastAttemptAt": "2026-12-22T00:00:00Z", "lastError": "timeout"}))
            self.assertEqual(maintenance_jobs.step(state, out), 2)
            lines = (out / maintenance_jobs.LOG).read_text().splitlines()
            self.assertEqual(len(lines), 2)
            self.assertEqual(contracts.check("event", wrap(lines), {}), [])

    def test_the_same_value_from_another_source_is_refused(self):
        shared = ROOT / "tests/fixtures/event/v1/valid/maintenance-unrecorded.json"
        document = json.loads(shared.read_text())
        self.assertEqual(contracts.check("event", document, {}), [])
        changed = copy.deepcopy(document)
        changed["events"][0]["source"] = "gateway"
        self.assertEqual(contracts.check("event", changed, {}), ["SCHEMA"])


class AccessProducer(unittest.TestCase):
    def test_access_adapter_output_is_accepted(self):
        with tempfile.TemporaryDirectory() as src, tempfile.TemporaryDirectory() as out:
            src, out = Path(src), Path(out)
            grants, revocations, users = src / "grants.json", src / "revoked.json", src / "users.yml"
            grants.write_text(json.dumps({"grants": [{
                "grant": "grant-admin", "actor": "admin-a", "approver": "owner-a",
                "approvedAt": "2026-12-01T00:00:00Z", "lastUsedAt": "2026-12-20T00:00:00Z",
                "revokedAt": None}]}))
            revocations.write_text("[]")
            users.write_text("users:\n  admin-a:\n    groups: [openwaf-admins]\n")
            self.assertTrue(access_grants.step(grants, revocations, users, out))
            lines = (out / access_grants.LOG).read_text().splitlines()
            self.assertGreaterEqual(len(lines), 2)
            self.assertEqual(contracts.check("event", wrap(lines), {}), [])


if __name__ == "__main__":
    unittest.main()
