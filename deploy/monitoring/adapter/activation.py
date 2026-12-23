#!/usr/bin/env python3
"""Turn site activation results into configuration events (FR-004-01, FR-004-02).

    activation.py RESULTS_DIR OUTPUT_DIR

Handles what is there, then exits. The results folder is written only by the
001 request service. Run on the host: the composition policy keeps containers
other than the setup API off the activation volume. The result names no operator,
so the actor is the requesting service.
"""
import json
import os
import re
import sys
from pathlib import Path

NAME = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")
OPERATION = re.compile(r"[a-z0-9][a-z0-9-]{7,63}")
TIME = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")
OUTCOMES = {"applied": "succeeded", "refused": "denied", "isolated": "failed", "indeterminate": "failed"}


def convert(record):
    """One activation result; None if it is not a supported version or is unusable."""
    try:
        if record["schemaVersion"] != "1.0.0" or not OPERATION.fullmatch(record["operationId"]):
            return None
        operation, state, moment = record["operationId"], record["state"], record["recordedAt"]
        revision = record["activeRevision"] or "none"
        reason = record["codes"][0].lower() if record["codes"] else state
        if not (TIME.fullmatch(moment) and NAME.fullmatch(revision) and NAME.fullmatch(reason)):
            return None
        result = OUTCOMES[state]
    except (KeyError, IndexError, TypeError, AttributeError):
        return None
    ident = f"act-{operation}"[:64]
    return {"schemaVersion": "1.0.0", "eventId": ident, "correlationId": operation, "time": moment,
            "source": "management", "kind": "configuration", "actor": "setup-api", "target": "appliance",
            "action": "activate-site", "result": result, "activeRevision": revision, "reason": reason}


def step(results_dir, output_dir):
    output = Path(output_dir)
    try:
        seen = set(json.loads((output / "activation.state").read_text()))
    except (FileNotFoundError, ValueError):
        seen = set()
    present, events = set(), []
    for path in sorted(Path(results_dir).glob("[!.]*.json")):
        if not OPERATION.fullmatch(path.stem):
            continue  # the service's status.json, not a result
        present.add(path.name)
        if path.name in seen:
            continue
        try:
            event = convert(json.loads(path.read_text()))
        except (OSError, ValueError):
            event = None
        if event:
            events.append(event)
        else:
            present.discard(path.name)  # look again next time
            print("openwaf-activation-adapter: unusable result skipped", file=sys.stderr, flush=True)
    if events:
        with open(output / "management.log", "a", encoding="utf-8") as handle:
            handle.write("".join(json.dumps(e, separators=(",", ":")) + "\n" for e in events))
    temporary = output / "activation.state.tmp"
    temporary.write_text(json.dumps(sorted(present)))
    os.replace(temporary, output / "activation.state")


def main(argv):
    os.umask(0o022)  # the forwarder reads the events as a different user
    results, output = argv
    if not Path(results).is_dir():
        print(f"ERROR {results} is not a directory", file=sys.stderr)
        return 2
    step(results, output)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
