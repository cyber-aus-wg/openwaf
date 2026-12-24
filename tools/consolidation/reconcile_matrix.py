#!/usr/bin/env python3
"""Essential Eight reconciliation per profile and asset (T053, FR-009-17).

    reconcile_matrix.py MATRIX EVIDENCE NOW     EVIDENCE is {"assets": [...], "records": [...]}

An asset is {profile, assetClass, assetId, owner, digest}. A record repeats those and adds
{statement, party, result, observedAt, reviewDue, evidenceRef}. A Shared assignment needs a
"product" and an "operator" record, an External one an "operator" record. Nothing is excluded by
omission. Stamps are UTC text. Exit 0 only when everything is accepted.

This reads records as given. It does not authenticate them or check the evidence they refer to.
"""
import json
import sys
from datetime import datetime, timedelta

STATEMENTS, WORK_ORDERS, STRATEGIES = 107, 30, 8
MAX_REPORT_AGE = timedelta(hours=24)
STAMP = "%Y-%m-%dT%H:%M:%SZ"
PARTIES = {"Shared": ("product", "operator"), "External": ("operator",)}


def _key(item):
    return tuple(item.get(k) for k in ("profile", "assetClass", "assetId", "statement", "party"))


def _record_findings(record, asset, now):
    findings = []
    if record.get("result") != "Passed":
        findings.append("NOT_PASSED")
    if not record.get("evidenceRef"):
        findings.append("NO_EVIDENCE")
    if record.get("owner") != asset["owner"]:
        findings.append("OWNER")
    if record.get("digest") != asset["digest"]:
        findings.append("DIGEST")
    try:
        observed = datetime.strptime(record["observedAt"], STAMP)
        due = datetime.strptime(record["reviewDue"], STAMP)
    except (KeyError, TypeError, ValueError):
        return findings + ["BAD_STAMP"]
    if observed > now:
        findings.append("FUTURE")
    elif now - observed > MAX_REPORT_AGE:
        findings.append("STALE")
    if due <= now:
        findings.append("EXPIRED")
    return findings


def reconcile(matrix, assets, records, now):
    """Return {"accepted", "findings", "assets": [{..., "strategies": {name: True|False|None}}]}."""
    now = datetime.strptime(now, STAMP)
    statements, work = matrix["statements"], matrix["workOrders"]
    findings, rows = [], []
    if len(statements) != STATEMENTS:
        findings.append(f"MATRIX_STATEMENTS {len(statements)} of {STATEMENTS}")
    if len(work) != WORK_ORDERS:
        findings.append(f"MATRIX_WORK_ORDERS {len(work)} of {WORK_ORDERS}")
    findings += [f"MATRIX_WORK_LINK {sid} {order}" for sid, statement in statements.items()
                 for order in statement["work"] if order not in work]
    names = sorted({s["strategy"] for s in statements.values()})
    if len(names) != STRATEGIES:
        findings.append("MATRIX_STRATEGIES")
    for profile in matrix["profiles"]:
        covered = {statements[sid]["strategy"] for assigned in matrix["assignments"][profile].values()
                   for sid in assigned if sid in statements}
        findings += [f"MATRIX_UNASSIGNED {profile}/{name}" for name in names if name not in covered]

    by_key = {}
    for record in records:
        if _key(record) in by_key:
            findings.append("DUPLICATE " + "/".join(map(str, _key(record))))
        by_key[_key(record)] = record

    expected = set()
    for profile in matrix["profiles"]:
        for asset_class, assigned in matrix["assignments"][profile].items():
            matching = [a for a in assets if (a["profile"], a["assetClass"]) == (profile, asset_class)]
            if not matching:
                findings.append(f"NO_ASSET {profile}/{asset_class}")
            for asset in matching:
                strategies = dict.fromkeys(names)   # None: the matrix assigns nothing here
                for sid, responsibility in assigned.items():
                    if sid not in statements:
                        findings.append(f"MATRIX_UNKNOWN_STATEMENT {sid}")
                        continue
                    name = statements[sid]["strategy"]
                    for party in PARTIES[responsibility]:
                        key = (profile, asset_class, asset["assetId"], sid, party)
                        expected.add(key)
                        record = by_key.get(key)
                        problems = ["MISSING"] if record is None else _record_findings(record, asset, now)
                        findings += [f"{code} " + "/".join(key) for code in problems]
                        strategies[name] = strategies[name] is not False and not problems
                rows.append({"profile": profile, "assetClass": asset_class, "assetId": asset["assetId"],
                             "strategies": strategies})
    findings += ["UNKNOWN_RECORD " + "/".join(map(str, key)) for key in by_key if key not in expected]
    return {"accepted": not findings, "findings": findings, "assets": rows}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 3:
        print("usage: reconcile_matrix.py MATRIX EVIDENCE NOW", file=sys.stderr)
        return 2
    with open(argv[0]) as matrix, open(argv[1]) as evidence:
        given = json.load(evidence)
        result = reconcile(json.load(matrix), given["assets"], given["records"], argv[2])
    print(json.dumps(result, indent=1))
    return 0 if result["accepted"] else 1


if __name__ == "__main__":
    sys.exit(main())
