#!/usr/bin/env python3
"""Exit 0 only when the running gateway enforces the given revision (FR-001-06).

    readiness.py REVISION

The revision is the site revision activated by deploy/gateway/validation.
"""
import json
import os
import subprocess
import sys
from pathlib import Path

STATE = Path(os.environ.get("OPENWAF_STATE", "/srv/openwaf/gateway"))


def ready(revision, running, on_disk):
    return bool(running and on_disk and running.get("mode") == "enforce"
                and running.get("revision") == revision == on_disk.get("revision")
                and running.get("release") == on_disk.get("release"))


def docker(*arguments):
    return subprocess.run(["docker", *arguments], capture_output=True, text=True, timeout=30, check=True).stdout


def main(argv):
    try:
        container = docker("ps", "-q", "--filter", "label=com.docker.compose.project=openwaf",
                           "--filter", "label=com.docker.compose.service=gateway").split()
        if len(argv) != 1 or len(container) != 1:
            return 1
        running = json.loads(docker("exec", container[0], "curl", "-sf", "--max-time", "5",
                                    "http://127.0.0.1:8081/ready"))
        on_disk = json.loads((STATE / "current/release.json").read_text())
        return 0 if ready(argv[0], running, on_disk) else 1
    except (OSError, ValueError, subprocess.SubprocessError):
        return 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
