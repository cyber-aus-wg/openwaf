#!/usr/bin/env python3
"""Build and verify a signed policy bundle.

    bundle.py build OUT --source DIR... --policy NAME --revision R --key KEY --approver WHO

A bundle holds policy.json (schemas/waf-policy), rules/*.conf, probes.json,
settings.json and policy.sig. The Ed25519 signature covers policy.json, which
lists every rule file digest, together with the probes and settings.
"""
import argparse
import hashlib
import json
import re
import shutil
import subprocess
import tempfile
from datetime import datetime, timezone
from pathlib import Path

import sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools"))
import contracts  # noqa: E402

CRS_VERSION = "4.25.2"
SIGNED = ("policy.json", "probes.json", "settings.json")
RULE_PATH = re.compile(r"rules/[a-z0-9][a-z0-9._-]*\.conf")
LIMIT_KEYS = ("bodyBytes", "connectSeconds", "readSeconds")
FORBIDDEN = re.compile(r"ctl:|exec:|@inspectFile|@pmFromFile|@pmf |@ipMatchFromFile|@rbl", re.I)


class Refused(Exception):
    """Carries reason codes."""

    def __init__(self, *reasons):
        super().__init__(", ".join(reasons))
        self.reasons = list(reasons)


def sha256(data):
    return "sha256:" + hashlib.sha256(data).hexdigest()


def statements(text):
    """Logical configuration lines: comments dropped, continuations joined."""
    joined = re.sub(r"\\\r?\n\s*", " ", text)
    return [line.strip() for line in joined.splitlines() if line.strip() and not line.strip().startswith("#")]


def rule_ids(statement):
    found = re.search(r"\bid:'?(\d+)", statement)
    return int(found.group(1)) if found else None


def blocking(statement):
    actions = re.findall(r'"([^"]*)"\s*$', statement)
    return bool(actions and re.search(r"(^|,)\s*(deny|block|drop|redirect)\b", actions[0]))


def check_limits(limits):
    """Optional owner-approved budgets: `defaults` and `maximums`, each with the three site limits as
    positive integers, and no default above its maximum. Absent means no maximum is enforced."""
    if limits is None:
        return None
    well_formed = isinstance(limits, dict) and set(limits) == {"defaults", "maximums"}
    for part in ("defaults", "maximums") if well_formed else ():
        values = limits[part]
        well_formed = well_formed and isinstance(values, dict) and set(values) == set(LIMIT_KEYS) and all(
            type(values[k]) is int and values[k] >= 1 for k in LIMIT_KEYS)
    if not well_formed or any(limits["defaults"][k] > limits["maximums"][k] for k in LIMIT_KEYS):
        raise Refused("LIMITS:defaults and maximums need positive integers for bodyBytes, connectSeconds "
                      "and readSeconds, with no default above its maximum")
    return limits


def signed_bytes(folder):
    return b"".join(f"{name} {sha256((folder / name).read_bytes())}\n".encode() for name in SIGNED)


def openssl(*args):
    return subprocess.run(["openssl", *map(str, args)], capture_output=True, timeout=30).returncode == 0


def sign(folder, key):
    with tempfile.NamedTemporaryFile() as message:
        message.write(signed_bytes(folder))
        message.flush()
        if not openssl("pkeyutl", "-sign", "-inkey", key, "-rawin", "-in", message.name,
                       "-out", folder / "policy.sig"):
            raise RuntimeError("signing failed")


def refresh(folder, key):
    """Recompute digests and re-sign after a deliberate edit."""
    folder = Path(folder)
    policy = json.loads((folder / "policy.json").read_text())
    rules = []
    for path in sorted((folder / "rules").glob("*.conf")):
        data = path.read_bytes()
        for statement in statements(data.decode()):
            ident = rule_ids(statement)
            if ident:
                rules.append({"id": ident, "file": f"rules/{path.name}", "sha256": sha256(data)})
    policy.update(rules=rules, digest=contracts.rules_digest(rules))
    (folder / "policy.json").write_text(json.dumps(policy, indent=2) + "\n")
    sign(folder, key)


def build(folder, sources, policy, revision, key, approver, approved_at=None, mode="enforce",
          exceptions=(), rate=None, limits=None):
    folder = Path(folder)
    (folder / "rules").mkdir(parents=True)
    probes = []
    for source in map(Path, sources):
        for path in sorted((source / "rules").glob("*.conf")):
            shutil.copyfile(path, folder / "rules" / path.name)
        probes += json.loads((source / "probes.json").read_text())["probes"]
    (folder / "probes.json").write_text(json.dumps({"probes": probes}, indent=2) + "\n")
    settings = {"rate": rate}
    if limits is not None:
        settings["limits"] = limits
    (folder / "settings.json").write_text(json.dumps(settings) + "\n")
    approved_at = approved_at or datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    document = {"schemaVersion": "1.0.0", "policy": policy, "revision": revision, "digest": "",
                "mode": mode, "crsVersion": CRS_VERSION, "rules": [], "exceptions": list(exceptions),
                "approval": {"approver": approver, "approvedAt": approved_at, "signatureRef": "policy.sig"}}
    (folder / "policy.json").write_text(json.dumps(document))
    refresh(folder, key)


