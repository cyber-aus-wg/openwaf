#!/usr/bin/env python3
"""The catalogue refresh the 008 host timer starts (FR-008-03, FR-008-04, T010).

    refresh.py refresh CONFIG STATE_DIR

One run: take the lock, refresh the approved source listing through scheduler.step() when due,
select the eligible release, and take a newly eligible one through provenance and staging. It then
stops at PendingApproval. It never activates, approves, composes into the live gateway or holds a
signing key. The 15-minute policy availability check belongs to 005 and is not run here.

CONFIG is JSON with exactly: schemaVersion, settings (the 008 settings record), branches (approved
support dates and engine minimums), assetName (release archive name with {version}; the detached
signature is that name plus .asc), and optionally trust {keyring, fingerprint} and bounds
{bytes, entries, expandedBytes, seconds}. It cannot name a source address: the source is fixed here.
Without trust or bounds an eligible release is reported Blocked and nothing is downloaded. A
disconnected site makes no call at all; an unprocessed release there is Blocked until it is imported.

A failed request is retried inside the run by the scheduler's backoff, for at most RETRY_BUDGET;
later retries wait for the next timer run.

Exit 0: current, or a candidate is held pending approval. 1: the source failed, the catalogue is
not current, or the candidate is blocked or rejected. 2: the configuration or state is unusable.
"""
import fcntl
import hashlib
import json
import os
import re
import shutil
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

# The unit runs python3 -I, which leaves the script's folder off the path.
sys.path.insert(0, str(Path(__file__).resolve().parent))
import observability  # noqa: E402
import provenance  # noqa: E402
import scheduler  # noqa: E402
import selection  # noqa: E402
import staging  # noqa: E402

LISTING = "https://api.github.com/repos/coreruleset/coreruleset/releases?per_page=100&page="
MAX_PAGES = 10
TIMER_SLACK = timedelta(minutes=10)    # the timer's randomised delay and accuracy
RETRY_BUDGET = 900                     # seconds; inside the unit's TimeoutStartSec
TRANSIENT = {"TRANSFER_FAILED", "TLS_FAILED", "TRUNCATED", "RATE_LIMITED"}
TAG = re.compile(r"^v(\d+\.\d+\.\d+(?:-rc\d+)?)$")
KEYS = {"schemaVersion", "settings", "branches", "assetName"}
OPTIONAL = {"trust", "bounds"}
SETTINGS_KEYS = {"schemaVersion", "provider", "channel", "activation", "connection", "approvedLine",
                 "compatibilityApproved", "engine", "schedule", "notifyFailures", "retainRevisions"}


class Invalid(Exception):
    pass


def load_config(path):
    try:
        config = json.loads(Path(path).read_text())
        settings, schedule = config["settings"], config["settings"]["schedule"]
        ok = (KEYS <= set(config) <= KEYS | OPTIONAL
              and config["schemaVersion"] == "1.0.0" == settings["schemaVersion"]
              and set(settings) == SETTINGS_KEYS
              and settings["provider"] == "owasp-crs"
              and settings["channel"] in ("Stable", "Current")
              and settings["activation"] in ("automatic", "manual")
              and settings["connection"] in ("online", "disconnected")
              and 0 < schedule["policyCheckMinutes"] <= 15
              and 0 < schedule["catalogueRefreshHours"] <= 6
              and re.fullmatch(r"[A-Za-z0-9._-]*\{version\}[A-Za-z0-9._-]*", config["assetName"])
              and all({"branch", "supportUntil", "engineMinimum"} <= set(b) for b in config["branches"])
              and ("trust" not in config or set(config["trust"]) == {"keyring", "fingerprint"})
              and ("bounds" not in config
                   or set(config["bounds"]) == {"bytes", "entries", "expandedBytes", "seconds"}))
    except (OSError, ValueError, KeyError, TypeError) as error:
        raise Invalid(f"configuration unreadable: {type(error).__name__}") from error
    if not ok:
        raise Invalid("configuration refused")
    return config


def write(path, value):
    temporary = path.with_suffix(".tmp")
    with open(temporary, "w", encoding="utf-8") as handle:
        json.dump(value, handle, sort_keys=True)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)


def read(path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text())
    except ValueError as error:
        raise Invalid(f"{path.name} is not readable") from error


def support_warnings(branches, line, now):
    """INV-11: warnings 90 and 30 days before the approved line's support ends."""
    until = next((b.get("supportUntil") for b in branches if b["branch"] == line), None)
    if not until:
        return ["SUPPORT_DATE_UNKNOWN"]
    left = (datetime.strptime(until, "%Y-%m-%d").date() - now.date()).days
    if left < 0:
        return ["SUPPORT_ENDED"]
    if left <= 30:
        return ["SUPPORT_ENDS_WITHIN_30_DAYS"]
    if left <= 90:
        return ["SUPPORT_ENDS_WITHIN_90_DAYS"]
    return []


