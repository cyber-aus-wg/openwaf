"""Build-context admission for the isolated assembler (FR-009-03, CON-03).

The context for each image is generated fresh from an allow-listed export.
Admission checks run before anything is written to the context directory:

* the recipe is parsed into an allow-listed set of instructions. ADD, RUN,
  ONBUILD, multi-stage builds, COPY --from, flags and continuation lines are
  refused, and FROM is scratch or an approved digest-pinned base;
* every COPY source is on the allow-list and every allow-listed path is copied;
* the export holds exactly the allow-listed regular files, with no links,
  hard links (nlink > 1), devices or extra entries.

verify_context checks the whole context again just before submission. It
refuses any link, extra file or extra directory, and returns the inventory of
actual bytes: path, SHA-256 and size.
"""
import hashlib
import os
import re
import shutil
import stat
from pathlib import Path, PurePosixPath

DOCKERFILE = "Dockerfile"
ALLOWED_OPS = {"FROM", "COPY", "ENTRYPOINT", "CMD", "LABEL", "USER", "WORKDIR", "EXPOSE", "ENV"}
_DIGEST_REF = re.compile(r"^[a-z0-9./:_-]+@sha256:[0-9a-f]{64}$")
_UNSAFE_SOURCE = re.compile(r"[*?\[\]]")


class ContextRejected(Exception):
    """Raised before the context is submitted to the assembler."""


def _safe_relative(text):
    if not isinstance(text, str) or not text or "\\" in text:
        return False
    path = PurePosixPath(text)
    return not path.is_absolute() and all(part not in ("", ".", "..") for part in path.parts)


def parse_recipe(text, approved_bases):
    """Return the normalised (operation, arguments) list, or raise ContextRejected."""
    instructions = []
    for number, raw in enumerate(text.splitlines(), start=1):
        line = raw.strip()
        if not line or line.startswith("#"):
            continue
        if line.endswith("\\"):
            raise ContextRejected(f"line {number}: continuation lines are not admitted")
        parts = line.split(None, 1)
        op = parts[0].upper()
        args = parts[1] if len(parts) > 1 else ""
        if op in ("ADD", "RUN", "ONBUILD", "HEALTHCHECK", "ARG", "VOLUME", "SHELL", "MAINTAINER"):
            raise ContextRejected(f"line {number}: {op} is not admitted")
        if op not in ALLOWED_OPS:
            raise ContextRejected(f"line {number}: unknown instruction {op}")
        instructions.append((op, args, number))

    from_lines = [item for item in instructions if item[0] == "FROM"]
    if len(from_lines) != 1 or instructions[0][0] != "FROM":
        raise ContextRejected("the recipe must have exactly one FROM, as its first instruction")
    normalised = []
    for op, args, number in instructions:
        if op == "FROM":
            tokens = args.split()
            if len(tokens) != 1:
                raise ContextRejected(f"line {number}: FROM takes one reference, no stage name or flags")
            base = tokens[0]
            if base != "scratch" and (base not in approved_bases or not _DIGEST_REF.match(base)):
                raise ContextRejected(f"line {number}: base is not an approved digest-pinned reference")
        elif op == "COPY":
            tokens = args.split()
            if len(tokens) != 2 or any(token.startswith("--") for token in tokens):
                raise ContextRejected(f"line {number}: COPY takes one source and one destination, no flags")
            source, destination = tokens
            if "://" in source or not _safe_relative(source) or _UNSAFE_SOURCE.search(source):
                raise ContextRejected(f"line {number}: COPY source is not a plain relative path")
            if not destination.startswith("/") or ".." in PurePosixPath(destination).parts:
                raise ContextRejected(f"line {number}: COPY destination must be an absolute path")
        normalised.append((op, args))
    return normalised


def check_base_metadata(inspect):
    """Refuse a base image that carries inherited ONBUILD triggers (fails closed)."""
    if not isinstance(inspect, list) or len(inspect) != 1 or not isinstance(inspect[0], dict):
        raise ContextRejected("base metadata is missing or malformed")
    config = inspect[0].get("Config")
    if not isinstance(config, dict):
        raise ContextRejected("base metadata has no configuration")
    if config.get("OnBuild"):
        raise ContextRejected("base image carries inherited ONBUILD triggers")
    return None