def load(folder, public_key, now, allow_test_rules=False, allow_detection=False):
    """Verify signature, contract, files and rule content. Returns what was verified."""
    folder = Path(folder)
    try:
        signed = signed_bytes(folder)
    except OSError:
        raise Refused("SIGNATURE:bundle is incomplete")
    with tempfile.NamedTemporaryFile() as message:
        message.write(signed)
        message.flush()
        if not (folder / "policy.sig").is_file() or not openssl(
                "pkeyutl", "-verify", "-pubin", "-inkey", public_key, "-rawin", "-in", message.name,
                "-sigfile", folder / "policy.sig"):
            raise Refused("SIGNATURE:not signed by the approved key")
    policy = json.loads((folder / "policy.json").read_text())
    codes = contracts.check("waf-policy", policy, {"now": now})
    if codes:
        raise Refused(*codes)
    if policy["crsVersion"] != CRS_VERSION:
        raise Refused("CRS_VERSION")
    if policy["mode"] != "enforce" and not allow_detection:
        raise Refused("DETECTION_MODE")
    files, reasons = {}, []
    for rule in policy["rules"]:
        name = rule["file"]
        path = folder / name
        if not RULE_PATH.fullmatch(name) or path.is_symlink() or not path.is_file():
            raise Refused(f"RULE_FILE:{name}")
        files[name] = path.read_bytes()
        if sha256(files[name]) != rule["sha256"]:
            raise Refused(f"RULE_DIGEST:{name}")
    if {f"rules/{p.name}" for p in (folder / "rules").iterdir()} != set(files):
        raise Refused("RULE_FILE:unlisted file")
    probes = json.loads((folder / "probes.json").read_text())["probes"]
    probed = {p.get("ruleId") for p in probes if p["expect"] == "deny"}
    found = []
    for name, data in files.items():
        for statement in statements(data.decode()):
            if not re.match(r"(SecRule|SecAction|SecMarker)\s", statement) or FORBIDDEN.search(statement):
                reasons.append(f"FORBIDDEN_DIRECTIVE:{name}")
            ident = rule_ids(statement)
            if ident:
                found.append(ident)
                if 100000 <= ident <= 100999 and not allow_test_rules:
                    reasons.append(f"TEST_RULE:{ident}")
                if blocking(statement) and ident not in probed:
                    reasons.append(f"UNPROBED_RULE:{ident}")
    if sorted(found) != sorted(r["id"] for r in policy["rules"]):
        reasons.append("RULE_LIST:files and policy disagree")
    if not any(p["expect"] == "allow" for p in probes):
        reasons.append("UNPROBED_RULE:no legitimate control")
    if reasons:
        raise Refused(*reasons)
    settings = json.loads((folder / "settings.json").read_text())
    rate = settings.get("rate")
    if rate is not None and not all(type(rate.get(k)) is int and rate[k] >= 1 for k in ("perSecond", "burst")):
        raise Refused("UNSAFE_VALUE:rate")
    limits = check_limits(settings.get("limits"))
    return {"policy": policy, "files": files, "probes": probes, "rate": rate, "limits": limits}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="command", required=True)
    make = sub.add_parser("build")
    make.add_argument("out")
    make.add_argument("--source", action="append", required=True)
    make.add_argument("--exceptions", help="JSON file holding the exception list")
    make.add_argument("--rate", help="perSecond:burst")
    make.add_argument("--limits", help="JSON file with defaults and maximums for the site limits")
    make.add_argument("--mode", default="enforce", choices=["enforce", "detect"])
    for name in ("policy", "revision", "key", "approver"):
        make.add_argument(f"--{name}", required=True)
    a = parser.parse_args()
    rate = dict(zip(("perSecond", "burst"), map(int, a.rate.split(":")))) if a.rate else None
    exceptions = json.loads(Path(a.exceptions).read_text()) if a.exceptions else []
    limits = json.loads(Path(a.limits).read_text()) if a.limits else None
    build(a.out, a.source, a.policy, a.revision, a.key, a.approver, mode=a.mode, exceptions=exceptions, rate=rate,
          limits=limits)


if __name__ == "__main__":
    main()