def fetch_listing(config, transport):
    """Every page of the approved release listing, as (catalogue, assets) or a refusal."""
    entries = []
    for page in range(1, MAX_PAGES + 1):
        result = transport(LISTING + str(page))
        if result.get("ok") is False:
            return {key: result[key] for key in ("reason", "retryAfterSeconds") if key in result}
        chain = provenance.check_redirect(result["chain"])
        if not chain["ok"]:
            return {"reason": chain["reason"]}
        if len(result["body"]) != result["contentLength"]:
            return {"reason": "TRUNCATED"}
        try:
            found = json.loads(result["body"])
            if not isinstance(found, list):
                return {"reason": "LISTING_INVALID"}
            entries += found
        except ValueError:
            return {"reason": "LISTING_INVALID"}
        if len(found) < 100:
            break
    else:
        return {"reason": "LISTING_TOO_LONG"}

    minimum = {b["branch"]: b["engineMinimum"] for b in config["branches"]}
    releases, assets = [], {}
    try:
        for entry in entries:
            tag = TAG.match(entry["tag_name"])
            if not tag:
                continue
            version = tag.group(1)
            name = config["assetName"].format(version=version)
            files = {a["name"]: a for a in entry.get("assets", []) if a["name"] in (name, name + ".asc")}
            stamp = hashlib.sha256(json.dumps(
                [[n, a.get("size"), a.get("updated_at"), a.get("digest"), a["browser_download_url"]]
                 for n, a in sorted(files.items())]).encode()).hexdigest()
            state = "draft" if entry["draft"] else "preview" if entry["prerelease"] or "-rc" in version else "stable"
            # A branch with no approved engine minimum is never eligible.
            releases.append({"version": version, "state": state, "publishedAt": entry.get("published_at"),
                             "engineMinimum": minimum.get(selection.branch_of(version), "999"),
                             "stamp": stamp})
            if len(files) == 2:
                assets[version] = [files[name]["browser_download_url"], files[name + ".asc"]["browser_download_url"]]
    except (KeyError, TypeError, AttributeError):
        return {"reason": "LISTING_INVALID"}
    if not releases:
        return {"reason": "LISTING_EMPTY"}
    return {"catalogue": {"releases": releases, "branches": config["branches"]}, "assets": assets}


def refresh_listing(config, folder, state, transport, clock, sleep):
    """Drive scheduler.step() for the refresh action, retrying inside the run budget."""
    settings, waited = config["settings"], 0
    now = clock()
    due = scheduler.parse(state["nextCatalogueRefreshAt"])
    if now < due <= now + TIMER_SLACK:
        state["nextCatalogueRefreshAt"] = scheduler.stamp(now)
    while True:
        attempt = {}

        def fetch(action, moment):
            found = fetch_listing(config, transport)
            attempt.update(found)
            if "catalogue" in found:
                write(folder / "catalogue.json", found)
                canonical = json.dumps(found["catalogue"], sort_keys=True).encode()
                return {"status": "ok", "digest": hashlib.sha256(canonical).hexdigest()}
            if found["reason"] == "RATE_LIMITED":
                return {"status": "rate-limited", "retryAfterSeconds": found.get("retryAfterSeconds", 3600)}
            return {"status": "error"}

        now = clock()
        state, _ = scheduler.step(state, now, settings, fetch, actions=(scheduler.REFRESH,))
        if not attempt:
            return state
        state["lastAttemptAt"] = scheduler.stamp(now)
        state["lastError"] = attempt.get("reason")
        write(folder / "schedule.json", state)
        if "catalogue" in attempt:
            return state
        retry = scheduler.parse(state["notBefore"][scheduler.REFRESH])
        delay = int((retry - now).total_seconds()) + 1
        if waited + delay > RETRY_BUDGET:
            return state
        waited += delay
        sleep(delay)


