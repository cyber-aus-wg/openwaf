"""T025 (RULE-10, FR-008-10): crash and recovery of rule activation.

Expectations are hand-written from spec.md RULE-10. A crash is an exception raised by the fault
hook at a named 005 point; the durable folder and the host state survive it, as on a real restart.
The host records the loaded digest. A switch is an effective change of the loaded digest, so a
repeated apply of the same candidate is not a second switch. The live 1, 0, 1 proof on a gateway
is not in this file (it needs the disposable replica and is open under T025 and T029).
"""
import importlib.util
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/rule_updates"))
import activation as rule_activation  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "activation_005", ROOT / "tools/maintenance/activation/activation.py")
host_005 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(host_005)

PREVIOUS = "sha256:" + "b" * 64
CANDIDATE = "sha256:" + "c" * 64


def manifest(release, revision, digest, restore=None):
    return {"release": release, "revision": revision,
            "components": [{"id": "crs", "digest": digest}], "restoreCompatibleWith": restore or []}


class Crash(Exception):
    pass


class Host:
    def __init__(self):
        self.loaded = PREVIOUS
        self.isolated = False
        self.admitted = False
        self.effective_switches = 0
        self.wrong_digest_after_apply = None

    def isolate(self):
        self.isolated = True

    def apply(self, candidate):
        digest = candidate["components"][0]["digest"]
        if digest != self.loaded:
            self.effective_switches += 1
        # The fault models a wrong loaded digest for the candidate only; the predecessor loads correctly.
        if self.wrong_digest_after_apply and digest == CANDIDATE:
            self.loaded = self.wrong_digest_after_apply
        else:
            self.loaded = digest

    def apply_revocations(self, revocations):
        pass

    def observe(self):
        return {"crs": self.loaded}

    def check(self):
        return True

    def admit(self):
        self.admitted = True
        self.isolated = False


class Recovery(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="openwaf-008-recovery-"))
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        host_005.initialise(self.folder, manifest("4.25.1", "rev-1", PREVIOUS))
        self.host = Host()
        self.revoked = set()
        self.candidate = manifest("4.25.2", "rev-2", CANDIDATE, restore=["4.25.1"])

    def eligible(self, candidate):
        reasons = []
        if candidate["release"] in self.revoked:
            reasons.append("REVOKED")
        return reasons

    def crash_at(self, point):
        def fault(current):
            if current == point:
                raise Crash(point)
        return fault

    def request(self, fault=lambda point: None):
        request = {"operation": "op-r", "source": "manual", "baseRevision": "rev-1",
                   "candidate": self.candidate, "unattended": False, "restoreProof": None}
        try:
            return rule_activation.request_activation(self.folder, self.host, request, self.eligible, [],
                                                      fault=fault, trusted_time=lambda: True)
        except Crash as crash:
            return {"result": "crashed", "point": str(crash)}

    def resume(self):
        return rule_activation.resume_activation(self.folder, self.host, self.eligible, [],
                                                 trusted_time=lambda: True)

    def test_crash_after_switch_resumes_to_one_effective_switch(self):
        crashed = self.request(fault=self.crash_at("apply:after"))
        self.assertEqual(crashed["result"], "crashed")
        resumed = self.resume()
        self.assertEqual(resumed.get("result"), "activated")
        self.assertEqual(self.host.loaded, CANDIDATE)
        self.assertEqual(self.host.effective_switches, 1)
        self.assertIsNone(host_005.journal(self.folder))

    def test_crash_before_switch_resumes_without_duplicate_switch(self):
        self.request(fault=self.crash_at("isolate:before"))
        resumed = self.resume()
        self.assertEqual(resumed.get("result"), "activated")
        self.assertEqual(self.host.effective_switches, 1)
        self.assertEqual(host_005.active(self.folder)["release"], "4.25.2")

    def test_crash_after_record_resumes_to_admitted_candidate(self):
        self.request(fault=self.crash_at("record:after"))
        self.resume()
        self.assertTrue(self.host.admitted)
        self.assertEqual(host_005.active(self.folder)["release"], "4.25.2")

    def test_wrong_loaded_digest_reverts_to_previous(self):
        self.host.wrong_digest_after_apply = "sha256:" + "e" * 64
        result = self.request()
        self.assertEqual(result.get("result"), "reverted")
        self.assertEqual(self.host.loaded, PREVIOUS)
        self.assertEqual(host_005.active(self.folder)["release"], "4.25.1")

    def test_revoked_predecessor_isolates_and_never_rolls_back(self):
        self.host.wrong_digest_after_apply = "sha256:" + "e" * 64
        self.revoked.add("4.25.1")
        result = self.request()
        self.assertEqual(result.get("result"), "isolated")
        self.assertTrue(self.host.isolated)
        self.assertNotEqual(self.host.loaded, PREVIOUS)
        self.assertFalse(self.host.admitted)

    def test_crash_during_recovery_completes_on_resume(self):
        self.host.wrong_digest_after_apply = "sha256:" + "e" * 64
        self.request(fault=self.crash_at("revert:applied"))
        resumed = self.resume()
        self.assertEqual(resumed.get("result"), "reverted")
        self.assertEqual(self.host.loaded, PREVIOUS)
        self.assertEqual(host_005.active(self.folder)["release"], "4.25.1")


if __name__ == "__main__":
    unittest.main()
