"""Consistent recovery sets with restic (FR-005-03 to FR-005-05).

backup() exports one aligned set and records it as the last complete one only
when every member is present and the repository checks clean. restore() brings
a set into an empty folder and reports whether it may be admitted; the folder
stays isolated unless every check passes. Custody separation is a property of
where the repository and its key live, which this code cannot establish.
"""
import hashlib
import json
import os
import shutil
import sqlite3
import subprocess
import sys
from contextlib import closing
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import contracts  # noqa: E402

STAMP = "%Y-%m-%dT%H:%M:%SZ"
DATABASE = "identity-database"
FILE_MEMBERS = ("configuration", "policy", "identity-users", "application-state", "permissions",
                "release", "documents")


class Repository:
    def __init__(self, path, password_file):
        self.path, self.password_file = str(path), str(password_file)

    def run(self, *args, cwd=None):
        env = {**os.environ, "RESTIC_REPOSITORY": self.path, "RESTIC_PASSWORD_FILE": self.password_file}
        return subprocess.run(["restic", "--no-cache", *args], cwd=cwd, env=env, check=True,
                              capture_output=True, text=True, timeout=600).stdout

    def init(self):
        self.run("init")

    def check(self):
        self.run("check", "--read-data")

    def snapshot(self, folder):
        lines = self.run("backup", "--json", ".", cwd=folder).splitlines()
        return next(json.loads(l)["snapshot_id"] for l in lines if '"summary"' in l)

    def restore(self, snapshot, target):
        self.run("restore", snapshot, "--target", str(target))


def digest(path):
    return "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()


def release_digest_reasons(manifest):
    """releaseDigest must be the digest of the release member, which is itself verified on restore."""
    member = next(m["sha256"] for m in manifest["members"] if m["kind"] == "release")
    return [] if manifest["releaseDigest"] == member else ["RELEASE_DIGEST_MISMATCH"]


def backup(repository, site, database, export, last_complete, release, at, revocations_as_of, key_ref,
           migration_version):
    export = Path(export)
    export.mkdir(mode=0o700)
    missing = [name for name in FILE_MEMBERS if not (Path(site) / name).is_file()]
    if not Path(database).is_file():
        missing.append(DATABASE)
    if missing:
        return {"result": "incomplete", "reasons": [f"MISSING_MEMBER:{n}" for n in missing]}
    before = {name: digest(Path(site) / name) for name in FILE_MEMBERS}
    for name in FILE_MEMBERS:
        shutil.copyfile(Path(site) / name, export / name)
    spoiled = {"result": "incomplete", "reasons": [f"INCONSISTENT_MEMBER:{DATABASE}"]}
    try:
        with closing(sqlite3.connect(database)) as source, closing(sqlite3.connect(export / DATABASE)) as target:
            source.backup(target)
            if target.execute("pragma integrity_check").fetchone() != ("ok",):
                return spoiled
    except sqlite3.Error:
        return spoiled
    # The file members must be one cut: any that moved while the set was exported spoils it.
    changed = [name for name in FILE_MEMBERS
               if digest(Path(site) / name) != before[name] or digest(export / name) != before[name]]
    if changed:
        return {"result": "incomplete", "reasons": [f"INCONSISTENT_MEMBER:{n}" for n in changed]}
    manifest = {"schemaVersion": "1.0.0", "set": "set-" + at.replace(":", "").replace("-", "").lower(),
                "createdAt": at, "release": release,
                "releaseDigest": digest(export / "release"), "migrationVersion": migration_version,
                "members": [{"kind": n, "sha256": digest(export / n), "consistent": True}
                            for n in (*FILE_MEMBERS, DATABASE)],
                "revocationsAsOf": revocations_as_of, "keyCustodyRef": key_ref}
    reasons = contracts.check("recovery-set", manifest, {})
    if reasons:
        return {"result": "incomplete", "reasons": reasons}
    (export / "manifest.json").write_text(json.dumps(manifest))
    snapshot = repository.snapshot(export)
    repository.check()
    temporary = Path(last_complete).with_suffix(".tmp")
    temporary.write_text(json.dumps({"snapshot": snapshot, "set": manifest["set"], "createdAt": at}))
    os.replace(temporary, last_complete)
    return {"result": "complete", "snapshot": snapshot}


def restore(repository, snapshot, target, *, revocations, eligible, verify, incident, clock, targets):
    target = Path(target)
    report = {"admit": False, "reasons": [], "folder": str(target), "snapshot": snapshot}
    reasons = report["reasons"]
    try:
        repository.check()
        target.mkdir(mode=0o700)
        repository.restore(snapshot, target)
        manifest = json.loads((target / "manifest.json").read_text())
    except (subprocess.SubprocessError, OSError, ValueError):
        reasons.append("REPOSITORY_ERROR")
        return report
    if contracts.check("recovery-set", manifest, {}):
        # Name each absent member: an incomplete set is refused, and the operator needs to know which.
        kinds = {m.get("kind") for m in manifest.get("members", []) if isinstance(m, dict)}
        missing = [k for k in (*FILE_MEMBERS, DATABASE) if k not in kinds]
        reasons += [f"MISSING_MEMBER:{k}" for k in missing] or ["INVALID_SET"]
        return report
    reasons += [f"CORRUPT_MEMBER:{m['kind']}" for m in manifest["members"]
                if not (target / m["kind"]).is_file() or digest(target / m["kind"]) != m["sha256"]]
    reasons += release_digest_reasons(manifest)
    if reasons:
        return report
    reasons += [f"INELIGIBLE_RELEASE:{code}" for code in eligible(manifest["release"])]
    if revocations is None:
        reasons.append("NO_CURRENT_REVOCATIONS")
    elif revocations["asOf"] < manifest["revocationsAsOf"]:
        reasons.append("REVOCATIONS_OLDER_THAN_SET")
    else:
        permissions = json.loads((target / "permissions").read_text())
        for grant in permissions["grants"]:
            if grant["grant"] in revocations["revoked"]:
                grant["revokedAt"] = grant["revokedAt"] or revocations["asOf"]
        (target / "permissions").write_text(json.dumps(permissions))
    if not reasons and not verify(target):
        reasons.append("VERIFICATION_FAILED")
    seconds = lambda later, earlier: int((datetime.strptime(later, STAMP)
                                          - datetime.strptime(earlier, STAMP)).total_seconds())
    report["elapsedSeconds"] = seconds(clock(), incident)
    report["dataAgeSeconds"] = seconds(incident, manifest["createdAt"])
    if not targets:
        reasons.append("NO_APPROVED_TARGETS")
    else:
        if report["elapsedSeconds"] > targets["recoveryTimeSeconds"]:
            reasons.append("RECOVERY_TIME_EXCEEDED")
        if report["dataAgeSeconds"] > targets["dataAgeSeconds"]:
            reasons.append("DATA_TOO_OLD")
    report["admit"] = not reasons
    return report
