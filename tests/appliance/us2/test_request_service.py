"""T045: the host service that accepts setup activation requests (FR-001-09, HOST-04).

The activator is a stand-in that records every call. Each refusal must make none.
"""
import contextlib
import hashlib
import io
import json
import os
import sys
import tempfile
import threading
import time
import unittest
from unittest import mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "deploy/appliance/activation"))
sys.path.insert(0, str(ROOT / "tools"))

import contracts  # noqa: E402
import request_service  # noqa: E402

SITE = json.loads((ROOT / "tests/fixtures/site/v1/valid/candidate-b.json").read_text())
ORIGINS = {(s["origin"]["address"], s["origin"]["port"]) for s in SITE["sites"]}
OP = "op-test-0001"


class Crash(BaseException):
    """The process dies here."""


class StandIn:
    def __init__(self):
        self.revision, self.calls, self.reconciled = SITE["expectedActiveRevision"], [], []
        self.outcome, self.crash, self.delay, self.after_reconcile = ("applied", []), None, 0, "unchanged"

    def exclusive(self):
        return contextlib.nullcontext()

    def active(self):
        return self.revision

    def origins(self):
        return ORIGINS

    def policies(self):
        return [{"name": "web-standard", "revision": "policy-1", "digest": "sha256:" + "a" * 64,
                 "mode": "enforce", "limits": None}]

    def site(self):
        return SITE if self.revision == SITE["revision"] else None

    def trust_references(self):
        return ["secret:trust/origin-a"]

    def activate(self, document):
        self.calls.append(document["revision"])
        time.sleep(self.delay)
        if self.crash == "before":
            raise Crash()
        if self.outcome[0] == "applied":
            self.revision = document["revision"]
        if self.crash == "after":
            raise Crash()
        return self.outcome

    def reconcile(self, expected, candidate):
        self.reconciled.append((expected, candidate))
        return "applied" if self.revision == candidate else self.after_reconcile


