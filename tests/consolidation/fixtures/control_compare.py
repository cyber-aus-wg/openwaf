"""Control comparison for the 009 fixtures.

Verdicts follow constitution I: Passed, Failed, Error, Inconclusive. A missing
or self-generated observation is never Passed. Each finding names the entry
that differs.
"""


def compare(expected, observed):
    if not isinstance(observed, dict):
        return _result("Error", ["observation is not a mapping"])
    if observed.get("source") != "inspect":
        return _result("Error", [f"observation source {observed.get('source')!r} is not an independent inspection"])

    missing = [key for key in ("images", "listeners", "deniedWriteOriginReceipts") if key not in observed]
    if missing:
        return _result("Inconclusive", [f"observation missing: {', '.join(missing)}"])

    findings = []
    observed_images = {image["name"]: image for image in observed["images"]}
    for want in expected["images"]:
        got = observed_images.get(want["name"])
        if got is None:
            findings.append(f"{want['name']}: absent from observation")
            continue
        for field in ("role", "digest", "platform"):
            if got.get(field) != want[field]:
                findings.append(f"{want['name']}: {field} {got.get(field)!r} differs from {want[field]!r}")
        if "layers" not in got or "prohibited" not in got:
            return _result("Inconclusive", [f"{want['name']}: layer or prohibited-content observation missing"])
        for path in got["prohibited"]:
            findings.append(f"{want['name']}: prohibited content {path}")

    expected_names = {image["name"] for image in expected["images"]}
    for name in observed_images:
        if name not in expected_names:
            findings.append(f"{name}: unexpected entry in observation")

    for listener in observed["listeners"]:
        if listener not in expected["listeners"]:
            findings.append(f"unexpected listener {listener}")

    if observed["deniedWriteOriginReceipts"] != expected["deniedWriteOriginReceipts"]:
        findings.append(
            f"deniedWriteOriginReceipts {observed['deniedWriteOriginReceipts']} differs from "
            f"{expected['deniedWriteOriginReceipts']}")

    return _result("Failed" if findings else "Passed", findings)


def _result(verdict, findings):
    return {"verdict": verdict, "findings": findings}
