"""Independent verifier runner for the constitution's "Independent verification" rule (4.0.0).

What it does: refuses a brief that carries a handoff or a checklist verdict, refuses a verifier model
equal to an implementer model, requires the digest of an expectations file before anything runs,
hands the brief to a launcher supplied by the caller, checks the report it returns, and writes one
verdict record. Any missing condition gives the verdict Inconclusive, and the record says which.

It does not launch a model. The launcher is a callable supplied by the caller; tests use a stub.
The runner never supplies a default launcher, so no model runs unless the caller passes one.

What it cannot enforce (also written into every record as LIMITATIONS):
  - Separation of sessions: the launcher reports whether it holds implementer context. The runner
    takes that as a self-report.
  - Model identity: the launcher reports the model. A different model is not an independent blind spot.
  - Shared host and toolchain: verifier and implementer use the same host, toolchain, fixtures and
    repository. A fault in any of them can mislead both.
  - Record integrity: the record digest detects accidental change only. An implementer running as the
    same OS user can rewrite the record and recompute its digest. Ownership and permissions of the
    record are not set by the runner.
  - Ordering: the runner checks the expectations digest it is given. It cannot show that the file was
    not edited between the verifier writing it and the digest being taken.
"""
import hashlib
import json
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True

LIMITATIONS = [
    "Separate session is a self-report by the launcher; the runner cannot inspect the verifier's context.",
    "Model identity is a self-report by the launcher. A different model is not an independent blind spot.",
    "Verifier and implementer share host, toolchain, fixtures and repository; a fault in any misleads both.",
    "The record digest detects accidental change only. An implementer running as the same OS user on the same host can rewrite the record and recompute the digest; the runner does not set ownership or permissions.",
    "The runner checks the expectations digest it is given; it cannot prove the file was not edited before the digest was taken.",
]

HANDOFF_NAME = re.compile(r"(^|/)handoff[^/]*\.md$", re.IGNORECASE)
CHECKLIST_NAME = re.compile(r"(^|/)checklist[^/]*\.md$", re.IGNORECASE)
# Markers of a handoff or checklist verdict in text that is meant to be a requirement only.
VERDICT_MARKERS = re.compile(
    r"(?im)^\s*(?:[-*]\s*\[[xX ]\]|#+\s*(?:stopping point|next action|completed work|outstanding work)\b)"
)


class Refused(Exception):
    """Raised before any launch. The caller gets no verdict record."""


class RefusedInput(Refused):
    pass


class RefusedModel(Refused):
    pass


def _sha256(data):
    return hashlib.sha256(data).hexdigest()


def assemble_brief(requirement, candidate, inputs):
    """Return (brief_text, brief_digest). Raises RefusedInput for a handoff or checklist verdict."""
    if VERDICT_MARKERS.search(requirement):
        raise RefusedInput("requirement text carries a checklist verdict or handoff section")
    for path in inputs:
        if HANDOFF_NAME.search(path):
            raise RefusedInput(f"input is a handoff: {path}")
        if CHECKLIST_NAME.search(path):
            raise RefusedInput(f"input is a checklist: {path}")
    lines = [
        "# Independent verification brief",
        "",
        "## Requirement",
        requirement.strip(),
        "",
        "## Candidate",
        f"commit: {candidate['commit']}",
    ]
    for name, digest in sorted(candidate.get("images", {}).items()):
        lines.append(f"image {name}: {digest}")
    lines += ["", "## Input paths"]
    lines += [f"- {path}" for path in inputs]
    text = "\n".join(lines) + "\n"
    return text, _sha256(text.encode("utf-8"))


def _normal(model):
    return " ".join(str(model or "").split()).lower()


def check_models(verifier_model, implementer_models):
    """Raise RefusedModel when the verifier model equals any implementer model."""
    verifier = _normal(verifier_model)
    if verifier and any(verifier == _normal(m) for m in implementer_models):
        raise RefusedModel(f"verifier model equals an implementer model: {verifier_model}")


def _load_expectations(path):
    """Return (entries, reasons). Entries are empty when the file is unusable."""
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
        entries = data["expectations"]
    except (OSError, ValueError, KeyError, TypeError) as exc:
        return [], [f"expectations file cannot be read: {exc}"]
    reasons = []
    kinds = {e.get("kind") for e in entries if isinstance(e, dict)}
    if "positive" not in kinds:
        reasons.append("expectations include no positive control")
    if "negative" not in kinds:
        reasons.append("expectations include no negative result")
    for e in entries:
        if not isinstance(e, dict) or not e.get("id") or e.get("expect") not in ("pass", "fail"):
            reasons.append(f"expectation entry is malformed: {e!r}")
    return entries, reasons


