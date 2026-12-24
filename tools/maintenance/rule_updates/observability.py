"""Rule-update outcomes as 004 events (FR-008-15, RULE-15).

    refresh_events(status, now) -> events
    activation_event(result, release, now) -> event
    record(folder, events)

Events use the shared event schema with source "maintenance" and are appended to events.log beside the
rule-update state, readable by the owner only. The file is the local record; 004 delivers it once the
host forwards it (that mount is 001 and 004 work). Only outcome codes, the collection, a version and
times are written: no address, path, fingerprint, request content or site exclusion.

An event is written once. Each refresh attempt is its own event; a candidate outcome is written once
per version, outcome and reason; a stale catalogue once a day.
"""
import hashlib
import json
import os
import re
from pathlib import Path

LOG = "events.log"
NAME = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")


def _event(action, result, reason, target, time, *identity):
    ident = "rul-" + hashlib.sha256("|".join((action, result, reason, target, *identity)).encode()).hexdigest()[:16]
    word = reason.lower()
    return {"schemaVersion": "1.0.0", "eventId": ident, "correlationId": ident, "time": time,
            "source": "maintenance", "kind": "release", "actor": "rule-updates",
            "target": target if NAME.fullmatch(target) else "owasp-crs", "action": action, "result": result,
            "activeRevision": "unrecorded", "reason": word if NAME.fullmatch(word) else "error"}


def refresh_events(status, now):
    events = []
    attempted = status["lastAttemptAt"]
    if attempted:
        error = status["lastError"]
        events.append(_event("rule-refresh", "failed" if error else "succeeded", error or "completed",
                             "owasp-crs", attempted, attempted))
    candidate = status["candidate"]
    if candidate:
        held = candidate["state"] == "PendingApproval"
        events.append(_event("rule-candidate", "succeeded" if held else "failed",
                             "pending-approval" if held else candidate["reason"],
                             f"owasp-crs-{candidate['version']}", now, candidate.get("identity", "")))
    if status["freshness"] != "current":
        events.append(_event("rule-freshness", "failed", status["freshness"], "owasp-crs", now, now[:10]))
    return events


def activation_event(result, release, now):
    return _event("rule-activation", "failed", result, f"owasp-crs-{release or 'none'}", now, now)


def record(folder, events):
    path = Path(folder) / LOG
    seen = set()
    if path.exists():
        seen = {json.loads(line)["eventId"] for line in path.read_text().splitlines() if line}
    fresh = [e for e in events if e["eventId"] not in seen]
    if not fresh:
        return
    handle = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o600)
    try:
        os.write(handle, "".join(json.dumps(e, sort_keys=True) + "\n" for e in fresh).encode())
        os.fsync(handle)
    finally:
        os.close(handle)
