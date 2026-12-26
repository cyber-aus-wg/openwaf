"""US3: execution fixtures through the runtime to the 004 collector (FR-001-07, T014).

An audit record with the execution policy key becomes an event through
004's process_events converter; the host stamps its location on the event
and the observations builder judges allowed and denied runs per location
with manifest.review(). Locations with no audit channel are recorded as
unsupported coverage, separately from unverified ones.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
for folder in ("deploy/appliance/execution", "deploy/monitoring/adapter", "tools/inventory"):
    sys.path.insert(0, str(ROOT / folder))

import manifest  # noqa: E402
import observations  # noqa: E402
from process_events import Adapter  # noqa: E402

NOW = "2026-12-25T00:00:00Z"


def audit_line(moment, serial, *, success, key="openwaf-execution", exe="/usr/bin/approved-tool"):
    return (f'type=SYSCALL msg=audit({moment}.123:{serial}): arch=c000003e syscall=59 success={success} '
            f'exe="{exe}" auid=1000 key="{key}"')


class ExecutionCollector(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)
        (self.dir / "rules").write_text("-a always,exit -F arch=b64 -S execve -k openwaf-execution\n")

    def events_for(self, blocks):
        audit = self.dir / "audit.log"
        audit.write_text("".join(block + "\n" for block in blocks))
        out = self.dir / "events"
        out.mkdir()
        self.assertTrue(Adapter(audit, out, self.dir / "rules").step())
        return [json.loads(line) for line in (out / "process.log").read_text().splitlines()]

    def test_allowed_and_denied_events_judge_a_location_verified(self):
        events = self.events_for([
            audit_line(1767139200, 101, success="yes"),
            audit_line(1767139201, 102, success="no"),
            audit_line(1767139202, 103, success="yes"),  # final block boundary marker
        ])
        observed, unsupported = observations.from_events(
            [(event, "debian-host") for event in events if event["kind"] == "execution"],
            unsupported=["windows-workstation"], now=NOW)
        self.assertEqual(unsupported, ["windows-workstation"])
        self.assertEqual(manifest.review(["debian-host"], observed, NOW), {"debian-host": "verified"})
        allowed = next(o for o in observed if o["location"] == "debian-host")
        self.assertEqual((allowed["allowedRan"], allowed["deniedRefused"], allowed["collectorReceived"]),
                         (True, True, True))

    def test_allowed_without_denied_is_failed_not_verified(self):
        events = self.events_for([
            audit_line(1767139200, 101, success="yes"),
            audit_line(1767139201, 102, success="yes"),
        ])
        observed, _ = observations.from_events(
            [(event, "debian-host") for event in events], unsupported=[], now=NOW)
        self.assertEqual(manifest.review(["debian-host"], observed, NOW), {"debian-host": "failed"})

    def test_no_events_leaves_the_location_unverified(self):
        observed, unsupported = observations.from_events([], unsupported=["windows-workstation"], now=NOW)
        self.assertEqual(observed, [])
        self.assertEqual(manifest.review(["windows-workstation"], observed, NOW),
                         {"windows-workstation": "unverified"})


if __name__ == "__main__":
    unittest.main()
