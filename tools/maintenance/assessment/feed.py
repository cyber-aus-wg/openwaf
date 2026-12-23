#!/usr/bin/env python3
"""Refresh signed advisory feeds from an approved upstream or an offline mirror (VUL-10).

    feed.py refresh SOURCES.json STATE_DIR

A source is a folder or HTTPS location holding advisories.json and its detached
Ed25519 signature. A failed refresh keeps the last good data and its time, and
records why. A `scannerDatabase` entry also downloads the Trivy databases.
Exit 0 all refreshed, 1 a refresh failed, 2 no sources to refresh.
"""
import argparse
import json
import os
import subprocess
import sys
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(1, str(Path(__file__).resolve().parents[1] / "selection"))
import assessment  # noqa: E402
from selection import signature_is_valid  # noqa: E402

DATA, SIGNATURE = "advisories.json", "advisories.json.sig"
LIMIT = 64 * 1024 * 1024
CLOCK_SKEW = timedelta(minutes=5)
DATABASE_AGE = timedelta(hours=24)
SEVERITIES = (None, "critical", "high", "medium", "low")


def write(path, text):
    temporary = path.with_name(path.name + ".tmp")
    temporary.write_text(text)
    os.replace(temporary, path)


def read(location, name):
    if "://" not in location:
        with open(Path(location) / name, "rb") as handle:
            data = handle.read(LIMIT + 1)
    else:
        with urllib.request.urlopen(f"{location.rstrip('/')}/{name}", timeout=60) as response:
            if not response.url.startswith("https://"):
                raise OSError("redirected away from HTTPS")
            data = response.read(LIMIT + 1)
    if len(data) > LIMIT:
        raise OSError("feed too large")
    return data


def valid(advisory):
    if not (isinstance(advisory, dict) and advisory.keys() >= {
            "id", "component", "affected", "severity", "exploit", "releasedAt", "fixAvailable"}):
        return False
    if advisory["releasedAt"] is not None:
        assessment.moment(advisory["releasedAt"])
    return (isinstance(advisory["id"], str) and isinstance(advisory["component"], str)
            and isinstance(advisory["affected"], list) and advisory["severity"] in SEVERITIES
            and advisory["exploit"] in (None, True, False) and isinstance(advisory["fixAvailable"], bool))


def fetch(source, previous, now):
    """Return (error, data, document, newer). Only signed content can show a newer feed."""
    location = source["location"]
    if "://" in location and not location.startswith("https://"):
        return "INSECURE_LOCATION", None, None, False
    try:
        data, signature = read(location, DATA), read(location, SIGNATURE)
    except (OSError, ValueError):
        return "UNREACHABLE", None, None, False
    if not signature_is_valid(data, signature, source["publicKey"]):
        return "BAD_SIGNATURE", None, None, False
    newer = False
    try:
        document = json.loads(data)
        if document["source"] != source["source"]:
            return "WRONG_SOURCE", None, None, False
        published = assessment.moment(document["publishedAt"])
        current = previous.get("publishedAt")
        newer = not current or published > assessment.moment(current)
        if current and published < assessment.moment(current):
            return "OLDER_THAN_CURRENT", None, None, False
        if published > assessment.moment(now) + CLOCK_SKEW:
            return "PUBLISHED_IN_FUTURE", None, None, False
        if assessment.moment(document["expiresAt"]) <= assessment.moment(now):
            return "EXPIRED", None, None, newer
        if not (isinstance(document["advisories"], list) and all(map(valid, document["advisories"]))):
            return "SCHEMA", None, None, newer
    except (ValueError, KeyError, TypeError):
        return "SCHEMA", None, None, newer
    return None, data, document, False


def load(source, state_dir):
    """The recorded state and last good advisories; a source never refreshed has neither."""
    name, folder = source["source"], Path(state_dir) / "feeds"
    empty = {"source": name, "publishedAt": None, "lastSuccessAt": None, "expiresAt": None,
             "feedSha256": None, "newerUnprocessed": False, "lastError": "NEVER_REFRESHED"}
    path = folder / f"{name}.feed.json"
    state = json.loads(path.read_text()) if path.exists() else empty
    data = folder / f"{name}.advisories.json"
    return state, json.loads(data.read_text())["advisories"] if data.exists() else []


def refresh(source, state_dir, now, scanner=lambda: None):
    state, _ = load(source, state_dir)
    folder = Path(state_dir) / "feeds"
    folder.mkdir(parents=True, exist_ok=True)
    error, data, document, newer = fetch(source, state, now)
    if error:
        state = assessment.refresh(state, now, error=error)
        state["newerUnprocessed"] = state["newerUnprocessed"] or newer
    else:
        write(folder / f"{source['source']}.advisories.json", data.decode())
        state = assessment.refresh(state, now, data=data, published=document["publishedAt"],
                                   expires=document["expiresAt"])
    state.update(location=source["location"], lastAttemptAt=now, scannerVersion=scanner())
    write(folder / f"{source['source']}.feed.json", json.dumps(state))
    return state


def execute(command):
    return subprocess.run(command, check=True, capture_output=True, text=True, timeout=900).stdout


def scanner_database(config, state_dir, now, execute=execute):
    """Download the Trivy databases from the configured OCI repositories only
    (VUL-10). There is no default. TRIVY_CACHE_DIR names where they are kept."""
    path = Path(state_dir) / "scanner-db.json"
    state = json.loads(path.read_text()) if path.exists() else {"lastSuccessAt": None, "updatedAt": None}
    state.update(lastAttemptAt=now, lastError=None)
    if not config.get("repository"):
        state["lastError"] = "NO_REPOSITORY"
    else:
        try:
            execute(["trivy", "image", "--quiet", "--download-db-only", "--db-repository", config["repository"]])
            if config.get("javaRepository"):
                execute(["trivy", "image", "--quiet", "--download-java-db-only", "--java-db-repository",
                         config["javaRepository"]])
            version = json.loads(execute(["trivy", "--version", "--format", "json"]))
            state["updatedAt"] = version["VulnerabilityDB"]["UpdatedAt"][:19] + "Z"
            if assessment.moment(now) - assessment.moment(state["updatedAt"]) > DATABASE_AGE:
                state["lastError"] = "DATABASE_STALE"
            else:
                state["lastSuccessAt"] = now
        except (OSError, ValueError, KeyError, TypeError, subprocess.SubprocessError):
            state["lastError"] = "DOWNLOAD_FAILED"
    path.parent.mkdir(parents=True, exist_ok=True)
    write(path, json.dumps(state))
    return state


def trivy_version():
    try:
        done = subprocess.run(["trivy", "--version", "--format", "json"], check=True, capture_output=True,
                              text=True, timeout=60)
        return json.loads(done.stdout)["Version"]
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return None


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("action", choices=["refresh"])
    parser.add_argument("sources")
    parser.add_argument("state_dir")
    args = parser.parse_args(argv)
    now = datetime.now(timezone.utc).strftime(assessment.STAMP)
    try:
        config = json.loads(Path(args.sources).read_text())
        sources = config["sources"]
        if not sources:
            raise ValueError("no advisory sources configured")
        database = config.get("scannerDatabase")
        updated = [scanner_database(database, args.state_dir, now)] if database is not None else []
        states = [refresh(s, args.state_dir, now, scanner=trivy_version) for s in sources]
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(states + updated, indent=2))
    return 1 if any(s["lastError"] for s in states + updated) else 0


if __name__ == "__main__":
    sys.exit(main())
