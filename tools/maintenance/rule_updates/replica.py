"""Replica gate (FR-008-08, RULE-08): publication needs complete, passing evidence from a replica.

    evaluate(evidence) -> {"published", "reasons", "unsupported", "newlyBlocked", "observed"}

evidence is a record from the isolated replica:
  config        {"status": "passed" | "failed" | "missing", "checks": [...]}   002 full configuration checks
  regression    {"tool", "version", "cases": [...]}                           pinned go-ftw run; absent means missing
  application   {"status": "passed" | "failed" | "missing", "tests": [...]}   independent application tests

Each regression case is {"id", "expected", "actual", "ruleIds", "originReceipts", "supported"}.
Publication is refused when any mandatory item is missing or failed. An unsupported case is listed
under "unsupported" and never counted as passing. An allow case that the candidate now denies is
REGRESSION_NEWLY_BLOCKED. Observed actions, rule IDs and origin receipts are reported per supported case.
"""


def evaluate(evidence):
    reasons, unsupported, newly_blocked, observed = [], [], [], {}

    config = evidence.get("config") or {}
    if config.get("status") == "failed":
        reasons.append("CONFIG_INVALID")
    elif config.get("status") != "passed":
        reasons.append("EVIDENCE_MISSING")

    regression = evidence.get("regression")
    cases = (regression or {}).get("cases") or []
    if regression is None or not cases:
        reasons.append("EVIDENCE_MISSING")

    for case in cases:
        if not case.get("supported", False):
            unsupported.append(case["id"])
            continue
        entry = {"actual": case.get("actual"), "originReceipts": case.get("originReceipts")}
        if case.get("ruleIds"):
            entry["ruleIds"] = list(case["ruleIds"])
        observed[case["id"]] = entry
        if case.get("actual") != case.get("expected"):
            if case.get("expected") == "allow" and case.get("actual") == "deny":
                newly_blocked.append(case["id"])
                reasons.append("REGRESSION_NEWLY_BLOCKED")
            else:
                reasons.append("REGRESSION_MISMATCH")

    application = evidence.get("application") or {}
    if application.get("status") == "failed":
        reasons.append("APPLICATION_FAILED")
    elif application.get("status") != "passed" or not application.get("tests"):
        reasons.append("EVIDENCE_MISSING")

    unique = sorted(set(reasons))
    return {
        "published": not unique,
        "reasons": unique,
        "unsupported": unsupported,
        "newlyBlocked": newly_blocked,
        "observed": observed,
    }
