#!/usr/bin/env python3
"""Scheduled maintenance reconciliation (FR-009-11, CON-11; T032 GREEN).

Reconcile durable operation state before any retry after overlap, termination or
host restart, so one effective update is made and the 005 and 008 cadence holds.

T031 RED recorded against the stub. The decision is made here from durable records only; the 005
and 008 host jobs do not call it, and their timers are not installed (001).
"""


class ScheduleError(Exception):
    """Raised when durable state cannot be reconciled safely."""


STATES = ("requested", "running", "completed", "failed")


def reconcile(operations, terminated_at, restarted_at):
    """Reconcile the durable operation records left by an overlap, termination or restart.

    operations: records {"operationId", "kind", "origin", "state", "effectiveUpdates",
    optional "candidateDigest"}. Records with one (kind, candidateDigest) ask for one update.
    Stamps are UTC "%Y-%m-%dT%H:%M:%SZ" text, or None when the job was not terminated.

    Returns {"effectiveUpdates", "retryAllowed", "retryOperationIds"}: how many updates will
    have taken effect once, and which operation identifiers may be retried, one per pending
    update. A retry reuses the identifier so the destination can refuse a duplicate. A record
    with an unknown outcome, or one still running in a job that was not terminated, blocks
    every retry. Contradictory records and an update applied twice raise ScheduleError.
    """
    if terminated_at and restarted_at and restarted_at < terminated_at:
        raise ScheduleError("the host restart is earlier than the termination")
    kinds, updates, blocked = {}, {}, False
    for record in operations:
        identifier, kind, state = record["operationId"], record["kind"], record["state"]
        if state not in STATES:
            raise ScheduleError(f"{identifier}: unknown state {state!r}")
        key = (kind, record.get("candidateDigest"))
        if kinds.setdefault(identifier, key) != key:
            raise ScheduleError(f"{identifier}: records disagree on what the operation does")
        applied = record.get("effectiveUpdates")
        if type(applied) is not int or applied < 0 or (state == "running" and not terminated_at):
            blocked = True
        entry = updates.setdefault(key, {"applied": {}, "records": []})
        if type(applied) is int:
            entry["applied"][identifier] = max(applied, entry["applied"].get(identifier, 0))
        entry["records"].append(record)

    effective, retry = 0, []
    for key, entry in updates.items():
        total = sum(entry["applied"].values())
        if total > 1:
            raise ScheduleError(f"{key[0]}: the update took effect {total} times")
        effective += 1
        if total == 0:
            running = [r for r in entry["records"] if r["state"] == "running"]
            retry.append((running or entry["records"])[0]["operationId"])
    if blocked:
        effective = sum(1 for e in updates.values() if sum(e["applied"].values()) == 1)
        retry = []
    return {"effectiveUpdates": effective, "retryAllowed": bool(retry), "retryOperationIds": retry}
