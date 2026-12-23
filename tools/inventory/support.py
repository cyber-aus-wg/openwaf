#!/usr/bin/env python3
"""Judge components against recorded vendor support dates (INV-11).

    support.py policies/support.json inventory.json [YYYY-MM-DD]

Exit 1 when a component is unsupported or has no recorded date. Such a
component may not be promoted or restored by a rollback.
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


if __name__ == "__main__":
    try:
        with open(sys.argv[1], encoding="utf-8") as policy, open(sys.argv[2], encoding="utf-8") as inventory:
            day = date.fromisoformat(sys.argv[3]) if len(sys.argv) > 3 else date.today()
            found = assess(json.load(policy), json.load(inventory)["components"], day)
    except (IndexError, OSError, ValueError, KeyError) as error:
        sys.exit(f"ERROR: {error}")
    print(json.dumps(found, indent=2))
    sys.exit(1 if blocking(found) else 0)
