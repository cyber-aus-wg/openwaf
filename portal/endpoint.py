#!/usr/bin/env python3
"""Check per-asset application hardening evidence (FR-003-09, ENDPOINT-01).

    endpoint.py ASSETS.json

{"assets": [{"assetId", "softwareDigest", "capabilities": {NAME: {"state":
"installed"|"absent", "evidence", "softwareDigest"}}}]}

softwareDigest on the asset identifies its current software inventory. Each
capability needs a policy export (installed) or proof of absence, taken against
that same inventory. Anything else is a gap. This reports what was supplied; it
does not observe an endpoint.
Exit 0 every capability evidenced, 1 gaps, 2 the record cannot be used.
"""
import json
import re
import sys
from pathlib import Path

CAPABILITIES = ("browser", "office", "pdf")


def gap(claim, current):
    if not claim or claim.get("state") == "unknown":
        return "UNKNOWN"
    if claim.get("state") not in ("installed", "absent"):
        return "UNKNOWN"
    if not claim.get("evidence"):
        return "MISSING_POLICY_EVIDENCE" if claim["state"] == "installed" else "MISSING_ABSENCE_EVIDENCE"
    if claim.get("softwareDigest") != current:
        return "STALE_EVIDENCE"
    return None


def check(record):
    assets = record["assets"]
    if not assets:
        raise ValueError("no assets")
    gaps = []
    for asset in assets:
        current = asset["softwareDigest"]
        if not re.fullmatch(r"sha256:[0-9a-f]{64}", current):
            raise ValueError("softwareDigest is not a SHA-256 digest")
        for name in CAPABILITIES:
            if reason := gap(asset["capabilities"].get(name), current):
                gaps.append({"assetId": asset["assetId"], "capability": name, "reason": reason})
    return {"assets": len(assets), "gaps": gaps}


def main(argv):
    if len(argv) != 1:
        print(__doc__, file=sys.stderr)
        return 2
    try:
        report = check(json.loads(Path(argv[0]).read_text(encoding="utf-8")))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(report, indent=2))
    return 1 if report["gaps"] else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
