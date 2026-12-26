#!/usr/bin/env python3
"""The 15-minute policy availability check (FR-005-06).

    policy.py check POLICY_JSON MAINTENANCE_DIR

Read-only: verifies a candidate manifest (signature, trust, expiry,
revocation, platform, digests) through the selection module and never
activates. Exit 0 = eligible, 1 = refused (reason codes on stdout),
2 = unreadable or malformed input. A successful or refused run records
last-check.json in MAINTENANCE_DIR when that directory exists and is
writable; a failure to record never changes the verdict.

POLICY_JSON is a wrapper around a release-manifest 1.0.0 record:

    {"manifest": {...}, "signature": "<base64 Ed25519 signature>",
     "signer": "release-signer", "platform": "linux/amd64",
     "active": {...}, "revokedReleases": [...],
     "expectedActiveRevision": "revision-1", "activeRevision": "revision-1",
     "trust": {"release-signer": {"publicKey": "...",
                                  "expiresAt": "...", "revoked": false}},
     "now": "2026-12-24T01:00:00Z" (optional; defaults to current UTC)}

The signature covers the canonical manifest bytes: JSON with sorted keys
and compact separators. "platform" defaults to this host's platform and
"site" may be supplied for the site validation step.
"""
import base64
import json
import platform
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "maintenance" / "selection"))
import selection  # noqa: E402


def canonical(manifest):
    return json.dumps(manifest, sort_keys=True, separators=(",", ":")).encode()


def host_platform():
    return "linux/arm64" if platform.machine() in ("aarch64", "arm64") else "linux/amd64"


def now_iso():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def build_context(policy):
    context = {"now": policy.get("now") or now_iso(),
               "platform": policy.get("platform") or host_platform(),
               "active": policy["active"], "signer": policy["signer"],
               "trust": policy["trust"], "revokedReleases": policy.get("revokedReleases", []),
               "expectedActiveRevision": policy["expectedActiveRevision"],
               "activeRevision": policy["activeRevision"]}
    if "site" in policy:
        context["site"] = policy["site"]
    return context


def record(state_dir, verdict):
    try:
        target = Path(state_dir) / "last-check.json"
        if not target.parent.is_dir():
            return
        tmp = target.with_suffix(".json.tmp")
        tmp.write_text(json.dumps(verdict, sort_keys=True) + "\n")
        tmp.replace(target)
    except OSError:
        pass


def check(policy_path, state_dir):
    try:
        policy = json.loads(Path(policy_path).read_text())
        manifest = policy["manifest"]
        signature = base64.b64decode(policy["signature"], validate=True)
        context = build_context(policy)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print(json.dumps({"eligible": None, "reasons": [f"UNREADABLE: {exc}"]}))
        return 2
    reasons = selection.check(canonical(manifest), signature, context)
    verdict = {"eligible": not reasons, "reasons": reasons, "checkedAt": context["now"]}
    print(json.dumps(verdict, sort_keys=True))
    record(state_dir, verdict)
    return 0 if not reasons else 1


def main(argv):
    if len(argv) != 4 or argv[1] != "check":
        print("usage: policy.py check POLICY_JSON MAINTENANCE_DIR", file=sys.stderr)
        return 2
    return check(argv[2], argv[3])


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
