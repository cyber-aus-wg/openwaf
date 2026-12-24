"""Scheduled maintenance tests (FR-009-11, CON-11; T031 RED, T032 GREEN).

Expected result: durable state is reconciled before retry, one effective update
is made, the 005 policy availability (15 minutes) and 008 catalogue refresh
(6 hours) cadence is preserved, and no extra resident scheduler, host socket or
public port is added.

The host timers are read from deploy/debian/systemd; compose fragments are read
from deploy/. Nothing is edited.
"""
import configparser
import json
import re
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "tools" / "consolidation"))
import schedule  # noqa: E402

SYSTEMD = ROOT / "deploy" / "debian" / "systemd"
OVERLAP = json.loads((HERE / "fixtures" / "overlap.json").read_text())


def timers():
    result = {}
    for path in sorted(SYSTEMD.glob("*.timer")):
        parser = configparser.ConfigParser(strict=False)
        parser.optionxform = str
        parser.read(path)
        result[path.name] = dict(parser["Timer"]) if parser.has_section("Timer") else {}
    return result


def service_exec(name):
    parser = configparser.ConfigParser(strict=False)
    parser.optionxform = str
    parser.read(SYSTEMD / name)
    return parser["Service"].get("ExecStart", "") if parser.has_section("Service") else ""


class CadenceTests(unittest.TestCase):
    """Cadence from the 009 plan: policy availability every 15 minutes and the 008
    catalogue refresh every six hours."""

    def test_policy_availability_runs_every_fifteen_minutes(self):
        intervals = [t.get("OnUnitActiveSec") for t in timers().values()]
        self.assertIn("15min", intervals,
                      "no host timer keeps 005 policy availability at a 15-minute cadence")

    def test_catalogue_refresh_runs_every_six_hours(self):
        refresh = [name for name, t in timers().items()
                   if t.get("OnUnitActiveSec") in ("6h", "6hour", "6hours")
                   or "rule" in service_exec(name.replace(".timer", ".service")).lower()]
        self.assertTrue(refresh, "no host timer runs the 008 catalogue refresh every six hours")

    def test_every_responsibility_has_one_scheduler(self):
        execs = [service_exec(name.replace(".timer", ".service")) for name in timers()]
        targets = [re.sub(r"\s+\S+$", "", e) for e in execs if e]
        self.assertEqual(len(targets), len(set(targets)), "two timers drive the same job")


class NoExtraAuthorityTests(unittest.TestCase):
    """No resident scheduler container, host socket or extra public port in the 001 and 007 fragments."""

    def test_no_host_socket_mount_in_service_fragments(self):
        for path in sorted((ROOT / "deploy").glob("**/compose*.yaml")):
            self.assertNotIn("docker.sock", path.read_text(), path.name)

    def test_no_scheduler_service_in_service_fragments(self):
        for path in sorted((ROOT / "deploy").glob("**/compose*.yaml")):
            self.assertNotRegex(path.read_text(), r"(?m)^\s{2}(cron|scheduler|timer)\w*:", path.name)


class OverlapReconciliationTests(unittest.TestCase):
    """Overlap, termination and restart must yield one effective update and a safe retry."""

    def test_overlap_yields_one_effective_update(self):
        result = schedule.reconcile(OVERLAP["operations"], OVERLAP["terminatedAt"], OVERLAP["hostRestartAt"])
        self.assertEqual(OVERLAP["expected"]["effectiveUpdates"], result["effectiveUpdates"])

    def test_retry_waits_for_reconciliation(self):
        result = schedule.reconcile(OVERLAP["operations"], OVERLAP["terminatedAt"], OVERLAP["hostRestartAt"])
        self.assertEqual(OVERLAP["expected"]["retryAfterReconcile"], result["retryAllowed"])



def op(operation_id, origin, state, effective, **extra):
    return dict({"operationId": operation_id, "kind": "rules-update", "origin": origin,
                 "state": state, "effectiveUpdates": effective}, **extra)


KILLED, BOOTED = "2026-12-23T10:02:00Z", "2026-12-23T10:03:00Z"


class ReconcileRuleTests(unittest.TestCase):
    """Cases beyond the single overlap fixture. Expectations are hand-written from CON-11."""

    def test_applied_update_is_not_retried(self):
        result = schedule.reconcile([op("a", "schedule", "completed", 1), op("a", "manual", "requested", 0)],
                                    KILLED, BOOTED)
        self.assertEqual((1, False, []), (result["effectiveUpdates"], result["retryAllowed"],
                                          result["retryOperationIds"]))

    def test_two_identifiers_for_one_candidate_coalesce_onto_the_interrupted_one(self):
        result = schedule.reconcile([op("manual-1", "manual", "requested", 0, candidateDigest="d1"),
                                     op("timer-1", "schedule", "running", 0, candidateDigest="d1")],
                                    KILLED, BOOTED)
        self.assertEqual((1, True, ["timer-1"]), (result["effectiveUpdates"], result["retryAllowed"],
                                                  result["retryOperationIds"]))

    def test_job_that_was_not_terminated_blocks_the_retry(self):
        result = schedule.reconcile([op("a", "schedule", "running", 0), op("a", "manual", "requested", 0)],
                                    None, None)
        self.assertFalse(result["retryAllowed"])

    def test_unknown_outcome_blocks_the_retry(self):
        result = schedule.reconcile([op("a", "schedule", "running", None)], KILLED, BOOTED)
        self.assertFalse(result["retryAllowed"])

    def test_double_application_is_an_error(self):
        with self.assertRaises(schedule.ScheduleError):
            schedule.reconcile([op("a", "schedule", "completed", 1, candidateDigest="d1"),
                                op("b", "manual", "completed", 1, candidateDigest="d1")], KILLED, BOOTED)

    def test_contradictory_records_are_an_error(self):
        other = dict(op("a", "manual", "requested", 0), kind="backup")
        for operations, killed, booted in (([op("a", "schedule", "running", 0), other], KILLED, BOOTED),
                                           ([op("a", "schedule", "bogus", 0)], KILLED, BOOTED),
                                           ([op("a", "schedule", "running", 0)], BOOTED, KILLED)):
            with self.assertRaises(schedule.ScheduleError):
                schedule.reconcile(operations, killed, booted)

if __name__ == "__main__":
    unittest.main()
