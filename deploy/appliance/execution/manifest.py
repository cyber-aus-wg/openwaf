#!/usr/bin/env python3
"""Signed execution manifest and execution evidence review (FR-001-07, FR-001-08).

    manifest.py build RELEASE PATH...           manifest on stdout
    manifest.py sign MANIFEST PRIVATE_KEY       signature (hex) on stdout
    manifest.py trust MANIFEST SIGNATURE KEY    fapolicyd trust lines on stdout
    manifest.py diff BEFORE AFTER               added, removed and changed paths (JSON)

Trust lines are produced only from a manifest whose Ed25519 signature verifies
and whose files still have the signed size and SHA-256.
"""
import hashlib
import json
import stat
import subprocess
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

STAMP = "%Y-%m-%dT%H:%M:%SZ"


class Refused(ValueError):
    pass


def entry(path):
    file = Path(path)
    if not file.is_absolute() or any(c.isspace() for c in path):
        raise Refused(f"path must be absolute and without spaces: {path}")
    try:
        if not stat.S_ISREG(file.lstat().st_mode) or str(file.resolve()) != path:
            raise Refused(f"not a regular file at its real path: {path}")
        data = file.read_bytes()
    except OSError as error:
        raise Refused(str(error)) from None
    return {"path": path, "size": len(data), "sha256": hashlib.sha256(data).hexdigest()}


def build(release, paths, now):
    return {"release": release, "createdAt": now, "files": [entry(p) for p in sorted(set(paths))]}


def canonical(document):
    return json.dumps(document, sort_keys=True, separators=(",", ":")).encode()


def openssl(document, *arguments):
    with tempfile.NamedTemporaryFile() as data:
        data.write(canonical(document))
        data.flush()
        return subprocess.run(["openssl", "pkeyutl", "-rawin", "-in", data.name, *map(str, arguments)],
                              capture_output=True, timeout=30)


def sign(document, private_key):
    done = openssl(document, "-sign", "-inkey", private_key)
    if done.returncode:
        raise Refused("signing failed")
    return done.stdout.hex()


def trust_lines(document, signature, public_key):
    with tempfile.NamedTemporaryFile() as sig:
        try:
            sig.write(bytes.fromhex(signature.strip()))
        except ValueError:
            raise Refused("signature is not hexadecimal") from None
        sig.flush()
        if openssl(document, "-verify", "-pubin", "-inkey", public_key, "-sigfile", sig.name).returncode:
            raise Refused("signature does not verify")
    lines = []
    for item in document["files"]:
        if entry(item["path"]) != item:
            raise Refused(f"file differs from the signed manifest: {item['path']}")
        lines.append(f"{item['path']} {item['size']} {item['sha256']}")
    return lines


def diff(before, after):
    """Compare two signed file manifests by path: files added, removed or with a new size or digest."""
    old = {item["path"]: item for item in before["files"]}
    new = {item["path"]: item for item in after["files"]}
    return {"added": sorted(set(new) - set(old)),
            "removed": sorted(set(old) - set(new)),
            "changed": sorted(p for p in set(old) & set(new) if old[p] != new[p])}


def review(locations, observations, now):
    """Verdict per location: verified, failed, unreceived, overdue or unverified."""
    moment = datetime.strptime(now, STAMP)
    result = {}
    for location in locations:
        seen = sorted((o for o in observations if o["location"] == location
                       and datetime.strptime(o["observedAt"], STAMP) <= moment), key=lambda o: o["observedAt"])
        if not seen:
            result[location] = "unverified"
            continue
        last = seen[-1]
        if moment - datetime.strptime(last["observedAt"], STAMP) > timedelta(days=365):
            result[location] = "overdue"
        elif not (last["allowedRan"] and last["deniedRefused"]):
            result[location] = "failed"
        else:
            result[location] = "verified" if last["collectorReceived"] else "unreceived"
    return result


def main(argv):
    try:
        if argv[0] == "build":
            stamp = datetime.now(timezone.utc).strftime(STAMP)
            print(json.dumps(build(argv[1], argv[2:], stamp), indent=2))
        elif argv[0] == "sign":
            print(sign(json.loads(Path(argv[1]).read_text()), argv[2]))
        elif argv[0] == "diff":
            before, after = (json.loads(Path(path).read_text()) for path in argv[1:3])
            print(json.dumps(diff(before, after), indent=2))
        elif argv[0] == "trust":
            document = json.loads(Path(argv[1]).read_text())
            print("\n".join(trust_lines(document, Path(argv[2]).read_text(), argv[3])))
        else:
            raise Refused("unknown command")
    except (IndexError, OSError, ValueError, KeyError) as error:
        sys.exit(f"REFUSED: {error}")


if __name__ == "__main__":
    main(sys.argv[1:])
