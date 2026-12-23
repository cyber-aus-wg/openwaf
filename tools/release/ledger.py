#!/usr/bin/env python3
"""Acceptance ledger: one verdict per case in specs/acceptance.md, for one exact candidate (H-23).

    ledger.py --acceptance specs/acceptance.md --records RECORDS.jsonl --candidate ID [--now UTC] [--out FILE]
    ledger.py --candidate-id            print the identity of the current checkout

A case with no record, a stale record, a record for another candidate, an expired
record, a record without evidence or one whose verifier is the implementer is
never a pass. A case that failed and then passed is `Failed` (FLAKE_UNEXPLAINED)
until a cause is recorded on the passing record. Unknown case IDs stop the ledger.
Exit 0 when every case passed and no record is unknown, 1 otherwise, 2 for input
that cannot be read.
"""
import argparse
import hashlib
import json
import re
import subprocess
import sys
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STAMP = "%Y-%m-%dT%H:%M:%SZ"
CASE_ROW = re.compile(r"^\|\s*([A-Z]{2,5}-\d{2})\s*\|")
FAILED = ("Failed", "Error")
REQUIRED = ("case", "candidate", "outcome", "recordedAt", "expiresAt")


def cases(path):
    """Case IDs in the first column of table rows, in document order, without repeats."""
    seen, found = set(), []
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        match = CASE_ROW.match(line)
        if match and match.group(1) not in seen:
            seen.add(match.group(1))
            found.append(match.group(1))
    return found


def moment(text):
    return datetime.strptime(text, STAMP).replace(tzinfo=timezone.utc)


def unusable(record):
    """Why a record cannot carry a verdict on its own, or None."""
    if not record.get("verifier") or record.get("verifier") == record.get("implementer"):
        return "NOT_INDEPENDENT"
    if not record.get("evidence"):
        return "NO_EVIDENCE"
    return None


def verdict_for(case, records, candidate, now_at):
    mine = sorted((r for r in records if r["case"] == case and r["candidate"] == candidate),
                  key=lambda r: r["recordedAt"])
    if not mine:
        others = [r for r in records if r["case"] == case]
        return {"case": case, "verdict": "Inconclusive",
                "reasons": ["OTHER_CANDIDATE_ONLY" if others else "NO_RECORD"], "records": []}
    live = [r for r in mine if moment(r["expiresAt"]) > now_at]
    refs = [r["evidence"] for r in mine if r.get("evidence")]
    if not live:
        return {"case": case, "verdict": "Expired", "reasons": ["EXPIRED"], "records": refs}
    latest = live[-1]
    problem = unusable(latest)
    if problem:
        return {"case": case, "verdict": "Inconclusive", "reasons": [problem], "records": refs}
    if latest["outcome"] != "Passed":
        return {"case": case, "verdict": latest["outcome"] if latest["outcome"] in (
            "Skipped", "Inconclusive", "Error", "Failed", "NotApplicable", "Expired") else "Inconclusive",
                "reasons": ["NOT_PASSED"], "records": refs}
    earlier_failure = any(r["outcome"] in FAILED for r in live[:-1])
    if earlier_failure and not latest.get("cause"):
        return {"case": case, "verdict": "Failed", "reasons": ["FLAKE_UNEXPLAINED"], "records": refs}
    return {"case": case, "verdict": "Passed", "reasons": [], "records": refs}


def build(case_ids, records, candidate, now):
    now_at = moment(now)
    rows = [verdict_for(case, records, candidate, now_at) for case in case_ids]
    known = set(case_ids)
    unknown = sorted({r["case"] for r in records if r["case"] not in known})
    passing = [row["case"] for row in rows if row["verdict"] == "Passed"]
    all_passed = len(passing) == len(rows)
    return {"candidate": candidate, "generatedAt": now, "cases": rows,
            "counts": dict(sorted(Counter(row["verdict"] for row in rows).items())),
            "passingSet": passing, "allPassed": all_passed, "unknownRecords": unknown,
            "ok": all_passed and not unknown}


def candidate_identity(root=ROOT):
    """The commit plus a digest of every uncommitted change, so any edit gives a new candidate."""
    git = lambda *args: subprocess.run(["git", "-C", str(root), *args], capture_output=True, check=True).stdout
    head = git("rev-parse", "HEAD").decode().strip()
    digest = hashlib.sha256(git("diff", "HEAD", "--binary"))
    for name in git("ls-files", "--others", "--exclude-standard", "-z").decode().split("\0"):
        if name:
            digest.update(name.encode() + b"\0" + (root / name).read_bytes())
    return f"{head}+tree:{digest.hexdigest()}"


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--acceptance", default=str(ROOT / "specs/acceptance.md"))
    parser.add_argument("--records", default="")
    parser.add_argument("--candidate", default="")
    parser.add_argument("--candidate-id", action="store_true")
    parser.add_argument("--now", default=datetime.now(timezone.utc).strftime(STAMP))
    parser.add_argument("--out", default="")
    args = parser.parse_args(argv)
    if args.candidate_id:
        print(candidate_identity())
        return 0
    try:
        case_ids = cases(args.acceptance)
        records = []
        if args.records:
            for line in Path(args.records).read_text(encoding="utf-8").splitlines():
                if line.strip():
                    records.append(json.loads(line))
        for record in records:
            for key in REQUIRED:
                if key not in record:
                    raise KeyError(f"record for {record.get('case', '?')} lacks {key}")
        candidate = args.candidate or candidate_identity()
        result = build(case_ids, records, candidate, args.now)
    except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    text = json.dumps(result, indent=2)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)
    return 0 if result["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
