#!/usr/bin/env python3
"""One assessment of every enrolled asset: coverage, deadlines and alerts (VUL-11).

    assess.py run CONFIG.json STATE_DIR
    assess.py overdue CONFIG.json COVERAGE.json [--now UTC]

CONFIG holds `assets`, `requiredSources` (advisory source names) and `owner`.
`run` writes scan-coverage.json and keeps findings.json so that due times survive
restarts; exit 0 means the assessment ran (read `gaps`), 2 that it could not.
`overdue` is for a monitor outside the appliance: exit 1 names assets whose
assessment is missing or late, as happens when the timer stops.
"""
import argparse
import hashlib
import json
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assessment  # noqa: E402
import feed as feeds_module  # noqa: E402
import scan  # noqa: E402

INTERVAL = timedelta(hours=12)
SCANNER_DATA_AGE = timedelta(hours=24)
RANK = {"critical": 3, "high": 2, "medium": 1, "low": 0}


def merge_feeds(feeds, required, now):
    """One view of every required source for coverage, with each gap named."""
    present = {state["source"]: state for state, _ in feeds}
    gaps = []
    for name in sorted(required):
        if name not in present:
            gaps.append(f"feed:{name}:NOT_CONFIGURED")
        else:
            gaps += [f"feed:{name}:{code}" for code in assessment.feed_gaps(present[name], now)]
    if not required:
        gaps.append("feed:NONE_REQUIRED")
    digest = "|".join(f"{n}={present[n]['feedSha256']}" for n in sorted(present))
    merged = {"lastSuccessAt": now, "lastError": None, "newerUnprocessed": False,
              "expiresAt": "9999-12-31T00:00:00Z",
              "feedSha256": "sha256:" + hashlib.sha256(digest.encode()).hexdigest()}
    return merged, gaps


def release(previous, advisory, hits, discovered):
    """When the clock started, and on whose word. The signed feed or a vendor report
    wins; without one the scanner's publication date is recorded (R1, NOTES.md), and
    deadline() lets it only bring the due time forward from discovery. A date after
    discovery is bad data. A due time already set is never moved later."""
    stated = previous.get("releaseSource") != "scanner-publication" and previous.get("releasedAt")
    for source, dates in (("feed", [advisory.get("releasedAt")]),
                          ("vendor-report", [h.get("releasedAt") for h in hits])):
        found = [d for d in dates if d]
        if found:
            return min([*found, *([stated] if stated else [])]), source
    if stated:
        return stated, previous.get("releaseSource") or "feed"
    dates = [h.get("publishedAt") for h in hits] + [previous.get("releasedAt")]
    found = [d for d in dates if d and d <= discovered]
    return (min(found), "scanner-publication") if found else (None, None)


def scanner_findings(assets, reports, advisories, findings, previous, now):
    """Overlay what the scanners saw on what the inventory shows. One finding per
    advisory and asset. Only a successful, supported report that still covers the
    package class closes a scanner finding."""
    known = {f["id"]: f for f in findings}
    before = {f["id"]: f for f in previous}
    published = {a["id"]: a for a in advisories}
    seen = {}
    for report in reports:
        for hit in report["findings"]:
            key = f"{hit['id']}/{report['assetId']}"
            seen.setdefault(key, []).append(hit)
    classes = {a["assetId"]: a["classes"] for a in assets}
    for key, hits in seen.items():
        identifier, asset = key.rsplit("/", 1)
        advisory = published.get(identifier, {})
        old = known.get(key)
        finding = dict(old) if old else {"id": key, "discoveredAt": now, "dueAt": None, "releasedAt": None,
                                         "severity": None, "exploit": None}
        severities = [s for s in [advisory.get("severity"), *[h["severity"] for h in hits]] if s]
        released, source = release(before.get(key, {}), advisory, hits, finding["discoveredAt"])
        exploits = [advisory.get("exploit"), finding.get("exploit"), *[h.get("exploit") for h in hits]]
        finding.update(
            classes=classes[asset], releasedAt=released, releaseSource=source,
            severity=max(severities, key=RANK.get, default=None),
            exploit=True if True in exploits else False if False in exploits else None,
            fixAvailable=any(h["fixAvailable"] for h in hits) or advisory.get("fixAvailable") is True,
            components=sorted({h["component"] for h in hits}),
            packageClasses=sorted({h["class"] for h in hits}), state="open", verifiedAt=None)
        finding.update(assessment.deadline(finding, finding["dueAt"]))
        known[key] = finding
    by_asset = {r["assetId"]: r for r in reports}
    for key, old in before.items():
        if key in seen or "packageClasses" not in old:
            continue
        report = by_asset.get(key.rsplit("/", 1)[1])
        covered = (report is not None and report["status"] == "ok" and report["supported"]
                   and set(old["packageClasses"]) <= set(report["classes"]))
        current = known[key]
        inventory_open = current["state"] == "open" and current.get("inventoryOpen")
        if covered and not inventory_open:
            current.update(state="closed", verifiedAt=old["verifiedAt"] or now)
        else:
            current.update(state="open", verifiedAt=None)
    return list(known.values())


