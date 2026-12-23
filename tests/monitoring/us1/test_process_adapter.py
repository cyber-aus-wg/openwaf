"""US1: host process and execution-policy records become allow-listed events (FR-004-01, FR-004-02; LOG-11).

The fixture is synthetic audit output in auditd's raw format. No auditd is installed on the
development host, so the host producer (T024) is not evidenced here.
"""
import hashlib
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "tools"), str(ROOT / "deploy/monitoring/adapter")]
import contracts  # noqa: E402
import process_events  # noqa: E402

FIXTURE = HERE / "fixtures/valid/audit.log"
CANARIES = ("SECRETCANARY-argv-1", "SECRETCANARY-argv-2")


def valid(events):
    records = [{k: v for k, v in e.items() if k not in ("schemaVersion", "receivedAt")} for e in events]
    return contracts.check("event", {"schemaVersion": "1.0.0", "events": records}, {})


class Converter(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.audit = Path(folder.name, "audit.log")
        self.audit.write_text(FIXTURE.read_text())
        self.out = Path(folder.name, "out")
        self.out.mkdir()
        self.rules = Path(folder.name, "openwaf.rules")
        self.rules.write_text("-w /usr/bin/id -p x -k openwaf-execution\n")

    def run_once(self):
        adapter = process_events.Adapter(self.audit, self.out, self.rules)
        self.assertTrue(adapter.step())
        return adapter

    def events(self):
        path = self.out / "process.log"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    def test_each_complete_record_becomes_one_event_with_its_outcome(self):
        self.run_once()
        events = self.events()
        self.assertEqual([(e["eventId"], e["kind"], e["result"], e["actor"], e["target"]) for e in events], [
            ("audit-1766448000-401", "execution", "allowed", "user-1000", "id"),
            ("audit-1766448001-402", "execution", "denied", "user-1000", "payload"),
            ("audit-1766448002-403", "process", "succeeded", "uid-0", "curl"),
        ])
        for event in events:
            self.assertEqual((event["source"], event["action"]), ("host", "exec"))
            self.assertEqual(event["correlationId"], event["eventId"])
        self.assertEqual(events[1]["reason"], "execution-policy")
        revision = "audit-" + hashlib.sha256(self.rules.read_bytes()).hexdigest()[:16]
        self.assertEqual({e["activeRevision"] for e in events}, {revision})
        self.assertEqual(valid(events), [])

    def test_without_its_rules_file_nothing_is_emitted(self):
        self.rules.unlink()
        adapter = process_events.Adapter(self.audit, self.out, self.rules)
        self.assertFalse(adapter.step())
        self.assertEqual(self.events(), [])

    def test_no_argument_value_leaves_the_converter(self):
        self.run_once()
        exported = (self.out / "process.log").read_text()
        for canary in CANARIES:
            self.assertNotIn(canary, exported)
        self.assertNotIn("--password", exported)
        self.assertNotIn("Authorization", exported)

    def test_a_record_without_its_system_call_is_skipped_and_counted(self):
        self.run_once()  # the last record may still be being written, so it waits
        self.assertNotIn("audit-1766448003-404", [e["eventId"] for e in self.events()])
        with self.audit.open("a") as handle:
            handle.write('type=SYSCALL msg=audit(1766448010.000:500): arch=c000003e syscall=59 success=yes '
                         'exit=0 auid=1000 uid=1000 exe="/usr/bin/true" comm="true" key="process-exec"\n')
        adapter = self.run_once()
        self.assertNotIn("audit-1766448003-404", [e["eventId"] for e in self.events()])
        self.assertEqual(adapter.skipped, 1)

    def test_each_record_is_emitted_once_and_new_records_follow(self):
        self.run_once()
        self.run_once()
        self.assertEqual(len(self.events()), 3)
        with self.audit.open("a") as handle:
            handle.write(
                'type=SYSCALL msg=audit(1766448010.000:500): arch=c000003e syscall=59 success=yes exit=0 '
                'auid=1000 uid=1000 exe="/usr/bin/true" comm="true" key="process-exec"\n'
                'type=EXECVE msg=audit(1766448010.000:500): argc=1 a0="true"\n'
                'type=SYSCALL msg=audit(1766448011.000:501): arch=c000003e syscall=59 success=yes exit=0 '
                'auid=1000 uid=1000 exe="/usr/bin/true" comm="true" key="process-exec"\n')
        self.run_once()
        ids = [e["eventId"] for e in self.events()]
        self.assertEqual(ids[3:], ["audit-1766448010-500"])  # 501 is still being written: not yet emitted
        self.assertEqual(len(ids), len(set(ids)))

    def test_a_truncated_file_is_read_from_the_start(self):
        self.run_once()
        self.audit.write_text(
            'type=SYSCALL msg=audit(1766448020.000:600): arch=c000003e syscall=59 success=yes exit=0 '
            'auid=1000 uid=1000 exe="/usr/bin/true" comm="true" key="process-exec"\n'
            'type=EXECVE msg=audit(1766448020.000:600): argc=1 a0="true"\n'
            'type=SYSCALL msg=audit(1766448021.000:601): arch=c000003e syscall=59 success=yes exit=0 '
            'auid=1000 uid=1000 exe="/usr/bin/true" comm="true" key="process-exec"\n')
        self.run_once()
        self.assertEqual([e["eventId"] for e in self.events()][-1], "audit-1766448020-600")
        self.assertEqual(len(self.events()), 4)


if __name__ == "__main__":
    unittest.main()
