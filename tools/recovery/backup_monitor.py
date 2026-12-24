#!/usr/bin/env python3
"""Say from outside the appliance whether the last complete recovery set is too old (BAK-10).

    backup_monitor.py OBJECTIVES.json LAST_COMPLETE.json [--tier NAME] [--now UTC]

LAST_COMPLETE is a copy of the worker's last-complete.json, fetched by the monitoring
host. Exit 0 recent enough, 1 alert, 2 the check could not run. The report repeats the
objectives' status, so a proposed default is never read as an approved target.
"""
import argparse
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

STAMP = "%Y-%m-%dT%H:%M:%SZ"


def check(objectives, reference, tier, now):
    name = tier or objectives["defaultTier"]
    limit = objectives["tiers"][name]["maxAgeSeconds"]
    report = {"alert": None, "ageSeconds": None, "tier": name, "status": objectives["status"]}
    try:
        created = datetime.strptime(json.loads(Path(reference).read_text())["createdAt"], STAMP)
    except (OSError, ValueError, KeyError, TypeError):
        report["alert"] = "NO_COMPLETE_SET"
        return report
    age = int((datetime.strptime(now, STAMP) - created).total_seconds())
    report["ageSeconds"] = age
    if age < 0:
        report["alert"] = "CLOCK_ERROR"
    elif age > limit:
        report["alert"] = "BACKUP_STALE"
    return report


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("objectives")
    parser.add_argument("reference")
    parser.add_argument("--tier")
    parser.add_argument("--now", default=datetime.now(timezone.utc).strftime(STAMP))
    args = parser.parse_args(argv)
    try:
        report = check(json.loads(Path(args.objectives).read_text()), args.reference, args.tier, args.now)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report))
    return 1 if report["alert"] else 0


if __name__ == "__main__":
    sys.exit(main())
