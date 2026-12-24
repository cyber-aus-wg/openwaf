"""T025 (RULE-10, FR-008-10): recovery is judged by behaviour, not by the switch having returned.

After a switch the loaded digest and a control write, a marked write that must be denied and a second
control write must show 1, 0, 1 origin receipts. Anything else reverts; with no usable predecessor the
routes are closed and an alert is recorded. Expectations are hand-written from spec.md RULE-10.

The first class uses fakes. The second drives a real gateway and synthetic origins (the 002 rig, read
only): a "rule revision" there is a signed policy bundle, so a bad candidate is one without the
test denial rule. It is not an upstream CRS version change. Needs Docker; absence is an error.
"""
import importlib.util
import json
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/rule_updates"))
sys.path.insert(0, str(ROOT / "tests/maintenance/rule_updates"))
import recovery  # noqa: E402
from harness.baseline import Baseline  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "activation_005", ROOT / "tools/maintenance/activation/activation.py")
host_005 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(host_005)

PREVIOUS, CANDIDATE = "sha256:" + "b" * 64, "sha256:" + "c" * 64
NOW = "2026-12-24T00:00:00Z"


def manifest(release, revision, digest, restore=None):
    return {"release": release, "revision": revision,
            "components": [{"id": "crs", "digest": digest}], "restoreCompatibleWith": restore or []}


class Crash(Exception):
    pass


def crash_at(point):
    def fault(current):
        if current == point:
            raise Crash(point)
    return fault


class FakeHost:
    def __init__(self):
        self.loaded, self.wrong, self.calls = PREVIOUS, False, []

    def isolate(self):
        self.calls.append("isolate")

    def apply(self, candidate):
        self.loaded = candidate["components"][0]["digest"]
        if self.wrong and self.loaded == CANDIDATE:
            self.loaded = "sha256:" + "e" * 64

    def apply_revocations(self, revocations):
        pass

    def observe(self):
        return {"crs": self.loaded}

    def check(self):
        return True

    def admit(self):
        self.calls.append("admit")


GOOD = [(200, True, 1), (403, False, 0), (200, True, 1)]


class Fake(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="openwaf-008-proof-"))
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        host_005.initialise(self.folder, manifest("4.25.1", "rev-1", PREVIOUS))
        self.host = FakeHost()
        self.silent = set()          # loaded digests for which no origin receipt arrives
        self.revoked = set()
        self.candidate = manifest("4.25.2", "rev-2", CANDIDATE, restore=["4.25.1"])

    def observe(self, step, marked):
        status, dispatched, receipts = (403, False, 0) if marked else (200, True, 1)
        if self.host.loaded in self.silent:
            receipts = 0
        return {"step": step, "status": status, "dispatched": dispatched, "originReceipts": receipts}

    def eligible(self, value):
        return ["REVOKED"] if value["release"] in self.revoked else []

    def activate(self, fault=lambda point: None):
        request = {"operation": "op-p", "source": "manual", "baseRevision": "rev-1",
                   "candidate": self.candidate, "unattended": False, "restoreProof": None}
        try:
            return recovery.activate(self.folder, self.host, self.observe, request, self.eligible, [],
                                     now=lambda: NOW, fault=fault, trusted_time=lambda: True)
        except Crash as crash:
            return {"result": "crashed", "point": str(crash)}

    def resume(self):
        return recovery.resume(self.folder, self.host, self.observe, self.eligible, [], now=lambda: NOW,
                               trusted_time=lambda: True)

    def lines(self, name):
        path = self.folder / name
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    def last_proof(self):
        proof = self.lines("proofs.jsonl")[-1]
        return proof["result"], [(r["status"], r["dispatched"], r["originReceipts"]) for r in proof["steps"]]

    def test_positive_control_activation_is_proven_1_0_1_without_an_alert(self):
        self.assertEqual(self.activate()["result"], "activated")
        self.assertEqual(self.last_proof(), ("Passed", GOOD))
        self.assertEqual(self.lines("alerts.jsonl"), [])

    def test_interrupted_before_the_switch_resumes_proven(self):
        self.activate(crash_at("isolate:before"))
        self.assertEqual(self.resume()["result"], "activated")
        self.assertEqual(self.last_proof(), ("Passed", GOOD))

    def test_interrupted_after_the_switch_resumes_proven(self):
        self.activate(crash_at("apply:after"))
        self.assertEqual(self.resume()["result"], "activated")
        self.assertEqual(self.last_proof(), ("Passed", GOOD))

    def test_wrong_loaded_digest_reverts_proves_the_predecessor_and_alerts(self):
        self.host.wrong = True
        self.assertEqual(self.activate()["result"], "reverted")
        self.assertEqual(self.last_proof(), ("Passed", GOOD))
        self.assertEqual([a["result"] for a in self.lines("alerts.jsonl")], ["reverted"])

    def test_missing_receipts_revert_and_alert(self):
        self.silent = {CANDIDATE}
        self.assertEqual(self.activate()["result"], "reverted")
        self.assertEqual(self.host.loaded, PREVIOUS)
        self.assertEqual([p["result"] for p in self.lines("proofs.jsonl")], ["Failed", "Passed"])
        self.assertEqual([a["result"] for a in self.lines("alerts.jsonl")], ["reverted"])

    def test_interrupted_during_recovery_completes_and_alerts(self):
        self.silent = {CANDIDATE}
        self.activate(crash_at("revert:applied"))
        self.assertEqual(self.resume()["result"], "reverted")
        self.assertEqual(self.last_proof(), ("Passed", GOOD))
        self.assertEqual([a["result"] for a in self.lines("alerts.jsonl")], ["reverted"])

    def test_revoked_predecessor_closes_the_routes_and_alerts(self):
        self.host.wrong = True
        self.revoked = {"4.25.1"}
        self.assertEqual(self.activate()["result"], "isolated")
        self.assertEqual(self.host.calls[-1], "isolate")
        self.assertNotIn("admit", self.host.calls)
        self.assertEqual([a["result"] for a in self.lines("alerts.jsonl")], ["isolated"])

    def test_predecessor_that_cannot_be_proven_closes_the_routes(self):
        self.silent = {CANDIDATE, PREVIOUS}
        self.assertEqual(self.activate()["result"], "isolated")
        self.assertEqual(self.host.calls[-1], "isolate")
        self.assertEqual([a["result"] for a in self.lines("alerts.jsonl")], ["isolated"])

    def test_an_observer_that_cannot_reach_the_gateway_is_a_failed_proof(self):
        def unreachable(step, marked):
            raise OSError("connection refused")
        self.observe = unreachable
        self.assertEqual(self.activate()["result"], "isolated")
        self.assertEqual(self.lines("proofs.jsonl")[-1]["result"], "Failed")