def _write_record(record_path, record):
    path = Path(record_path)
    if path.exists():
        raise FileExistsError(f"verdict record already exists and is never overwritten: {path}")
    body = dict(record)
    body["record_digest"] = _sha256(json.dumps(record, sort_keys=True).encode("utf-8"))
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as handle:
        json.dump(body, handle, indent=2, sort_keys=True)
        handle.write("\n")
    return body


def run_verification(*, requirement, candidate, inputs, verifier_model, implementer_models,
                     expectations_path, expectations_digest, launcher, record_path,
                     implementer_result=None):
    """Run one independent verification and return the verdict record (also written to record_path).

    Raises Refused (no launch, no record) for a handoff or checklist in the brief, or a verifier model
    equal to an implementer model. Every other failure of a condition yields an Inconclusive record.
    """
    brief, brief_digest = assemble_brief(requirement, candidate, inputs)
    check_models(verifier_model, implementer_models)

    reasons = []
    expect_digest_actual = None
    entries = []
    if not _normal(verifier_model):
        reasons.append("verifier model identity not given")
    if not implementer_models:
        reasons.append("implementer model identity not given")
    try:
        expect_digest_actual = _sha256(Path(expectations_path).read_bytes())
    except OSError as exc:
        reasons.append(f"expectations file cannot be read: {exc}")
    if not expectations_digest:
        reasons.append("expectations digest not given before execution")
    elif expect_digest_actual and expectations_digest != expect_digest_actual:
        reasons.append("expectations digest does not match the expectations file")
    if expect_digest_actual:
        entries, expectation_reasons = _load_expectations(expectations_path)
        reasons += expectation_reasons
    if launcher is None:
        reasons.append("no launcher supplied; nothing was launched")

    record = {
        "schema": "openwaf.verification.record/1",
        "requirement_digest": _sha256(requirement.encode("utf-8")),
        "brief_digest": brief_digest,
        "candidate": candidate,
        "inputs": list(inputs),
        "verifier_model": verifier_model,
        "implementer_models": list(implementer_models),
        "expectations_digest": expectations_digest,
        "expectations_actual_digest": expect_digest_actual,
        "implementer_result": implementer_result,
        "limitations": LIMITATIONS,
    }

    if not reasons:
        try:
            report = launcher(brief)
        except Exception as exc:  # a crashed launch is an incomplete observation
            report = None
            reasons.append(f"launcher failed: {exc}")
        if report is not None:
            record.update(session=report.get("session"), launcher_model=report.get("model"),
                          commands=report.get("commands", []),
                          tool_versions=report.get("tool_versions", {}),
                          observed=report.get("results", {}))
            reasons += _check_report(report, verifier_model, entries)
    else:
        record.update(commands=[], tool_versions={}, observed={})

    if reasons:
        verdict = "Inconclusive"
    else:
        observed = record["observed"]
        failed_controls = [e["id"] for e in entries if e["kind"] == "positive"
                           and observed.get(e["id"]) != e["expect"]]
        if failed_controls:
            verdict = "Inconclusive"
            reasons.append("positive control did not give its expected result: " + ", ".join(failed_controls))
        else:
            contradicted = [e["id"] for e in entries if e["kind"] == "negative"
                            and observed.get(e["id"]) != e["expect"]]
            verdict = "Fail" if contradicted else "Pass"
            if contradicted:
                reasons.append("negative result not as expected: " + ", ".join(contradicted))
            if implementer_result is not None and implementer_result != verdict:
                verdict = "Inconclusive"
                reasons.append(f"disagrees with the implementer's result ({implementer_result})")
    record["verdict"] = verdict
    record["reasons"] = reasons
    return _write_record(record_path, record)


def _check_report(report, verifier_model, entries):
    reasons = []
    if _normal(report.get("model")) != _normal(verifier_model):
        reasons.append("model identity reported by the launcher does not match the verifier model")
    if report.get("holds_implementer_context") is not False:
        reasons.append("verifier session does not state that it holds no implementer context")
    if not report.get("session"):
        reasons.append("verifier session identity not reported")
    if not report.get("tool_versions"):
        reasons.append("tool versions not reported")
    if not report.get("commands"):
        reasons.append("commands not reported")
    results = report.get("results") or {}
    missing = [e["id"] for e in entries if e.get("id") not in results]
    if missing:
        reasons.append("missing observation for: " + ", ".join(missing))
    return reasons
