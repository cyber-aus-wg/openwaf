"""T023 (RULE-09, FR-008-09): activation call-order tests for rule-update candidates.

Expectations are hand-written from spec.md RULE-09 and the plan's activation step. The switch is
the 005 durable activation (tools/maintenance/activation/activation.py) driven through a fake host
that records every call. A switch is one host.apply of a candidate. Races are injected through the
fault hook at named journal points, never by sleeping. Every case runs in a fresh temporary folder.
"""
import fcntl
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
import importlib.util

sys.path.insert(0, str(ROOT / "tools/maintenance/rule_updates"))
import activation as rule_activation  # noqa: E402

_spec = importlib.util.spec_from_file_location(
    "activation_005", ROOT / "tools/maintenance/activation/activation.py")
host_activation_005 = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(host_activation_005)

CRS = "sha256:" + "c" * 64
PREVIOUS_DIGEST = "sha256:" + "b" * 64


def manifest(release, revision, digest, *, restore=None):
    return {
        "release": release,
        "revision": revision,
        "components": [{"id": "crs", "digest": digest}],
        "restoreCompatibleWith": restore or [],
    }


class FakeHost:
    """Records every 001 host operation. observe() reports what was last applied."""

    def __init__(self):
        self.calls = []
        self.loaded = {"crs": PREVIOUS_DIGEST}

    def isolate(self):
        self.calls.append("isolate")

    def apply(self, candidate):
        self.calls.append(("apply", candidate["release"]))
        self.loaded = {c["id"]: c["digest"] for c in candidate["components"]}

    def apply_revocations(self, revocations):
        self.calls.append("revocations")

    def observe(self):
        return dict(self.loaded)

    def check(self):
        return True

    def admit(self):
        self.calls.append("admit")

    def switches(self):
        return [c for c in self.calls if isinstance(c, tuple) and c[0] == "apply"]


