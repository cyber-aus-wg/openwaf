#!/usr/bin/env python3
"""Make the administrator group follow current access grants (FR-003-03).

    grants.py reconcile  --grants G --revocations R --users U [--now TIME]
    grants.py revoke ID  --grants G --revocations R --users U
    grants.py watch      --grants G --revocations R --users U [--interval 300]

The identity service rereads the user file on every request, so withdrawing the
group also ends a running session. Revocations are kept apart from the grant
store, so a restored store or user file does not return access; reconcile after
any restore, before management is reachable. Unusable records withdraw every
administrator. Exit 0 reconciled, 2 records unusable or the change failed.
"""
import argparse
import fcntl
import json
import os
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))
import contracts  # noqa: E402

GROUP = "openwaf-admins"
TARGET = "management"
SCOPE = "admin"
IDLE = timedelta(days=45)


class Unusable(Exception):
    pass


def moment(text):
    return datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)


def stamp(value):
    return value.strftime("%Y-%m-%dT%H:%M:%SZ")


def a_year_after(value):
    """Twelve months, never more than 365 days."""
    try:
        later = value.replace(year=value.year + 1)
    except ValueError:  # 29 February
        later = value.replace(year=value.year + 1, day=28)
    return min(later, value + timedelta(days=365))


def limits(grant):
    """When each limit ends the grant. It is refused from that instant on."""
    anchor = max(moment(grant["approvedAt"]), moment(grant["lastUsedAt"]))
    return {"EXPIRED": moment(grant["expiresAt"]), "IDLE": anchor + IDLE,
            "REVALIDATION_OVERDUE": a_year_after(moment(grant["revalidatedAt"]))}


def refusals(grant, revoked, now):
    reasons = set(contracts.check("access-grant", grant, {"revoked": revoked}))
    reasons.update(code for code, end in limits(grant).items() if now >= end)
    if moment(grant["approvedAt"]) > now:
        reasons.add("NOT_YET_APPROVED")
    if grant["target"] != TARGET:
        reasons.add("WRONG_TARGET")
    if grant["scope"] != SCOPE:
        reasons.add("WRONG_SCOPE")
    return sorted(reasons)


def read_revocations(path):
    try:
        revoked = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, ValueError) as error:
        raise Unusable(f"revocation list: {error}") from None
    if not isinstance(revoked, list) or not all(isinstance(item, str) for item in revoked):
        raise Unusable("revocation list: not a list of grant identifiers")
    return revoked


def read_grants(path):
    try:
        grants = json.loads(path.read_text(encoding="utf-8"))["grants"]
        for grant in grants:
            if "SCHEMA" in contracts.check("access-grant", grant, {}) or grant.get("schemaVersion") != contracts.VERSION:
                raise Unusable("grant store: a record does not match the access-grant contract")
            limits(grant), moment(grant["approvedAt"])  # impossible dates
        if len({grant["grant"] for grant in grants}) != len(grants):
            raise Unusable("grant store: duplicate grant identifier")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as error:
        raise Unusable(f"grant store: {error}") from None
    return grants


def replace(path, text):
    """One step, keeping the mode and owner the identity service needs."""
    current = path.stat()
    temporary = path.with_name(path.name + ".new")
    temporary.write_text(text, encoding="utf-8")
    temporary.chmod(current.st_mode & 0o7777)
    if os.geteuid() == 0:
        os.chown(temporary, current.st_uid, current.st_gid)
    temporary.replace(path)


def set_administrators(users_path, actors):
    """Return the users who hold the group afterwards."""
    document = yaml.safe_load(users_path.read_text(encoding="utf-8"))
    changed, holders = False, []
    for name, user in document["users"].items():
        groups = user.get("groups") or []
        wanted = [g for g in groups if g != GROUP] if name not in actors else \
            groups if GROUP in groups else [*groups, GROUP]
        if wanted != groups:
            user["groups"], changed = wanted, True
        if name in actors:
            holders.append(name)
    if changed:
        replace(users_path, yaml.safe_dump(document, sort_keys=False))
    return sorted(holders)


def reconcile(grants_path, revocations_path, users_path, now):
    try:
        revoked = read_revocations(revocations_path)
        grants = read_grants(grants_path)
    except Unusable:
        set_administrators(users_path, set())
        raise
    refused, deadlines, actors = {}, [], set()
    for grant in grants:
        reasons = refusals(grant, revoked, now)
        if reasons:
            refused[grant["grant"]] = reasons
        else:
            actors.add(grant["actor"])
            deadlines.append(min(limits(grant).values()))
    return {"admins": set_administrators(users_path, actors), "refused": refused,
            "nextDeadline": stamp(min(deadlines)) if deadlines else None}


def revoke(ident, revocations_path):
    """Add to the list. A list that cannot be read is replaced by nothing."""
    revoked = read_revocations(revocations_path)
    temporary = revocations_path.with_name(revocations_path.name + ".new")
    temporary.write_text(json.dumps(sorted({*revoked, ident})) + "\n", encoding="utf-8")
    temporary.replace(revocations_path)


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    actions = parser.add_subparsers(dest="action", required=True)
    parsers = [actions.add_parser("reconcile"), actions.add_parser("revoke"), actions.add_parser("watch")]
    parsers[1].add_argument("grant")
    parsers[2].add_argument("--interval", type=float, default=300)
    for command in parsers:
        for name in ("--grants", "--revocations", "--users"):
            command.add_argument(name, required=True, type=Path)
        command.add_argument("--now", type=moment)
    args = parser.parse_args(argv)

    def once():
        # One writer at a time, so a slow reconciliation cannot undo a revocation.
        with open(args.users.with_name(args.users.name + ".lock"), "a") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            if args.action == "revoke":
                revoke(args.grant, args.revocations)
            return reconcile(args.grants, args.revocations, args.users,
                             args.now or datetime.now(timezone.utc))

    while True:
        report = None
        try:
            report = once()
            print(json.dumps(report), flush=True)
        except (Unusable, OSError, ValueError, KeyError, yaml.YAMLError) as error:
            print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr, flush=True)
            if args.action != "watch":
                return 2
        if args.action != "watch":
            return 0
        wait = args.interval
        if report and report["nextDeadline"]:
            until = (moment(report["nextDeadline"]) - datetime.now(timezone.utc)).total_seconds()
            wait = min(wait, max(until, 0.2))
        time.sleep(wait)


if __name__ == "__main__":
    sys.exit(main())
