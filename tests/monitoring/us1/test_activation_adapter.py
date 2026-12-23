"""US1: activation results become configuration events (FR-004-01, -02).

The producer is the real 001 request service; only the activator behind it is a stand-in.
"""
import contextlib
import hashlib
import io
import json
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1]
ROOT = HERE.parents[1]
sys.path[:0] = [str(ROOT / "tools"), str(ROOT / "deploy/monitoring/adapter"),
                str(ROOT / "deploy/appliance/activation")]
import activation  # noqa: E402
import contracts  # noqa: E402
import request_service  # noqa: E402


class Activator:
    exclusive = staticmethod(contextlib.nullcontext)
    active = staticmethod(lambda: "revision-a")
    # Published in the service's status file, which is not an activation result.
    site = staticmethod(lambda: None)
    origins = trust_references = policies = staticmethod(lambda: [])


class Results(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        root = Path(folder.name)
        self.volume, self.state, self.out = root / "volume", root / "state", root / "out"
        for path in (self.volume / "requests", self.volume / "candidates", self.volume / "results", self.out):
            path.mkdir(parents=True)
        self.results = self.volume / "results"

    def events(self):
        path = self.out / "management.log"
        return [json.loads(l) for l in path.read_text().splitlines()] if path.exists() else []

    def step(self):
        activation.step(self.results, self.out)

    def test_a_real_refusal_is_recorded_once(self):
        request = {"schemaVersion": "1.0.0", "operationId": "operation-0002", "expectedActiveRevision": "revision-z",
                   "draftDigest": "sha256:" + hashlib.sha256(b"SECRETCANARY").hexdigest()}
        (self.volume / "requests/operation-0002.json").write_text(json.dumps(request))
        request_service.Service(self.volume, self.state, Activator()).run_once()
        self.assertTrue((self.results / "status.json").exists())
        complaints = io.StringIO()
        with contextlib.redirect_stderr(complaints):
            self.step()
            self.step()
        self.assertEqual(complaints.getvalue(), "")
        [event] = self.events()
        self.assertEqual((event["kind"], event["source"], event["result"], event["reason"], event["correlationId"],
                          event["activeRevision"]),
                         ("configuration", "management", "denied", "stale_revision", "operation-0002",
                          "revision-a"))
        record = {k: v for k, v in event.items() if k != "schemaVersion"}
        self.assertEqual(contracts.check("event", {"schemaVersion": "1.0.0", "events": [record]}, {}), [])

    def test_current_fixture_converts_and_incompatible_fixture_does_not(self):
        for name, kind in (("operation-0001", "valid"), ("operation-0003", "invalid")):
            (self.results / f"{name}.json").write_bytes(
                (HERE / f"fixtures/{kind}/activation-result.json").read_bytes())
        (self.results / "operation-0004.json").write_text("not json")
        self.step()
        self.assertEqual([(e["correlationId"], e["result"], e["activeRevision"]) for e in self.events()],
                         [("operation-0001", "succeeded", "revision-b")])

    def test_outcomes_that_did_not_apply_are_failures(self):
        current = json.loads((HERE / "fixtures/valid/activation-result.json").read_text())
        for number, state in enumerate(("isolated", "indeterminate"), 5):
            operation = f"operation-000{number}"
            (self.results / f"{operation}.json").write_text(json.dumps(
                {**current, "operationId": operation, "state": state, "activeRevision": None,
                 "codes": ["INTERRUPTED"]}))
        self.step()
        self.assertEqual([(e["result"], e["reason"], e["activeRevision"]) for e in self.events()],
                         [("failed", "interrupted", "none")] * 2)


if __name__ == "__main__":
    unittest.main()
