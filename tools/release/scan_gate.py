#!/usr/bin/env python3
"""Coverage, freshness, fixable and carried-findings gates for the scan of a release candidate (H-08).

    scan_gate.py GATE_INPUT.json [--now UTC]

The input holds the inventory (every image the repository builds or references),
the scan results from collect_scan.py, the register of the previous scan, the
exceptions an independent authority has signed and the recorded causes for
removed findings. One raw result feeds both counts (occurrences and unique
package and advisory pairs), and the database date is printed with them.

Exit 0 promote, 1 blocked, 2 the input could not be read. A missing result,
an error or an incomplete scan is never a pass.
"""
import argparse
import json
import re
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone

STAMP = "%Y-%m-%dT%H:%M:%SZ"
MAX_DATABASE_AGE = timedelta(hours=24)
VARIABLE = re.compile(r"\$\{[^}]*\}")
SEVERITIES = ("critical", "high", "medium", "low", "unknown")


def moment(text):
    return datetime.strptime(text, STAMP).replace(tzinfo=timezone.utc)


def key(name, finding):
    return f"{name}|{finding['component']}|{finding['id']}"


def severity_of(finding):
    return finding["severity"] or "unknown"


def evaluate(doc, now):
    now_at = moment(now)
    reasons, register = [], []
    inventory = doc["inventory"]
    targets = {t["name"]: t["ref"] for t in inventory["targets"]}
    refs = set(targets.values())

    # Coverage: every reference the repository makes must be an inventory target, directly or through a binding.
    bindings = inventory.get("bindings") or {}
    for reference in inventory["references"]:
        variable = VARIABLE.search(reference)
        if variable:
            resolved = bindings.get(re.match(r"\$\{([A-Za-z0-9_]+)", reference).group(1))
            if resolved is None:
                reasons.append(f"UNRESOLVED_REFERENCE:{reference}")
            elif resolved not in refs:
                reasons.append(f"MISSING_FROM_INVENTORY:{resolved}")
        elif reference not in refs:
            reasons.append(f"MISSING_FROM_INVENTORY:{reference}")

    results = {r["name"]: r for r in doc["scan"]["results"]}
    database = doc["scan"].get("database") or {}
    stamp = database.get("updatedAt")
    database_fresh = False
    if stamp:
        try:
            database_fresh = now_at - moment(stamp) <= MAX_DATABASE_AGE
        except ValueError:
            database_fresh = False
    if not database_fresh:
        reasons.append(f"STALE_DB:{stamp or 'none'}")

    occurrences, unique, registered = Counter(), set(), set()
    for name, ref in targets.items():
        result = results.get(name)
        if result is None or result.get("ref") != ref:
            reasons.append(f"MISSING_SCAN:{name}")
            continue
        if result["status"] != "ok":
            reasons.append(f"SCAN_ERROR:{name}")
            continue
        if not result.get("packages"):
            reasons.append(f"EMPTY_SCAN:{name}")
        if not result.get("supported"):
            reasons.append(f"UNSUPPORTED_SCAN:{name}")
        for finding in result["findings"]:
            occurrences[severity_of(finding)] += 1
            unique.add((name, finding["component"], finding["id"], severity_of(finding)))
            if finding.get("fixAvailable"):
                reasons.append(f"FIXABLE:{key(name, finding)}")
            elif key(name, finding) not in registered:
                registered.add(key(name, finding))
                register.append({"key": key(name, finding), "name": name, "component": finding["component"],
                                 "id": finding["id"], "severity": severity_of(finding)})

    # Fixable findings in a scan result for a target outside the inventory are also reported.
    for name, result in results.items():
        if name not in targets:
            reasons.append(f"MISSING_FROM_INVENTORY:{name}")

    # Carried findings: a finding the previous scan recorded stays visible until it is gone for a recorded cause.
    current = {row["key"] for row in register}
    prior = {row["key"]: row for row in doc.get("priorRegister") or []}
    causes = doc.get("causes") or {}
    for old_key in sorted(prior):
        if old_key not in current and not causes.get(old_key):
            reasons.append(f"CARRIED_DISAPPEARED:{old_key}")

    exceptions = {}
    for exception in doc.get("exceptions") or []:
        if exception.get("approver") == doc.get("implementer"):
            reasons.append(f"SELF_APPROVED_EXCEPTION:{exception['key']}")
            continue
        try:
            live = moment(exception["expiresAt"]) > now_at
        except (KeyError, ValueError):
            live = False
        if live:
            exceptions[exception["key"]] = exception

    for row in register:
        old = prior.get(row["key"])
        row["firstSeen"] = old["firstSeen"] if old else now
        if row["key"] not in exceptions:
            reasons.append(f"UNEXCEPTED:{row['key']}")
        else:
            row["exception"] = exceptions[row["key"]]["approver"]
            row["expiresAt"] = exceptions[row["key"]]["expiresAt"]

    counts = {
        "database": stamp,
        "occurrences": dict(sorted(occurrences.items())),
        "uniquePairs": dict(sorted(Counter(sev for _, _, _, sev in unique).items())),
    }
    return {"promote": not reasons, "reasons": sorted(set(reasons)), "counts": counts, "register": register}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("input")
    parser.add_argument("--now", default=datetime.now(timezone.utc).strftime(STAMP))
    args = parser.parse_args(argv)
    try:
        with open(args.input, encoding="utf-8") as handle:
            result = evaluate(json.load(handle), args.now)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["promote"] else 1


if __name__ == "__main__":
    sys.exit(main())
