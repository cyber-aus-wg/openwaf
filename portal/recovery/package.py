#!/usr/bin/env python3
"""Package pre-installation and recovery material to keep off the appliance.

    package.py build [PUBLICATION] --out DIR [--docs GUIDES]
    package.py verify DIR

DIR/before-installation holds the appliance guides and needs no appliance.
PUBLICATION (the live "current" directory) adds DIR/recovery, a copy of its
guides for the installed components. MANIFEST.json lists every file's SHA-256:
it shows accidental damage, and is not a signature.
Exit 0 done, 1 the copy does not match its manifest, 2 error.
"""
import argparse
import hashlib
import json
import shutil
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "portal"))
import build  # noqa: E402

MANIFEST = "MANIFEST.json"


def digests(folder):
    return {str(path.relative_to(folder)): hashlib.sha256(path.read_bytes()).hexdigest()
            for path in sorted(folder.rglob("*")) if path.is_file() and path.name != MANIFEST}


def package(publication, out, docs):
    if out.exists():
        raise OSError(f"{out} already exists")
    out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=out.parent) as work:
        work = Path(work)
        staged = work / "package"
        manifest = {"release": None, "stale": None, "generatedAt": build.now()}
        build.assemble_content(docs, {"entries": []}, work / "content")
        build.hugo(work / "content", staged / "before-installation", work, recovery=True)
        if publication is not None:
            live = publication.resolve(strict=True)
            status = json.loads((live / "data/status.json").read_text(encoding="utf-8"))
            manifest.update(release=status["release"], stale=status["stale"])
            shutil.copytree(live / "recovery", staged / "recovery")
        manifest["files"] = digests(staged)
        build.write_json(staged / MANIFEST, manifest)
        staged.replace(out)


def verify(folder):
    """Return the files that are changed, missing or added."""
    recorded = json.loads((folder / MANIFEST).read_text(encoding="utf-8"))["files"]
    found = digests(folder)
    return sorted(name for name in {*recorded, *found} if recorded.get(name) != found.get(name))


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    actions = parser.add_subparsers(dest="action", required=True)
    one = actions.add_parser("build")
    one.add_argument("publication", nargs="?", type=Path)
    one.add_argument("--out", required=True, type=Path)
    one.add_argument("--docs", type=Path, default=ROOT / "docs/administration")
    actions.add_parser("verify").add_argument("folder", type=Path)
    args = parser.parse_args(argv)
    try:
        if args.action == "build":
            package(args.publication, args.out, args.docs)
            print(f"packaged {args.out}")
            return 0
        differences = verify(args.folder)
    except (build.Rejected, OSError, ValueError, KeyError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    for name in differences:
        print(f"differs: {name}")
    return 1 if differences else 0


if __name__ == "__main__":
    sys.exit(main())
