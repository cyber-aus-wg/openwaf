"""Publish-result verification and offline assembly (FR-009-02, CON-02).

A publish step on a clean build host writes RESULT_NAME into each runtime
output directory. It lists every output with its digest, the source revision
and the target architecture. Assembly accepts an output only when the result
matches the expected revision and architecture, every listed file matches its
digest and no unlisted file or link exists. All checks run before Docker is
invoked. The image is built from a fresh staging directory that holds only the
verified outputs and a minimal FROM scratch recipe, with no build network.
"""
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path, PurePosixPath

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import context  # noqa: E402

RESULT_NAME = "publish-result.json"
SCHEMA = "openwaf.publish-result/1"
_HEX40 = re.compile(r"^[0-9a-f]{40}$")
_ARCH = re.compile(r"^linux/(amd64|arm64)$")


class PublishRejected(Exception):
    """Raised before any Docker invocation when a publish result is unacceptable."""


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _safe_relative(text):
    if not isinstance(text, str) or not text or "\\" in text:
        return False
    path = PurePosixPath(text)
    return not path.is_absolute() and all(part not in ("", ".", "..") for part in path.parts)


def verify_publish_result(output_dir, expected_revision, expected_architecture):
    """Return the parsed publish result, or raise PublishRejected."""
    if not _HEX40.match(expected_revision or ""):
        raise PublishRejected("expected revision is not a full commit id")
    if not _ARCH.match(expected_architecture or ""):
        raise PublishRejected("expected architecture is not supported")
    root = Path(output_dir)
    if root.is_symlink() or not root.is_dir():
        raise PublishRejected("output directory is missing or is a link")
    result_path = root / RESULT_NAME
    if result_path.is_symlink() or not result_path.is_file():
        raise PublishRejected("publish result withheld")
    try:
        result = json.loads(result_path.read_text(encoding="utf-8"))
    except (ValueError, UnicodeDecodeError) as error:
        raise PublishRejected(f"publish result unreadable: {error}") from None
    if not isinstance(result, dict) or result.get("schema") != SCHEMA:
        raise PublishRejected("publish result has an unknown schema")
    if result.get("revision") != expected_revision:
        raise PublishRejected("publish result is for another revision")
    if result.get("architecture") != expected_architecture:
        raise PublishRejected("publish result is for another architecture")
    outputs = result.get("outputs")
    if not isinstance(outputs, list) or not outputs:
        raise PublishRejected("publish result lists no outputs")

    listed = set()
    for entry in outputs:
        if not isinstance(entry, dict):
            raise PublishRejected("publish output entry is malformed")
        relative = entry.get("path")
        if not _safe_relative(relative):
            raise PublishRejected(f"output path is not a safe relative path: {relative!r}")
        if relative in listed:
            raise PublishRejected(f"output listed twice: {relative}")
        listed.add(relative)
        target = root.joinpath(*PurePosixPath(relative).parts)
        if target.is_symlink() or not target.is_file():
            raise PublishRejected(f"listed output missing or not a regular file: {relative}")
        if target.stat().st_size != entry.get("size"):
            raise PublishRejected(f"listed output size changed: {relative}")
        if _sha256(target) != entry.get("sha256"):
            raise PublishRejected(f"listed output digest changed: {relative}")

    for directory, subdirectories, files in os.walk(root, followlinks=False):
        for name in subdirectories + files:
            full = Path(directory) / name
            if full.is_symlink():
                raise PublishRejected(f"link found in output: {full.relative_to(root)}")
        for name in files:
            relative = (Path(directory) / name).relative_to(root).as_posix()
            if relative != RESULT_NAME and relative not in listed:
                raise PublishRejected(f"unlisted file in output: {relative}")
    return result


def assemble_image(output_dir, expected_revision, expected_architecture, tag, docker="docker"):
    """Verify the output, admit a closed context, then build offline."""
    result = verify_publish_result(output_dir, expected_revision, expected_architecture)
    root = Path(output_dir)
    export = Path(tempfile.mkdtemp(prefix="openwaf-009-asm-export-"))
    context_dir = Path(tempfile.mkdtemp(prefix="openwaf-009-asm-context-"))
    try:
        allowlist = sorted(entry["path"] for entry in result["outputs"])
        for relative in allowlist:
            destination = export.joinpath(*PurePosixPath(relative).parts)
            destination.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(root.joinpath(*PurePosixPath(relative).parts), destination)
            shutil.copymode(root.joinpath(*PurePosixPath(relative).parts), destination)
        recipe = ["FROM scratch", *[f"COPY {path} /{path}" for path in allowlist],
                  f'LABEL org.openwaf.revision="{expected_revision}"']
        context.prepare_context(export, allowlist, "\n".join(recipe) + "\n",
                                context_dir, approved_bases=set())
        cmd = [docker, "build", "--network", "none", "--platform", expected_architecture,
               "-t", tag, str(context_dir)]
        return subprocess.run(cmd, check=False)
    finally:
        shutil.rmtree(export, ignore_errors=True)
        shutil.rmtree(context_dir, ignore_errors=True)
