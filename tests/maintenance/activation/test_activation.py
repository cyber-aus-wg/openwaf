"""US3: FR-005-07, FR-005-08. UPD-01, UPD-02, MAINT-02, MAINT-04. Real process kills."""
import json
import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE), str(ROOT / "tools/maintenance/activation")]
import activation  # noqa: E402
from host import Host  # noqa: E402

load = lambda name: json.loads((ROOT / "tests/maintenance/fixtures" / name).read_text())
A, B = load("valid/release-a.json"), load("valid/release-b.json")
REVOKED = load("valid/revocations.json")
PROOF = {"result": "Passed", "release": "release-a", "at": "2026-12-20T00:00:00Z"}

DRIVER = """
import os, sys, json
sys.path[:0] = [{here!r}, {tools!r}]
import activation
from host import Host
args = json.loads(sys.argv[1])
def fault(point):
    if point == args["die"]:
        os._exit(77)
activation.activate(args["folder"], Host(args["folder"], args["broken"]), args["candidate"], lambda m: [],
                    args["revocations"], fault=fault)
"""


def manifests(manifest):
    return {c["id"]: c["digest"] for c in manifest["components"]}


class Activation(unittest.TestCase):
    def fresh(self, active=A):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        folder = tmp.name
        Host(folder).write(admitted=True, running=manifests(active), release=active["release"],
                           revoked=[], schema=active["sequence"])
        activation.initialise(folder, active)
        return folder

    def run_(self, folder, candidate=B, broken=(), eligible=lambda m: [], **k):
        return activation.activate(folder, Host(folder, broken), candidate, eligible, REVOKED, **k)

    def assert_coherent(self, folder, allowed=("release-a", "release-b")):
        host = Host(folder).read()
        if host["admitted"]:
            self.assertIn(host["release"], allowed)
            self.assertEqual(host["running"], manifests(A if host["release"] == "release-a" else B))
            self.assertEqual(activation.active(folder)["release"], host["release"])

    def test_success(self):
        folder = self.fresh()
        self.assertEqual(self.run_(folder)["result"], "activated")
        self.assert_coherent(folder, ("release-b",))
        self.assertEqual(Host(folder).read()["revoked"], ["grant-removed"])

    def test_refused_candidate_changes_nothing(self):
        folder = self.fresh()
        result = self.run_(folder, eligible=lambda m: ["PROHIBITED_ROLLBACK"])
        self.assertEqual(result, {"result": "refused", "reasons": ["PROHIBITED_ROLLBACK"]})
        self.assertEqual(Host(folder).read()["release"], "release-a")
        self.assertTrue(Host(folder).read()["admitted"])

    def test_failed_functional_check_restores_the_previous_release(self):
        folder = self.fresh()
        self.assertEqual(self.run_(folder, broken=["release-b"])["result"], "reverted")
        self.assert_coherent(folder, ("release-a",))
        self.assertTrue(Host(folder).read()["admitted"])

    def test_no_eligible_previous_release_means_isolation(self):
        folder = self.fresh()
        eligible = lambda m: ["PROHIBITED_ROLLBACK"] if m["release"] == "release-a" else []
        self.assertEqual(self.run_(folder, broken=["release-b"], eligible=eligible)["result"], "isolated")
        self.assertFalse(Host(folder).read()["admitted"])

    def test_no_rollback_across_an_incompatible_schema_change(self):
        folder = self.fresh()
        candidate = {**B, "restoreCompatibleWith": []}
        self.assertEqual(self.run_(folder, candidate, broken=["release-b"])["result"], "isolated")
        self.assertFalse(Host(folder).read()["admitted"])
        self.assertEqual(Host(folder).read()["release"], "release-b")

    def test_unattended_needs_a_restore_proof_for_the_active_release(self):
        folder = self.fresh()
        for proof in (None, {**PROOF, "result": "Failed"}, {**PROOF, "release": "release-z"}):
            result = self.run_(folder, unattended=True, restore_proof=proof)
            self.assertEqual(result, {"result": "refused", "reasons": ["NO_RESTORE_PROOF"]})
        self.assertEqual(self.run_(folder, unattended=True, restore_proof=PROOF)["result"], "activated")

    def test_kill_at_every_point_then_resume(self):
        """Interrupt before and after each durable change, with and without a bad candidate."""
        for broken in ([], ["release-b"]):
            for point in activation.FAULT_POINTS:
                with self.subTest(point=point, broken=broken):
                    folder = self.fresh()
                    script = DRIVER.format(here=str(HERE), tools=str(ROOT / "tools/maintenance/activation"))
                    args = {"folder": folder, "die": point, "broken": broken, "candidate": B,
                            "revocations": REVOKED}
                    code = subprocess.run([sys.executable, "-c", script, json.dumps(args)]).returncode
                    reverting = point.startswith("revert")
                    self.assertEqual(code, 77 if broken or not reverting else 0)
                    self.assert_coherent(folder, ("release-a",) if broken else ("release-a", "release-b"))
                    activation.resume(folder, Host(folder, broken), lambda m: [], REVOKED)
                    self.assert_coherent(folder, ("release-a",) if broken else ("release-a", "release-b"))
                    self.assertTrue(Host(folder).read()["admitted"])
                    self.assertIsNone(activation.journal(folder))

    def test_candidate_revoked_during_interruption_is_not_resumed(self):
        folder = self.fresh()

        class Stop(Exception):
            pass

        def fault(point):
            if point == "apply:after":
                raise Stop

        with self.assertRaises(Stop):
            self.run_(folder, fault=fault)
        eligible = lambda m: ["RELEASE_REVOKED"] if m["release"] == "release-b" else []
        self.assertEqual(activation.resume(folder, Host(folder), eligible, REVOKED)["result"], "reverted")
        self.assert_coherent(folder, ("release-a",))

    def test_a_second_change_is_locked_out(self):
        folder = self.fresh()

        def fault(point):
            if point == "isolate:after":
                with self.assertRaises(activation.Busy):
                    self.run_(folder)

        self.run_(folder, fault=fault)


if __name__ == "__main__":
    unittest.main()
