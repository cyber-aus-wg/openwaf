#!/usr/bin/env python3
"""Restore one recovery set into an isolated folder and admit it only when every check passes (BAK-12).

    restore_job.py CONFIG.json

The job refuses a non-empty target before touching it, verifies the repository and each member,
checks release eligibility, the current revocations and approved recovery targets, applies the
revocations to the restored permissions, runs every declared check (service, network, policy and
browser, or a browser check marked not applicable with a reason) and only then calls the admit
command. Every run writes state/disaster-recovery-report.json. The report holds no secrets.

Exit 0 admitted, 1 refused, 2 the job could not start (bad configuration or unreadable input).
The checks and admit command receive RESTORED (the restored folder) and RESTORE_STATE (the state folder).
"""
import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import contracts  # noqa: E402
import recovery  # noqa: E402

KINDS = ("service", "network", "policy", "browser")
REQUIRED = ("repository", "passwordFile", "snapshot", "target", "state", "revocationsFile",
            "eligibilityFile", "targetsFile", "checks", "admit")
DEFAULT_CHECK_TIMEOUT = 300


class ConfigError(ValueError):
    pass


def now_stamp():
    return datetime.now(timezone.utc).strftime(recovery.STAMP)


def seconds(later, earlier):
    return int((datetime.strptime(later, recovery.STAMP) - datetime.strptime(earlier, recovery.STAMP)).total_seconds())


def load_json(path):
    """Return the parsed file, or None when it is absent or unreadable."""
    try:
        return json.loads(Path(path).read_text())
    except (OSError, ValueError):
        return None


def validate(config):
    missing = [key for key in REQUIRED if key not in config]
    if missing:
        raise ConfigError(f"missing configuration: {', '.join(missing)}")
    if not _is_command(config["admit"]):
        raise ConfigError("admit must be a non-empty command list")
    declared = {}
    for check in config["checks"]:
        if not isinstance(check, dict) or check.get("kind") not in KINDS:
            raise ConfigError(f"check has an unknown kind: {check!r}")
        if "command" in check:
            if not _is_command(check["command"]):
                raise ConfigError(f"{check['kind']} check command must be a non-empty command list")
        elif check["kind"] == "browser" and isinstance(check.get("notApplicable"), str) and check["notApplicable"].strip():
            pass
        else:
            raise ConfigError(f"{check['kind']} check has neither a command nor a reason it is not applicable")
        declared.setdefault(check["kind"], []).append(check)
    for kind in KINDS:
        if kind not in declared:
            raise ConfigError(f"no {kind} check declared")
    return declared


def _is_command(value):
    return isinstance(value, list) and bool(value) and all(isinstance(part, str) for part in value)


def run_command(command, env, timeout):
    """Return (passed, detail) for one command; a hang, a missing program or a non-zero exit fails."""
    try:
        done = subprocess.run(command, env=env, capture_output=True, text=True, timeout=timeout)
    except subprocess.TimeoutExpired:
        return False, f"timeout after {timeout} s"
    except OSError as error:
        return False, f"could not run: {type(error).__name__}"
    if done.returncode != 0:
        return False, f"exit {done.returncode}"
    return True, "exit 0"


