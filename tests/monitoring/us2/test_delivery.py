"""US2: authenticated, bounded, reconcilable delivery (FR-004-03, FR-004-04; LOG-02, MON-02)."""
import json
import sys
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "deploy/monitoring")]
import reconcile  # noqa: E402
import rig  # noqa: E402

TEMPLATE = json.loads((HERE / "fixtures/valid/producer.jsonl").read_text().splitlines()[5])


def records(prefix, count):
    return [{**TEMPLATE, "eventId": f"{prefix}-{n}", "correlationId": f"{prefix}-{n}"} for n in range(count)]


def lines(items):
    return "".join(json.dumps(item) + "\n" for item in items)


class Reconciliation(unittest.TestCase):
    def test_loss_duplicate_order_and_skew_fixture(self):
        case = json.loads((HERE / "fixtures/invalid/collector-loss-skew.json").read_text())
        result = reconcile.reconcile(case["emitted"], case["received"], case["pending"], case["discarded"],
                                     case["skewSeconds"])
        self.assertEqual(result, case["expect"])
        self.assertFalse(reconcile.complete(result))


class Peers(unittest.TestCase):
    def refused(self, project, **peer):
        r = rig.Rig(project, **peer)
        self.addCleanup(r.stop)
        r.start("logging", "exporter", "collector")
        r.emit(lines(records("refused", 3)))
        rig.wait_for(lambda: r.metrics().get("openwaf_queue_messages") == 3, what="records held in the queue")
        time.sleep(10)
        self.assertEqual(r.metrics()["openwaf_queue_messages"], 3)
        self.assertEqual(r.received(), [])
        self.assertEqual(r.metrics()["openwaf_collector_reachable"], 0)
        self.assertEqual(len(r.record_file("accepted.jsonl").splitlines()), 3)  # local audit continues

    def test_wrong_peer_name_receives_nothing(self):
        self.refused("openwaf-004-name", peer="intruder.example.test")

    def test_untrusted_authority_receives_nothing(self):
        self.refused("openwaf-004-trust", peer_ca="other-ca")


class Outage(unittest.TestCase):
    def outage(self, project):
        r = rig.Rig(project)
        self.addCleanup(r.stop)
        r.start("logging", "exporter", "collector")
        first, second = records("first", 5), records("second", 50)
        r.emit(lines(first))
        rig.wait_for(lambda: len(r.received()) == 5, what="first receipts")
        r.compose("stop", "collector")
        r.emit(lines(second))
        rig.wait_for(lambda: len(r.record_file("accepted.jsonl").splitlines()) == 55, what="local records")
        return r, first + second

    def test_outage_delivers_every_record_once_the_peer_returns(self):
        r, sent = self.outage("openwaf-004-outage")
        r.compose("start", "collector")
        rig.wait_for(lambda: {e["eventId"] for e in sent} <= set(r.received_ids()), seconds=60, what="recovery")
        result = reconcile.reconcile(sent, r.received())
        self.assertEqual((result["received"], result["unexplained"], result["unknown"]), (55, [], []))

    def test_restart_during_outage_identifies_and_replays_the_gap(self):
        """Records in flight when the forwarder stops can be lost; they must be named and recoverable."""
        r, sent = self.outage("openwaf-004-restart")
        r.compose("restart", "logging")
        r.compose("start", "collector")
        rig.wait_for(lambda: "second-49" in r.received_ids(), seconds=60, what="recovery")
        time.sleep(5)
        ledger = [json.loads(line) for line in r.record_file("accepted.jsonl").splitlines()]
        gap = reconcile.reconcile(ledger, r.received())["unexplained"]
        self.assertLessEqual(len(gap), 10, "loss is larger than the in-flight window")
        print(f"\n  restart during outage: lost in flight={len(gap)}")
        r.emit(reconcile.replay(ledger, gap), "replay.log")
        rig.wait_for(lambda: {e["eventId"] for e in sent} <= set(r.received_ids()), seconds=60, what="replay")
        self.assertEqual(reconcile.reconcile(sent, r.received())["unexplained"], [])


class Isolation(unittest.TestCase):
    def test_a_rig_started_under_a_name_in_use_starts_with_no_earlier_records(self):
        """An interrupted run leaves its named volumes behind; a later run must not count them."""
        first = rig.Rig("openwaf-004-stale")
        self.addCleanup(first.stop)
        first.start("logging")
        first.emit(lines(records("earlier", 3)))
        rig.wait_for(lambda: len(first.record_file("accepted.jsonl").splitlines()) == 3, what="earlier records")
        second = rig.Rig("openwaf-004-stale")  # the first is not stopped, as after an interrupted run
        self.addCleanup(second.stop)
        second.start("logging")
        time.sleep(5)
        self.assertEqual(second.record_file("accepted.jsonl"), "")


class Saturation(unittest.TestCase):
    def test_queue_stays_bounded_and_loss_is_counted(self):
        r = rig.Rig("openwaf-004-full", queue_messages=100, queue_bytes="128k")
        self.addCleanup(r.stop)
        r.start("logging", "exporter", "collector")
        r.compose("stop", "collector")
        flood = records("flood", 1000)
        r.emit(lines(flood))
        rig.wait_for(lambda: len(r.record_file("accepted.jsonl").splitlines()) == 1000, what="local records")
        rig.wait_for(lambda: r.metrics().get("openwaf_queue_discarded_total", 0) > 0, what="visible loss")
        size = int(r.exec("logging", "sh", "-c", "du -sk /var/spool/openwaf | cut -f1").stdout)
        self.assertLessEqual(size, 128 + 128, "disk queue exceeds budget plus one file of slack")
        discarded = r.metrics()["openwaf_queue_discarded_total"]
        r.compose("start", "collector")
        rig.wait_for(lambda: len(set(r.received_ids())) >= 1000 - discarded, seconds=60, what="drain")
        time.sleep(4)
        result = reconcile.reconcile(flood, r.received())
        missing = result["input"] - result["received"]
        self.assertGreater(missing, 0)
        self.assertFalse(reconcile.complete(result))
        self.assertLessEqual(missing, r.metrics()["openwaf_queue_discarded_total"], "loss is not accounted for")
        print(f"\n  saturation: spool={size}KiB missing={missing} discarded={discarded:.0f}")


if __name__ == "__main__":
    unittest.main()
