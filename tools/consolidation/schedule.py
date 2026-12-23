#!/usr/bin/env python3
"""Scheduled maintenance reconciliation (FR-009-11, CON-11; T032 GREEN).

Reconcile durable operation state before any retry after overlap, termination or
host restart, so one effective update is made and the 005 and 008 cadence holds.

T031 RED: declared, not implemented yet.
"""


class ScheduleError(Exception):
    """Raised when durable state cannot be reconciled safely."""


def reconcile(operations, terminated_at, restarted_at):
    """Return the reconciled state: the number of effective updates and whether a retry
    may proceed. Must never count an operation twice."""
    raise NotImplementedError("reconcile is not implemented (T032)")
