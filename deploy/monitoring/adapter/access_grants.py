#!/usr/bin/env python3
"""Turn 003 access grant, revocation, administrator and account changes into identity events (FR-004-02; LOG-10).

    access_grants.py GRANTS REVOCATIONS USERS OUTPUT_DIR

Runs on the host, with python3-yaml, as a periodic job. It reads the grant store, the
revocation list and the user file, all read-only, and compares them with the state it saved
last time. Each change is appended once to OUTPUT_DIR/access.log. Nothing in the 003
files is written, and password hashes, tokens and grant contents beyond these fields never
leave this file.

The records name no operator for a revocation, a membership or an account change, so the
actor is "unrecorded". Their time is the observation time unless the record carries one.
On the first pass every existing record is reported with reason "first-observed", because
its change time is unknown. activeRevision is "unrecorded": the files carry no revision.
A grant that cannot be read is reported and changes nothing; no administrator is withdrawn.
"""
import hashlib
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path

import yaml

NAME = re.compile(r"[a-z0-9][a-z0-9._-]{0,63}")
STAMP = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z")
GROUP = "openwaf-admins"
STATE = "access.state"
LOG = "access.log"


class Unreadable(Exception):
    """A record that is present but cannot be read: a real failure, the unit must fail."""


class Absent(Unreadable):
    """A site file that does not exist yet. The user file in particular is a site value the
    installer never creates, so until it arrives every pass reports this and changes nothing;
    the unit stays successful, because a permanently failed unit hides real failures behind
    one that is expected."""


def digest(*parts):
    return "acc-" + hashlib.sha256("|".join(parts).encode()).hexdigest()[:16]


def event(parts, moment, actor, target, action, result, reason):
    ident = digest(*parts)
    return {"schemaVersion": "1.0.0", "eventId": ident, "correlationId": ident, "time": moment,
            "source": "identity", "kind": "privilege", "actor": actor, "target": target, "action": action,
            "result": result, "activeRevision": "unrecorded", "asset": "identity", "reason": reason}


def read_grants(grants_path, revocations_path, users_path):
    """The records the reconciler and the sign-in service act on, reduced to the fields we report."""
    try:
        grants = json.loads(grants_path.read_text(encoding="utf-8"))["grants"]
        revoked = json.loads(revocations_path.read_text(encoding="utf-8"))
        document = yaml.safe_load(users_path.read_text(encoding="utf-8"))["users"]
    except FileNotFoundError as error:
        raise Absent(f"{type(error).__name__}: {error}") from None
    except (OSError, ValueError, KeyError, TypeError, yaml.YAMLError) as error:
        raise Unreadable(f"{type(error).__name__}: {error}") from None
    if not isinstance(revoked, list) or not isinstance(document, dict):
        raise Unreadable("revocation list or user file has an unexpected shape")
    records = {}
    for grant in grants:
        try:
            ident, holder, approver = grant["grant"], grant["actor"], grant["approver"]
            approved, used, ended = grant["approvedAt"], grant["lastUsedAt"], grant.get("revokedAt")
        except (KeyError, TypeError) as error:
            print(f"openwaf-access-adapter: grant without {error} skipped", file=sys.stderr, flush=True)
            continue
        if not all(NAME.fullmatch(v) for v in (ident, holder, approver)) \
                or not all(STAMP.fullmatch(v) for v in (approved, used)) \
                or (ended is not None and not STAMP.fullmatch(str(ended))):
            print("openwaf-access-adapter: grant with an unusable field skipped", file=sys.stderr, flush=True)
            continue
        records[ident] = {"holder": holder, "approver": approver, "approvedAt": approved, "lastUsedAt": used,
                          "revoked": bool(ended) or ident in revoked, "revokedAt": ended}
    accounts = sorted(name for name in document if NAME.fullmatch(str(name)))
    admins = sorted(name for name in accounts if GROUP in ((document[name] or {}).get("groups") or []))
    return {"grants": records, "accounts": accounts, "admins": admins}


def changes(previous, current, now, first):
    """Events for everything that differs from the saved state."""
    found, before = [], previous.get("grants", {})
    reason_new = "first-observed" if first else None
    for ident, record in sorted(current["grants"].items()):
        old = before.get(ident)
        if old is None:
            found.append(event(["grant-approved", ident, record["approvedAt"]], record["approvedAt"],
                               record["approver"], record["holder"], "grant-approved", "succeeded", "approved"))
        elif old["lastUsedAt"] != record["lastUsedAt"]:
            found.append(event(["grant-used", ident, record["lastUsedAt"]], record["lastUsedAt"],
                               record["holder"], "management", "grant-used", "succeeded", "used"))
        if record["revoked"] and not (old or {}).get("revoked"):
            found.append(event(["grant-revoked", ident], record["revokedAt"] or now, "unrecorded",
                               record["holder"], "grant-revoked", "succeeded", "revoked"))
    for kind, label, added, removed in (
            ("membership", "membership", set(current["admins"]) - set(previous.get("admins", [])),
             set(previous.get("admins", [])) - set(current["admins"])),
            ("account", "account", set(current["accounts"]) - set(previous.get("accounts", [])),
             set(previous.get("accounts", [])) - set(current["accounts"]))):
        for name in sorted(added):
            found.append(event([f"{kind}-added", name, now], now, "unrecorded", name, f"{label}-added",
                               "succeeded", reason_new or ("granted" if kind == "membership" else "created")))
        for name in sorted(removed):
            found.append(event([f"{kind}-removed", name, now], now, "unrecorded", name, f"{label}-removed",
                               "succeeded", "removed"))
    return found


def step(grants_path, revocations_path, users_path, output_dir):
    """Append the changes since the last pass. None if a 003 site file is absent (nothing to do),
    False if a record that exists cannot be read, True otherwise."""
    output = Path(output_dir)
    try:
        previous = json.loads((output / STATE).read_text())
        first = False
    except (FileNotFoundError, ValueError):
        previous, first = {}, True
    try:
        current = read_grants(Path(grants_path), Path(revocations_path), Path(users_path))
    except Absent as error:
        print(f"openwaf-access-adapter: cannot read records: {error}", file=sys.stderr, flush=True)
        return None
    except Unreadable as error:
        print(f"openwaf-access-adapter: cannot read records: {error}", file=sys.stderr, flush=True)
        return False
    now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    found = changes(previous, current, now, first)
    if found:
        with open(output / LOG, "a", encoding="utf-8") as handle:
            handle.write("".join(json.dumps(e, separators=(",", ":")) + "\n" for e in found))
    temporary = output / (STATE + ".tmp")
    temporary.write_text(json.dumps(current, sort_keys=True))
    os.replace(temporary, output / STATE)
    return True


def main(argv):
    os.umask(0o022)  # the forwarder reads the events as a different user
    grants, revocations, users, output = argv
    result = step(grants, revocations, users, output)
    # An absent site file (None) is reported and changes nothing; the unit stays successful.
    # A record that exists but cannot be read (False) fails the unit so the failure is visible.
    return 0 if result is not False else 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