class ActivationCallOrder(unittest.TestCase):
    def setUp(self):
        self.folder = Path(tempfile.mkdtemp(prefix="openwaf-008-activation-"))
        self.addCleanup(shutil.rmtree, self.folder, ignore_errors=True)
        host_activation_005.initialise(self.folder, manifest("4.25.1", "rev-1", PREVIOUS_DIGEST))
        self.host = FakeHost()
        self.approved = True
        self.candidate = manifest("4.25.2", "rev-2", CRS, restore=["4.25.1"])

    def request(self, **changes):
        base = {
            "operation": "op-1",
            "source": "manual",
            "baseRevision": "rev-1",
            "candidate": self.candidate,
            "unattended": False,
            "restoreProof": None,
        }
        base.update(changes)
        return base

    def eligible(self, candidate):
        if not self.approved:
            return ["APPROVAL_REVOKED"]
        return []

    trusted = True

    def run_request(self, request, fault=lambda point: None):
        return rule_activation.request_activation(
            self.folder, self.host, request, self.eligible, [], fault=fault,
            trusted_time=lambda: self.trusted)

    def test_positive_control_one_switch(self):
        result = self.run_request(self.request())
        self.assertEqual(result.get("result"), "activated")
        self.assertEqual(len(self.host.switches()), 1)

    def test_stale_base_refused_zero_switches(self):
        result = self.run_request(self.request(baseRevision="rev-0"))
        self.assertEqual(result.get("result"), "refused")
        self.assertIn("STALE_BASE", result.get("reasons", []))
        self.assertEqual(self.host.switches(), [])

    def test_wizard_edit_during_staging_refused(self):
        def wizard_edit(point):
            if point == "journal:staged":
                host_activation_005.initialise(self.folder, manifest("4.25.1", "rev-1b", PREVIOUS_DIGEST))
        result = self.run_request(self.request(), fault=wizard_edit)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(self.host.switches(), [])

    def test_image_change_during_staging_refused(self):
        def image_change(point):
            if point == "journal:staged":
                self.host.loaded = {"crs": "sha256:" + "d" * 64}
                host_activation_005.initialise(self.folder, manifest("4.25.1", "rev-1c", "sha256:" + "d" * 64))
        result = self.run_request(self.request(), fault=image_change)
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(self.host.switches(), [])

    def test_duplicate_matching_requests_one_switch(self):
        first = self.run_request(self.request(source="timer", unattended=True,
                                              restoreProof={"result": "Passed", "release": "4.25.1"}))
        second = self.run_request(self.request(source="manual"))
        self.assertEqual(first.get("result"), "activated")
        self.assertEqual(len(self.host.switches()), 1)
        self.assertNotEqual(second.get("result"), "activated")

    def test_revoked_approval_during_staging_zero_switches(self):
        def revoke(point):
            if point == "journal:staged":
                self.approved = False
        result = self.run_request(self.request(), fault=revoke)
        self.assertEqual(result.get("result"), "refused")
        self.assertIn("APPROVAL_REVOKED", result.get("reasons", []))
        self.assertEqual(self.host.switches(), [])

    def test_unattended_without_restore_proof_refused(self):
        result = self.run_request(self.request(source="timer", unattended=True, restoreProof=None))
        self.assertEqual(result.get("result"), "refused")
        self.assertIn("NO_RESTORE_PROOF", result.get("reasons", []))
        self.assertEqual(self.host.switches(), [])

    def test_recovery_proof_removed_during_staging_zero_switches(self):
        proof = {"result": "Passed", "release": "4.25.1"}
        request = self.request(source="timer", unattended=True, restoreProof=proof)

        def remove_proof(point):
            if point == "journal:staged":
                proof.clear()
        result = self.run_request(request, fault=remove_proof)
        self.assertEqual(result.get("result"), "refused")
        self.assertIn("NO_RESTORE_PROOF", result.get("reasons", []))
        self.assertEqual(self.host.switches(), [])

    def test_timer_without_unattended_grant_refused(self):
        result = self.run_request(self.request(source="timer", unattended=False,
                                               restoreProof={"result": "Passed", "release": "4.25.1"}))
        self.assertEqual(result.get("result"), "refused")
        self.assertEqual(self.host.switches(), [])

    def test_untrusted_time_refused_zero_switches(self):
        self.trusted = False
        result = self.run_request(self.request())
        self.assertEqual((result.get("result"), result.get("reasons")), ("refused", ["TIME_UNTRUSTED"]))
        self.assertEqual(self.host.calls, [])

    def test_time_trust_lost_during_staging_zero_switches(self):
        def lose(point):
            if point == "journal:staged":
                self.trusted = False
        result = self.run_request(self.request(), fault=lose)
        self.assertEqual(result.get("reasons"), ["TIME_UNTRUSTED"])
        self.assertEqual(self.host.switches(), [])
        self.assertIsNone(host_activation_005.journal(self.folder))

    def test_resume_with_untrusted_time_changes_nothing_and_keeps_the_journal(self):
        def crash(point):
            if point == "isolate:after":
                raise RuntimeError("crash")
        with self.assertRaises(RuntimeError):
            self.run_request(self.request(), fault=crash)
        result = rule_activation.resume_activation(self.folder, self.host, self.eligible, [],
                                                   trusted_time=lambda: False)
        self.assertEqual(result.get("reasons"), ["TIME_UNTRUSTED"])
        self.assertEqual(self.host.switches(), [])
        self.assertIsNotNone(host_activation_005.journal(self.folder))

    def test_the_deciding_check_before_the_switch_holds_the_activation_lock(self):
        held = []

        def eligible(candidate):
            with open(self.folder / "activation.lock", "a") as handle:
                try:
                    fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    fcntl.flock(handle, fcntl.LOCK_UN)
                    held.append(False)
                except BlockingIOError:
                    held.append(True)
            return []

        rule_activation.request_activation(self.folder, self.host, self.request(), eligible, [],
                                           trusted_time=lambda: True)
        self.assertTrue(held[-1], held)


if __name__ == "__main__":
    unittest.main()
