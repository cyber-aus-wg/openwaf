"""Is this signed release eligible to replace the active one? (FR-005-06)

The signature is Ed25519 over the manifest bytes, verified with OpenSSL against
a site trust store. Site validation is the shared validator, standing in until
002 supplies its own.
"""
import json
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
import contracts  # noqa: E402


def signature_is_valid(data, signature, public_key):
    with tempfile.TemporaryDirectory() as folder:
        paths = [Path(folder) / name for name in ("data", "signature", "key")]
        for path, content in zip(paths, (data, signature, public_key.encode())):
            path.write_bytes(content)
        done = subprocess.run(["openssl", "pkeyutl", "-verify", "-pubin", "-inkey", str(paths[2]), "-rawin",
                               "-in", str(paths[0]), "-sigfile", str(paths[1])], capture_output=True)
        return done.returncode == 0


def check(data, signature, context):
    """Return reason codes; an empty list means eligible."""
    signer = context["trust"].get(context["signer"])
    if signer is None:
        return ["UNTRUSTED_SIGNER"]
    if signer["revoked"]:
        return ["SIGNER_REVOKED"]
    if signer["expiresAt"] <= context["now"]:
        return ["SIGNER_EXPIRED"]
    if not signature_is_valid(data, signature, signer["publicKey"]):
        return ["BAD_SIGNATURE"]
    try:
        manifest = json.loads(data)
    except ValueError:
        return ["SCHEMA"]
    reasons = contracts.check("release-manifest", manifest, {"platform": context["platform"]})
    if set(reasons) & {"SCHEMA", "UNSUPPORTED_VERSION"}:
        return reasons
    return sorted(set(reasons) | set(eligibility(manifest, context)))


def eligibility(manifest, context):
    """The checks that must be repeated at activation and before any rollback."""
    active = context["active"]
    if manifest["expiresAt"] <= context["now"]:
        yield "RELEASE_EXPIRED"
    if manifest["release"] in context["revokedReleases"]:
        yield "RELEASE_REVOKED"
    if context["expectedActiveRevision"] != context["activeRevision"]:
        yield "STALE_REVISION"
    if (manifest["release"] != active["release"] and manifest["sequence"] <= active["sequence"]
            and manifest["release"] not in active["restoreCompatibleWith"]):
        yield "PROHIBITED_ROLLBACK"
    if "site" in context and contracts.check("site", context["site"], {}):
        yield "SITE_INVALID"
