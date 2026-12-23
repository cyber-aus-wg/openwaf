"""Resolve certificate and trust references and check them offline.

secret:tls/NAME   -> <secrets>/tls/NAME.crt and .key   (public listener)
secret:trust/NAME -> <secrets>/trust/NAME.crt          (approved origin authority)
"""
import re
import subprocess
from pathlib import Path

REFERENCE = re.compile(r"secret:(tls|trust)/([a-z0-9][a-z0-9._-]*)")


def openssl(*args):
    return subprocess.run(["openssl", *map(str, args)], capture_output=True, text=True, timeout=30)


def resolve(reference, kind, secrets):
    match = REFERENCE.fullmatch(reference)
    if not match or match[1] != kind or ".." in match[2]:
        return None
    stem = Path(secrets) / kind / match[2]
    paths = [Path(f"{stem}.crt")] + ([Path(f"{stem}.key")] if kind == "tls" else [])
    return paths if all(p.is_file() for p in paths) else None


def public(paths, hostname):
    """Reason codes for a listener certificate and key."""
    crt, key = paths
    if openssl("x509", "-in", crt, "-noout", "-checkend", "0").returncode:
        yield "CERTIFICATE:expired or unreadable"
        return
    if "does match" not in openssl("x509", "-in", crt, "-noout", "-checkhost", hostname).stdout:
        yield f"CERTIFICATE:does not name {hostname}"
    certified = openssl("x509", "-in", crt, "-noout", "-pubkey").stdout
    held = openssl("pkey", "-in", key, "-pubout").stdout
    if not held or certified != held:
        yield "CERTIFICATE:key does not match"


def authority(paths):
    if openssl("x509", "-in", paths[0], "-noout", "-checkend", "0").returncode:
        yield "TRUST:expired or unreadable"
