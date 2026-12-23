#!/usr/bin/env python3
"""Turn host audit records into process and execution-policy events (FR-004-01, FR-004-02; LOG-11).

    process_events.py AUDIT_LOG OUTPUT_DIR AUDIT_RULES [--follow SECONDS]

Reads auditd's raw records (SYSCALL, with the EXECVE arguments that follow it). Only the
system call's own fields are used: the program's file name, the user, the outcome and the
audit key. Argument values are never written, so a secret passed on a command line stays
out of events. A record block is final only once a later block has begun, because the
audit daemon writes one event's records together. A block without its system call is
counted in `skipped`.

activeRevision is the digest of the audit rules file on disk. It does not prove the audit
daemon has loaded those rules. Without a readable rules file nothing is emitted.

The event carries no command line. Matching a command to a case therefore needs a schema
change (see docs/monitoring/developer.md); this converter does not add one.
"""
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

NAME = re.compile(r"[a-z0-9][a-z0-9._-]{0,58}")
MESSAGE = re.compile(r"audit\((\d+)\.\d+:(\d+)\)")
FIELD = re.compile(r'(\w+)=("([^"]*)"|\S+)')
POLICY_KEY = "openwaf-execution"
UNSET_UID = "4294967295"


def digest(data):
    return hashlib.sha256(data).hexdigest()[:16]


def fields(line):
    return {m.group(1): m.group(3) if m.group(3) is not None else m.group(2) for m in FIELD.finditer(line)}


def convert(lines, revision):
    """Event for one record block, or None when it has no system call."""
    syscall = next((line for line in lines if line.startswith("type=SYSCALL")), None)
    if syscall is None:
        return None
    moment, serial = MESSAGE.search(syscall).groups()
    values = fields(syscall)
    auid = values.get("auid", UNSET_UID)
    actor = f"user-{auid}" if auid != UNSET_UID else f"uid-{values.get('uid', '')}"
    if not NAME.fullmatch(actor):
        actor = "unrecorded"
    target = Path(values.get("exe", "")).name.lower()
    if not NAME.fullmatch(target):
        target = "unrecorded"
    policy = values.get("key") == POLICY_KEY
    success = values.get("success") == "yes"
    event = {"schemaVersion": "1.0.0", "eventId": f"audit-{moment}-{serial}",
             "correlationId": f"audit-{moment}-{serial}",
             "time": datetime.fromtimestamp(int(moment), timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
             "source": "host", "kind": "execution" if policy else "process", "actor": actor,
             "target": target, "action": "exec",
             "result": ("allowed" if success else "denied") if policy else ("succeeded" if success else "failed"),
             "activeRevision": revision}
    if policy and not success:
        event["reason"] = "execution-policy"
    return event


class Adapter:
    def __init__(self, audit, output_dir, rules):
        self.audit, self.output, self.rules = Path(audit), Path(output_dir), Path(rules)
        self.skipped = 0

    def _state(self):
        try:
            return json.loads((self.output / "process.state").read_text())
        except (FileNotFoundError, ValueError):
            return {"offset": 0}

    def _save(self, state):
        temporary = self.output / "process.state.tmp"
        temporary.write_text(json.dumps(state))
        os.replace(temporary, self.output / "process.state")

    def step(self):
        """Emit the final record blocks not yet seen. False if the audit log cannot be read."""
        try:
            data = self.audit.read_bytes()
            revision = f"audit-{digest(self.rules.read_bytes())}"
        except OSError as error:
            print(f"openwaf-process-adapter: cannot read records: {type(error).__name__}: {error}",
                  file=sys.stderr, flush=True)
            return False
        offset = self._state()["offset"]
        if offset > len(data):  # truncated or replaced: read it from the start
            offset = 0
        blocks, position = [], offset
        for raw in data[offset:].splitlines(keepends=True):
            if not raw.endswith(b"\n"):
                break  # still being written
            line = raw.decode("utf-8", "replace")
            match = MESSAGE.search(line)
            if match:
                if not blocks or blocks[-1][0] != match.group(0):
                    blocks.append([match.group(0), position, []])
                blocks[-1][2].append(line)
            position += len(raw)
        if len(blocks) >= 2:
            final, consumed = blocks[:-1], blocks[-1][1]
        elif blocks:
            final, consumed = [], blocks[0][1]
        else:
            final, consumed = [], position
        events = []
        for _, _, lines in final:
            event = convert(lines, revision)
            if event is None:
                self.skipped += 1
            else:
                events.append(event)
        if events:
            with open(self.output / "process.log", "a", encoding="utf-8") as handle:
                handle.write("".join(json.dumps(e, separators=(",", ":")) + "\n" for e in events))
        if self.skipped:
            print(f"openwaf-process-adapter: {self.skipped} records without a system call skipped",
                  file=sys.stderr, flush=True)
        self._save({"offset": consumed})
        return True


def main(argv):
    os.umask(0o022)  # the forwarder reads the events as a different user
    adapter = Adapter(*argv[:3])
    while True:
        readable = adapter.step()
        if len(argv) < 5:
            return 0 if readable else 2
        time.sleep(float(argv[4]))


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
