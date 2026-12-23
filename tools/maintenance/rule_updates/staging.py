"""Staging of a verified rule archive (FR-008-05, RULE-05).

    stage(archive, root, bounds, writer=None, after_member=None, clock=None) -> verdict

Everything is checked from the tar headers before any byte is written: bytes, entry count, expanded
size, names, member types and the expected file set. Only then are regular files written, one by one,
under root. Any failure after writing starts removes what was written, so root is left empty.
Provider content is never executed; written files are normalised to mode 0644.

The writer, after_member and clock hooks exist so that full storage, interruption and a slow run can
be injected in tests. Production passes none of them.
"""
import errno
import os
import re
import tarfile
import time
from pathlib import Path

ALLOWED_FILE = re.compile(r"^(rules/[A-Za-z0-9._-]+\.conf|LICENSE|NOTICE|README\.md)$")
ALLOWED_DIRECTORY = {"rules"}


def refused(reason):
    return {"ok": False, "reason": reason, "files": [], "entries": 0}


def normal_name(name):
    if name.startswith("/") or "\\" in name:
        return None
    parts = [part for part in name.split("/") if part not in ("", ".")]
    if not parts or any(part == ".." for part in parts):
        return None
    return "/".join(parts)


def default_writer(path, data):
    Path(path).write_bytes(data)
    os.chmod(path, 0o644)


def clear(root):
    """Remove everything under root, leaving root itself in place and empty."""
    for child in Path(root).iterdir():
        if child.is_dir() and not child.is_symlink():
            for inner in sorted(child.rglob("*"), key=lambda p: len(p.parts), reverse=True):
                if inner.is_dir() and not inner.is_symlink():
                    inner.rmdir()
                else:
                    inner.unlink()
            child.rmdir()
        else:
            child.unlink()


def stage(archive, root, bounds, writer=None, after_member=None, clock=None):
    clock = clock or time.monotonic
    writer = writer or default_writer
    root = Path(root)
    start = clock()
    if Path(archive).stat().st_size > bounds["bytes"]:
        return refused("BYTE_LIMIT")
    try:
        with tarfile.open(archive, "r:gz") as tar:
            members = tar.getmembers()
            if len(members) > bounds["entries"]:
                return refused("ENTRY_LIMIT")
            plan, seen, expanded = [], set(), 0
            for member in members:
                name = normal_name(member.name)
                if name is None:
                    return refused("UNSAFE_PATH")
                if member.issym() or member.islnk():
                    return refused("LINK_REFUSED")
                if member.isdir():
                    if name not in ALLOWED_DIRECTORY:
                        return refused("UNEXPECTED_FILE")
                    continue
                if not member.isreg():
                    return refused("NOT_REGULAR_FILE")
                if not ALLOWED_FILE.match(name):
                    return refused("UNEXPECTED_FILE")
                if name in seen:
                    return refused("DUPLICATE_DESTINATION")
                seen.add(name)
                expanded += member.size
                plan.append((name, member))
            if expanded > bounds["expandedBytes"]:
                return refused("EXPANSION_EXCEEDED")
            written = []
            for name, member in plan:
                if clock() - start > bounds["seconds"]:
                    raise _Stop("TIME_LIMIT")
                data = tar.extractfile(member).read()
                destination = root / name
                destination.parent.mkdir(parents=True, exist_ok=True)
                try:
                    writer(destination, data)
                except OSError as error:
                    if error.errno == errno.ENOSPC:
                        raise _Stop("STORAGE_FULL")
                    raise _Stop("WRITE_FAILED")
                written.append(name)
                if after_member is not None:
                    after_member(name)
    except _Stop as stop:
        clear(root)
        return refused(stop.reason)
    except (RuntimeError, tarfile.TarError, EOFError, OSError):
        clear(root)
        return refused("INTERRUPTED")
    return {"ok": True, "reason": None, "files": sorted(written), "entries": len(plan),
            "bytes": Path(archive).stat().st_size, "expandedBytes": expanded}


class _Stop(Exception):
    def __init__(self, reason):
        super().__init__(reason)
        self.reason = reason
