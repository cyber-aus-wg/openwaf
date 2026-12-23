"""Rule revision retention (FR-008-11, RULE-11).

Three prior verified revisions are kept besides the active one (default KEEP). Revisions are
listed oldest first. The active revision is never removed. A protected revision (in flight, or a
recovery reference) is kept. A protected revision that is also revoked is kept and reported under
"blocked", because its cleanup cannot proceed safely. A revoked revision is never a restore
candidate. apply_plan removes only the listed revision folders below the revisions folder; it
never touches a sibling such as an independent backup folder.
"""
import shutil
from pathlib import Path

KEEP = 3


def _prior_newest_first(revisions, active):
    return [r for r in reversed(revisions) if r != active]


def restore_candidates(revisions, active, revoked, eligible=None):
    """Prior revisions that may be restored, newest first.

    Revoked content is never a candidate. When `eligible` is given it is asked again for each
    candidate at the point of use (T028): it returns a list of refusal reasons, and any revision
    with reasons is not offered. Retained content is never trusted on the strength of an earlier check.
    """
    candidates = [r for r in _prior_newest_first(revisions, active) if r not in revoked]
    if eligible is None:
        return candidates
    return [r for r in candidates if not eligible(r)]


def plan_retention(revisions, active, protected, revoked, keep=KEEP):
    verified = restore_candidates(revisions, active, revoked)
    kept_prior = set(verified[:keep])
    protected, revoked = set(protected), set(revoked)
    keep_list, remove, blocked = [], [], []
    for revision in revisions:
        if revision == active or revision in protected:
            keep_list.append(revision)
            if revision in protected and revision in revoked and revision != active:
                blocked.append(revision)
        elif revision in kept_prior:
            keep_list.append(revision)
        else:
            remove.append(revision)
    return {"active": active, "keep": keep_list, "remove": remove, "blocked": blocked}


def apply_plan(revisions_dir, plan):
    """Remove the planned surplus. Returns {"removed": [...], "failed": {name: reason}}.

    A failure on one revision (for example a full or read-only volume) is reported with its reason
    and the remaining surplus is still handled. The active revision is never removed, even if a plan
    lists it, and a name outside the revisions folder is refused and reported.
    """
    root = Path(revisions_dir).resolve()
    report = {"removed": [], "failed": {}}
    for name in plan["remove"]:
        if name == plan.get("active"):
            report["failed"][name] = "ACTIVE_REVISION"
            continue
        target = (root / name).resolve()
        if target.parent != root:
            report["failed"][name] = "OUTSIDE_REVISIONS_FOLDER"
            continue
        try:
            if target.exists():
                shutil.rmtree(target)
            report["removed"].append(name)
        except OSError as error:
            report["failed"][name] = f"STORAGE_ERROR: {error.strerror or error}"
    return report