class Base(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.tmp = Path(holder.name)
        self.volume, self.state = self.tmp / "volume", self.tmp / "state"
        for name in ("requests", "candidates", "results"):
            (self.volume / name).mkdir(parents=True)
        self.activator = StandIn()

    def candidate(self, document=SITE, raw=None):
        data = raw if raw is not None else json.dumps(document).encode()
        digest = hashlib.sha256(data).hexdigest()
        (self.volume / "candidates" / f"{digest}.json").write_bytes(data)
        return f"sha256:{digest}"

    def submit(self, digest=None, op=OP, raw=None, **changes):
        request = {"schemaVersion": "1.0.0", "operationId": op,
                   "expectedActiveRevision": SITE["expectedActiveRevision"],
                   "draftDigest": digest or self.candidate(), **changes}
        (self.volume / "requests" / f"{op}.json").write_bytes(raw or json.dumps(request).encode())
        return request

    def service(self):
        return request_service.Service(self.volume, self.state, self.activator)

    def run_once(self):
        return self.service().run_once()

    def result(self, op=OP):
        return json.loads((self.volume / "results" / f"{op}.json").read_text())

    def assert_refused(self, code, op=OP):
        outcomes = self.run_once()
        self.assertEqual([("refused", [code])], [(o["state"], o["codes"]) for o in outcomes])
        self.assertEqual([], self.activator.calls)
        self.assertEqual(SITE["expectedActiveRevision"], self.activator.revision)
        self.assertEqual([], os.listdir(self.volume / "requests"), "the request is consumed")


class Accepted(Base):
    def test_valid_request_activates_once_and_reports(self):
        request = self.submit()
        self.run_once()
        self.assertEqual([SITE["revision"]], self.activator.calls)
        result = self.result()
        self.assertEqual(("applied", [], SITE["revision"]),
                         (result["state"], result["codes"], result["activeRevision"]))
        self.assertEqual(request["draftDigest"], result["draftDigest"])
        self.assertEqual([], contracts.check("activation-result", result, {}))

    def test_validator_rejection_is_reported_without_internals(self):
        self.activator.outcome = ("refused", ["PROBE:site-a sql (status 200, rules [])", "CERTIFICATE:expired"])
        self.submit()
        self.run_once()
        self.assertEqual(("refused", ["CERTIFICATE", "PROBE"]), (self.result()["state"], self.result()["codes"]))

    def test_isolation_is_reported(self):
        self.activator.outcome = ("isolated", ["NOT_ADMITTED"])
        self.submit()
        self.run_once()
        self.assertEqual("isolated", self.result()["state"])


class Status(Base):
    """R4: what the setup API may offer, published by the host and by nobody else."""

    def status(self):
        return json.loads((self.volume / "results/status.json").read_text())

    def test_published_with_nothing_waiting(self):
        self.assertEqual([], self.run_once())
        status = self.status()
        self.assertEqual([], contracts.check("activation-status", status, {}))
        self.assertEqual(SITE["expectedActiveRevision"], status["activeRevision"])
        self.assertEqual(sorted(ORIGINS), [(o["address"], o["port"]) for o in status["origins"]])
        self.assertEqual(["web-standard"], [p["name"] for p in status["policies"]])
        self.assertEqual(["secret:trust/origin-a"], status["trustReferences"])
        self.assertIsNone(status["activeSite"])
        self.assertEqual(["status.json"], os.listdir(self.volume / "results"), "no temporary file is left")

    def test_readable_by_the_setup_identity_only_where_a_group_is_given(self):
        group = os.getgid()
        request_service.Service(self.volume, self.state, self.activator, reader_group=group).run_once()
        found = (self.volume / "results/status.json").stat()
        self.assertEqual((0o640, group), (found.st_mode & 0o777, found.st_gid))

    def test_reports_the_revision_after_an_activation(self):
        self.submit()
        self.run_once()
        self.assertEqual(SITE["revision"], self.status()["activeRevision"])
        self.assertEqual(SITE, self.status()["activeSite"])
        self.assertEqual([], contracts.check("activation-status", self.status(), {}))

    def test_unknown_revision_is_null(self):
        self.activator.revision = None
        self.run_once()
        self.assertIsNone(self.status()["activeRevision"])
        self.assertEqual([], contracts.check("activation-status", self.status(), {}))

    def test_a_link_in_its_place_is_replaced_not_followed(self):
        outside = self.tmp / "outside.json"
        outside.write_text("untouched")
        (self.volume / "results/status.json").symlink_to(outside)
        self.run_once()
        self.assertEqual("untouched", outside.read_text())
        self.assertFalse((self.volume / "results/status.json").is_symlink())

    def test_no_operation_can_take_its_name(self):
        self.assertIsNone(request_service.REQUEST_NAME.fullmatch("status.json"))


class Refused(Base):
    def test_stale_revision(self):
        self.submit()
        self.activator.revision = "revision-z"
        outcomes = self.run_once()
        self.assertEqual(["STALE_REVISION"], outcomes[0]["codes"])
        self.assertEqual([], self.activator.calls)

    def test_digest_mismatch(self):
        digest = self.candidate()
        path = self.volume / "candidates" / f"{digest[7:]}.json"
        path.write_bytes(path.read_bytes() + b" ")
        self.submit(digest)
        self.assert_refused("DIGEST_MISMATCH")

    def test_missing_candidate(self):
        self.submit("sha256:" + "0" * 64)
        self.assert_refused("CANDIDATE_UNREADABLE")

    def test_candidate_outside_the_contract(self):
        self.submit(self.candidate({**SITE, "command": "revert"}))
        self.assert_refused("CANDIDATE_INVALID")

    def test_candidate_built_on_another_revision(self):
        self.submit(self.candidate({**SITE, "expectedActiveRevision": "revision-z"}))
        self.assert_refused("REVISION_MISMATCH")

    def test_candidate_reusing_the_active_revision(self):
        self.submit(self.candidate({**SITE, "revision": SITE["expectedActiveRevision"]}))
        self.assert_refused("REVISION_MISMATCH")

    def test_origin_outside_the_approved_paths(self):
        other = json.loads(json.dumps(SITE))
        other["sites"][0]["origin"]["address"] = "198.51.100.200"
        self.submit(self.candidate(other))
        self.assert_refused("ORIGIN_NOT_APPROVED")

    def test_unknown_field(self):
        self.submit(command="revert")
        outcomes = self.run_once()
        self.assertEqual(["REQUEST_INVALID"], outcomes[0]["codes"])
        self.assertEqual([], self.activator.calls)

    def test_malformed_duplicate_key_and_deep_nesting(self):
        for raw in (b"{", b'{"operationId": "a", "operationId": "b"}', b"[" * 3000, b"\xff"):
            with self.subTest(raw=raw[:20]):
                self.submit(raw=raw)
                self.assertEqual("refused", self.run_once()[0]["state"])
                self.assertEqual([], self.activator.calls)

    def test_oversized_request_and_candidate(self):
        self.submit(raw=b" " * 5000)
        self.assertEqual(["REQUEST_UNREADABLE"], self.run_once()[0]["codes"])
        self.submit(self.candidate(raw=json.dumps(SITE).encode() + b" " * 300_000))
        self.assert_refused("CANDIDATE_UNREADABLE")

    def test_operation_id_must_match_the_file_name(self):
        self.submit(operationId="op-other-0001")
        self.assert_refused("OPERATION_MISMATCH")

    def test_symbolic_links_are_not_followed(self):
        outside = self.tmp / "outside.json"
        outside.write_text(json.dumps(SITE))
        digest = "sha256:" + hashlib.sha256(outside.read_bytes()).hexdigest()
        (self.volume / "candidates" / f"{digest[7:]}.json").symlink_to(outside)
        self.submit(digest)
        self.assert_refused("CANDIDATE_UNREADABLE")

    def test_linked_request_and_special_file(self):
        outside = self.tmp / "request.json"
        outside.write_text("{}")
        (self.volume / "requests" / f"{OP}.json").symlink_to(outside)
        os.mkfifo(self.volume / "requests" / "op-test-0002.json")
        self.assertEqual({"REQUEST_UNREADABLE"}, {o["codes"][0] for o in self.run_once()})
        self.assertTrue(outside.exists(), "only the link is removed")
        self.assertEqual([], self.activator.calls)

    def test_linked_folders_are_refused(self):
        elsewhere = self.tmp / "elsewhere"
        elsewhere.mkdir()
        for name in ("results", "candidates", "requests"):
            with self.subTest(folder=name):
                (self.volume / name).rmdir()
                (self.volume / name).symlink_to(elsewhere)
                with self.assertRaises(OSError):
                    self.run_once()
                (self.volume / name).unlink()
                (self.volume / name).mkdir()
        self.assertEqual([], os.listdir(elsewhere))

    def test_names_that_are_not_operation_ids_are_ignored(self):
        (self.volume / "requests" / ".hidden.json").write_text("{}")
        (self.volume / "requests" / "UPPER.json").write_text("{}")
        self.assertEqual([], self.run_once())
        # Left in place a stray *.json would retrigger the path unit for ever.
        self.assertEqual([".hidden.json"], os.listdir(self.volume / "requests"))

    def test_a_folder_posing_as_a_request_is_removed(self):
        outside = self.tmp / "keep"
        outside.mkdir()
        (outside / "file").write_text("x")
        for name in ("op-test-0003.json", "OTHER.json"):
            (self.volume / "requests" / name).mkdir()
            (self.volume / "requests" / name / "inner").symlink_to(outside)
        self.run_once()
        self.assertEqual([], os.listdir(self.volume / "requests"))
        self.assertTrue((outside / "file").exists())
        self.assertEqual([], self.activator.calls)


class Replay(Base):
    def test_same_payload_is_not_activated_again(self):
        request = self.submit()
        self.run_once()
        first = self.result()
        self.submit(request["draftDigest"])
        self.run_once()
        self.assertEqual(first, self.result())
        self.assertEqual(1, len(self.activator.calls))

    def test_changed_payload_is_a_conflict_and_keeps_the_first_result(self):
        self.submit()
        self.run_once()
        first = self.result()
        self.submit(self.candidate({**SITE, "revision": "revision-c"}))
        self.assertEqual(["OPERATION_CONFLICT"], self.run_once()[0]["codes"])
        self.assertEqual(first, self.result())
        self.assertEqual(1, len(self.activator.calls))

    def test_mismatched_request_cannot_overwrite_an_earlier_result(self):
        self.submit()
        self.run_once()
        first = self.result()
        self.submit(operationId="op-other-0001")
        self.assertEqual(["OPERATION_CONFLICT"], self.run_once()[0]["codes"])
        self.assertEqual(first, self.result())

    def test_concurrent_requests_publish_once(self):
        self.activator.delay = 0.2
        self.submit()
        self.submit(self.candidate({**SITE, "revision": "revision-c"}), op="op-test-0002")
        threads = [threading.Thread(target=self.run_once) for _ in range(2)]
        for thread in threads:
            thread.start()
        for thread in threads:
            thread.join()
        self.assertEqual(1, len(self.activator.calls))
        self.assertEqual({"applied", "refused"}, {self.result()["state"], self.result("op-test-0002")["state"]})


class Interrupted(Base):
    def crash(self, when):
        self.submit()
        self.activator.crash = when
        with self.assertRaises(Crash):
            self.run_once()
        self.activator.crash = None

    def test_death_during_activation_never_repeats_it(self):
        self.crash("before")
        self.run_once()
        self.assertEqual(1, len(self.activator.calls))
        self.assertEqual(("refused", ["INTERRUPTED"]), (self.result()["state"], self.result()["codes"]))

    def test_death_after_the_change_reports_what_is_running(self):
        self.crash("after")
        self.run_once()
        self.assertEqual(1, len(self.activator.calls))
        self.assertEqual("applied", self.result()["state"])

    def test_inconsistent_state_ends_isolated(self):
        self.activator.after_reconcile = "isolated"
        self.crash("before")
        self.run_once()
        self.assertEqual("isolated", self.result()["state"])

    def test_recovery_runs_even_if_the_request_file_is_gone(self):
        self.crash("after")
        (self.volume / "requests" / f"{OP}.json").unlink(missing_ok=True)
        self.run_once()
        self.assertEqual("applied", self.result()["state"])

    def test_death_before_the_result_is_written(self):
        self.submit()
        service = self.service()

        def die(*_):
            raise Crash()

        service._publish = die
        with self.assertRaises(Crash):
            service.run_once()
        self.run_once()
        self.assertEqual("applied", self.result()["state"])
        self.assertEqual(1, len(self.activator.calls))

    def test_activator_error_is_reconciled(self):
        def fail(document):
            self.activator.calls.append(document["revision"])
            raise OSError("docker unavailable")

        self.activator.activate = fail
        self.submit()
        self.run_once()
        self.assertEqual(("refused", ["ACTIVATION_FAILED"]), (self.result()["state"], self.result()["codes"]))
        self.assertEqual(1, len(self.activator.reconciled))


class Launched(unittest.TestCase):
    def test_an_activation_from_the_volume_keeps_the_inventory_snapshot_rollback_needs(self):
        with mock.patch("activate.Controller") as controller, \
                mock.patch.object(request_service.Service, "run_once", return_value=[]), \
                contextlib.redirect_stdout(io.StringIO()):
            arguments = [part for name in ("volume", "state", "appliance-state", "gateway-state", "secrets",
                                           "public-key", "readiness") for part in (f"--{name}", "x")]
            self.assertEqual(0, request_service.main([*arguments, "--bundle", "x"]))
        self.assertTrue(callable(controller.call_args.kwargs.get("snapshot")))
        self.assertTrue(callable(controller.call_args.kwargs.get("judge")))


if __name__ == "__main__":
    unittest.main()