def _sha256(path):
    digest = hashlib.sha256()
    with open(path, "rb") as handle:
        for block in iter(lambda: handle.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def _check_allowlist(allowlist):
    if not allowlist or len(set(allowlist)) != len(allowlist):
        raise ContextRejected("allow-list is empty or repeats a path")
    for relative in allowlist:
        if not _safe_relative(relative) or relative == DOCKERFILE:
            raise ContextRejected(f"allow-listed path is not admitted: {relative!r}")


def _check_export(export_dir, allowlist):
    root = Path(export_dir)
    if root.is_symlink() or not root.is_dir():
        raise ContextRejected("export directory is missing or is a link")
    allowed = set(allowlist)
    for directory, subdirectories, files in os.walk(root, followlinks=False):
        for name in subdirectories + files:
            full = Path(directory) / name
            relative = full.relative_to(root).as_posix()
            status = full.lstat()
            if stat.S_ISLNK(status.st_mode):
                raise ContextRejected(f"link in export: {relative}")
            if name in files:
                if not stat.S_ISREG(status.st_mode):
                    raise ContextRejected(f"non-regular file in export: {relative}")
                if status.st_nlink != 1:
                    raise ContextRejected(f"hard link in export: {relative}")
                if relative not in allowed:
                    raise ContextRejected(f"unlisted file in export: {relative}")
            elif not stat.S_ISDIR(status.st_mode):
                raise ContextRejected(f"unexpected entry in export: {relative}")
    for relative in allowlist:
        target = root.joinpath(*PurePosixPath(relative).parts)
        if not target.exists():
            raise ContextRejected(f"allow-listed file missing from export: {relative}")


def prepare_context(export_dir, allowlist, recipe_text, context_dir, approved_bases):
    """Admit the recipe and export, copy the closed context, and verify it."""
    _check_allowlist(allowlist)
    instructions = parse_recipe(recipe_text, approved_bases)
    copied = [args.split()[0] for op, args in instructions if op == "COPY"]
    if sorted(copied) != sorted(allowlist):
        raise ContextRejected("COPY sources must match the allow-list exactly")
    _check_export(export_dir, allowlist)
    destination_root = Path(context_dir)
    if destination_root.is_symlink() or not destination_root.is_dir() or any(destination_root.iterdir()):
        raise ContextRejected("context directory must exist and be empty")

    for relative in allowlist:
        source = Path(export_dir).joinpath(*PurePosixPath(relative).parts)
        target = destination_root.joinpath(*PurePosixPath(relative).parts)
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        shutil.copymode(source, target)
    rendered = "\n".join(f"{op} {args}" for op, args in instructions) + "\n"
    (destination_root / DOCKERFILE).write_text(rendered, encoding="utf-8")
    return verify_context(context_dir, allowlist, approved_bases=None)


def verify_context(context_dir, allowlist, approved_bases=None):
    """Check the closed context before submission and return its inventory.

    With approved_bases=None any digest-pinned base or scratch is accepted in the
    recipe; the caller passes the approved set when it has one.
    """
    _check_allowlist(allowlist)
    root = Path(context_dir)
    if root.is_symlink() or not root.is_dir():
        raise ContextRejected("context directory is missing or is a link")
    expected_files = set(allowlist) | {DOCKERFILE}
    expected_dirs = set()
    for relative in allowlist:
        parts = PurePosixPath(relative).parts
        for depth in range(1, len(parts)):
            expected_dirs.add(PurePosixPath(*parts[:depth]).as_posix())
    seen_files, seen_dirs = set(), set()
    for directory, subdirectories, files in os.walk(root, followlinks=False):
        for name in subdirectories + files:
            full = Path(directory) / name
            relative = full.relative_to(root).as_posix()
            status = full.lstat()
            if stat.S_ISLNK(status.st_mode):
                raise ContextRejected(f"link in context: {relative}")
            if name in files:
                if not stat.S_ISREG(status.st_mode) or status.st_nlink != 1:
                    raise ContextRejected(f"non-regular or linked file in context: {relative}")
                if relative not in expected_files:
                    raise ContextRejected(f"extra file in context: {relative}")
                seen_files.add(relative)
            else:
                if not stat.S_ISDIR(status.st_mode) or relative not in expected_dirs:
                    raise ContextRejected(f"extra directory in context: {relative}")
                seen_dirs.add(relative)
    if seen_files != expected_files:
        raise ContextRejected("context is missing an admitted file")
    if seen_dirs != expected_dirs:
        raise ContextRejected("context is missing an admitted directory")

    recipe = (root / DOCKERFILE).read_text(encoding="utf-8")
    parse_recipe(recipe, approved_bases if approved_bases is not None else
                 {line.split()[1] for line in recipe.splitlines() if line.startswith("FROM ")})
    inventory = []
    for relative in sorted(expected_files):
        path = root.joinpath(*PurePosixPath(relative).parts)
        inventory.append({"path": relative, "sha256": _sha256(path), "size": path.stat().st_size})
    return inventory
