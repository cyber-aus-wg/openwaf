"""Layer and runtime admission (FR-009-04, CON-04).

Each image layer is inspected from its bytes before any whiteout from a higher
layer is applied, so a file deleted later is still found where it was added.
Content is classified by what it is, not by its name: ELF debug sections, PDB
files, source maps, private key armour, source text under any extension and
nested archives. Anything that cannot be read or parsed is an 'uninspectable'
finding and fails closed. The merged view and runtime configuration are checked
after the layers. Findings are returned, never silently dropped.
"""
import gzip
import hashlib
import io
import json
import os
import re
import struct
import tarfile
import zlib
from pathlib import Path, PurePosixPath

MAX_LAYER = 512 * 1024 * 1024
MAX_MEMBER = 256 * 1024 * 1024
TEXT_PROBE = 8192

PROHIBITED_PATHS = (
    ("sdk", ("usr/share/dotnet/sdk", "usr/lib/dotnet/sdk", "usr/local/dotnet/sdk")),
    ("source tree", ("src/", "app/src/", "workspace/", ".git/")),
    ("package cache", ("root/.nuget/", "root/.dotnet/", "node_modules/")),
    ("development headers", ("usr/include/", "usr/local/include/")),
)
RUNTIME_SOURCE_VOLUMES = ("/src", "/app/src", "/workspace", "/usr/share/dotnet/sdk")

_KEY_ARMOUR = re.compile(rb"-----BEGIN (?:[A-Z0-9 ]+ )?PRIVATE KEY-----")
_SOURCE_PATTERNS = (
    re.compile(rb"^#!\s*/\S*(python|sh|bash|zsh|dash)\b", re.M),
    re.compile(rb"^\s*using\s+System[.;]", re.M),
    re.compile(rb"^\s*namespace\s+[\w.]+\s*\{?\s*$", re.M),
    re.compile(rb"^@(page|code|inject|model)\b", re.M),
    re.compile(rb"^\s*def\s+\w+\s*\(.*\)\s*:\s*$", re.M),
    re.compile(rb"^\s*#include\s*[<\"][\w./-]+[>\"]", re.M),
    re.compile(rb"^\s*(export\s+)?interface\s+\w+\s*\{", re.M),
)
_ARCHIVE_MAGIC = (b"\x1f\x8b", b"PK\x03\x04", b"\xfd7zXZ\x00", b"BZh", b"7z\xbc\xaf\x27\x1c")


class LayerRejected(Exception):
    """Raised when an image layer or runtime configuration is not admitted."""


class _Uninspectable(Exception):
    pass


def _finding(layer, path, category, detail):
    return {"layer": layer, "path": path, "category": category, "detail": detail}


def _normal(name):
    text = name[2:] if name.startswith("./") else name.lstrip("/")
    return PurePosixPath(text).as_posix() if text else ""


def _members(blob):
    """Return (member, content) pairs for one layer, or raise _Uninspectable."""
    if not isinstance(blob, (bytes, bytearray)) or len(blob) > MAX_LAYER:
        raise _Uninspectable("layer is missing or too large to inspect")
    data = bytes(blob)
    if data[:2] == b"\x1f\x8b":
        try:
            data = gzip.decompress(data)
        except (OSError, EOFError, zlib.error) as error:
            raise _Uninspectable(f"layer is not readable gzip: {error}") from None
        if len(data) > MAX_LAYER:
            raise _Uninspectable("decompressed layer too large to inspect")
    try:
        archive = tarfile.open(fileobj=io.BytesIO(data), mode="r:")
    except (tarfile.TarError, OSError, EOFError) as error:
        raise _Uninspectable(f"layer is not a readable archive: {error}") from None
    items = []
    try:
        for member in archive:
            content = None
            if member.isreg():
                if member.size > MAX_MEMBER:
                    raise _Uninspectable(f"member too large to inspect: {member.name}")
                handle = archive.extractfile(member)
                content = handle.read() if handle is not None else b""
                if len(content) != member.size:
                    raise _Uninspectable(f"member truncated: {member.name}")
            items.append((member, content))
    except (tarfile.TarError, OSError, EOFError, ValueError) as error:
        raise _Uninspectable(f"layer member unreadable: {error}") from None
    return items


