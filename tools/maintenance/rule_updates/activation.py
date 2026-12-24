"""Rule-update activation wrapper (FR-008-09, RULE-09).

request_activation drives the 005 durable activation (tools/maintenance/activation/activation.py)
for one rule candidate. The wrapper adds what 005 does not check for rule candidates:

  * one operation identity: a repeated request with the same operation is a duplicate and
    causes no switch (timer and manual requests for the same change);
  * the base revision must still be the active one, checked before the request is journaled
    and again at the 005 "isolate:before" point, so a wizard edit or image change made during
    staging refuses the request;
  * eligibility (approval, support, grants, restore proof) is asked again at "isolate:before",
    so an approval revoked during staging refuses the request before any route is isolated;
  * an unattended request (timer) needs an explicit unattended grant and a passed restore proof
    for the current release; a manual request never implies unattended authority.

Trusted time (eligibility is a matter of expiry dates) means the host clock is synchronised. It is asked
with the other checks, again under the lock before any change, and again before a resume.

A refusal made before any host operation removes the 005 journal, so nothing is left to resume.
Operations are recorded in operations.json next to the 005 state.
"""
import importlib.util
import json
import subprocess
from pathlib import Path

_SPEC = importlib.util.spec_from_file_location(
    "activation_005", Path(__file__).resolve().parents[1] / "activation" / "activation.py")
_005 = importlib.util.module_from_spec(_SPEC)
_SPEC.loader.exec_module(_005)


class _RefusedBeforeChange(Exception):
    def __init__(self, reasons):
        super().__init__(",".join(reasons))
        self.reasons = reasons


def _operations_path(folder):
    return Path(folder) / "operations.json"


def _operations(folder):
    path = _operations_path(folder)
    return json.loads(path.read_text()) if path.exists() else {}


def _record(folder, operation, outcome):
    ops = _operations(folder)
    ops[operation] = outcome
    temporary = _operations_path(folder).with_suffix(".tmp")
    temporary.write_text(json.dumps(ops))
    temporary.replace(_operations_path(folder))


def _proof_valid(proof, current):
    return bool(proof) and proof.get("result") == "Passed" and proof.get("release") == current["release"]


def host_time_synchronised():
    """True only when systemd reports the host clock synchronised."""
    try:
        done = subprocess.run(["timedatectl", "show", "--property=NTPSynchronized", "--value"],
                              capture_output=True, text=True, timeout=10)
    except (OSError, subprocess.TimeoutExpired):
        return False
    return done.returncode == 0 and done.stdout.strip() == "yes"


def request_activation(folder, host, request, eligible, revocations, *, fault=lambda point: None,
                       trusted_time=None):
    trusted_time = trusted_time or host_time_synchronised
    operation = request["operation"]
    done = _operations(folder)
    if operation in done:
        return {"result": "duplicate", "operation": operation, "outcome": done[operation]}

    candidate = request["candidate"]
    unattended = bool(request.get("unattended"))
    if request.get("source") == "timer" and not unattended:
        return {"result": "refused", "reasons": ["UNATTENDED_NOT_GRANTED"]}

    def pre_check():
        if not trusted_time():
            return ["TIME_UNTRUSTED"]
        current = _005.active(folder)
        reasons = []
        if current is None or request.get("baseRevision") != current.get("revision"):
            reasons.append("STALE_BASE")
        if unattended and not _proof_valid(request.get("restoreProof"), current or {}):
            reasons.append("NO_RESTORE_PROOF")
        reasons.extend(eligible(candidate))
        return sorted(set(reasons))

    reasons = pre_check()
    if reasons:
        return {"result": "refused", "reasons": reasons}

    def guard(point):
        fault(point)
        # 005 reaches "isolate:before" on the normal path and "revert:before" when the candidate is
        # ineligible at that moment. Both come before any host operation, so nothing has changed.
        if point in ("isolate:before", "revert:before"):
            reasons = pre_check()
            if reasons:
                raise _RefusedBeforeChange(reasons)

    try:
        result = _005.activate(folder, host, candidate, eligible, revocations,
                               unattended=unattended, restore_proof=request.get("restoreProof"),
                               fault=guard)
    except _RefusedBeforeChange as refused:
        if _005.journal(folder) is not None:
            (Path(folder) / "journal.json").unlink()
        return {"result": "refused", "reasons": refused.reasons}
    except _005.Busy:
        return {"result": "refused", "reasons": ["BUSY"]}

    if result.get("result") != "refused":
        _record(folder, operation, result.get("result"))
    return result



def resume_activation(folder, host, eligible, revocations, *, fault=lambda point: None, trusted_time=None):
    """Start-up resume of an interrupted rule activation (T026). Eligibility is asked again.

    Without trusted time nothing is changed: the journal stays and the routes stay as they are."""
    if not (trusted_time or host_time_synchronised)():
        return {"result": "refused", "reasons": ["TIME_UNTRUSTED"]}
    return _005.resume(folder, host, eligible, revocations, fault=fault)
