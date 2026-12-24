"""T025 on a test VM: openwaf-backup.service as the scoped worker. Synthetic data only.

Runs as root inside a disposable VM, after run-t025.sh has put tools/ and schemas/ under
/opt/openwaf and the unit and sysusers files in place.
    python3 -I t025_backup_guest.py OUTDIR
"""
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import time
from contextlib import closing
from pathlib import Path

OUT = Path(sys.argv[1])
SOURCE = Path("/var/lib/openwaf-source")
STATE = Path("/var/lib/openwaf-backup")
ETC = Path("/etc/openwaf")
UNIT = "openwaf-backup.service"
PASSWORD = "synthetic-fixture-only"
MEMBERS = ("configuration", "policy", "identity-users", "application-state", "permissions", "release",
           "documents")
RESULTS = {"checks": {}}


def run(*command, **kwargs):
    return subprocess.run(command, capture_output=True, text=True, **kwargs)


def check(name, ok, detail=None):
    RESULTS["checks"][name] = {"passed": bool(ok), "detail": detail}
    print(("PASS " if ok else "FAIL ") + name, "" if detail is None else detail, flush=True)


def can_read(user, path):
    return run("runuser", "-u", user, "--", "cat", str(path)).returncode == 0


def can_list(user, path):
    return run("runuser", "-u", user, "--", "ls", str(path)).returncode == 0


def setup():
    run("systemd-sysusers", "/etc/sysusers.d/openwaf-backup.conf", check=True)
    SOURCE.mkdir(mode=0o750)
    (SOURCE / "site").mkdir(mode=0o750)
    for name in MEMBERS:
        (SOURCE / "site" / name).write_text(f"synthetic {name}\n")
    (SOURCE / "site/permissions").write_text(json.dumps({"grants": []}))
    with (SOURCE / "site/documents").open("wb") as handle:  # large enough to observe the export
        for _ in range(300):
            handle.write(os.urandom(1024 * 1024))
    with closing(sqlite3.connect(SOURCE / "identity.sqlite3")) as con, con:
        con.execute("create table record(label text)")
        con.execute("insert into record values ('before-cut')")
    run("chown", "-R", "root:openwaf-export", str(SOURCE), check=True)
    run("chmod", "-R", "u=rwX,g=rX,o=", str(SOURCE), check=True)
    ETC.mkdir(mode=0o755, exist_ok=True)
    (ETC / "backup.password").write_text(PASSWORD + "\n")
    (ETC / "backup.password").chmod(0o600)
    config = {"repository": str(STATE / "repository"),
              "passwordFile": f"/run/credentials/{UNIT}/repository-password",
              "site": str(SOURCE / "site"), "database": str(SOURCE / "identity.sqlite3"),
              "release": "release-a", "migrationVersion": "schema-1",
              "revocationsAsOf": "2026-12-24T00:00:00Z", "keyCustodyRef": "secret:recovery/key-t025",
              "state": str(STATE)}
    (ETC / "backup.json").write_text(json.dumps(config))
    run("useradd", "--system", "bystander", check=True)
    run("systemctl", "daemon-reload", check=True)


def restic(*args):
    """As root, which holds the fixture password: the custody separation of BAK-11 is not shown here."""
    return run("restic", "--no-cache", "-r", str(STATE / "repository"), "--password-file",
               str(ETC / "backup.password"), *args)


def initialise_repository():
    """A one-off run of the same worker identity, so the repository belongs to it."""
    made = run("systemd-run", "--wait", "--collect", "--pipe", "-p", "DynamicUser=yes", "-p",
               "StateDirectory=openwaf-backup", "-p", "StateDirectoryMode=0700", "-p",
               f"LoadCredential=password:{ETC}/backup.password", "--unit", "openwaf-backup-init", "/bin/sh", "-c",
               'exec restic --no-cache -r /var/lib/openwaf-backup/repository '
               '--password-file "$CREDENTIALS_DIRECTORY/password" init')
    check("the repository is initialised by the worker identity", made.returncode == 0, made.stderr[-300:])