def _elf_section_names(data):
    if len(data) < 64 or data[4] != 2 or data[5] != 1:
        raise _Uninspectable("unsupported ELF class or byte order")
    shoff, = struct.unpack_from("<Q", data, 0x28)
    shentsize, shnum, shstrndx = struct.unpack_from("<HHH", data, 0x3A)
    if shnum == 0:
        return []
    if shentsize != 64 or shstrndx >= shnum or shoff + shnum * 64 > len(data):
        raise _Uninspectable("malformed ELF section table")

    def header(index):
        return struct.unpack_from("<IIQQQQIIQQ", data, shoff + index * 64)

    string_offset, string_size = header(shstrndx)[4], header(shstrndx)[5]
    if string_offset + string_size > len(data):
        raise _Uninspectable("ELF section name table out of range")
    table = data[string_offset:string_offset + string_size]
    names = []
    for index in range(shnum):
        name_offset = header(index)[0]
        end = table.find(b"\0", name_offset)
        if name_offset >= len(table) or end < 0:
            raise _Uninspectable("ELF section name out of range")
        names.append(table[name_offset:end].decode("ascii", "replace"))
    return names


def _is_source_map(content):
    if len(content) > 32 * 1024 * 1024 or content.lstrip()[:1] != b"{":
        return False
    try:
        document = json.loads(content.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        return False
    return isinstance(document, dict) and "mappings" in document and "sources" in document


def _content_findings(layer, path, content):
    findings = []
    if content.startswith(b"\x7fELF"):
        try:
            names = _elf_section_names(content)
        except _Uninspectable as error:
            return [_finding(layer, path, "uninspectable", str(error))]
        if any(name.startswith((".debug_", ".zdebug_")) for name in names):
            findings.append(_finding(layer, path, "debug symbol", "ELF debug section present"))
    if content.startswith(b"Microsoft C/C++ MSF 7.00"):
        findings.append(_finding(layer, path, "debug symbol", "PDB debug file"))
    if any(content.startswith(magic) for magic in _ARCHIVE_MAGIC) or content[257:262] == b"ustar":
        findings.append(_finding(layer, path, "nested archive", "opaque archive inside a layer"))
    if _KEY_ARMOUR.search(content):
        findings.append(_finding(layer, path, "key material", "private key armour present"))
    if _is_source_map(content):
        findings.append(_finding(layer, path, "source map", "JSON source map with mappings"))
    if b"\0" not in content[:TEXT_PROBE]:
        try:
            content.decode("utf-8")
        except UnicodeDecodeError:
            return findings
        if any(pattern.search(content) for pattern in _SOURCE_PATTERNS):
            findings.append(_finding(layer, path, "source", "source text under any extension"))
    return findings


def inspect_layers(layers):
    """Return findings for every layer, inspected before any whiteout is applied."""
    findings = []
    for index, blob in enumerate(layers):
        try:
            items = _members(blob)
        except _Uninspectable as error:
            findings.append(_finding(index, "", "uninspectable", str(error)))
            continue
        for member, content in items:
            path = _normal(member.name)
            base = PurePosixPath(path).name
            if base.startswith(".wh."):
                continue
            if ".." in PurePosixPath(path).parts or not path:
                findings.append(_finding(index, member.name, "path escape", "unsafe member path"))
                continue
            if member.issym() or member.islnk():
                target = member.linkname
                if PurePosixPath(target).is_absolute() or ".." in PurePosixPath(target).parts:
                    findings.append(_finding(index, path, "link escape", f"link target {target}"))
                if member.islnk():
                    findings.append(_finding(index, path, "hard link", "hard link member"))
            if member.isdev() or member.isfifo():
                findings.append(_finding(index, path, "device", "device or fifo member"))
            for category, prefixes in PROHIBITED_PATHS:
                probe = path + "/" if member.isdir() else path
                if any(probe.startswith(prefix) for prefix in prefixes):
                    findings.append(_finding(index, path, category, "prohibited path in layer"))
            if content is not None:
                findings.extend(_content_findings(index, path, content))
    return findings


def merged_view(layers):
    """Return the runtime file set after whiteouts, or raise LayerRejected."""
    merged = set()
    for index, blob in enumerate(layers):
        try:
            items = _members(blob)
        except _Uninspectable as error:
            raise LayerRejected(f"layer {index} is uninspectable: {error}") from None
        deletions, opaque = set(), set()
        for member, _ in items:
            path = _normal(member.name)
            base = PurePosixPath(path).name
            if base == ".wh..wh..opq":
                opaque.add(str(PurePosixPath(path).parent))
            elif base.startswith(".wh."):
                deletions.add(str(PurePosixPath(path).parent / base[4:]))
        for prefix in deletions | opaque:
            if prefix in ("", "."):
                merged.clear()
                continue
            merged = {p for p in merged if p != prefix and not p.startswith(prefix + "/")}
        for member, _ in items:
            path = _normal(member.name)
            if PurePosixPath(path).name.startswith(".wh."):
                continue
            if not member.isdir():
                merged.add(path)
    return merged


def check_runtime_config(config):
    """Refuse runtime metadata that mounts or declares a source location."""
    body = config.get("Config", config) if isinstance(config, dict) else None
    if not isinstance(body, dict):
        raise LayerRejected("runtime configuration is malformed")
    for volume in (body.get("Volumes") or {}):
        if any(volume == path or volume.startswith(path + "/") for path in RUNTIME_SOURCE_VOLUMES):
            raise LayerRejected(f"runtime configuration declares a source volume: {volume}")
    return None


def admit_image(layers, config=None):
    """Return the sorted runtime file set only when no layer or metadata finding exists."""
    findings = inspect_layers(layers)
    if findings:
        categories = sorted({item["category"] for item in findings})
        raise LayerRejected(f"{len(findings)} finding(s): {', '.join(categories)}")
    merged = merged_view(layers)
    for path in merged:
        for category, prefixes in PROHIBITED_PATHS:
            if any(path.startswith(prefix) for prefix in prefixes):
                raise LayerRejected(f"merged view holds a prohibited {category}: {path}")
    if config is not None:
        check_runtime_config(config)
    return sorted(merged)


def quarantine(findings, layers, quarantine_dir):
    """Copy each defective layer aside and write a report beside it."""
    directory = Path(quarantine_dir)
    directory.mkdir(parents=True, exist_ok=True)
    flagged = sorted({item["layer"] for item in findings})
    for index in flagged:
        (directory / f"layer-{index}.tar").write_bytes(bytes(layers[index]))
    report = {"layers": flagged, "findings": findings}
    (directory / "report.json").write_text(json.dumps(report, indent=2, sort_keys=True), encoding="utf-8")
    return directory / "report.json"


# ---------------------------------------------------------------------------
# Real archives: `docker save` output of the containerd image store.
#
# The archive is an OCI image layout (`oci-layout`, `index.json`,
# `blobs/sha256/<hex>`), optionally with a legacy `manifest.json`. The OCI
# index is the authority. Every blob is checked against its digest before it
# is read. Any unreadable, unverifiable or unsupported part is 'uninspectable'
# and the whole image fails closed. Archives are read in place and nothing is
# extracted to disk.
# ---------------------------------------------------------------------------

INDEX_MEDIA = (
    "application/vnd.oci.image.index.v1+json",
    "application/vnd.docker.distribution.manifest.list.v2+json",
)
MANIFEST_MEDIA = (
    "application/vnd.oci.image.manifest.v1+json",
    "application/vnd.docker.distribution.manifest.v2+json",
)
LAYER_MEDIA = (
    "application/vnd.oci.image.layer.v1.tar",
    "application/vnd.oci.image.layer.v1.tar+gzip",
    "application/vnd.docker.image.rootfs.diff.tar",
    "application/vnd.docker.image.rootfs.diff.tar.gzip",
)
MAX_INDEX_DEPTH = 3
MAX_JSON = 16 * 1024 * 1024


def _json_blob(data, what):
    if len(data) > MAX_JSON:
        raise _Uninspectable(f"{what} too large to read")
    try:
        document = json.loads(data.decode("utf-8"))
    except (ValueError, UnicodeDecodeError):
        raise _Uninspectable(f"{what} is not readable JSON") from None
    if not isinstance(document, dict):
        raise _Uninspectable(f"{what} is not a JSON object")
    return document


def _is_attestation(descriptor, manifest=None):
    annotations = descriptor.get("annotations") or {}
    if annotations.get("vnd.docker.reference.type") == "attestation-manifest":
        return True
    artifact = (manifest or {}).get("artifactType") or ""
    return artifact.startswith("application/vnd.docker.attestation")


class _ArchiveReader:
    """Reads verified blobs from an open tar without extracting it."""

    def __init__(self, tar, members):
        self._tar = tar
        self._members = members

    def has(self, name):
        return name in self._members

    def read(self, name):
        member = self._members.get(name)
        if member is None or not member.isreg():
            raise _Uninspectable(f"archive member missing: {name}")
        if member.size > MAX_LAYER:
            raise _Uninspectable(f"archive member too large: {name}")
        handle = self._tar.extractfile(member)
        data = handle.read() if handle is not None else b""
        if len(data) != member.size:
            raise _Uninspectable(f"archive member truncated: {name}")
        return data

    def blob(self, digest, expected_size=None):
        algorithm, _, hex_digest = str(digest).partition(":")
        if algorithm != "sha256" or len(hex_digest) != 64:
            raise _Uninspectable(f"unsupported digest: {digest}")
        name = f"blobs/sha256/{hex_digest}"
        if not self.has(name):
            raise _Uninspectable(f"blob missing for digest {digest}")
        data = self.read(name)
        if hashlib.sha256(data).hexdigest() != hex_digest:
            raise _Uninspectable(f"blob bytes do not match digest {digest}")
        if expected_size is not None and len(data) != expected_size:
            raise _Uninspectable(f"blob size does not match descriptor {digest}")
        return data


def _walk_index(document, reader, depth, found, skipped):
    if depth > MAX_INDEX_DEPTH:
        raise _Uninspectable("image index nested too deeply")
    manifests = document.get("manifests")
    if not isinstance(manifests, list):
        raise _Uninspectable("image index lists no manifests")
    for descriptor in manifests:
        if not isinstance(descriptor, dict) or "digest" not in descriptor:
            raise _Uninspectable("image index entry has no digest")
        media = descriptor.get("mediaType")
        if media in INDEX_MEDIA:
            child = _json_blob(reader.blob(descriptor["digest"], descriptor.get("size")), "nested index")
            _walk_index(child, reader, depth + 1, found, skipped)
        elif media in MANIFEST_MEDIA:
            data = reader.blob(descriptor["digest"], descriptor.get("size"))
            manifest = _json_blob(data, "image manifest")
            if _is_attestation(descriptor, manifest):
                skipped.append({
                    "digest": descriptor["digest"],
                    "reason": "attestation manifest, not a runtime image",
                    "platform": _platform_name(descriptor),
                })
                continue
            found.append((descriptor, manifest))
        else:
            raise _Uninspectable(f"unsupported index media type: {media}")


def _platform_name(descriptor):
    platform = descriptor.get("platform") or {}
    if not platform:
        return "unspecified"
    return f"{platform.get('os', 'unknown')}/{platform.get('architecture', 'unknown')}"


def _inspect_runtime_manifest(descriptor, manifest, reader, report):
    platform = _platform_name(descriptor)
    config_descriptor = manifest.get("config")
    layer_descriptors = manifest.get("layers")
    if not isinstance(config_descriptor, dict) or not isinstance(layer_descriptors, list):
        raise _Uninspectable(f"{platform} manifest has no config or layers")
    for layer in layer_descriptors:
        if not isinstance(layer, dict) or layer.get("mediaType") not in LAYER_MEDIA:
            media = layer.get("mediaType") if isinstance(layer, dict) else None
            raise _Uninspectable(f"{platform} layer has unsupported media type {media}")
    config = _json_blob(reader.blob(config_descriptor["digest"], config_descriptor.get("size")),
                        f"{platform} configuration")
    digests = [layer["digest"] for layer in layer_descriptors]
    blobs = [reader.blob(layer["digest"], layer.get("size")) for layer in layer_descriptors]
    layer_findings = inspect_layers(blobs)
    failed = False
    for finding in layer_findings:
        digest = digests[finding["layer"]] if isinstance(finding["layer"], int) else ""
        if finding["category"] == "uninspectable":
            failed = True
            report["uninspectable"].append(
                f"{platform} layer {digest or '(archive)'}: {finding['detail']}")
            continue
        report["findings"].append({
            "platform": platform, "layerDigest": digest, "path": finding["path"],
            "category": finding["category"], "detail": finding["detail"],
        })
    try:
        check_runtime_config({"Config": config.get("config") or {}})
    except LayerRejected as error:
        report["findings"].append({
            "platform": platform, "layerDigest": "", "path": "",
            "category": "runtime configuration", "detail": str(error),
        })
    if not failed:
        try:
            report["runtimeFileCount"][platform] = len(merged_view(blobs))
        except LayerRejected as error:
            report["uninspectable"].append(f"{platform}: {error}")
    report["layersByPlatform"][platform] = digests
    report["configByPlatform"][platform] = config_descriptor["digest"]


def _check_legacy(document, layers_by_platform, configs_by_platform):
    """A legacy manifest.json must describe one of the verified runtime images."""
    if not isinstance(document, list) or not document or not isinstance(document[0], dict):
        raise _Uninspectable("legacy manifest.json is malformed")
    entry = document[0]
    legacy_layers = [str(path) for path in entry.get("Layers") or []]
    legacy_config = str(entry.get("Config") or "")
    for platform, digests in layers_by_platform.items():
        expected = [f"blobs/sha256/{d.split(':', 1)[1]}" for d in digests]
        config_name = f"blobs/sha256/{configs_by_platform[platform].split(':', 1)[1]}"
        if legacy_layers == expected and legacy_config == config_name:
            return
    raise _Uninspectable("legacy manifest.json disagrees with the image index")


def _finish(report):
    if report["uninspectable"] or not report["platforms"]:
        if not report["platforms"] and not report["uninspectable"]:
            report["uninspectable"].append("archive holds no runtime image manifest")
        report["status"] = "uninspectable"
    elif report["findings"]:
        report["status"] = "refused"
    else:
        report["status"] = "admitted"
    return report


def inspect_archive(path):
    """Inspect one `docker save` archive read-only and return a report.

    The report never carries file contents. Status is 'admitted' only when every
    runtime image was read, verified and found clean; 'refused' when a finding
    exists; 'uninspectable' for anything that could not be read.
    """
    report = {
        "archive": Path(path).name, "status": None, "imageId": [], "platforms": [],
        "skipped": [], "findings": [], "uninspectable": [], "runtimeFileCount": {},
        "layersByPlatform": {}, "configByPlatform": {},
    }
    try:
        tar = tarfile.open(path, "r:")
    except (tarfile.TarError, OSError, EOFError) as error:
        report["uninspectable"].append(f"archive is not a readable tar: {error}")
        return _finish(report)
    with tar:
        try:
            members = {}
            for member in tar:
                members[_normal(member.name)] = member
        except (tarfile.TarError, OSError, EOFError, ValueError) as error:
            report["uninspectable"].append(f"archive is truncated or unreadable: {error}")
            return _finish(report)
        reader = _ArchiveReader(tar, members)
        try:
            if not reader.has("oci-layout"):
                raise _Uninspectable("archive is not an OCI image layout (no oci-layout)")
            layout = _json_blob(reader.read("oci-layout"), "oci-layout")
            if layout.get("imageLayoutVersion") is None:
                raise _Uninspectable("oci-layout has no imageLayoutVersion")
            index = _json_blob(reader.read("index.json"), "index.json")
            if index.get("schemaVersion") != 2:
                raise _Uninspectable("index.json is not schema version 2")
            report["imageId"] = [entry.get("digest") for entry in index.get("manifests") or []
                                 if isinstance(entry, dict)]
            found, skipped = [], []
            _walk_index(index, reader, 0, found, skipped)
            report["skipped"] = skipped
            for descriptor, manifest in found:
                platform = _platform_name(descriptor)
                if platform not in report["platforms"]:
                    report["platforms"].append(platform)
                _inspect_runtime_manifest(descriptor, manifest, reader, report)
            if reader.has("manifest.json"):
                try:
                    legacy = json.loads(reader.read("manifest.json").decode("utf-8"))
                except (ValueError, UnicodeDecodeError):
                    raise _Uninspectable("legacy manifest.json is not readable JSON") from None
                _check_legacy(legacy, report["layersByPlatform"], report["configByPlatform"])
        except _Uninspectable as error:
            report["uninspectable"].append(str(error))
        except (ValueError, KeyError, TypeError, AttributeError) as error:
            report["uninspectable"].append(f"archive structure is malformed: {error}")
    return _finish(report)


def main(argv=None):
    """Print one JSON report per archive; exit 0 only when every archive is admitted."""
    import sys

    paths = list(sys.argv[1:] if argv is None else argv)
    if not paths:
        print("usage: layers.py ARCHIVE.tar [ARCHIVE.tar ...]", file=sys.stderr)
        return 2
    status = 0
    for path in paths:
        report = inspect_archive(path)
        print(json.dumps(report, indent=2, sort_keys=True))
        if report["status"] != "admitted":
            status = 1
    return status


if __name__ == "__main__":
    raise SystemExit(main())
