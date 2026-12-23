"""T022: what a policy change tells 004, 001 and 005.

Every decided activation attempt leaves one `event` record (004) and every accepted
release states the gateway image and rule bundle identities (001, 005). The
identity file is not an `asset` document: deployment, owner and support values
belong to the inventory 001 builds. Producer checks only: no consumer is
exercised.
"""
import json
import sys
import time
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig"))
from rig import Material  # noqa: E402

import activate  # noqa: E402
import contracts  # noqa: E402


class Observations(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.material = Material()
        cls.addClassCleanup(cls.material.close)
        cls.bundle = cls.material.policy()

    def activate(self, state, revision, expected, **options):
        document = {"schemaVersion": "1.0.0", "revision": revision, "expectedActiveRevision": expected,
                    "sites": [self.material.site("site-a")]}
        return activate.activate(state, document, [self.bundle], self.material.secrets, self.material.pub,
                                 compose=None, allow_test_rules=True, **options)

    def events(self, state):
        lines = (state / "observations.jsonl").read_text().splitlines()
        found = [json.loads(line) for line in lines]
        self.assertEqual(contracts.check("event", {"schemaVersion": "1.0.0", "events": found}, {}), [])
        return found

    def test_accepted_and_rejected_changes_are_observed_without_altering_policy(self):
        state = self.material.dir / f"state-{time.monotonic_ns()}"
        self.assertEqual(self.activate(state, "r1", "none")["result"], "accepted")
        current = (state / "current").resolve()
        before = {p.relative_to(current): p.read_bytes() for p in current.rglob("*") if p.is_file()}
        self.assertEqual(self.activate(state, "r2", "r-older", actor="operator-a")["result"], "rejected")
        self.assertEqual((state / "current").resolve(), current)
        self.assertEqual({p.relative_to(current): p.read_bytes() for p in current.rglob("*") if p.is_file()},
                         before)
        accepted, refused = self.events(state)
        self.assertEqual((accepted["kind"], accepted["result"], accepted["activeRevision"], accepted["target"]),
                         ("configuration", "succeeded", "r1", "gateway-policy"))
        self.assertEqual((refused["result"], refused["activeRevision"], refused["actor"], refused["reason"]),
                         ("denied", "r1", "operator-a", "stale_revision"))
        self.assertEqual(refused["correlationId"], "r2")
        self.assertNotEqual(accepted["eventId"], refused["eventId"])

    def test_the_release_states_image_and_rule_identity(self):
        state = self.material.dir / f"state-{time.monotonic_ns()}"
        self.assertEqual(self.activate(state, "r1", "none")["result"], "accepted")
        document = json.loads((state / "current" / "identity.json").read_text())
        found = {c["id"]: c for c in document["components"]}
        self.assertEqual(set(found), {"gateway", "gateway-policy-a"})
        image, digest = activate.IMAGE.split("@")
        self.assertEqual((found["gateway"]["source"], found["gateway"]["digest"]), (image, digest))
        policy = json.loads((self.bundle / "policy.json").read_text())
        self.assertEqual((found["gateway-policy-a"]["version"], found["gateway-policy-a"]["digest"]),
                         (policy["revision"], policy["digest"]))


if __name__ == "__main__":
    unittest.main()
