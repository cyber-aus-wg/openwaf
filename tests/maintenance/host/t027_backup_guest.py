"""TEST-BAK-10 (T027) on a test VM: a labelled write during backup, recovery to the cut, one omitted member.

Runs inside the VM as the ordinary user, with restic on PATH and synthetic data only.
    python3 -I t027_backup_guest.py WORKDIR
WORKDIR holds tools/ (contracts.py, recovery/), schemas/ and receives out/.
Writes out/results.json and copies of the manifests. Exit 0 when every check passes.
"""
import json
import shutil
import sqlite3
import subprocess
import sys
import threading
import time
from contextlib import closing
from datetime import datetime, timedelta, timezone
from pathlib import Path

WORK = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(WORK / "tools" / "recovery"))
import backup_job  # noqa: E402
import recovery  # noqa: E402

STAMP = "%Y-%m-%dT%H:%M:%SZ"
OUT = WORK / "out"
RESULTS = {"checks": {}, "restic": subprocess.run(["restic", "version"], capture_output=True, text=True).stdout.strip()}


def now():
    return datetime.now(timezone.utc).strftime(STAMP)


def check(name, ok, detail=None):
    RESULTS["checks"][name] = {"passed": bool(ok), "detail": detail}
    print(("PASS " if ok else "FAIL ") + name, detail if detail is not None else "", flush=True)
    return ok


def setup():
    if WORK.joinpath("site").exists():
        shutil.rmtree(WORK / "site")
    for path in ("state", "repo", "restored", "restored-2", "out"):
        shutil.rmtree(WORK / path, ignore_errors=True)
    (WORK / "site").mkdir()
    for name in recovery.FILE_MEMBERS:
        (WORK / "site" / name).write_text(f"synthetic {name}\n")
    (WORK / "site" / "permissions").write_text(json.dumps({"grants": []}))
    (WORK / "password").write_text("synthetic-fixture-only\n")
    database = WORK / recovery.DATABASE
    database.unlink(missing_ok=True)
    with closing(sqlite3.connect(database)) as con, con:
        con.execute("create table record(label text primary key)")
        con.execute("insert into record values ('before-cut')")
    OUT.mkdir(exist_ok=True)
    config = {"repository": str(WORK / "repo"), "passwordFile": str(WORK / "password"),
              "site": str(WORK / "site"), "database": str(database), "release": "release-a",
              "migrationVersion": "schema-1",
              "revocationsAsOf": now(), "keyCustodyRef": "secret:recovery/key-t027", "state": str(WORK / "state")}
    recovery.Repository(config["repository"], config["passwordFile"]).init()
    return config


class Writer(threading.Thread):
    """Inserts labelled rows, one per transaction, until stopped; the labels form one sequence."""

    def __init__(self, database):
        super().__init__(daemon=True)
        self.database, self.count, self.stop_event = database, 0, threading.Event()

    def run(self):
        with closing(sqlite3.connect(self.database, timeout=60)) as con:
            while not self.stop_event.is_set():
                with con:
                    con.execute("insert into record values (?)", (f"during-backup-{self.count:06d}",))
                self.count += 1
                time.sleep(0.002)


def labels(database):
    with closing(sqlite3.connect(database)) as con:
        return sorted(row[0] for row in con.execute("select label from record"))


def test_write_during_backup_and_recovery_to_the_cut(config):
    database = Path(config["database"])
    writer = Writer(database)
    writer.start()
    time.sleep(0.2)
    at = now()
    made = backup_job.run(config, at)
    time.sleep(0.5)
    writer.stop_event.set()
    writer.join()
    RESULTS["writesDuringRun"] = writer.count
    check("backup completes with the writer running", made["result"] == "complete", made)
    repository = recovery.Repository(config["repository"], config["passwordFile"])
    restored = WORK / "restored"
    repository.restore(made["snapshot"], restored)
    got = labels(restored / recovery.DATABASE)
    during = sorted(label for label in got if label.startswith("during-backup-"))
    expected_prefix = [f"during-backup-{i:06d}" for i in range(len(during))]
    check("restored database is an exact prefix of the write sequence (one cut, no gaps)",
          during == expected_prefix and "before-cut" in got, {"restoredRows": len(got)})
    check("the cut excludes at least one later write", 0 < len(during) < writer.count,
          {"restoredWrites": len(during), "writesMade": writer.count})
    with closing(sqlite3.connect(restored / recovery.DATABASE)) as con:
        check("restored database passes integrity_check",
              con.execute("pragma integrity_check").fetchone() == ("ok",))
    manifest = json.loads((restored / "manifest.json").read_text())
    check("manifest declares the cut time and eight members",
          manifest["createdAt"] == at and len(manifest["members"]) == 8, {"createdAt": manifest["createdAt"]})
    shutil.copy(config["state"] + "/backup-manifest.json", OUT / "backup-manifest.json")
    return made


def test_omitted_member_alerts_and_keeps_last_complete(config, first):
    state = Path(config["state"])
    before_reference = json.loads((state / "last-complete.json").read_text())
    before_manifest = json.loads((state / "backup-manifest.json").read_text())
    (WORK / "site" / "documents").unlink()
    config_path = WORK / "backup-config.json"
    config_path.write_text(json.dumps(config))
    done = subprocess.run([sys.executable, "-I", str(WORK / "tools/recovery/backup_job.py"), str(config_path)],
                          capture_output=True, text=True)
    alert = json.loads((state / "backup-alert.json").read_text()) if (state / "backup-alert.json").exists() else {}
    check("the incomplete run exits 1", done.returncode == 1, {"rc": done.returncode, "stderr": done.stderr[-300:]})
    check("the job alerts on the omitted member", alert.get("reasons") == ["MISSING_MEMBER:documents"], alert)
    check("the last complete reference is unchanged",
          json.loads((state / "last-complete.json").read_text()) == before_reference)
    check("the last complete manifest is unchanged",
          json.loads((state / "backup-manifest.json").read_text()) == before_manifest)
    check("no plaintext export is left behind", not list(state.glob("export*")))
    check("the earlier complete snapshot is still restorable",
          recovery.Repository(config["repository"], config["passwordFile"]).run("snapshots", "--json") != "" and
          first["snapshot"] in recovery.Repository(config["repository"], config["passwordFile"]).run(
              "snapshots", "--json"))
    shutil.copy(state / "backup-alert.json", OUT / "backup-alert.json")
    (OUT / "last-complete.json").write_text((state / "last-complete.json").read_text())


def main():
    config = setup()
    first = test_write_during_backup_and_recovery_to_the_cut(config)
    test_omitted_member_alerts_and_keeps_last_complete(config, first)
    RESULTS["ok"] = all(c["passed"] for c in RESULTS["checks"].values())
    (OUT / "results.json").write_text(json.dumps(RESULTS, indent=2) + "\n")
    print("RESULT", "pass" if RESULTS["ok"] else "fail", flush=True)
    return 0 if RESULTS["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
