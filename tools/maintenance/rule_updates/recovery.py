"""Rule activation judged by behaviour, with recovery and alerts (FR-008-10, RULE-10).

    activate(folder, host, observe, request, eligible, revocations, *, now, ...)
    resume(folder, host, observe, eligible, revocations, *, now, ...)

005 activation already reapplies, reverts and resumes, and asks the host whether the loaded release
is good. This adds what "good" means for a rule update: the loaded digest matches and three writes
through the gateway show 1, 0, 1 origin receipts (control, denied, control). `observe(step, marked)`
is supplied by the site: an authorised canary or test endpoint, never a replayed customer write. It
returns {"status", "dispatched", "originReceipts"}. An observation that cannot be made is a failure.

A wrong digest or a failed proof closes the routes at once, before 005 decides what to apply next, so
no unproven revision is left serving between two steps. Every proof is appended to proofs.jsonl and
every revert or isolation to alerts.jsonl (and as a 004 event), all beside the 005 state and readable by the owner only.
"""
import json
import os
from pathlib import Path

import activation
import observability

STEPS = (("control-before", False), ("denied", True), ("control-after", False))
FIELDS = ("status", "dispatched", "originReceipts")


def _append(folder, name, record):
    handle = os.open(Path(folder) / name, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(handle, (json.dumps(record, sort_keys=True) + "\n").encode())
        os.fsync(handle)
    finally:
        os.close(handle)


def _expected(marked, seen):
    if marked:
        return (seen["status"], seen["dispatched"], seen["originReceipts"]) == (403, False, 0)
    return 200 <= seen["status"] < 300 and seen["dispatched"] is True and seen["originReceipts"] == 1


def prove(observe):
    """Return (passed, steps). All three steps are attempted so the record shows what happened."""
    passed, steps = True, []
    for step, marked in STEPS:
        try:
            seen = observe(step, marked)
            record = {key: seen[key] for key in FIELDS}
            passed = _expected(marked, record) and passed
        except Exception as error:  # any failure to observe is a failed proof, never a pass
            record, passed = {"error": type(error).__name__}, False
        steps.append({"step": step, **record})
    return passed, steps


class ProvenHost:
    """The 001 host operations, with check() and observe() tied to the behaviour proof."""

    def __init__(self, folder, host, observe, now):
        self._folder, self._host, self._observer, self._now = folder, host, observe, now
        self._applied = None

    def __getattr__(self, name):
        return getattr(self._host, name)

    def apply(self, manifest):
        self._applied = manifest
        self._host.apply(manifest)

    def observe(self):
        loaded = self._host.observe()
        if self._applied and loaded != {c["id"]: c["digest"] for c in self._applied["components"]}:
            _append(self._folder, "proofs.jsonl", {"time": self._now(), "release": self._applied["release"],
                                                   "result": "Failed", "steps": [], "reason": "LOADED_DIGEST"})
            self._host.isolate()
        return loaded

    def check(self):
        passed, steps = prove(self._observer) if self._host.check() else (False, [])
        _append(self._folder, "proofs.jsonl",
                {"time": self._now(), "release": self._applied and self._applied["release"],
                 "result": "Passed" if passed else "Failed", "steps": steps})
        if not passed:
            self._host.isolate()
        return passed


def _alert(folder, result, operation, now):
    if result.get("result") in ("reverted", "isolated"):
        _append(folder, "alerts.jsonl", {"time": now(), "operation": operation, "result": result["result"],
                                         "release": result.get("release")})
        observability.record(folder, [observability.activation_event(result["result"], result.get("release"),
                                                                     now())])
    return result


def activate(folder, host, observe, request, eligible, revocations, *, now, fault=lambda point: None,
             trusted_time=None):
    result = activation.request_activation(folder, ProvenHost(folder, host, observe, now), request,
                                           eligible, revocations, fault=fault, trusted_time=trusted_time)
    return _alert(folder, result, request["operation"], now)


def resume(folder, host, observe, eligible, revocations, *, now, fault=lambda point: None, trusted_time=None):
    result = activation.resume_activation(folder, ProvenHost(folder, host, observe, now), eligible,
                                          revocations, fault=fault, trusted_time=trusted_time)
    return _alert(folder, result, None, now)