def observe_one_run():
    run("systemctl", "start", "--no-block", UNIT, check=True)
    seen = None
    deadline = time.monotonic() + 1200
    while time.monotonic() < deadline:
        exports = list(STATE.glob("export-*/set/documents"))
        if exports and seen is None:
            path = exports[0]
            try:
                pid = run("systemctl", "show", "-p", "MainPID", "--value", UNIT).stdout.strip()
                status = Path(f"/proc/{pid}/status").read_text()
                seen = {"workerUid": int(status.split("\nUid:")[1].split()[0]),
                        "onDiskOwnerUid": path.parent.stat().st_uid,
                        "exportMode": oct(path.parent.stat().st_mode & 0o777),
                        "bystanderReadsExport": can_read("bystander", path),
                        "bystanderListsState": can_list("bystander", STATE),
                        "nobodyReadsExport": can_read("nobody", path),
                        "loginUserReadsExport": can_read("openwaf", path),
                        "otherDynamicUserReadsExport": run(
                            "systemd-run", "--wait", "--collect", "--pipe", "-p", "DynamicUser=yes",
                            "/bin/cat", str(path)).returncode == 0,
                        "bystanderReadsCredential": can_read(
                            "bystander", f"/run/credentials/{UNIT}/repository-password"),
                        "bystanderReadsSource": can_read("bystander", SOURCE / "site/policy"),
                        "bystanderReadsPassword": can_read("bystander", ETC / "backup.password")}
            except FileNotFoundError:
                seen = None
        if run("systemctl", "is-active", UNIT).stdout.strip() not in ("activating", "active"):
            break
        time.sleep(0.05)
    return seen


def state(name):
    path = STATE / name
    return json.loads(path.read_text()) if path.exists() else None


def journal():
    return run("journalctl", "-u", UNIT, "--no-pager", "-o", "cat").stdout


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    setup()
    initialise_repository()
    seen = observe_one_run()
    check("the export was observed while the unit ran", seen is not None, seen)
    if seen:
        check("the worker runs as a transient user (systemd dynamic range)", 61184 <= seen["workerUid"] <= 65519,
              seen["workerUid"])
        check("the export directory is 0700", seen["exportMode"] == "0o700", seen["exportMode"])
        for key in ("bystanderReadsExport", "bystanderListsState", "nobodyReadsExport", "loginUserReadsExport",
                    "otherDynamicUserReadsExport",
                    "bystanderReadsCredential", "bystanderReadsSource", "bystanderReadsPassword"):
            check(f"refused: {key}", seen[key] is False, seen[key])
    first = state("last-complete.json")
    check("the unit succeeds and records a complete set",
          run("systemctl", "show", "-p", "Result", "--value", UNIT).stdout.strip() == "success" and first,
          journal()[-600:])
    manifest = state("backup-manifest.json") or {}
    check("the manifest names release digest, migration version and key reference",
          manifest.get("migrationVersion") == "schema-1" and str(manifest.get("releaseDigest")).startswith("sha256:")
          and manifest.get("keyCustodyRef") == "secret:recovery/key-t025" and len(manifest.get("members", [])) == 8)
    check("no plaintext export is left behind", not list(STATE.glob("export*")))
    verified = restic("check", "--read-data")
    check("the repository passes restic check --read-data", verified.returncode == 0, verified.stderr[-300:])
    plain = run("grep", "-r", "-a", "-l", "synthetic configuration", str(STATE / "repository"))
    check("the snapshot is encrypted at rest (no plaintext member in the repository)", plain.returncode == 1,
          plain.stdout)
    (SOURCE / "site/policy").unlink()
    again = run("systemctl", "start", UNIT)
    check("an omitted member fails the unit", again.returncode != 0, again.stderr.strip())
    check("the job alerts and keeps the last complete set",
          (state("backup-alert.json") or {}).get("reasons") == ["MISSING_MEMBER:policy"]
          and state("last-complete.json") == first, state("backup-alert.json"))
    for name in ("backup-manifest.json", "backup-alert.json", "last-complete.json"):
        shutil.copy(STATE / name, OUT / name)
    (OUT / "unit-journal.txt").write_text(journal())
    RESULTS["observed"] = seen
    RESULTS["versions"] = {"systemd": run("systemctl", "--version").stdout.splitlines()[0],
                           "restic": run("restic", "version").stdout.strip(),
                           "debian": Path("/etc/debian_version").read_text().strip()}
    RESULTS["ok"] = all(c["passed"] for c in RESULTS["checks"].values())
    (OUT / "results.json").write_text(json.dumps(RESULTS, indent=2) + "\n")
    print("RESULT", "pass" if RESULTS["ok"] else "fail", flush=True)
    return 0 if RESULTS["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
