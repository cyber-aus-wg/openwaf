"""T009 (RULE-03, FR-008-03): controlled UTC clock for the policy check and the catalogue refresh.

The clock, the fake provider and every scripted outcome are local; no test contacts a network.
Expected counts come from tests/fixtures/rule-updates/clock/*.json, written by hand.
"""
import json
import sys
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/rule_updates"))
import scheduler  # noqa: E402

FIX = ROOT / "tests/fixtures/rule-updates"
TIMELINE = json.loads((FIX / "clock/timeline.json").read_text())
EXPECTED = json.loads((FIX / "clock/expected.json").read_text())
SETTINGS = json.loads((FIX / "settings/default.json").read_text())
DISCONNECTED = json.loads((FIX / "settings/disconnected.json").read_text())
START = datetime.strptime(TIMELINE["start"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def stamp(moment):
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


class Provider:
    """Scripted fake provider. Records every call; makes no external connection."""

    def __init__(self, script=None):
        self.calls = []
        self.script = script or (lambda action, moment: {"status": "ok", "digest": "sha256:a"})

    def __call__(self, action, moment):
        self.calls.append((action, moment))
        return self.script(action, moment)

    def count(self, action, outcome="ok"):
        return sum(1 for name, _ in self.calls if name == action)


def simulate(hours, settings, provider, state=None, start=START, restart_at=None):
    state = state if state is not None else scheduler.initial(start)
    moment, end, log = start, start + timedelta(hours=hours), []
    tick = timedelta(seconds=TIMELINE["tickSeconds"])
    while moment < end:
        if restart_at is not None and moment == restart_at:
            state = json.loads(json.dumps(state))  # the process restarts: only the saved state survives
        state, effects = scheduler.step(state, moment, settings, provider)
        log.append((moment, effects))
        moment += tick
    return state, log


class Clock(unittest.TestCase):
    def test_24_hours_give_the_hand_computed_policy_checks_and_refreshes(self):
        provider = Provider()
        simulate(TIMELINE["horizonHours"], SETTINGS, provider)
        self.assertEqual(provider.count("policy-check"), EXPECTED["policyChecksIn24Hours"])
        self.assertEqual(provider.count("catalogue-refresh"), EXPECTED["catalogueRefreshesIn24Hours"])

    def test_the_first_check_and_refresh_are_due_at_the_start(self):
        provider = Provider()
        simulate(0.1, SETTINGS, provider)
        self.assertIn(("policy-check", START), provider.calls)
        self.assertIn(("catalogue-refresh", START), provider.calls)

    def test_missed_checks_during_an_outage_give_one_catch_up_and_no_burst(self):
        outage_start = datetime.strptime(EXPECTED["missedChecks"]["outageStart"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
        outage_end = datetime.strptime(EXPECTED["missedChecks"]["outageEnd"], "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)

        def script(action, moment):
            if outage_start <= moment < outage_end:
                return {"status": "timeout"}
            return {"status": "ok", "digest": "sha256:a"}

        provider = Provider(script)
        state, log = simulate(4, SETTINGS, provider)
        during = [e for m, e in log if outage_start <= m < outage_end]
        self.assertTrue(all("policy-success" not in e for e in during), "a failed check must not count as success")
        # The first attempt after recovery is the first moment the backoff allows (review.md H-13),
        # so it is not necessarily at outage_end; it must be one catch-up and not before recovery.
        catch_up = [m for m, e in log if "policy-success" in e and m >= outage_end]
        self.assertTrue(catch_up, "a catch-up check happens after recovery")
        self.assertLess(catch_up[0], START + timedelta(hours=4), "the catch-up falls inside the window")
        self.assertEqual(len(set(catch_up)), len(catch_up), "no burst: no two checks at one instant")
        in_outage = [m for a, m in provider.calls if a == "catalogue-refresh" and outage_start <= m < outage_end]
        self.assertEqual(in_outage, [], "no catalogue refresh is due inside the outage")
        # 4 hours from 00:00: one refresh at 00:00, the next due at 06:00 (outside this window).
        self.assertEqual(provider.count("catalogue-refresh"), 1)


class Outcomes(unittest.TestCase):
    def test_unchanged_replies_are_successes_without_a_new_effect(self):
        provider = Provider(lambda action, moment: {"status": "ok", "digest": "sha256:a"})
        _, log = simulate(24, SETTINGS, provider)
        self.assertEqual(provider.count("catalogue-refresh"), 4, "positive control: the replies were used")
        effects = [e for _, es in log for e in es]
        self.assertNotIn("evaluate", effects)
        self.assertNotIn("catalogue-changed", effects)

    def test_a_changed_listing_triggers_evaluation_at_that_tick(self):
        change = START + timedelta(hours=6)

        def script(action, moment):
            return {"status": "ok", "digest": "sha256:a" if moment < change else "sha256:b"}

        _, log = simulate(18, SETTINGS, Provider(script))
        at_change = dict(log)[change]
        self.assertIn("evaluate", at_change)
        self.assertNotIn("evaluate", dict(log)[change + timedelta(hours=6)])

    def test_rate_limiting_defers_the_next_policy_check_until_retry_after(self):
        limited = START

        def script(action, moment):
            if action == "policy-check" and moment == limited:
                return {"status": "rate-limited", "retryAfterSeconds": 1800}
            return {"status": "ok", "digest": "sha256:a"}

        provider = Provider(script)
        simulate(1, SETTINGS, provider)
        policy_moments = [m for a, m in provider.calls if a == "policy-check"]
        self.assertEqual(policy_moments[1], limited + timedelta(seconds=1800))

    def test_timeout_never_advances_the_last_success_or_moves_the_due_time(self):
        provider = Provider(lambda action, moment: {"status": "timeout"})
        state, _ = simulate(0.5, SETTINGS, provider)
        self.assertIsNone(state.get("lastPolicySuccess"))
        self.assertIsNone(state.get("lastCatalogueSuccess"))
        self.assertEqual(state["nextPolicyCheckAt"], stamp(START), "a failure leaves the check due, not rescheduled")


class Restart(unittest.TestCase):
    def test_a_restart_neither_repeats_nor_loses_a_due_check(self):
        provider = Provider()
        simulate(TIMELINE["horizonHours"], SETTINGS, provider, restart_at=START + timedelta(hours=12, seconds=30))
        self.assertEqual(provider.count("policy-check"), EXPECTED["policyChecksIn24Hours"])
        self.assertEqual(provider.count("catalogue-refresh"), EXPECTED["catalogueRefreshesIn24Hours"])


class Backoff(unittest.TestCase):
    """Retry policy decided in review.md H-13 input 7 (FR-008-03): exponential backoff with jitter
    from one minute, capped at the six-hour interval; a failing source is never contacted more
    often than the cap allows. Red against the code that retried at every tick."""

    CAP = timedelta(hours=6)

    def failing_gaps(self, hours):
        provider = Provider(lambda action, moment: {"status": "error"} if action == "catalogue-refresh"
                            else {"status": "ok", "digest": "sha256:a"})
        simulate(hours, SETTINGS, provider)
        moments = [m for a, m in provider.calls if a == "catalogue-refresh"]
        return moments, [b - a for a, b in zip(moments, moments[1:])]

    def test_positive_control_the_failing_source_is_contacted(self):
        moments, _ = self.failing_gaps(1)
        self.assertGreater(len(moments), 1)

    def test_a_failing_source_is_not_contacted_at_every_tick(self):
        moments, _ = self.failing_gaps(24)
        self.assertLess(len(moments), 24 * 60 // 10, "retries must back off, not occur every 60 s tick")

    def test_the_first_retry_waits_at_least_one_minute(self):
        _, gaps = self.failing_gaps(1)
        self.assertGreaterEqual(gaps[0], timedelta(minutes=1))

    def test_the_gaps_grow_with_consecutive_failures_and_never_exceed_the_cap(self):
        _, gaps = self.failing_gaps(48)
        self.assertGreaterEqual(max(gaps), timedelta(hours=1), "the gap must grow, not stay at one minute")
        self.assertLessEqual(max(gaps), self.CAP)
        self.assertEqual(gaps[-1], self.CAP, "after enough failures the gap sits at the cap")

    def test_a_success_ends_the_backoff(self):
        recover = START + timedelta(hours=2)

        def script(action, moment):
            if action == "catalogue-refresh" and moment < recover:
                return {"status": "error"}
            return {"status": "ok", "digest": "sha256:a"}

        provider = Provider(script)
        simulate(14, SETTINGS, provider)
        after = [m for a, m in provider.calls if a == "catalogue-refresh" and m >= recover]
        self.assertLessEqual(after[0] - recover, self.CAP, "the next attempt after recovery is within the cap")
        self.assertEqual(after[1] - after[0], self.CAP, "normal six-hour interval again")

    def test_the_jitter_is_deterministic_for_the_same_inputs(self):
        first = self.failing_gaps(12)[1]
        second = self.failing_gaps(12)[1]
        self.assertEqual(first, second)


class Freshness(unittest.TestCase):
    """VUL-10 (work order in specs/control-matrix.json): the feed is incomplete after 24 hours
    without a successful synchronisation. The threshold is read as reached at exactly 24 hours
    (the stricter reading). Red against a stub that returns no verdict."""

    def state_at(self, last):
        return {**scheduler.initial(last), "lastCatalogueSuccess": stamp(last)}

    def test_boundary_one_second_before_is_current(self):
        last = START
        self.assertEqual(scheduler.freshness(self.state_at(last), last + timedelta(hours=24) - timedelta(seconds=1)), "current")

    def test_exactly_at_24_hours_is_incomplete(self):
        last = START
        self.assertEqual(scheduler.freshness(self.state_at(last), last + timedelta(hours=24)), "incomplete")

    def test_one_second_after_24_hours_is_incomplete(self):
        last = START
        self.assertEqual(scheduler.freshness(self.state_at(last), last + timedelta(hours=24, seconds=1)), "incomplete")

    def test_failed_refreshes_never_reset_the_clock(self):
        provider = Provider(lambda action, moment: {"status": "error"} if action == "catalogue-refresh"
                            else {"status": "ok", "digest": "sha256:a"})
        state = self.state_at(START)
        state, _ = simulate(25, SETTINGS, provider, state=state)
        self.assertEqual(state["lastCatalogueSuccess"], stamp(START))
        self.assertEqual(scheduler.freshness(state, START + timedelta(hours=25)), "incomplete")

    def test_no_synchronisation_yet_is_reported_as_never_synchronised(self):
        self.assertEqual(scheduler.freshness(scheduler.initial(START), START), "never-synchronised")


class Disconnected(unittest.TestCase):
    def test_no_external_call_and_the_evidence_age_is_shown(self):
        imported = START - timedelta(hours=36)
        state = {**scheduler.initial(imported), "lastCatalogueSuccess": stamp(imported),
                 "lastPolicySuccess": stamp(imported)}
        control = Provider()
        simulate(24, SETTINGS, control, state=dict(state))
        self.assertGreater(len(control.calls), 0, "positive control: the same clock calls an online provider")
        provider = Provider()
        simulate(24, DISCONNECTED, provider, state=state)
        self.assertEqual(provider.calls, [])
        self.assertEqual(scheduler.evidence_age(state, START), 36 * 3600)


if __name__ == "__main__":
    unittest.main()
