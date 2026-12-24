"""Clock-driven checks for rule updates (FR-008-03, RULE-03).

    initial(start) -> state
    step(state, moment, settings, fetch) -> (state, effects)
    evidence_age(state, moment) -> seconds since the last successful catalogue refresh, or None

`fetch(action, moment)` returns an outcome: {"status": "ok", "digest": ...}, {"status": "timeout"},
{"status": "error"} or {"status": "rate-limited", "retryAfterSeconds": n}. The scheduler calls it
only for online settings; a disconnected installation makes no call at all.

Rules:
  - a success moves the next due time to one interval after that success; nothing is replayed
    for a missed period, so one catch-up call happens after an outage;
  - a failure, a timeout or a rate limit never advances the last success or moves the next due
    time; a rate limit defers the next attempt by Retry-After;
  - a failure defers the next attempt by exponential backoff from one minute, with deterministic
    jitter of up to a fifth, capped at the six-hour interval (review.md H-13, input 7). A success
    clears the backoff. A Retry-After reply is honoured and is not counted as a failure;
  - a catalogue whose digest differs from the last seen one emits "evaluate" at that tick. The
    first observation is recorded and not evaluated as a change;
  - the state is plain JSON, so a restart resumes from it without repeating a success.
"""
import hashlib
from datetime import datetime, timedelta, timezone

STAMP = "%Y-%m-%dT%H:%M:%SZ"
POLICY, REFRESH = "policy-check", "catalogue-refresh"
BACKOFF_BASE = timedelta(minutes=1)
BACKOFF_CAP = timedelta(hours=6)


def stamp(moment):
    return moment.strftime(STAMP)


def parse(text):
    return datetime.strptime(text, STAMP).replace(tzinfo=timezone.utc)


def initial(start):
    return {
        "nextPolicyCheckAt": stamp(start),
        "nextCatalogueRefreshAt": stamp(start),
        "lastPolicySuccess": None,
        "lastCatalogueSuccess": None,
        "catalogueDigest": None,
        "notBefore": {},
        "failures": {},
    }


def retry_delay(action, failures, moment):
    """Exponential backoff from one minute, with deterministic jitter, capped at six hours."""
    nominal = min(BACKOFF_CAP, BACKOFF_BASE * (2 ** (min(failures, 16) - 1)))
    seed = hashlib.sha256(f"{action}|{failures}|{stamp(moment)}".encode()).digest()
    jitter = nominal * (seed[0] / 256) / 5
    return min(BACKOFF_CAP, nominal + jitter)


def step(state, moment, settings, fetch, actions=(POLICY, REFRESH)):
    """`actions` limits a run to the jobs its caller owns: the 008 timer runs only the catalogue refresh."""
    if settings["connection"] == "disconnected":
        return state, []
    state = {**state, "notBefore": dict(state.get("notBefore", {})), "failures": dict(state.get("failures", {}))}
    effects = []
    now = stamp(moment)
    schedule = settings["schedule"]
    jobs = (
        (POLICY, "nextPolicyCheckAt", timedelta(minutes=schedule["policyCheckMinutes"])),
        (REFRESH, "nextCatalogueRefreshAt", timedelta(hours=schedule["catalogueRefreshHours"])),
    )
    for action, due_key, interval in jobs:
        if action not in actions or now < state[due_key]:
            continue
        if action in state["notBefore"] and now < state["notBefore"][action]:
            continue
        outcome = fetch(action, moment)
        status = outcome["status"]
        if status == "ok":
            state[due_key] = stamp(moment + interval)
            state["notBefore"].pop(action, None)
            state["failures"].pop(action, None)
            if action == POLICY:
                state["lastPolicySuccess"] = now
                effects.append("policy-success")
            else:
                previous = state["catalogueDigest"]
                state["lastCatalogueSuccess"] = now
                state["catalogueDigest"] = outcome["digest"]
                effects.append("catalogue-success")
                if previous is not None and previous != outcome["digest"]:
                    effects += ["catalogue-changed", "evaluate"]
        elif status == "rate-limited":
            state["notBefore"][action] = stamp(moment + timedelta(seconds=outcome["retryAfterSeconds"]))
            effects.append("rate-limited")
        else:
            failures = state["failures"].get(action, 0) + 1
            state["failures"][action] = failures
            delay = retry_delay(action, failures, moment)
            state["notBefore"][action] = stamp(moment + delay)
            effects.append(f"{action}-failure")
    return state, effects


INCOMPLETE_AFTER = timedelta(hours=24)


def freshness(state, moment):
    """VUL-10: "never-synchronised", "current", or "incomplete" once 24 hours (inclusive) have passed
    since the last successful catalogue refresh. A failed refresh never moves that instant."""
    last = state.get("lastCatalogueSuccess")
    if last is None:
        return "never-synchronised"
    return "incomplete" if moment - parse(last) >= INCOMPLETE_AFTER else "current"


def evidence_age(state, moment):
    last = state.get("lastCatalogueSuccess")
    if last is None:
        return None
    return int((moment - parse(last)).total_seconds())
