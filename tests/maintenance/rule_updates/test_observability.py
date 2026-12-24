"""T040 (RULE-15, FR-008-15): rule-update failures are visible locally, queued and delivered.

A refresh run fails validation (a release whose bytes do not match its signature) while the synthetic
004 collector is stopped. A record in flight at that moment can be lost by the forwarder, so delivery
is judged after 004 reconciliation and replay. The operator view, the retained records and the collector's receipts are
inspected, then the collector returns. The 004 logging service and collector are the real 004 rig
(tests/monitoring, imported read only); no real destination is contacted. The step that hands the
event file to the forwarder is done by the test: installing that mount belongs to 001 and 004.
Needs Docker and OpenSSL; absence is an error.
"""
import importlib.util
import json
import sys
import time
import unittest
from datetime import timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "tools/maintenance/rule_updates"), str(ROOT / "tests/maintenance/rule_updates"),
                str(ROOT / "tools"), str(ROOT / "deploy/monitoring")]
import contracts  # noqa: E402
import reconcile  # noqa: E402
import test_refresh  # noqa: E402

# Loaded by path: the 002 harness in this suite imports a different module also named "rig".
_spec = importlib.util.spec_from_file_location("rig_004", ROOT / "tests/monitoring/rig.py")
rig = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(rig)

PRIVATE = ("canary-private-keyring", "github.com", "BEGIN PGP", "exclusion")


class Delivery(test_refresh.Gates):
    """Reuses the T010 gate fixtures; only the cases below run."""

    def events(self):
        path = self.state / "events.log"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    def failing_source(self):
        source = self.provisioned(archive=self.archive + b"x")
        keyring = self.work / "canary-private-keyring.gpg"
        keyring.write_bytes(Path(self.config["trust"]["keyring"]).read_bytes())
        self.config["trust"]["keyring"] = str(keyring)
        return source

    def test_events_are_schema_valid_recorded_once_and_carry_no_private_value(self):
        source = self.failing_source()
        self.run_refresh(source)
        self.now = test_refresh.START + timedelta(hours=1)    # nothing new happens: no new record
        self.run_refresh(source)
        events = self.events()
        self.assertEqual([(e["action"], e["result"], e["reason"]) for e in events],
                         [("rule-refresh", "succeeded", "completed"),
                          ("rule-candidate", "failed", "signature_invalid")])
        records = [{k: v for k, v in e.items() if k != "schemaVersion"} for e in events]   # per-line form
        self.assertEqual(contracts.check("event", {"schemaVersion": "1.0.0", "events": records}, {}), [])
        self.assertEqual((self.state / "events.log").stat().st_mode & 0o777, 0o600)
        for value in PRIVATE + (self.fpr,):
            self.assertNotIn(value, (self.state / "events.log").read_text())

    def test_collector_loss_keeps_the_failure_visible_queued_and_delivers_it_on_return(self):
        collector = rig.Rig("openwaf-008-t040")
        self.addCleanup(collector.stop)
        collector.start("logging", "collector")
        source = self.provisioned()
        self.run_refresh(source)                                 # positive control: a good release
        collector.emit((self.state / "events.log").read_text(), "rule-updates.log")
        sent = len(self.events())
        rig.wait_for(lambda: len(collector.received()) == sent, seconds=60, what="control delivery")

        collector.compose("stop", "collector")
        self.now = test_refresh.START + timedelta(hours=6)
        source = self.failing_source()
        source.releases[0]["assets"][0]["updated_at"] = "2026-12-24T01:00:00Z"   # reissued bytes
        self.assertEqual(self.run_refresh(source), 1)

        self.assertEqual(self.status()["candidate"]["state"], "Rejected")     # visible local failure
        new = self.events()[sent:]
        self.assertIn(("rule-candidate", "failed"), [(e["action"], e["result"]) for e in new])
        collector.emit("".join(json.dumps(e) + "\n" for e in new), "rule-updates.log")
        wanted = {e["eventId"] for e in new}
        rig.wait_for(lambda: wanted <= {json.loads(line)["eventId"] for line in
                                        collector.record_file("accepted.jsonl").splitlines()},
                     what="protected local record")
        time.sleep(5)
        self.assertEqual(len(collector.received()), sent)        # nothing delivered while it is away

        collector.compose("start", "collector")
        time.sleep(20)
        ledger = [json.loads(line) for line in collector.record_file("accepted.jsonl").splitlines()]
        self.assertEqual({e["eventId"] for e in ledger}, {e["eventId"] for e in self.events()})
        # 004 delivery is complete only after reconciliation: a record in flight when the peer went away
        # can be missing from the collector and must then be named by the ledger and replayed.
        gap = reconcile.reconcile(ledger, collector.received())["unexplained"]
        self.assertLessEqual(set(gap), wanted)
        print(f"\n  collector outage: in flight and lost before replay={len(gap)}")
        if gap:
            collector.emit(reconcile.replay(ledger, gap), "replay.log")
        rig.wait_for(lambda: wanted <= set(collector.received_ids()), seconds=60, what="delivery")
        final = reconcile.reconcile(self.events(), collector.received())
        self.assertEqual((final["unexplained"], final["unknown"]), ([], []))
        delivered = json.dumps(collector.received())
        for value in PRIVATE + (self.fpr,):
            self.assertNotIn(value, delivered)


def load_tests(loader, tests, pattern):
    """Only this file's cases, not the inherited T010 ones."""
    names = [n for n in vars(Delivery) if n.startswith("test_")]
    return unittest.TestSuite(Delivery(n) for n in names)


if __name__ == "__main__":
    unittest.main()
