#!/usr/bin/env python3
"""Turn 005 maintenance job and feed state into release events (FR-004-01, FR-004-02, FR-004-06).

    maintenance_jobs.py STATE_DIR OUTPUT_DIR

Reads STATE_DIR/*.job.json and STATE_DIR/feeds/*.json, read-only, and appends one event
for each last attempt not yet recorded. The state keeps only the last attempt, so runs
between two passes are not visible here; job.py counts them as skipped runs. The state
files name no revision, so activeRevision is "unrecorded". Only the attempt time, the
job or source name, the outcome and a reason code leave this file; the feed location and
every other field are never copied.
"""
import hashlib
import json
import os
import re
import sys
from pathlib import Path

NAME = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")
STAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")
STATE = "maintenance.state"
LOG = "maintenance.log"


def sources(state_dir):
    """(kind, name, path) for each state file, in a stable order."""
    for path in sorted(state_dir.glob("*.job.json")):
        yield "job", path.name[:-len(".job.json")], path
    for path in sorted((state_dir / "feeds").glob("*.json")):
        yield "feed", path.stem, path


def convert(kind, name, record):
    """One state record as an event; None if it is unusable."""
    try:
        attempt = record["lastAttemptAt"]
        error = record.get("lastError")
        if kind == "job":
            target, action, ok = name, f"{name}-run", record["result"] == "ok"
        else:
            target, action, ok = record["source"], "feed-refresh", not error
        if not (STAMP.fullmatch(attempt) and NAME.fullmatch(target)):
            return None
    except (KeyError, TypeError, AttributeError):
        return None
    if ok:
        reason = "completed"
    else:
        reason = str(error).lower() if error else "error"
        if not NAME.fullmatch(reason):
            reason = "error"
    ident = "mnt-" + hashlib.sha256(f"{kind}|{name}|{attempt}".encode()).hexdigest()[:16]
    return {"schemaVersion": "1.0.0", "eventId": ident, "correlationId": ident, "time": attempt,
            "source": "maintenance", "kind": "release", "actor": "maintenance-job", "target": target,
            "action": action, "result": "succeeded" if ok else "failed",
            "activeRevision": "unrecorded", "reason": reason}


def load_seen(output):
    try:
        return json.loads((output / STATE).read_text())
    except (FileNotFoundError, ValueError):
        return {}


def step(state_dir, output_dir):
    """Append events for new attempts. Returns the number appended."""
    output = Path(output_dir)
    seen = load_seen(output)
    events = []
    for kind, name, path in sources(Path(state_dir)):
        key = f"{kind}:{name}"
        try:
            record = json.loads(path.read_text())
        except (OSError, ValueError):
            record = None
        event = convert(kind, name, record) if isinstance(record, dict) else None
        if event is None:
            print(f"openwaf-maintenance-adapter: unusable state skipped: {path.name}", file=sys.stderr,
                  flush=True)
            continue
        if seen.get(key) == event["time"]:
            continue
        events.append(event)
        seen[key] = event["time"]
    if events:
        with open(output / LOG, "a", encoding="utf-8") as handle:
            handle.write("".join(json.dumps(e, separators=(",", ":")) + "\n" for e in events))
    temporary = output / (STATE + ".tmp")
    temporary.write_text(json.dumps(seen, sort_keys=True))
    os.replace(temporary, output / STATE)
    return len(events)


def main(argv):
    os.umask(0o022)  # the forwarder reads the events as a different user
    state_dir, output_dir = argv
    if not Path(state_dir).is_dir():
        print(f"ERROR {state_dir} is not a directory", file=sys.stderr)
        return 2
    step(state_dir, output_dir)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
