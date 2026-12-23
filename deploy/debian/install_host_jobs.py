#!/usr/bin/env python3
"""Install the 005 maintenance jobs from deploy/maintenance/host-jobs.json (001, T007).

    install_host_jobs.py [--source DIR] [--trivy-archive FILE] [--enable]

Every prerequisite is checked before anything is written. Nothing is downloaded and
no site file is created. The scanner is installed only from the pinned release
archive the operator supplies. Exit 0 installed, 1 refused.
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tarfile
from pathlib import Path

TRIVY_VERSION = "0.77.0"
TRIVY_SHA256 = "c9504e6ff8184b91e8e7266c84ad8538f76347f1e5488e07cb083855883cd9a6"
FRAGMENT = "deploy/maintenance/host-jobs.json"


class Refused(Exception):
    pass


def inside(path):
    """A relative path that stays where it is put."""
    if not isinstance(path, str) or not path or os.path.isabs(path) or ".." in Path(path).parts:
        raise Refused(f"unsafe path in the fragment: {path!r}")
    return path


def absolute(path):
    if not isinstance(path, str) or not path.startswith("/"):
        raise Refused(f"not an absolute path: {path!r}")
    return inside(path.lstrip("/"))


def version_of(name):
    try:
        done = subprocess.run([name, "--version", "--format", "json"], check=True, capture_output=True,
                              text=True, timeout=60)
        return json.loads(done.stdout)["Version"]
    except (OSError, ValueError, KeyError, subprocess.SubprocessError):
        return None


def present(name):
    if name == "python3-jsonschema":
        return subprocess.run(["/usr/bin/python3", "-I", "-c", "import jsonschema"],
                              capture_output=True).returncode == 0
    return shutil.which(name) is not None


def scanner_from(archive, checksum):
    data = Path(archive).read_bytes()
    if hashlib.sha256(data).hexdigest() != checksum:
        raise Refused("the scanner archive is not the pinned release")
    try:
        with tarfile.open(archive) as bundle:
            return bundle.extractfile(bundle.getmember("trivy")).read()
    except (KeyError, tarfile.TarError, AttributeError):
        raise Refused("the scanner archive holds no trivy")


def install(source, root="/", trivy_archive=None, checksum=TRIVY_SHA256, version_of=version_of,
            present=present):
    source, root = Path(source), Path(root)
    fragment = json.loads((source / FRAGMENT).read_text())
    if fragment.get("installedBy") != "001":
        raise Refused("the fragment is not for 001 to install")
    units = [inside(u) for u in fragment["units"]]
    if any(Path(u).name != u or not u.endswith((".service", ".timer", ".path")) for u in units):
        raise Refused("unit names must be plain service, timer or path files")
    if set(fragment["enable"]) - set(units):
        raise Refused("only the fragment's own units may be enabled")
    unit_source = source / inside(fragment["unitSource"])
    code = [inside(p) for p in fragment["codePaths"]]
    code_root = root / absolute(fragment["codeRoot"])
    state = root / absolute(fragment["stateDirectory"])
    site_files = fragment["siteFiles"]
    missing = [p for p in [*(source / c for c in code), *(unit_source / u for u in units)] if not p.exists()]
    if missing:
        raise Refused(f"missing from the source: {missing[0]}")

    scanner = None
    for tool in fragment["hostTools"]:
        if tool.startswith("trivy "):
            if tool != f"trivy {TRIVY_VERSION}":
                raise Refused(f"the fragment asks for {tool}; the pin is {TRIVY_VERSION}")
            if version_of("trivy") != TRIVY_VERSION:
                if not trivy_archive:
                    raise Refused(f"trivy {TRIVY_VERSION} is required; supply --trivy-archive")
                scanner = scanner_from(trivy_archive, checksum)
        elif not present(tool):
            raise Refused(f"host tool missing: {tool}")

    if scanner is not None:
        binary = root / "usr/local/bin/trivy"
        binary.parent.mkdir(parents=True, exist_ok=True)
        temporary = binary.with_name("trivy.new")
        temporary.write_bytes(scanner)
        temporary.chmod(0o755)
        os.replace(temporary, binary)
    for name in code:
        origin, target = source / name, code_root / name
        if target.exists() and origin.samefile(target):
            continue  # installed from the code already in place
        target.parent.mkdir(parents=True, exist_ok=True)
        if origin.is_dir():
            shutil.rmtree(target, ignore_errors=True)
            shutil.copytree(origin, target, ignore=shutil.ignore_patterns("__pycache__"))
        else:
            shutil.copyfile(origin, target)
    system = root / "etc/systemd/system"
    system.mkdir(parents=True, exist_ok=True)
    for unit in units:
        shutil.copyfile(unit_source / unit, system / unit)
        (system / unit).chmod(0o644)
    state.mkdir(parents=True, exist_ok=True)
    state.chmod(0o700)
    return {"installed": units, "enable": fragment["enable"],
            "missingSiteFiles": [f for f in site_files if not (root / f.lstrip("/")).exists()]}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--source", default=str(Path(__file__).resolve().parents[2]))
    parser.add_argument("--trivy-archive")
    parser.add_argument("--enable", action="store_true", help="reload systemd and start the timers")
    args = parser.parse_args(argv)
    try:
        report = install(args.source, trivy_archive=args.trivy_archive)
        if args.enable:
            subprocess.run(["systemctl", "daemon-reload"], check=True)
            subprocess.run(["systemctl", "enable", "--now", *report["enable"]], check=True)
    except (Refused, OSError, ValueError, KeyError, subprocess.SubprocessError) as error:
        print(f"refused: {error}", file=sys.stderr)
        return 1
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
