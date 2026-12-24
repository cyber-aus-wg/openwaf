#!/usr/bin/env python3
"""Make the synthetic set and restore inputs that run-t037.sh carries to a fresh VM.

    t037_set.py WORKDIR

Runs on the workstation, which stands for the production site and its backup target.
"""
import json
import sqlite3
import sys
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
sys.path.insert(0, str(ROOT / "tools/recovery"))
import recovery  # noqa: E402

GUEST = "/home/openwaf/t037"

work = Path(sys.argv[1])
now = datetime.now(timezone.utc)
stamp = lambda delta=timedelta(): (now + delta).strftime(recovery.STAMP)
site = work / "site"
site.mkdir()
for name in recovery.FILE_MEMBERS:
    (site / name).write_text(f"synthetic {name}\n")
(site / "permissions").write_text(json.dumps(
    {"grants": [{"grant": "grant-removed", "revokedAt": None}, {"grant": "grant-kept", "revokedAt": None}]}))
with closing(sqlite3.connect(work / "identity.sqlite3")) as con, con:
    con.execute("create table record(label text)")
    con.execute("insert into record values ('labelled-transaction')")
(work / "password").write_text("synthetic-fixture-only\n")
repository = recovery.Repository(work / "repo", work / "password")
repository.init()


def take(folder, at):
    made = recovery.backup(repository, site, work / "identity.sqlite3", work / folder, work / "last.json",
                           "release-a", at, at, "secret:recovery/key-t037", "schema-1")
    assert made["result"] == "complete", made
    return made["snapshot"]


good = take("export", stamp(timedelta(minutes=-10)))
(work / "export/policy").write_text("altered after the manifest was written\n")
corrupt = repository.snapshot(work / "export")

files = {"revocations.json": {"asOf": stamp(), "revoked": ["grant-removed"]},
         "eligibility.json": {"asOf": stamp(), "eligible": ["release-a"]},
         # Synthetic targets for the exercise. Not approved; see tools/recovery/proposed-objectives.json.
         "targets.json": {"recoveryTimeSeconds": 14400, "dataAgeSeconds": 14400,
                          "approvedBy": "custodian-synthetic", "approvedAt": stamp(timedelta(days=-1))},
         "targets-rpo.json": {"recoveryTimeSeconds": 14400, "dataAgeSeconds": 60,
                              "approvedBy": "custodian-synthetic", "approvedAt": stamp(timedelta(days=-1))}}
for name, value in files.items():
    (work / name).write_text(json.dumps(value))

sh = lambda script: ["/bin/sh", "-c", script]
checks = [
    {"name": "identity-database-and-transaction", "kind": "service", "command": sh(
        "python3 -I -c \"import sqlite3,os;c=sqlite3.connect(os.environ['RESTORED']+'/identity-database');"
        "assert c.execute('pragma integrity_check').fetchone()==('ok',);"
        "assert c.execute('select label from record').fetchall()==[('labelled-transaction',)]\"")},
    {"name": "only-ssh-listens-before-admission", "kind": "network", "command": sh(
        "test -z \"$(ss -H -lnt | awk '{print $4}' | grep -v -E '(:22$|^127\\.|^\\[::1\\])')\"")},
    {"name": "revoked-grant-stays-blocked", "kind": "policy", "command": sh(
        "python3 -I -c \"import json,os;g={x['grant']:x['revokedAt'] for x in "
        "json.load(open(os.environ['RESTORED']+'/permissions'))['grants']};"
        "assert g['grant-removed'] and g['grant-kept'] is None\"")},
    {"kind": "browser", "notApplicable": "the synthetic set holds no portal"}]


def config(name, snapshot, targets="targets.json"):
    (work / f"{name}.config.json").write_text(json.dumps({
        "repository": f"{GUEST}/repo", "passwordFile": f"{GUEST}/password", "snapshot": snapshot,
        "target": f"{GUEST}/restored-{name}", "state": f"{GUEST}/state-{name}",
        "revocationsFile": f"{GUEST}/revocations.json", "eligibilityFile": f"{GUEST}/eligibility.json",
        "targetsFile": f"{GUEST}/{targets}", "checks": checks,
        "admit": sh('echo admitted > "$RESTORE_STATE/admit-command-ran"')}))


config("sound", good)
config("corrupt", corrupt)
config("too-old", good, "targets-rpo.json")
for name in ("identity.sqlite3", "last.json"):
    (work / name).unlink()