def process(config, folder, version, stamp, assets, previous, transport):
    """Take a newly eligible release through provenance and staging, then hold it for approval."""
    trust, bounds = config.get("trust"), config.get("bounds")
    for value, reason in ((trust and Path(trust["keyring"]).is_file(), "TRUST_NOT_PROVISIONED"), (bounds, "BOUNDS_NOT_CONFIGURED"),
                          (version in assets, "ASSET_MISSING")):
        if not value:
            return {"version": version, "state": "Blocked", "reason": reason}
    identity = f"{stamp}:{trust['fingerprint']}"
    staged = folder / "staged" / version
    if previous and previous.get("identity") == identity and previous["state"] != "Blocked":
        if previous["state"] == "Rejected" or staged.is_dir():
            return previous
    if config["settings"]["connection"] == "disconnected":
        return {"version": version, "state": "Blocked", "reason": "IMPORT_REQUIRED"}

    def rejected(reason):
        shutil.rmtree(incoming, ignore_errors=True)
        state = "Blocked" if reason in TRANSIENT else "Rejected"
        return {"version": version, "state": state, "reason": reason, "identity": identity}

    incoming = folder / "incoming" / version
    shutil.rmtree(incoming, ignore_errors=True)
    incoming.mkdir(parents=True)
    paths = []
    for url in assets[version]:
        path = incoming / url.rsplit("/", 1)[1]
        got = provenance.fetch(url, path, transport=transport)
        if not got["ok"]:
            return rejected(got["reason"])
        paths.append(path)
    archive, signature = paths
    # No approval exists yet: the digest is recorded here, and the 005 approval must later bind it.
    verdict = provenance.verify(archive, signature, trust["keyring"], trust["fingerprint"],
                                provenance.content_digest(archive))
    if not verdict["ok"]:
        return rejected(verdict["reason"])
    shutil.rmtree(staged, ignore_errors=True)
    staged.mkdir(parents=True)
    result = staging.stage(archive, staged, bounds)
    if not result["ok"]:
        staged.rmdir()
        return rejected(result["reason"])
    return {"version": version, "state": "PendingApproval", "reason": None, "identity": identity,
            "digest": verdict["digest"], "signer": verdict["signer"],
            "gates": {"provenance": "passed", "staging": "passed", "composition": "not-run",
                      "replica": "not-run", "approval": "pending"}}


def run(config, folder, transport, clock, sleep):
    settings = config["settings"]
    state = read(folder / "schedule.json", None) or scheduler.initial(clock())
    state = refresh_listing(config, folder, state, transport, clock, sleep)
    write(folder / "schedule.json", state)

    now = clock()
    listing = read(folder / "catalogue.json", None)
    previous = read(folder / "status.json", {}).get("candidate")
    decision = {"selected": None, "reasons": [], "notices": []}
    candidate = previous
    if listing:
        decision = selection.select(listing["catalogue"], settings, scheduler.stamp(now))
        version = decision["selected"]
        if version is None:
            candidate = None
        else:
            stamp = next(r["stamp"] for r in listing["catalogue"]["releases"] if r["version"] == version)
            same = previous if previous and previous["version"] == version else None
            candidate = process(config, folder, version, stamp, listing["assets"], same, transport)

    freshness = scheduler.freshness(state, now)
    error = state.get("lastError")
    status = {
        "schemaVersion": "1.0.0", "connection": settings["connection"], "channel": settings["channel"],
        "lastAttemptAt": state.get("lastAttemptAt"), "lastSuccessAt": state["lastCatalogueSuccess"],
        "nextRefreshAt": state["nextCatalogueRefreshAt"] if settings["connection"] == "online" else None,
        "lastError": error, "freshness": freshness, "evidenceAgeSeconds": scheduler.evidence_age(state, now),
        "available": decision["selected"], "reasons": decision["reasons"],
        "notices": sorted(set(decision["notices"])
                          | set(support_warnings(config["branches"], settings["approvedLine"], now))),
        "candidate": candidate,
    }
    write(folder / "status.json", status)
    observability.record(folder, observability.refresh_events(status, scheduler.stamp(now)))
    print(json.dumps(status, sort_keys=True))
    held = candidate is None or candidate["state"] == "PendingApproval"
    return 0 if held and error is None and freshness == "current" and not decision["reasons"] else 1


def main(argv=None, transport=None, clock=None, sleep=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 3 or argv[0] != "refresh":
        print("usage: refresh.py refresh CONFIG STATE_DIR", file=sys.stderr)
        return 2
    transport = transport or provenance.https_get
    clock = clock or (lambda: datetime.now(timezone.utc).replace(microsecond=0))
    try:
        config = load_config(argv[1])
        folder = Path(argv[2])
        folder.mkdir(mode=0o700, parents=True, exist_ok=True)
        with open(folder / "refresh.lock", "w") as lock:
            try:
                fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except BlockingIOError:
                print("another refresh is running", file=sys.stderr)
                return 1
            return run(config, folder, transport, clock, sleep or time.sleep)
    except (Invalid, OSError) as error:
        print(f"ERROR {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
