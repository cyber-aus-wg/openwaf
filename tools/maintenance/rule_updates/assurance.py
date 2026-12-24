"""Release and site decisions around a rule update (FR-008-16, RULE-16).

    assess(gate, advisories, inventory, previous, mitigations, now)
        -> {"promote", "site", "reasons", "findings"}

gate is the 005 promotion document (tools/maintenance/release/decide.py), which already refuses stale
scan feeds, changed digests and missing or mismatched evidence. Application findings come from 005
ingest(), which keeps the earliest deadline and closes a finding only on an observed running version.

A blocking rule for a flaw (`mitigations`: {finding, ruleId}) is listed on the finding and changes
nothing else: it cannot close it or move its deadline. An application finding is a site obligation, so
it blocks the site decision and not the gateway release.
"""
import importlib.util
from pathlib import Path


def _load(name, relative):
    spec = importlib.util.spec_from_file_location(name, Path(__file__).resolve().parents[1] / relative)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


_decide = _load("decide_005", "release/decide.py")
_assessment = _load("assessment_005", "assessment/assessment.py")


def assess(gate, advisories, inventory, previous, mitigations, now):
    release = _decide.decide(gate, now)
    findings = _assessment.ingest(advisories, inventory, previous, now)
    reasons = set(release["reasons"])
    site_open = False
    for finding in findings:
        finding["mitigations"] = sorted({m["ruleId"] for m in mitigations if m["finding"] == finding["id"]})
        if finding["state"] == "closed":
            continue
        site_open = True
        reasons.add(f"OPEN_FINDING:{finding['id']}")
        if _assessment.status(finding["releasedAt"], finding["dueAt"], now, None) == "breached":
            reasons.add(f"DEADLINE_MISSED:{finding['id']}")
    site = "blocked" if site_open or release["deployment"] != "passed" else "passed"
    return {"promote": release["promote"], "site": site, "reasons": sorted(reasons), "findings": findings}
