#!/usr/bin/env python3
"""Migration checkpoints and recovery decisions (FR-009-16, CON-16; T048 in part).

decide() reads a journal of the cutover transitions and the observed active release and says
whether to resume, restore an eligible release or isolate the affected routes. rebuild() takes a
005 recovery set to an empty folder through tools/recovery/recovery.py and isolates the routes
unless it is admitted.

    migration.py rebuild CUSTODY     CUSTODY holds repository/, password and request.json

Nothing here performs a transition, and the 005 activation tooling does not call it yet. The
rebuild verifies the set and the identity database only, not running services.
"""
import json
import os
import shutil
import sqlite3
import subprocess
import sys
import tempfile
from contextlib import closing
from pathlib import Path

TRANSITIONS = ("freeze-writers", "capture-state", "verify-recovery", "switch", "verify-active",
               "retire-previous")
CLEAN_HOST_IMAGE = "python:3.14-slim"


class MigrationError(Exception):
    """Raised when a migration journal cannot be trusted."""


def ineligible(candidate, minimum_policy, now):
    """Reason codes that stop a release being recovered. Stamps are UTC text; expiry is inclusive."""
    reasons = []
    if candidate.get("verified") is not True:
        reasons.append("NOT_VERIFIED")
    if not candidate.get("eligibleUntil") or candidate["eligibleUntil"] <= now:
        reasons.append("EXPIRED")
    if candidate.get("prohibitedContent") is not False:
        reasons.append("PROHIBITED_CONTENT")
    if candidate.get("policyVersion", -1) < minimum_policy:
        reasons.append("POLICY_DOWNGRADE")
    return reasons


def decide(journal, active_release, candidates, revocations, minimum_policy, now):
    """Return {"action": resume|restore|isolate, "release", "nextStep", "revoked", "reasons"}."""
    completed, in_flight = journal["completed"], journal.get("inFlight")
    if tuple(completed) != TRANSITIONS[:len(completed)]:
        raise MigrationError("completed transitions are not in order")
    if in_flight is not None and TRANSITIONS[len(completed):len(completed) + 1] != (in_flight,):
        raise MigrationError("the transition in flight does not follow the completed ones")

    def result(action, release=None, step=None, reasons=()):
        return {"action": action, "release": release, "nextStep": step, "reasons": list(reasons),
                "revoked": sorted((revocations or {}).get("revoked", []))}

    if revocations is None:
        return result("isolate", reasons=["NO_CURRENT_REVOCATIONS"])
    eligible = {c["release"]: c for c in candidates if not ineligible(c, minimum_policy, now)}
    previous, target = journal["previous"], journal["target"]
    proven = "verify-recovery" in completed
    if active_release == previous and previous in eligible and (target in eligible or len(completed) < 3):
        step = TRANSITIONS[len(completed)] if len(completed) < len(TRANSITIONS) else None
        return result("resume", previous, step)
    if active_release == target and target in eligible and proven:
        # The switch is observed to have happened, whatever the journal had recorded.
        step = max(len(completed), TRANSITIONS.index("verify-active"))
        return result("resume", target, TRANSITIONS[step] if step < len(TRANSITIONS) else None)
    fallback = [eligible[previous]] if previous in eligible else sorted(
        eligible.values(), key=lambda c: c["policyVersion"], reverse=True)
    if fallback:
        return result("restore", fallback[0]["release"])
    return result("isolate", reasons=sorted({f"{c['release']}:{code}" for c in candidates
                                             for code in ineligible(c, minimum_policy, now)})
                  or ["NO_RECOVERY_CANDIDATE"])


def rebuild(custody):
    """Rebuild from custody alone. Routes stay isolated unless the set is admitted."""
    sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "recovery"))
    import recovery

    custody = Path(custody)
    request = json.loads((custody / "request.json").read_text())
    known = {c["release"]: c for c in request["candidates"]}

    def eligible(release):
        if release not in known:
            return ["UNKNOWN_RELEASE"]
        return ineligible(known[release], request["minimumPolicyVersion"], request["now"])

    def verify(folder):
        with closing(sqlite3.connect(folder / recovery.DATABASE)) as database:
            return database.execute("pragma integrity_check").fetchone() == ("ok",)

    with tempfile.TemporaryDirectory() as work:
        target = Path(work) / "restored"
        report = recovery.restore(
            recovery.Repository(custody / "repository", custody / "password"), request["snapshot"], target,
            revocations=request["revocations"], eligible=eligible, verify=verify,
            incident=request["incident"], clock=lambda: request["now"], targets=request["targets"])
        grants = json.loads((target / "permissions").read_text())["grants"] if report["admit"] else []
    return {"routes": "serve" if report["admit"] else "isolated", "reasons": report["reasons"],
            "grants": grants}


def run_on_clean_host(custody, root):
    """Run rebuild in a disposable container: no network, only custody, code and dependencies."""
    import jsonschema

    root, custody = Path(root), Path(custody)
    restic = shutil.which("restic")
    dependencies = Path(jsonschema.__file__).parents[1]
    mounts = [(custody, "/custody", ""), (root / "tools", "/opt/openwaf/tools", ":ro"),
              (root / "schemas", "/opt/openwaf/schemas", ":ro"), (dependencies, "/deps", ":ro"),
              (Path(restic).resolve(), "/usr/local/bin/restic", ":ro")]
    command = ["docker", "run", "--rm", "--pull", "never", "--network", "none",
               "--user", f"{os.getuid()}:{os.getgid()}", "-e", "PYTHONPATH=/deps"]
    for source, destination, mode in mounts:
        command += ["-v", f"{source}:{destination}{mode}"]
    command += [CLEAN_HOST_IMAGE, "python3", "-B", "-c",
                "import json, os, sys; sys.path.insert(0, '/opt/openwaf/tools/consolidation'); "
                "import migration; result = migration.rebuild('/custody'); "
                "result['sourcePresent'] = os.path.exists(sys.argv[1]); print(json.dumps(result))",
                str(custody.parent / "site")]
    done = subprocess.run(command, capture_output=True, text=True, timeout=300)
    if done.returncode != 0:
        raise MigrationError(f"clean-host rebuild failed: {done.stderr.strip()[-600:]}")
    return json.loads(done.stdout.splitlines()[-1])


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 2 or argv[0] != "rebuild":
        print("usage: migration.py rebuild CUSTODY", file=sys.stderr)
        return 2
    result = rebuild(argv[1])
    print(json.dumps(result, sort_keys=True))
    return 0 if result["routes"] == "serve" else 1


if __name__ == "__main__":
    sys.exit(main())
