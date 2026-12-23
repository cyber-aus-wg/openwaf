#!/usr/bin/env python3
"""Assurance decision gate (FR-009-17, CON-17; T050 GREEN).

Block every decision whose evidence is missing, changed, stale or not for the
exact release, and preserve the owner, evidence gap and original deadline. An
image or rule change never closes an unrelated finding.

T049 RED recorded against the stub. T050 GREEN implements the gate on the synthetic
fixture only; reconciliation with real 005 evidence is outside 009 paths and not done.
"""


class AssuranceError(Exception):
    """Raised when evidence cannot be evaluated."""


def _age_hours(later, earlier):
    from datetime import datetime
    stamp = "%Y-%m-%dT%H:%M:%SZ"
    return (datetime.strptime(later, stamp) - datetime.strptime(earlier, stamp)).total_seconds() / 3600


MAX_SCAN_AGE_HOURS = 24
IMAGE_CLOSURE_COMPONENTS = ("gateway", "base-image")


def _gaps(decision, release, now):
    evidence = decision["evidence"]
    gaps = []
    if evidence.get("endpointReport") not in ("present", "not-applicable"):
        gaps.append("endpoint report absent")
    if _age_hours(now, evidence["scanAt"]) > MAX_SCAN_AGE_HOURS:
        gaps.append(f"stale scan data from {evidence['scanAt']}")
    if evidence.get("releaseDigest") != release["gatewayDigest"]:
        gaps.append("release digest does not match the candidate")
    if evidence.get("scannedDigest", evidence.get("releaseDigest")) != evidence.get("releaseDigest"):
        gaps.append("scanned digest differs from the release digest")
    closed_by = evidence.get("closedBy")
    if closed_by and decision["component"] not in IMAGE_CLOSURE_COMPONENTS:
        gaps.append(f"closure by {closed_by} does not cover component {decision['component']}")
    return gaps


def evaluate(decisions, release, now):
    """Return one result per decision: {"id", "blocked", "owner", "evidenceGap", "originalDeadline"}."""
    results = []
    for decision in decisions:
        gaps = _gaps(decision, release, now)
        results.append({"id": decision["id"], "blocked": bool(gaps), "owner": decision["owner"],
                        "evidenceGap": "; ".join(gaps) or None,
                        "originalDeadline": decision["originalDeadline"]})
    return results
