#!/usr/bin/env python3
"""The one promotion decision, used locally and in CI (FR-005-09 to FR-005-11).

    decide.py candidate.json [--now UTC]

Exit 0 promote, 1 blocked, 2 the decision could not be made. Product and site
results are reported separately. No exception or suppression promotes
automatically; only an authorised decision outside this gate can.
"""
import argparse
import json
import sys
from collections import Counter
from datetime import datetime, timedelta, timezone

STAMP = "%Y-%m-%dT%H:%M:%SZ"


def decide(doc, now):
    product, site = [], []
    moment = lambda text: datetime.strptime(text, STAMP)
    expected = doc["expected"]
    if not expected or not doc["platforms"]:
        product.append("EMPTY_EXPECTATION")

    seen = Counter((r["statement"], r["side"]) for r in doc["records"])
    for statement, sides in expected.items():
        if doc["tasks"].get(statement) not in doc["knownTasks"]:
            product.append(f"BROKEN_TASK_LINK:{statement}")
        for side in sides:
            if not seen[(statement, side)]:
                (site if side == "site" else product).append(f"MISSING_RECORD:{statement}/{side}")
    for record in doc["records"]:
        statement, side = record["statement"], record["side"]
        into = site if side == "site" else product
        label = f"{statement}/{side}"
        if side not in expected.get(statement, []):
            into.append(f"UNKNOWN_STATEMENT:{label}")
        if seen[(statement, side)] > 1:
            into.append(f"DUPLICATE_RECORD:{label}")
        if record["outcome"] != "Passed":
            into.append(f"NOT_PASSED:{label}")
        if record["expiresAt"] <= now:
            into.append(f"EXPIRED:{label}")
        if any(record.get(key) != value for key, value in doc["bound"].items()):
            into.append(f"MISMATCHED_EVIDENCE:{label}")

    for exclusion in doc["exclusions"]:
        installed = doc["assets"].get(exclusion["asset"])
        if installed is None or exclusion["capability"] in installed:
            product.append(f"INVALID_EXCLUSION:{exclusion['asset']}/{exclusion['capability']}")

    for platform, digest in doc["platforms"].items():
        scans = [s for s in doc["scans"] if s["platform"] == platform]
        if not scans:
            product.append(f"PLATFORM_NOT_SCANNED:{platform}")
        for scan in scans:
            for code, bad in (("SCAN_FAILED", scan["status"] != "ok"), ("EMPTY_SCAN", scan["packages"] <= 0),
                              ("UNREVIEWED_PACKAGE", scan["unreviewed"] != 0),
                              ("CHANGED_DIGEST", scan["digest"] != digest),
                              ("STALE_FEED", moment(now) - moment(scan["feedAt"]) > timedelta(hours=24))):
                if bad:
                    product.append(f"{code}:{platform}")

    for platform, digest in doc["installed"].items():
        if doc["platforms"].get(platform) != digest:
            product.append(f"INSTALLED_DIGEST_DIFFERS:{platform}")

    # A finding the previous release carried must stay visible: shrinking scan
    # coverage or omitting it is not a closure. Absence from `findings` blocks.
    listed = {finding["id"]: finding for finding in doc["findings"]}
    for prior in doc["priorFindings"]:
        if prior not in listed:
            product.append(f"FINDING_DROPPED:{prior}")

    for finding in doc["findings"]:
        if finding["state"] != "fixed":
            product.append(f"OPEN_FINDING:{finding['id']}")
        elif not all(finding.get(k) for k in ("originalRef", "regressionTest", "rebuiltDigest")):
            product.append(f"NO_CORRECTION_LINEAGE:{finding['id']}")
    for exception in doc["exceptions"]:
        if exception["approver"] == doc["implementer"]:
            product.append(f"SELF_APPROVED_EXCEPTION:{exception['finding']}")

    verdict = lambda reasons: "blocked" if reasons else "passed"
    return {"promote": not product, "product": verdict(product), "deployment": verdict(product + site),
            "reasons": sorted(set(product + site))}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("candidate")
    parser.add_argument("--now", default=datetime.now(timezone.utc).strftime(STAMP))
    args = parser.parse_args(argv)
    try:
        with open(args.candidate, encoding="utf-8") as handle:
            result = decide(json.load(handle), args.now)
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if result["promote"] else 1


if __name__ == "__main__":
    sys.exit(main())
