#!/usr/bin/env python3
"""Take one recovery set and alert when it is not complete (BAK-10).

    backup_job.py CONFIG.json

Writes backup-manifest.json and last-complete.json only for a complete set, and
backup-alert.json otherwise. The plaintext export is removed either way.
Exit 0 complete, 1 incomplete, 2 the job could not start.
"""
import argparse
import json
import subprocess
import sys
import tempfile
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import recovery  # noqa: E402


def run(config, at):
    state = Path(config["state"])
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    repository = recovery.Repository(config["repository"], config["passwordFile"])
    with tempfile.TemporaryDirectory(prefix="export-", dir=state) as folder:
        export = Path(folder) / "set"
        try:
            made = recovery.backup(repository, config["site"], config["database"], export,
                                   state / "last-complete.json", config["release"], at,
                                   config["revocationsAsOf"], config["keyCustodyRef"],
                                   config["migrationVersion"])
        except (subprocess.SubprocessError, OSError, StopIteration):
            made = {"result": "incomplete", "reasons": ["REPOSITORY_ERROR"]}
        if made["result"] == "complete":
            (state / "backup-manifest.json").write_text((export / "manifest.json").read_text())
            (state / "backup-alert.json").unlink(missing_ok=True)
        else:
            (state / "backup-alert.json").write_text(json.dumps({"at": at, "reasons": made["reasons"]}))
    return made


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("config")
    args = parser.parse_args(argv)
    now = datetime.now(timezone.utc).strftime(recovery.STAMP)
    try:
        made = run(json.loads(Path(args.config).read_text()), now)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(made))
    return 0 if made["result"] == "complete" else 1


if __name__ == "__main__":
    sys.exit(main())