def assess(assets, feeds, required, previous, now, execute, owner=None, next_window=None):
    """`feeds` pairs each source's state with its advisories."""
    merged, feed_problems = merge_feeds(feeds, required, now)
    advisories = [a for _, items in feeds for a in items]
    reports = []
    for asset in assets:
        if asset["kind"] == "vendor":
            report = scan.vendor(asset, now)
        else:
            report = scan.scan(asset, execute, now, merged["feedSha256"])
        if report:
            reports.append(report)

    inventory = [{**c, "assetId": a["assetId"], "classes": a["classes"]}
                 for a in assets for c in a.get("components", [])]
    findings = assessment.ingest(advisories, inventory, previous, now)
    entries = {(i["assetId"], i["component"]): i for i in inventory}
    for advisory in advisories:
        for (asset, component), entry in entries.items():
            key = f"{advisory['id']}/{asset}"
            if component == advisory["component"]:
                for finding in findings:
                    if finding["id"] == key:
                        finding["inventoryOpen"] = (entry["running"] is None
                                                    or entry["running"] in advisory["affected"])
    findings = scanner_findings(assets, reports, advisories, findings, previous, now)

    changed = {a["assetId"]: a.get("changedAt") for a in assets}
    expected = {a["assetId"]: a["classes"] for a in assets}
    result = assessment.coverage(expected, reports, merged, findings, now, changed)
    gaps = feed_problems + [g for g in result["gaps"] if not g.startswith("feed:")]
    for report in reports:
        updated = report.get("dataUpdatedAt")
        if updated and assessment.moment(now) - assessment.moment(updated) > SCANNER_DATA_AGE:
            gaps.append(f"{report['assetId']}:SCANNER_DATA_STALE")
    if not owner:
        gaps.append("escalation:NO_OWNER")
    due = assessment.stamp(assessment.moment(now) + INTERVAL)
    uncovered = {g.split(":")[0] for g in gaps}
    open_findings = [f for f in findings if f["state"] != "closed"]
    summaries = [{"assetId": a["assetId"], "covered": a["assetId"] not in uncovered, "nextDueAt": due}
                 for a in assets]
    return {"assessedAt": now, "complete": not gaps, "clean": not gaps and not open_findings, "gaps": gaps,
            "assets": summaries, "nextAssessmentDueAt": due,
            "reports": [{k: v for k, v in r.items() if k != "findings"} for r in reports],
            "findings": findings,
            "missedUpdates": [f["id"] for f in open_findings
                              if assessment.moment(now) > assessment.moment(f["dueAt"])],
            "alerts": assessment.alerts(findings, now, owner or "UNASSIGNED", next_window)}


def overdue(report, expected, now):
    """Read from outside: an asset is overdue once its due time has passed or it was never assessed."""
    due = {a["assetId"]: a["nextDueAt"] for a in report["assets"]} if report else {}
    return [a for a in expected
            if a not in due or assessment.moment(now) > assessment.moment(due[a])]


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["run", "overdue"])
    parser.add_argument("config")
    parser.add_argument("target", help="state folder for run, coverage file for overdue")
    parser.add_argument("--now", default=datetime.now(timezone.utc).strftime(assessment.STAMP))
    args = parser.parse_args(argv)
    try:
        config = json.loads(Path(args.config).read_text())
        if args.action == "overdue":
            path = Path(args.target)
            late = overdue(json.loads(path.read_text()) if path.exists() else None,
                           [a["assetId"] for a in config["assets"]], args.now)
            print(json.dumps({"overdue": late}))
            return 1 if late else 0
        state = Path(args.target)
        history = state / "findings.json"
        previous = json.loads(history.read_text()) if history.exists() else []
        feeds = [feeds_module.load({"source": name}, state) for name in config["requiredSources"]]
        feeds = [pair for pair in feeds if pair[0].get("lastAttemptAt")]  # never fetched: not configured
        report = assess(config["assets"], feeds, config["requiredSources"], previous, args.now, scan.run,
                        owner=config["owner"], next_window=config.get("nextWindow"))
        state.mkdir(parents=True, exist_ok=True)
        feeds_module.write(history, json.dumps(report["findings"]))
        feeds_module.write(state / "scan-coverage.json", json.dumps(report, indent=2))
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps({k: report[k] for k in ("complete", "clean", "gaps", "missedUpdates")}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
