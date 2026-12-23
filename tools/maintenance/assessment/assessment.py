#!/usr/bin/env python3
"""Patch deadlines, feed freshness, coverage and escalation (FR-005-01, FR-005-02).

    assessment.py findings.json --now UTC     print each finding's deadline and state

Every function takes the clock as an argument. Unknown data shortens a deadline
and escalates; it never lengthens one.
"""
import argparse
import calendar
import hashlib
import json
import sys
from datetime import datetime, timedelta

STAMP = "%Y-%m-%dT%H:%M:%SZ"
EXPOSED = {"online-service", "exposed-server-os", "exposed-device-os"}
FORTNIGHT = {"office", "browser", "browser-extension", "email", "pdf", "security"}
MONTHLY = {"other-application", "workstation-os", "internal-server-os", "internal-device-os"}
URGENT, TWO_WEEKS = timedelta(hours=48), timedelta(days=14)


def moment(text):
    return datetime.strptime(text, STAMP)


def stamp(value):
    return value.strftime(STAMP)


def next_month(value):
    year, month = (value.year + 1, 1) if value.month == 12 else (value.year, value.month + 1)
    return value.replace(year=year, month=month, day=min(value.day, calendar.monthrange(year, month)[1]))


def deadline(item, previous):
    """Earliest due time over every classification, never later than `previous`."""
    escalate = set()
    if item["releasedAt"] is None:
        escalate.add("UNKNOWN_RELEASE_TIME")
        candidates = [moment(item["discoveredAt"])]
    else:
        released = moment(item["releasedAt"])
        if item["severity"] is None:
            escalate.add("UNKNOWN_SEVERITY")
        if item["exploit"] is None:
            escalate.add("UNKNOWN_EXPLOIT")
        candidates = []
        for name in item["classes"] or [None]:
            if name in EXPOSED:
                calm = item["severity"] not in (None, "critical") and item["exploit"] is False
                candidates.append(released + (TWO_WEEKS if calm else URGENT))
            elif name in FORTNIGHT:
                candidates.append(released + TWO_WEEKS)
            elif name in MONTHLY:
                candidates.append(next_month(released))
            else:
                escalate.add("UNKNOWN_CLASS")
                candidates.append(released + URGENT)
        if item.get("releaseSource") == "scanner-publication":
            # Not the vendor's release, which stays unknown: it may only bring the due time forward.
            escalate.update(("UNKNOWN_RELEASE_TIME", "RELEASE_FROM_PUBLICATION"))
            candidates.append(moment(item["discoveredAt"]))
    if previous:
        candidates.append(moment(previous))
    return {"dueAt": stamp(min(candidates)), "escalate": sorted(escalate)}


def status(released, due, now, verified):
    """A verification at the due instant is in time; one second later is a breach."""
    if verified:
        return "closed" if moment(verified) <= moment(due) else "closed-breached"
    if moment(now) > moment(due):
        return "breached"
    start = moment(released or due)
    return "warning" if moment(now) >= start + (moment(due) - start) * 0.75 else "open"


def ingest(advisories, inventory, previous, now):
    """One finding per advisory and asset. Only an observed running version outside
    the affected list closes it; installation alone or missing data does not.
    Versions are matched exactly as the advisory source lists them."""
    known = {f["id"]: f for f in previous}
    for advisory in advisories:
        for entry in inventory:
            if entry["component"] != advisory["component"]:
                continue
            key = f"{advisory['id']}/{entry['assetId']}"
            old = known.get(key)
            affected = entry["running"] in advisory["affected"] or entry["installed"] in advisory["affected"]
            if old is None and not (affected or entry["running"] is None):
                continue
            finding = old or {"id": key, "discoveredAt": now, "dueAt": None, "verifiedAt": None, "state": "open"}
            finding = {**finding, "classes": entry["classes"], "releasedAt": advisory["releasedAt"],
                       "severity": advisory["severity"], "exploit": advisory["exploit"],
                       "fixAvailable": advisory["fixAvailable"]}
            finding.update(deadline(finding, finding["dueAt"]))
            if entry["running"] is None or entry["running"] in advisory["affected"]:
                finding.update(state="open", verifiedAt=None)
            else:
                finding.update(state="closed", verifiedAt=finding["verifiedAt"] or now)
            known[key] = finding
    return list(known.values())


