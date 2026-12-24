#!/usr/bin/env python3
"""Runs the 001 host request service once, with a stand-in activator (006 T042 integration).

The service is the real deploy/appliance/activation/request_service.py. Only the gateway is a stand-in:
it keeps its state in a JSON file and records each activation. It is test tooling and never installed.

    host_driver.py VOLUME STATE_DIR STANDIN_FILE [--fail-switch] [--restored]

Prints the outcomes as JSON. Exit 0 when the service ran, 2 when it could not.
"""
import contextlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "deploy/appliance/activation"))
sys.path.insert(0, str(ROOT / "tools"))

import request_service  # noqa: E402


class StandIn:
    """A gateway that serves what the file says and records every switch."""

    def __init__(self, path, fail_switch, restored=False):
        self.path = Path(path)
        self.fail_switch, self.restored = fail_switch, restored
        self.data = json.loads(self.path.read_text())

    def save(self):
        self.path.write_text(json.dumps(self.data))

    def exclusive(self):
        return contextlib.nullcontext()

    def active(self):
        return self.data["revision"]

    def origins(self):
        return {(o["address"], o["port"]) for o in self.data["origins"]}

    def policies(self):
        return self.data["policies"]

    def site(self):
        return self.data["site"] if self.data["site"] is not None and self.data["site"]["revision"] == self.data["revision"] else None

    def trust_references(self):
        return self.data["trustReferences"]

    def activate(self, document):
        self.data["calls"].append(document["revision"])
        if self.restored:  # as the real activator: the previous revision is serving again
            self.save()
            return "refused", ["POST_SWITCH_FAILED", "RESTORED"]
        if not self.fail_switch:
            self.data["revision"], self.data["site"] = document["revision"], document
        self.save()
        return "applied", []

    def reconcile(self, expected, candidate):
        return "applied" if self.data["revision"] == candidate else "unchanged"


def main(argv):
    volume, state, standin = argv[1], argv[2], argv[3]
    fail_switch = "--fail-switch" in argv[4:]
    try:
        outcomes = request_service.Service(volume, state, StandIn(standin, fail_switch, "--restored" in argv[4:])).run_once()
    except (OSError, ValueError, KeyError) as error:
        print(f"could not run: {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(outcomes))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
