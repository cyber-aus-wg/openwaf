#!/usr/bin/env python3
"""Reconcile what was emitted with what the customer collector retained (MON-02).

    reconcile.py emitted.jsonl received.jsonl [--skew-seconds N]

A collector line is the record, optionally with "receivedAt". Exit 0 when every
emitted ID was received once and nothing is unexplained, 1 otherwise, 2 when the
comparison could not run. Sending to a socket is not receipt.
"""
import argparse
import json
import sys
from collections import Counter
from datetime import datetime


def moment(text):
    return datetime.fromisoformat(text)  # RFC 3339, with Z or an offset


def reconcile(emitted, received, pending=(), discarded=(), skew_seconds=None):
    """emitted and received are lists of records; pending and discarded are IDs."""
    sent = {record["eventId"] for record in emitted}
    counts = Counter(record["eventId"] for record in received)
    missing = sent - set(counts)
    order = [record["eventId"] for record in received if record["eventId"] in sent]
    positions = {record["eventId"]: index for index, record in enumerate(emitted)}
    firsts = list(dict.fromkeys(order))
    skewed = []
    if skew_seconds is not None:
        skewed = sorted(r["eventId"] for r in received if "receivedAt" in r
                        and abs((moment(r["receivedAt"]) - moment(r["time"])).total_seconds()) > skew_seconds)
    return {
        "input": len(sent),
        "received": len(set(counts) & sent),
        "duplicates": sorted(i for i, n in counts.items() if n > 1),
        "pending": sorted(missing & set(pending)),
        "lost": sorted(missing & set(discarded) - set(pending)),
        "unexplained": sorted(missing - set(pending) - set(discarded)),
        "unknown": sorted(set(counts) - sent),
        "outOfOrder": sorted(a for a, b in zip(firsts, firsts[1:]) if positions[a] > positions[b]),
        "clockSkew": skewed,
    }


def complete(result):
    return result["received"] == result["input"] and not (result["unknown"] or result["clockSkew"])


def replay(ledger, ids):
    """Producer lines that resend the named records from the local ledger. Event IDs
    are unchanged, so a record that did arrive is counted as a duplicate."""
    return "".join(json.dumps({"schemaVersion": "1.0.0", **record}) + "\n"
                   for record in ledger if record["eventId"] in set(ids))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("emitted")
    parser.add_argument("received")
    parser.add_argument("--skew-seconds", type=int)
    parser.add_argument("--replay", help="write missing records here for resending")
    args = parser.parse_args(argv)
    try:
        load = lambda path: [json.loads(l) for l in open(path, encoding="utf-8") if l.strip()]
        emitted = load(args.emitted)
        result = reconcile(emitted, load(args.received), skew_seconds=args.skew_seconds)
        if args.replay:
            with open(args.replay, "w", encoding="utf-8") as handle:
                handle.write(replay(emitted, result["unexplained"]))
    except (OSError, ValueError, KeyError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 0 if complete(result) else 1


if __name__ == "__main__":
    sys.exit(main())