def run(config, clock=now_stamp):
    validate_result = validate(config)
    state = Path(config["state"])
    state.mkdir(mode=0o700, parents=True, exist_ok=True)
    (state / "admitted.json").unlink(missing_ok=True)
    incident = config.get("incident") or clock()
    timeout = config.get("checkTimeoutSeconds", DEFAULT_CHECK_TIMEOUT)
    target = Path(config["target"])
    repository = recovery.Repository(config["repository"], config["passwordFile"])
    report = {"admit": False, "reasons": [], "folder": str(target), "snapshot": config["snapshot"],
              "incidentAt": incident, "verifiedAt": None, "setCreatedAt": None, "release": None,
              "releaseDigest": None, "migrationVersion": None,
              "revocations": None, "targets": None, "elapsedSeconds": None, "dataAgeSeconds": None,
              "checks": _not_run(validate_result)}
    reasons = report["reasons"]

    def finish():
        (state / "disaster-recovery-report.json").write_text(json.dumps(report, indent=2) + "\n")
        return report

    if target.exists() and (not target.is_dir() or any(target.iterdir())):
        reasons.append("TARGET_NOT_EMPTY")
        return finish()
    try:
        repository.check()
        target.mkdir(mode=0o700, parents=True, exist_ok=True)
        repository.restore(config["snapshot"], target)
        manifest = json.loads((target / "manifest.json").read_text())
    except (subprocess.SubprocessError, OSError, ValueError):
        reasons.append("REPOSITORY_ERROR")
        return finish()
    if contracts.check("recovery-set", manifest, {}):
        reasons.append("INVALID_SET")
        return finish()
    report["setCreatedAt"], report["release"] = manifest["createdAt"], manifest["release"]
    report["releaseDigest"], report["migrationVersion"] = manifest["releaseDigest"], manifest["migrationVersion"]
    reasons += [f"CORRUPT_MEMBER:{m['kind']}" for m in manifest["members"]
                if not (target / m["kind"]).is_file() or recovery.digest(target / m["kind"]) != m["sha256"]]
    reasons += recovery.release_digest_reasons(manifest)
    if reasons:
        return finish()

    eligibility = load_json(config["eligibilityFile"])
    if eligibility is None:
        reasons.append("INELIGIBLE_RELEASE:NO_ELIGIBILITY_RECORD")
    elif manifest["release"] not in eligibility.get("eligible", []):
        reasons.append("INELIGIBLE_RELEASE:RELEASE_NOT_ELIGIBLE")

    revocations = load_json(config["revocationsFile"])
    if revocations is None:
        reasons.append("NO_CURRENT_REVOCATIONS")
    elif revocations["asOf"] < manifest["revocationsAsOf"]:
        reasons.append("REVOCATIONS_OLDER_THAN_SET")
    else:
        report["revocations"] = {"asOf": revocations["asOf"], "applied": revocations["revoked"]}

    if not reasons:
        permissions = json.loads((target / "permissions").read_text())
        for grant in permissions["grants"]:
            if grant["grant"] in revocations["revoked"]:
                grant["revokedAt"] = grant["revokedAt"] or revocations["asOf"]
        (target / "permissions").write_text(json.dumps(permissions))
        env = {**os.environ, "RESTORED": str(target), "RESTORE_STATE": str(state)}
        failed = False
        for kind in KINDS:
            for check in validate_result[kind]:
                entry = _entry(check)
                if "command" not in check:
                    entry.update(result="not-applicable", detail=check["notApplicable"])
                else:
                    passed, detail = run_command(check["command"], env, timeout)
                    entry.update(result="passed" if passed else "failed", detail=detail)
                    if not passed:
                        failed = True
                        reasons.append(f"CHECK_FAILED:{entry['name']}")
                _replace(report["checks"], entry)
        if failed:
            reasons.append("VERIFICATION_FAILED")

    if report["setCreatedAt"] is not None:
        verified = clock()
        report["verifiedAt"] = verified
        report["elapsedSeconds"] = seconds(verified, incident)
        report["dataAgeSeconds"] = seconds(incident, manifest["createdAt"])
    targets = load_json(config["targetsFile"])
    if not targets or not targets.get("approvedBy") or not targets.get("approvedAt"):
        reasons.append("NO_APPROVED_TARGETS")
    else:
        report["targets"] = targets
        if report["elapsedSeconds"] > targets["recoveryTimeSeconds"]:
            reasons.append("RECOVERY_TIME_EXCEEDED")
        if report["dataAgeSeconds"] > targets["dataAgeSeconds"]:
            reasons.append("DATA_TOO_OLD")

    if not reasons:
        env = {**os.environ, "RESTORED": str(target), "RESTORE_STATE": str(state)}
        passed, _ = run_command(config["admit"], env, timeout)
        if passed:
            report["admit"] = True
            (state / "admitted.json").write_text(json.dumps(
                {"snapshot": config["snapshot"], "admittedAt": report["verifiedAt"]}) + "\n")
        else:
            reasons.append("ADMISSION_FAILED")
    return finish()


def _entry(check):
    return {"kind": check["kind"], "name": check.get("name", check["kind"]), "result": None, "detail": ""}


def _not_run(declared):
    return [{**_entry(check), "result": "not-run"} for kind in KINDS for check in declared[kind]]


def _replace(checks, entry):
    checks[[c["name"] for c in checks].index(entry["name"])] = entry


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("config")
    args = parser.parse_args(argv)
    try:
        config = json.loads(Path(args.config).read_text())
        report = run(config, now_stamp)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps({"admit": report["admit"], "reasons": report["reasons"]}))
    return 0 if report["admit"] else 1


if __name__ == "__main__":
    sys.exit(main())
