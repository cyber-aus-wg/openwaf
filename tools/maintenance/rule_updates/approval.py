"""Independent approval of one complete rule candidate (FR-008-07, RULE-07).

    evaluate(state_dir, candidate, data, signature, context) -> {"proceed", "state", "reasons"}

The approval is a 005 release manifest (schemas/release-manifest.schema.json), signed by the release
authority and checked by 005 selection.check against the site trust store. An upstream OpenPGP
signature is not an approval. The manifest binds the candidate like this (a 008 convention on the
existing 005 fields; no schema change):

  component "crs"            the release version and the exact archive digest
  component "crs-candidate"  the canonical digest of the whole candidate record
  configurationRevision      the base revision the candidate was built on
  policyDigest               the composed policy
  evidence "replica"         the replica evidence
  platform                   the platform it may run on

Anything short of an exact match is held as PendingApproval and nothing is recorded. context is the
005 selection context without expectedActiveRevision, which is the candidate's base revision. The
highest approval sequence accepted is kept in approvals.json so an older manifest cannot be replayed.
Only public keys are used here; this module cannot sign.
"""
import fcntl
import hashlib
import importlib.util
import json
import os
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "selection_005", Path(__file__).resolve().parents[1] / "selection" / "selection.py")
_005 = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_005)


def digest_of(value):
    text = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return "sha256:" + hashlib.sha256(text.encode()).hexdigest()


def _held(reasons):
    return {"proceed": False, "state": "PendingApproval", "reasons": sorted(set(reasons))}


def _binding(candidate, manifest):
    components = {c["id"]: c for c in manifest["components"]}
    archive, whole = components.get("crs"), components.get("crs-candidate")
    if archive is None or whole is None:
        return ["CANDIDATE_MISMATCH"]
    reasons = []
    if archive["version"] != candidate["version"]:
        reasons.append("VERSION_NOT_APPROVED")
    elif archive["digest"] != candidate["archiveDigest"]:
        reasons.append("DIGEST_MISMATCH")
    if candidate["platform"] != manifest["platform"]:
        reasons.append("WRONG_PLATFORM")
    if (whole["digest"] != digest_of(candidate)
            or manifest["configurationRevision"] != candidate["baseRevision"]
            or manifest["policyDigest"] != candidate["policyDigest"]
            or {"name": "replica", "digest": candidate["evidenceDigest"]} not in manifest["evidence"]):
        reasons.append("CANDIDATE_MISMATCH")
    return reasons


def evaluate(state_dir, candidate, data, signature, context):
    if data is None or signature is None:
        return _held(["APPROVAL_ABSENT"])
    reasons = _005.check(data, signature, {**context, "expectedActiveRevision": candidate["baseRevision"]})
    if set(reasons) & {"UNTRUSTED_SIGNER", "SIGNER_REVOKED", "SIGNER_EXPIRED", "BAD_SIGNATURE", "SCHEMA",
                       "UNSUPPORTED_VERSION"}:
        return _held(reasons)
    manifest = json.loads(data)
    reasons = list(reasons) + _binding(candidate, manifest)
    if reasons:
        return _held(reasons)

    folder = Path(state_dir)
    path = folder / "approvals.json"
    record = {"sequence": manifest["sequence"], "manifest": "sha256:" + hashlib.sha256(data).hexdigest()}
    with open(folder / "approvals.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        seen = json.loads(path.read_text()) if path.exists() else None
        if seen and record != seen and record["sequence"] <= seen["sequence"]:
            return _held(["REPLAYED_APPROVAL"])
        temporary = path.with_suffix(".tmp")
        with open(temporary, "w") as handle:
            json.dump(record, handle)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    return {"proceed": True, "state": "Approved", "reasons": []}
