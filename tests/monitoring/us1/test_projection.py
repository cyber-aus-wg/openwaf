"""US1: allow-listed projection of producer records (FR-004-01, FR-004-02; LOG-01, MON-02)."""
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(HERE), str(HERE.parents[1] / "tools")]
import contracts  # noqa: E402
import rig  # noqa: E402

VALID = (HERE / "fixtures/valid/producer.jsonl").read_text()
INVALID = (HERE / "fixtures/invalid/rejected.jsonl").read_text()
EXPECTED = [json.loads(line)["eventId"] for line in VALID.splitlines()]
CANARY = "SECRETCANARY"


class Projection(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rig = rig.Rig("openwaf-004-us1")
        cls.addClassCleanup(cls.rig.stop)
        cls.rig.start("logging", "exporter", "collector")
        cls.rig.emit(VALID)
        cls.rig.emit(INVALID)
        rig.wait_for(lambda: len(cls.rig.received()) >= len(EXPECTED), what="receipts")
        rig.wait_for(lambda: len(cls.rig.record_file("rejected.log").splitlines()) >= 6, what="rejections")

    def test_every_valid_record_arrives_once_with_its_source_and_outcome(self):
        sent = {json.loads(l)["eventId"]: json.loads(l) for l in VALID.splitlines()}
        records = [r for r in self.rig.received() if r["eventId"] in sent]
        self.assertEqual(sorted(r["eventId"] for r in records), sorted(EXPECTED))
        self.assertEqual([i for i in self.rig.received_ids() if i not in sent and not i.startswith("repaired-")], [])
        for record in records:
            for field in ("source", "kind", "result", "time", "correlationId"):
                self.assertEqual(record[field], sent[record["eventId"]][field])

    def test_the_receipts_satisfy_the_shared_event_contract(self):
        events = [{k: v for k, v in r.items() if k != "receivedAt"} for r in self.rig.received()]
        self.assertEqual(contracts.check("event", {"schemaVersion": "1.0.0", "events": events}, {}), [])

    def test_no_canary_leaves_restricted_storage(self):
        exported = json.dumps(self.rig.received()) + self.rig.record_file("accepted.jsonl")
        labels = "".join(self.rig.metrics())
        self.assertNotIn(CANARY, exported + labels)
        self.assertIn(CANARY, self.rig.record_file("rejected.log"))  # the canaries really were processed

    def test_each_defective_record_is_held_back_and_counted(self):
        self.assertEqual(self.rig.metrics()["openwaf_records_rejected_total"], 6)  # repairs add none
        for ident in ("future-1", "urltarget-1", "object-1", "nodispatch-1", "noreason-1"):
            self.assertNotIn(ident, self.rig.received_ids())

    def test_each_defect_alone_is_why_the_record_was_held_back(self):
        """The same record with only its named defect put right is delivered."""
        repairs = {"future-1": {"schemaVersion": "1.0.0"}, "urltarget-1": {"target": "site-a"},
                   "object-1": {"actor": "client-a"}, "nodispatch-1": {"dispatch": "not-dispatched"},
                   "noreason-1": {"reason": "bad-factor"}}
        rejected = {r["eventId"]: r for r in map(json.loads, INVALID.splitlines()[:-1])}
        self.assertEqual(sorted(rejected), sorted(repairs))
        repaired = [{**rejected[i], **fix, "eventId": f"repaired-{i}"} for i, fix in repairs.items()]
        self.rig.emit("".join(json.dumps(r) + "\n" for r in repaired), "repaired.log")
        wanted = {r["eventId"] for r in repaired}
        rig.wait_for(lambda: wanted <= set(self.rig.received_ids()), what="repaired records")

    def test_zz_log_rotation_loses_and_repeats_nothing(self):
        producers = self.rig.dir / "producers"
        line = json.loads(VALID.splitlines()[5])
        self.rig.emit(json.dumps({**line, "eventId": "before-rotate"}) + "\n")
        rig.wait_for(lambda: "before-rotate" in self.rig.received_ids(), what="pre-rotation receipt")
        (producers / "gateway.log").rename(producers / "gateway.log.1")
        self.rig.emit(json.dumps({**line, "eventId": "after-rotate"}) + "\n")
        rig.wait_for(lambda: "after-rotate" in self.rig.received_ids(), what="post-rotation receipt")
        ids = self.rig.received_ids()
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(len([i for i in ids if not i.startswith("repaired-")]), len(EXPECTED) + 2)


if __name__ == "__main__":
    unittest.main()
