"""T021 (TEST-INV-11): a rollback restores only from an inventory snapshot saved at the
predecessor's admission, and refuses when that snapshot is missing, unreadable or blocked.

The activation controller is real; the host is the stand-in from test_network.
FR-001-06, INV-11.
"""
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
for folder in ("deploy/appliance/network", "deploy/appliance/activation", "tests/appliance/us2"):
    sys.path.insert(0, str(ROOT / folder))

import activate  # noqa: E402
from test_network import CONFIG, FakeHost  # noqa: E402


class Source:
    """Stands in for the live and recovery inventories read at admission."""

    def __init__(self):
        self.available, self.blocked = True, []

    def __call__(self, revision):
        if not self.available:
            return None
        return {"revision": revision, "blocked": list(self.blocked),
                "live": {"components": []}, "recovery": {"components": []}}


class RevertGate(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.state = Path(folder.name)
        self.host = FakeHost()
        self.source = Source()
        self.expired = []  # components whose support has ended by the day of the rollback
        self.control = activate.Controller(self.state, self.host, snapshot=self.source,
                                           judge=lambda document: list(self.expired))

    def config(self, revision):
        return {**CONFIG, "approvedRevision": revision}

    def admit(self, revision):
        expected = self.control._read()["active"]
        self.control.stage(self.config(revision), expected)
        return self.control.activate()

    def snapshot_file(self, revision):
        return self.state / "inventory" / f"{revision}.json"

    def test_admission_saves_the_inventory_snapshot_of_that_revision(self):
        self.admit("revision-a")
        document = json.loads(self.snapshot_file("revision-a").read_text())
        self.assertEqual((document["revision"], document["blocked"]), ("revision-a", []))

    def test_revert_uses_the_snapshot_saved_at_the_predecessors_admission(self):
        self.admit("revision-a")
        self.source.blocked = ["synthetic-unsupported"]  # the later admission is blocked
        self.admit("revision-b")
        result = self.control.revert(eligible=["revision-a"])
        self.assertEqual((result["state"], result["active"]), ("admitted", "revision-a"))
        self.assertTrue(self.host.gate)

    def test_revert_refuses_when_the_predecessor_snapshot_is_missing(self):
        self.source.available = False
        self.admit("revision-a")
        self.source.available = True
        self.admit("revision-b")
        result = self.control.revert(eligible=["revision-a"])
        self.assertEqual(result["state"], "isolated")
        self.assertFalse(self.host.gate)
        self.assertTrue(any("snapshot" in reason for reason in result["reasons"]), result["reasons"])

    def test_revert_refuses_when_the_predecessor_snapshot_was_blocked(self):
        self.source.blocked = ["synthetic-unsupported"]
        self.admit("revision-a")
        self.source.blocked = []
        self.admit("revision-b")
        result = self.control.revert(eligible=["revision-a"])
        self.assertEqual(result["state"], "isolated")
        self.assertFalse(self.host.gate)
        self.assertTrue(any("blocked" in reason for reason in result["reasons"]), result["reasons"])

    def test_revert_refuses_an_unreadable_snapshot(self):
        self.admit("revision-a")
        self.admit("revision-b")
        self.snapshot_file("revision-a").write_text("{not json")
        result = self.control.revert(eligible=["revision-a"])
        self.assertEqual((result["state"], self.host.gate), ("isolated", False))

    def test_the_snapshot_is_judged_again_on_the_day_of_the_rollback(self):
        self.admit("revision-a")  # nothing blocked at admission
        self.admit("revision-b")
        self.expired = ["synthetic-expired"]  # its support date passes after admission
        result = self.control.revert(eligible=["revision-a"])
        self.assertEqual((result["state"], self.host.gate), ("isolated", False))
        self.assertTrue(any("blocked" in reason for reason in result["reasons"]), result["reasons"])

    def test_a_controller_without_a_snapshot_source_never_reverts(self):
        bare = activate.Controller(self.state / "bare", self.host)
        bare.stage(self.config("revision-a"), None)
        bare.activate()
        bare.stage(self.config("revision-b"), "revision-a")
        bare.activate()
        result = bare.revert(eligible=["revision-a"])
        self.assertEqual(result["state"], "isolated")
        self.assertFalse(self.host.gate)


if __name__ == "__main__":
    unittest.main()
