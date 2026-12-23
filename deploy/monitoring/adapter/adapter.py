#!/usr/bin/env python3
"""Turn the gateway's dispatch and audit files into events (FR-004-01, FR-004-02).

    adapter.py INPUT_DIR OUTPUT_DIR [--follow SECONDS]

Allow-list only: URLs, headers, bodies and matched data are never read into an
event or into state. A dispatch line is converted one pass after it is first
seen, so that its audit record has been written. Consumed input files are
emptied once large, which bounds the volume they live on.
"""
import ipaddress
import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

NAME = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")
REQUEST = re.compile(r"[0-9a-f]{32}")
DIGEST = re.compile(r"sha256:[0-9a-f]{64}")
METHODS = ("GET", "HEAD", "POST", "PUT", "PATCH", "DELETE", "OPTIONS")
# Rule families that only add up or report the anomaly score.
SUMMARY = (949, 959, 980)
KEPT_AUDITS = 5000


def convert(record, rules):
    """One dispatch record and the rule IDs matched for it; None if unusable."""
    try:
        ident, site, revision = record["request_id"], record["site"], record["revision"]
        policy, mode, status = record["policy"], record["mode"], int(record["status"])
        if not (REQUEST.fullmatch(ident) and NAME.fullmatch(site) and NAME.fullmatch(revision)
                and DIGEST.fullmatch(policy) and mode in ("enforce", "detect")):
            return None
        moment = datetime.fromisoformat(record["time"]).astimezone(timezone.utc)
        dispatched = bool(record["upstream"])
        method = record["method"]
    except (KeyError, TypeError, ValueError):
        return None
    try:
        client = str(ipaddress.ip_address(record.get("client", ""))).replace(":", "-").split("%")[0]
    except ValueError:
        client = "unknown"
    event = {"schemaVersion": "1.0.0", "eventId": f"gw-{ident}", "correlationId": ident,
             "transactionId": ident, "time": moment.strftime("%Y-%m-%dT%H:%M:%SZ"), "source": "gateway",
             "kind": "decision", "actor": f"client-{client}", "target": site,
             "action": method.lower() if method in METHODS else "other", "result": "allowed",
             "activeRevision": revision, "site": site, "mode": mode, "policyDigest": policy,
             "dispatch": "dispatched" if dispatched else "not-dispatched"}
    deciding = next((r for r in rules if r // 1000 not in SUMMARY), rules[0] if rules else None)
    scored = any(r // 1000 in SUMMARY[:2] for r in rules)
    if status == 499 or status in (502, 504) or (not dispatched and status >= 500):
        # An outage or abandoned request: not a protection decision.
        event.update(kind="delivery", result="failed", dispatch="unknown", reason=f"http-{status}")
    elif (not dispatched and status >= 400) or (mode == "enforce" and status == 403 and scored):
        event["result"] = "denied"
        if deciding is None:
            event["reason"] = f"http-{status}"
        else:
            event["ruleId"] = deciding
    elif mode == "detect" and deciding is not None:
        event["ruleId"] = deciding
    return event


def complete_lines(path, offset):
    """Whole lines after offset as (end offset, text)."""
    try:
        with open(path, "rb") as handle:
            if os.fstat(handle.fileno()).st_size < offset:
                offset = 0  # replaced or emptied by someone else
            handle.seek(offset)
            data = handle.read()
    except FileNotFoundError:
        return []
    found = []
    for line in data.split(b"\n")[:-1]:
        offset += len(line) + 1
        found.append((offset, line.decode("utf-8", "replace")))
    return found


def parsed(text):
    try:
        value = json.loads(text)
    except ValueError:
        return {}
    return value if isinstance(value, dict) else {}


class Adapter:
    def __init__(self, input_dir, output_dir, limit=8 << 20, output_limit=16 << 20):
        self.input, self.output = Path(input_dir), Path(output_dir)
        self.limit, self.output_limit = limit, output_limit

    def _state(self):
        try:
            return json.loads((self.output / "adapter.state").read_text())
        except (FileNotFoundError, ValueError):
            return {"audit": 0, "dispatch": 0, "seen": 0, "rules": {}}

    def _empty(self, name, offset):
        path = self.input / name
        # A line written between the size check and the truncation is lost.
        if offset > self.limit and path.stat().st_size == offset:
            os.truncate(path, 0)
            return 0
        return offset

    def step(self):
        state = self._state()
        for end, text in complete_lines(self.input / "audit.log", state["audit"]):
            state["audit"] = end
            try:
                transaction = parsed(text)["transaction"]
                if REQUEST.fullmatch(transaction["unique_id"]):
                    state["rules"][transaction["unique_id"]] = [
                        int(m["details"]["ruleId"]) for m in transaction.get("messages", [])]
            except (KeyError, TypeError, ValueError):
                continue
        lines = complete_lines(self.input / "dispatch.log", state["dispatch"])
        events = []
        for end, text in lines:
            if end > state["seen"]:
                break
            state["dispatch"] = end
            record = parsed(text)
            event = convert(record, state["rules"].get(record.get("request_id"), []))
            if event:
                events.append(event)
            else:
                print("openwaf-adapter: unusable dispatch record skipped", file=sys.stderr, flush=True)
        state["seen"] = lines[-1][0] if lines else state["dispatch"]
        state["rules"] = dict(list(state["rules"].items())[-KEPT_AUDITS:])
        if events:
            path = self.output / "gateway.log"
            if path.exists() and path.stat().st_size > self.output_limit:
                os.truncate(path, 0)
            with open(path, "a", encoding="utf-8") as handle:
                handle.write("".join(json.dumps(e, separators=(",", ":")) + "\n" for e in events))
        for name, key in (("audit.log", "audit"), ("dispatch.log", "dispatch")):
            if (self.input / name).exists() and self._empty(name, state[key]) != state[key]:
                state[key] = 0
                if key == "dispatch":
                    state["seen"] = 0
        temporary = self.output / "adapter.state.tmp"
        temporary.write_text(json.dumps(state))
        os.replace(temporary, self.output / "adapter.state")


def main(argv):
    os.umask(0o022)  # the forwarder reads the events as a different user
    adapter = Adapter(argv[0], argv[1])
    while True:
        adapter.step()
        if len(argv) < 4:
            return
        time.sleep(float(argv[3]))


if __name__ == "__main__":
    main(sys.argv[1:])