class LiveHost:
    """001 host operations on the rig. Isolation stops the gateway; apply loads the revision and starts it."""

    def __init__(self, baseline, bundles):
        self.rig, self.bundles, self.loaded_as, self.count = baseline.rig, bundles, {}, 0

    def isolate(self):
        self.rig.compose("stop", "--timeout", "3", "gateway")
        self.rig.url_port = None

    def apply(self, value):
        self.count += 1
        revision = f"{value['revision']}-{self.count}"
        sites = [self.rig.site("site-a"), self.rig.site("site-b")]
        result = self.rig.activate(sites, [self.bundles[value["release"]]], revision)
        if result.get("result") != "accepted":
            raise RuntimeError(f"gateway refused {revision}: {result}")
        self.loaded_as[revision] = value["components"][0]["digest"]
        self.rig.compose("up", "-d", "--force-recreate", "gateway")
        self.rig.url_port = self.rig.port("gateway")
        self.rig.wait_ready()

    def apply_revocations(self, revocations):
        pass

    def observe(self):
        return {"crs": self.loaded_as.get(self.rig.ready()["revision"])}

    def check(self):
        return True

    def admit(self):
        pass


class Live(unittest.TestCase):
    def setUp(self):
        self.baseline = Baseline("008-t025")
        self.addCleanup(self.baseline.stop)
        self.baseline.start()
        rig = self.baseline.rig
        bundles = {"4.25.1": rig.policy(revision="p-previous"),
                   "4.25.2": rig.policy(revision="p-good"),
                   "4.25.3": rig.policy(revision="p-lets-the-write-through", marker=False)}
        self.host = LiveHost(self.baseline, bundles)
        self.folder = Path(tempfile.mkdtemp(prefix="openwaf-008-live-"))
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        previous = manifest("4.25.1", "rev-1", PREVIOUS)
        self.host.apply(previous)
        host_005.initialise(self.folder, previous)
        self.revoked = set()

    eligible = Fake.eligible
    lines = Fake.lines
    last_proof = Fake.last_proof

    def activate(self, release, digest, fault=lambda point: None):
        request = {"operation": f"op-{release}", "source": "manual", "baseRevision": "rev-1",
                   "candidate": manifest(release, f"rev-{release}", digest, restore=["4.25.1"]),
                   "unattended": False, "restoreProof": None}
        try:
            return recovery.activate(self.folder, self.host, self.baseline.observe, request, self.eligible,
                                     [], now=lambda: NOW, fault=fault, trusted_time=lambda: True)
        except Crash as crash:
            return {"result": "crashed", "point": str(crash)}

    def resume(self):
        return recovery.resume(self.folder, self.host, self.baseline.observe, self.eligible, [],
                               now=lambda: NOW, trusted_time=lambda: True)

    def test_interrupted_switch_resumes_with_1_0_1(self):
        self.assertEqual(self.activate("4.25.2", CANDIDATE, crash_at("apply:after"))["result"], "crashed")
        self.assertEqual(self.resume()["result"], "activated")
        self.assertEqual(self.last_proof(), ("Passed", GOOD))
        self.assertEqual(self.host.observe(), {"crs": CANDIDATE})

    def test_candidate_that_lets_the_denied_write_through_is_reverted(self):
        self.assertEqual(self.activate("4.25.3", CANDIDATE)["result"], "reverted")
        failed, passed = self.lines("proofs.jsonl")
        self.assertEqual((failed["result"], failed["steps"][1]["originReceipts"]), ("Failed", 1))
        self.assertEqual(passed["result"], "Passed")
        self.assertEqual(self.host.observe(), {"crs": PREVIOUS})
        self.assertEqual([a["result"] for a in self.lines("alerts.jsonl")], ["reverted"])

    def test_no_usable_predecessor_leaves_no_path_to_the_origin(self):
        self.revoked = {"4.25.1"}
        self.assertEqual(self.activate("4.25.3", CANDIDATE)["result"], "isolated")
        with self.assertRaises(Exception):
            self.baseline.observe("after-isolation", False)
        running = self.baseline.rig.compose("ps", "--status", "running", "--services").stdout.split()
        self.assertNotIn("gateway", running)
        self.assertEqual([a["result"] for a in self.lines("alerts.jsonl")], ["isolated"])


if __name__ == "__main__":
    unittest.main()