def alerts(findings, now, owner, next_window):
    if not owner:
        raise ValueError("an escalation owner is required")
    result = []
    for finding in findings:
        state = status(finding["releasedAt"], finding["dueAt"], now, finding["verifiedAt"])
        if state.startswith("closed"):
            continue
        reasons = list(finding["escalate"])
        if state in ("warning", "breached"):
            reasons.append({"warning": "DEADLINE_WARNING", "breached": "DEADLINE_MISSED"}[state])
        if not finding["fixAvailable"]:
            reasons.append("NO_FIX")
        if next_window and next_window > finding["dueAt"]:
            reasons.append("WINDOW_TOO_LATE")
        result += [{"finding": finding["id"], "owner": owner, "reason": r, "dueAt": finding["dueAt"]}
                   for r in reasons]
    return result


def refresh(feed, now, *, data=None, published=None, expires=None, error=None):
    """Record a refresh attempt. A failure never moves the last successful time."""
    if error or not data:
        return {**feed, "lastError": error or "empty feed"}
    return {**feed, "lastSuccessAt": now, "lastError": None, "newerUnprocessed": False, "publishedAt": published,
            "expiresAt": expires, "feedSha256": "sha256:" + hashlib.sha256(data).hexdigest()}


def max_age(classes):
    if not classes or set(classes) & EXPOSED:
        return timedelta(days=1)
    return timedelta(days=7 if set(classes) & FORTNIGHT else 14)


def feed_gaps(feed, now):
    """A feed that never refreshed is both stale and expired, never merely unknown."""
    current = moment(now)
    return [code for code, bad in (
        ("FEED_ERROR", feed["lastError"]),
        ("FEED_STALE", not feed["lastSuccessAt"]
         or current - moment(feed["lastSuccessAt"]) > timedelta(hours=24)),
        ("FEED_UNPROCESSED", feed["newerUnprocessed"]),
        ("FEED_EXPIRED", not feed["expiresAt"] or current >= moment(feed["expiresAt"]))) if bad]


def coverage(assets, reports, feed, findings, now, changed=None):
    """`assets` maps each expected asset to its classes, `changed` to the time of
    its last material change. Absence is a gap. A report made before that change,
    or against other advisory data, no longer covers the asset. Vendor reports
    bring their own advisory data."""
    current = moment(now)
    gaps = [f"feed:{code}" for code in feed_gaps(feed, now)]
    if not assets:
        gaps.append("assets:NONE_EXPECTED")
    latest = {}
    for report in sorted(reports, key=lambda r: r["assessedAt"]):
        latest[report["assetId"]] = report
    for asset, classes in sorted(assets.items()):
        report = latest.get(asset)
        if report is None:
            gaps.append(f"{asset}:NO_REPORT")
        elif report["status"] != "ok":
            gaps.append(f"{asset}:SCAN_FAILED")
        elif not report["supported"]:
            gaps.append(f"{asset}:UNSUPPORTED")
        elif current - moment(report["assessedAt"]) > max_age(classes):
            gaps.append(f"{asset}:REPORT_TOO_OLD")
        elif (changed or {}).get(asset) and moment(report["assessedAt"]) < moment(changed[asset]):
            gaps.append(f"{asset}:REPORT_PREDATES_CHANGE")
        elif report.get("source") != "vendor" and report.get("feedSha256") != feed["feedSha256"]:
            gaps.append(f"{asset}:REPORT_PREDATES_FEED")
    open_findings = any(f["state"] != "closed" for f in findings)
    return {"complete": not gaps, "clean": not gaps and not open_findings, "gaps": gaps}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("findings")
    parser.add_argument("--now", required=True)
    args = parser.parse_args(argv)
    try:
        with open(args.findings, encoding="utf-8") as handle:
            items = json.load(handle)
        output = []
        for item in items:
            result = deadline(item, item.get("dueAt"))
            state = status(item["releasedAt"], result["dueAt"], args.now, item.get("verifiedAt"))
            output.append({"id": item["id"], **result, "state": state})
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(output, indent=2))
    return 1 if any(o["state"].endswith("breached") for o in output) else 0


if __name__ == "__main__":
    sys.exit(main())
