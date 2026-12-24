#!/usr/bin/env python3
"""Stage the approved Core Rule Set release for the gateway's read-only upstream mount.

    stage.py OUT_DIR

Reads /opt/owasp-crs from the pinned gateway image through `docker create` and
`docker cp` (no network), extracts it into OUT_DIR with no ownership changes,
and writes MANIFEST.json with a SHA-256 for every file. The gateway reads the
folder through `/opt/openwaf/upstream:ro`; activate.py refuses a folder whose
files no longer match the manifest. OUT_DIR must be empty or absent.

Exit 0 staged. A RuntimeError names what could not be staged.
"""
import hashlib
import io
import json
import subprocess
import sys
import tarfile
import uuid
from pathlib import Path

IMAGE = ("ghcr.io/coreruleset/modsecurity-crs@sha256:"
         "a382a12313fd81319d83d15450288828a21ef62bfd5247d44a9f9d622a7f1c44")
CRS_VERSION = "4.25.3"                  # the Core Rule Set inside IMAGE
SOURCE = "/opt/owasp-crs"
MANIFEST = "MANIFEST.json"


def docker(*args):
    return subprocess.run(["docker", *args], capture_output=True, timeout=600)


def stage(out):
    out = Path(out)
    if out.exists() and any(out.iterdir()):
        raise RuntimeError(f"{out} is not empty; a staged set is replaced as a whole, not merged")
    name = f"openwaf-002-stage-{uuid.uuid4().hex[:10]}"
    made = docker("create", "--name", name, IMAGE)
    if made.returncode:
        raise RuntimeError(f"cannot create a container from the pinned image: {made.stderr.decode()[:300]}")
    try:
        copied = docker("cp", f"{name}:{SOURCE}/.", "-")
        if copied.returncode:
            raise RuntimeError(f"cannot read {SOURCE}: {copied.stderr.decode()[:300]}")
    finally:
        docker("rm", "-f", name)
    out.mkdir(parents=True, exist_ok=True)
    with tarfile.open(fileobj=io.BytesIO(copied.stdout)) as archive:
        # Extract as the calling user: the image's owner IDs are not kept on the host.
        archive.extractall(out, filter="data")
    setup = out / "crs-setup.conf"
    if not setup.is_file() or f"ver.{CRS_VERSION}" not in setup.read_text(errors="replace"):
        raise RuntimeError(f"the image does not carry Core Rule Set {CRS_VERSION}")
    if not any((out / "rules").glob("*.conf")):
        raise RuntimeError("the image carries no rule files")
    files = {}
    for path in sorted(out.rglob("*")):
        if path.is_file():
            files[path.relative_to(out).as_posix()] = "sha256:" + hashlib.sha256(path.read_bytes()).hexdigest()
    manifest = {"schemaVersion": "1.0.0", "crsVersion": CRS_VERSION, "image": IMAGE, "files": files}
    (out / MANIFEST).write_text(json.dumps(manifest, indent=2) + "\n")
    return manifest


def main(argv):
    if len(argv) == 2 and argv[1] in ("-h", "--help"):
        print(__doc__)
        return 0
    if len(argv) != 2 or argv[1].startswith("-"):
        print(__doc__, file=sys.stderr)
        return 2
    try:
        manifest = stage(argv[1])
    except (OSError, RuntimeError, tarfile.TarError) as error:
        print(f"could not stage: {error}", file=sys.stderr)
        return 2
    print(json.dumps({"crsVersion": manifest["crsVersion"], "files": len(manifest["files"])}))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
