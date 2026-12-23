"""Independent observer for the 1, 0, 1 proof. It compares what was observed with what the fixture expects.

A missing observation is Inconclusive, never a pass. A wrong observation is Failed.
"""

PASSED, FAILED, INCONCLUSIVE = "Passed", "Failed", "Inconclusive"


def verdict(observed, expected):
    """Return (verdict, mismatches) for one step.

    observed: {"status", "dispatched", "originReceipts", "rules"} from the gateway decision,
    the dispatch record and the origin receipts. expected: the fixture's "expect" object.
    """
    if observed is None:
        return INCONCLUSIVE, ["NO_OBSERVATION"]
    missing = [key for key in expected if key != "rule" and key not in observed]
    if "rule" in expected and "rules" not in observed:
        missing.append("rules")
    if missing:
        return INCONCLUSIVE, [f"MISSING:{key}" for key in missing]
    mismatches = []
    for key, want in expected.items():
        if key == "rule":
            if want not in observed["rules"]:
                mismatches.append(f"rule:{want} not in {observed['rules']}")
        elif observed[key] != want:
            mismatches.append(f"{key}: expected {want!r}, observed {observed[key]!r}")
    return (FAILED, mismatches) if mismatches else (PASSED, [])
