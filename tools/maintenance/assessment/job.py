#!/usr/bin/env python3
"""Run one scheduled maintenance job under a lock with bounded retries.

    job.py STATE.json --interval-hours N --retries N -- command ...

The state file keeps the last attempt, last success and runs that did not happen;
STATE.json.locked lists the times a run found the lock held.
"""
import argparse
import fcntl
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

STAMP = "%Y-%m-%dT%H:%M:%SZ"


def run(state_path, work, now, interval_hours, retries):
    with open(f"{state_path}.lock", "w") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            with open(f"{state_path}.locked", "a") as record:
                record.write(f"{now}\n")
            return {"result": "locked"}
        path = Path(state_path)
        state = json.loads(path.read_text()) if path.exists() else {"lastSuccessAt": None, "skippedRuns": 0}
        if state.get("lastAttemptAt"):
            gap = datetime.strptime(now, STAMP) - datetime.strptime(state["lastAttemptAt"], STAMP)
            state["skippedRuns"] += max(int(gap.total_seconds() // (interval_hours * 3600)) - 1, 0)
        state.update(lastAttemptAt=now, result="failed")
        for attempt in range(retries + 1):
            try:
                work()
            except (OSError, subprocess.SubprocessError) as error:
                state["lastError"] = type(error).__name__
                continue
            state.update(lastSuccessAt=now, result="ok", lastError=None)
            break
        temporary = path.with_suffix(".tmp")
        temporary.write_text(json.dumps(state))
        os.replace(temporary, path)
        return state


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("state")
    parser.add_argument("--interval-hours", type=int, required=True)
    parser.add_argument("--retries", type=int, default=2)
    parser.add_argument("command", nargs="+")
    args = parser.parse_args(argv)
    now = datetime.now(timezone.utc).strftime(STAMP)
    result = run(args.state, lambda: subprocess.run(args.command, check=True, timeout=1800), now,
                 args.interval_hours, args.retries)
    print(json.dumps(result))
    return 0 if result["result"] == "ok" else 1


if __name__ == "__main__":
    sys.exit(main())
