"""Recoverable activation (FR-005-07, FR-005-08).

Order: journal, isolate, apply, reapply current revocations, check, record,
admit. The journal is written before anything changes and removed only when the
result is coherent, so an interrupted run is resumed or reverted. When neither
the candidate nor the previous release is usable the routes stay isolated.

`host` is the 001 host operation: isolate, apply, apply_revocations, observe,
check and admit, each idempotent. `eligible(manifest)` returns reason codes and
is asked again on every resume and rollback.
"""
import fcntl
import json
import os
from contextlib import contextmanager
from pathlib import Path

FAULT_POINTS = ("journal:staged", "isolate:before", "isolate:after", "apply:before", "apply:after",
                "revocations:after", "check:after", "record:before", "record:after", "admit:before",
                "admit:after", "revert:before", "revert:applied")


class Busy(Exception):
    pass


def _write(path, value):
    temporary = path.with_suffix(".tmp")
    with open(temporary, "w", encoding="utf-8") as handle:
        json.dump(value, handle)
        handle.flush()
        os.fsync(handle.fileno())
    os.replace(temporary, path)
    directory = os.open(path.parent, os.O_RDONLY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def _read(path):
    return json.loads(path.read_text()) if path.exists() else None


def initialise(folder, manifest):
    _write(Path(folder) / "active.json", manifest)


def active(folder):
    return _read(Path(folder) / "active.json")


def journal(folder):
    return _read(Path(folder) / "journal.json")


@contextmanager
def _lock(folder):
    with open(Path(folder) / "activation.lock", "w") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as error:
            raise Busy("another change holds the activation lock") from error
        yield


def _verified(host, manifest):
    return host.observe() == {c["id"]: c["digest"] for c in manifest["components"]} and host.check()


def _finish(folder, host, manifest, fault, result):
    fault("record:before")
    _write(Path(folder) / "active.json", manifest)
    fault("record:after")
    fault("admit:before")
    host.admit()
    fault("admit:after")
    (Path(folder) / "journal.json").unlink()
    return {"result": result, "release": manifest["release"]}


def _revert(folder, host, entry, eligible, revocations, fault):
    _write(Path(folder) / "journal.json", {**entry, "phase": "reverting"})
    fault("revert:before")
    previous = entry["previous"]
    host.isolate()
    compatible = previous["release"] in entry["candidate"]["restoreCompatibleWith"]
    if compatible and not eligible(previous):
        host.apply(previous)
        fault("revert:applied")
        host.apply_revocations(revocations)
        fault("revocations:after")
        verified = _verified(host, previous)
        fault("check:after")
        if verified:
            return _finish(folder, host, previous, fault, "reverted")
    (Path(folder) / "journal.json").unlink()
    return {"result": "isolated", "release": None}


def _drive(folder, host, entry, eligible, revocations, fault):
    candidate = entry["candidate"]
    if entry["phase"] == "reverting" or eligible(candidate):
        return _revert(folder, host, entry, eligible, revocations, fault)
    fault("isolate:before")
    host.isolate()
    fault("isolate:after")
    fault("apply:before")
    host.apply(candidate)
    fault("apply:after")
    host.apply_revocations(revocations)
    fault("revocations:after")
    verified = _verified(host, candidate)
    fault("check:after")
    if not verified:
        return _revert(folder, host, entry, eligible, revocations, fault)
    return _finish(folder, host, candidate, fault, "activated")


def activate(folder, host, candidate, eligible, revocations, *, unattended=False, restore_proof=None,
             fault=lambda point: None):
    with _lock(folder):
        if journal(folder):
            return {"result": "refused", "reasons": ["INTERRUPTED_ACTIVATION"]}
        current = active(folder)
        if unattended and not (restore_proof and restore_proof.get("result") == "Passed"
                               and restore_proof.get("release") == current["release"]):
            return {"result": "refused", "reasons": ["NO_RESTORE_PROOF"]}
        reasons = eligible(candidate)
        if reasons:
            return {"result": "refused", "reasons": reasons}
        entry = {"candidate": candidate, "previous": current, "phase": "staged"}
        _write(Path(folder) / "journal.json", entry)
        fault("journal:staged")
        return _drive(folder, host, entry, eligible, revocations, fault)


def resume(folder, host, eligible, revocations, *, fault=lambda point: None):
    """Run at start-up. Eligibility and revocations are the current ones."""
    with _lock(folder):
        entry = journal(folder)
        if entry is None:
            return {"result": "nothing-to-resume"}
        return _drive(folder, host, entry, eligible, revocations, fault)
