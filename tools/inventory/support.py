#!/usr/bin/env python3
"""Judge components against recorded vendor support dates (INV-11).

    support.py policies/support.json inventory.json [YYYY-MM-DD]
    support.py status policies/support.json live.json recovery.json [YYYY-MM-DD]

Exit 1 when a component is unsupported or has no recorded date. Such a
component may not be promoted or restored by a rollback. `status` also
opens a retirement or review ticket for each component inside a warning window,
removes unsupported components from the live and recovery inventories and prints
one document (the shape saved as support-status.json).
"""
import json
import sys
from datetime import date


def assess(policy, components, today):
    results = []
    for item in components:
        product = next((p for p in policy["products"] if p["component"] == item["id"]
                        and (item["version"] == p["version"] or item["version"].startswith(p["version"] + "."))), None)
        if product is None:
            results.append({**item, "state": "review", "supportEnds": None})
            continue
        left = (date.fromisoformat(product["supportEnds"]) - today).days
        state = ("unsupported" if left < 0 else "warn-30" if left <= 30
                 else "warn-90" if left <= 90 else "supported")
        results.append({**item, "state": state, "supportEnds": product["supportEnds"]})
    return results


def blocking(results):
    return [r["id"] for r in results if r["state"] in ("unsupported", "review")]


def tickets(results):
    opened = []
    for item in results:
        if item["state"] in ("unsupported", "review", "warn-30", "warn-90"):
            action = {"unsupported": "retire", "review": "review"}.get(item["state"], "replace")
            opened.append({"id": f"RETIRE-{item['id']}-{item['version']}", "component": item["id"],
                           "version": item["version"], "state": item["state"], "action": action,
                           "due": item["supportEnds"]})
    return opened


def status(policy, live, recovery, today):
    """Assess the live and recovery inventories; unsupported components are removed from both."""
    live_results = assess(policy, live["components"], today)
    recovery_results = assess(policy, recovery["components"], today)
    retired = {r["id"] for r in live_results + recovery_results if r["state"] == "unsupported"}
    keep = lambda components: [c for c in components if c["id"] not in retired]  # noqa: E731
    return {"date": today.isoformat(),
            "live": {"components": keep(live["components"])},
            "recovery": {"components": keep(recovery["components"])},
            "results": {"live": live_results, "recovery": recovery_results},
            "blocked": blocking(live_results) + blocking(recovery_results),
            "tickets": tickets(live_results) + tickets(recovery_results),
            "retired": sorted(retired)}


if __name__ == "__main__":
    try:
        if sys.argv[1] == "status":
            with open(sys.argv[2], encoding="utf-8") as policy, open(sys.argv[3], encoding="utf-8") as live_file, \
                    open(sys.argv[4], encoding="utf-8") as recovery_file:
                day = date.fromisoformat(sys.argv[5]) if len(sys.argv) > 5 else date.today()
                document = status(json.load(policy), json.load(live_file), json.load(recovery_file), day)
            print(json.dumps(document, indent=2))
            sys.exit(1 if document["blocked"] else 0)
        with open(sys.argv[1], encoding="utf-8") as policy, open(sys.argv[2], encoding="utf-8") as inventory:
            day = date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else date.today()
            found = assess(json.load(policy), json.load(inventory)["components"], day)
    except (IndexError, OSError, ValueError, KeyError) as error:
        sys.exit(f"ERROR: {error}")
    print(json.dumps(found, indent=2))
    sys.exit(1 if blocking(found) else 0)
