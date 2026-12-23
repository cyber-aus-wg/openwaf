"""T047: one lock for every caller that changes admission (FR-001-06, FR-001-09)."""
import sys
import tempfile
import threading
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "deploy/appliance/activation"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

import activate  # noqa: E402
import request_service  # noqa: E402
from test_network import CONFIG, FakeHost  # noqa: E402
import test_appliance_activator  # noqa: E402

WAIT = 0.3


class Lock(unittest.TestCase):
    """While a request is activating, the timer and a manual run must wait."""

    setUp = test_appliance_activator.Activator.setUp
    release = test_appliance_activator.Activator.release
    run_validator = test_appliance_activator.Activator.run_validator
    document = test_appliance_activator.Activator.document

    def contender(self):
        # A separate controller, as the timer and the command line are separate processes.
        return activate.Controller(self.control.path.parent, self.host)

    def start(self, work):
        thread = threading.Thread(target=work, daemon=True)
        thread.start()
        thread.join(WAIT)
        return thread

    def during_validation(self, work):
        seen = {}

        def validator(command):
            seen["thread"] = self.start(work)
            seen["waited"] = seen["thread"].is_alive()
            return self.run_validator(command)

        self.target.run = validator
        with self.target.exclusive():
            self.assertEqual("applied", self.target.activate(self.document())[0])
        seen["thread"].join(5)
        self.assertFalse(seen["thread"].is_alive(), "released afterwards")
        return seen["waited"]

    def test_assessment_waits(self):
        self.assertTrue(self.during_validation(lambda: self.contender().assess("2026-12-23T10:00:00Z")))
        self.assertTrue(self.host.gate, "the assessment judged the finished state")

    def test_manual_stage_waits(self):
        def manual():
            try:
                self.contender().stage({**CONFIG, "approvedRevision": "revision-m"}, "revision-a")
            except activate.Stale:
                pass  # it lost the race and was told so

        self.assertTrue(self.during_validation(manual))

    def test_isolate_closes_at_once_and_stays_closed(self):
        seen = {}

        def validator(command):
            seen["thread"] = self.start(self.contender().isolate)
            seen["gate"] = self.host.gate
            return self.run_validator(command)

        self.target.run = validator
        with self.target.exclusive():
            self.target.activate(self.document())
        seen["thread"].join(5)
        self.assertFalse(seen["gate"], "traffic closed without waiting for the activation")
        self.assertEqual(("isolated", False), (self.contender()._read()["state"], self.host.gate))

    def test_nested_use_does_not_deadlock(self):
        done = []

        def nested():
            with self.control.locked(), self.control.locked():
                self.control.assess("2026-12-23T10:00:00Z")
            done.append(True)

        self.assertFalse(self.start(nested).is_alive())
        self.assertEqual([True], done)

    def test_the_service_holds_the_lock_for_each_operation(self):
        held = []
        original = self.target.activate

        def activate_and_check(document):
            held.append(self.start(lambda: self.contender().assess("2026-12-23T10:00:00Z")).is_alive())
            return original(document)

        self.target.activate = activate_and_check
        self.target.origins = lambda: {("x", 1)}
        volume = self.work.parent / "volume"
        service = request_service.Service(volume, self.work.parent / "service", self.target)
        for name in ("requests", "candidates", "results"):
            (volume / name).mkdir(parents=True)
        import test_request_service as requests
        digest = requests.Base.candidate(type("C", (), {"volume": volume})(), {
            **requests.SITE, "revision": "revision-b", "expectedActiveRevision": "revision-a", "sites": [
                {**requests.SITE["sites"][0], "origin": {**requests.SITE["sites"][0]["origin"],
                                                         "address": "x", "port": 1}}]})
        (volume / "requests" / "op-lock-0001.json").write_text(
            '{"schemaVersion":"1.0.0","operationId":"op-lock-0001","expectedActiveRevision":"revision-a",'
            f'"draftDigest":"{digest}"}}')
        self.assertEqual("applied", service.run_once()[0]["state"])
        self.assertEqual([True], held)


if __name__ == "__main__":
    unittest.main()
