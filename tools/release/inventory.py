#!/usr/bin/env python3
"""Derive the scan inventory from the tracked compose files and Dockerfiles (H-08 coverage gate).

    inventory.py                       regenerate tools/release/scan-inventory.json
    inventory.py --check               exit 1 when the file no longer matches the repository
    inventory.py --bind VAR=REF ...    record a binding for a variable image reference

Every literal `image:` in a compose file and every `FROM` in a Dockerfile is a
reference. Variable references (`${OPENWAF_*_IMAGE}`) need a binding to an
immutable image reference; bindings are kept when the file is regenerated.
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
INVENTORY = ROOT / "tools/release/scan-inventory.json"
COMPOSE_IMAGE = re.compile(r"^\s*image:\s*['\"]?(.*?)['\"]?\s*(?:#.*)?$")
FROM = re.compile(r"^\s*FROM\s+(?:--platform=\S+\s+)?(\S+)(?:\s+AS\s+(\S+))?", re.IGNORECASE)


def tracked(root=ROOT):
    listing = subprocess.run(["git", "-C", str(root), "ls-files"], capture_output=True, text=True, check=True)
    return listing.stdout.splitlines()


def references(files, root=ROOT):
    """Sorted image references named by the given tracked files, with where each was found."""
    found = {}
    for name in files:
        base = name.rsplit("/", 1)[-1]
        if not (re.search(r"\.ya?ml$", base) or base.startswith("Dockerfile")):
            continue
        stages = set()
        for number, line in enumerate((root / name).read_text(encoding="utf-8", errors="replace").splitlines(), 1):
            if base.startswith("Dockerfile"):
                match = FROM.match(line)
                if match and match.group(1).lower() != "scratch" and match.group(1) not in stages:
                    found.setdefault(match.group(1), []).append(f"{name}:{number}")
                if match and match.group(2):
                    stages.add(match.group(2))
            else:
                match = COMPOSE_IMAGE.match(line)
                if match:
                    found.setdefault(match.group(1), []).append(f"{name}:{number}")
    return {ref: sorted(where) for ref, where in sorted(found.items())}


def variable_of(reference):
    return re.match(r"\$\{([A-Za-z0-9_]+)", reference).group(1)


def build(found, bindings):
    literal = [ref for ref in found if "${" not in ref]
    targets = sorted(set(literal) | set(bindings.values()))
    return {
        "generatedBy": "tools/release/inventory.py",
        "targets": [{"name": ref, "ref": ref} for ref in targets],
        "references": sorted(found),
        "bindings": dict(sorted(bindings.items())),
        "sources": found,
    }


def load_bindings(path=INVENTORY):
    if not path.exists():
        return {}
    return json.loads(path.read_text(encoding="utf-8")).get("bindings", {})


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--bind", action="append", default=[], metavar="VAR=REF")
    args = parser.parse_args(argv)
    bindings = load_bindings()
    for pair in args.bind:
        variable, _, ref = pair.partition("=")
        if not variable or not re.fullmatch(r"(?:\S+@|)sha256:[0-9a-f]{64}", ref):
            print(f"ERROR binding must be VAR=IMAGE@sha256:digest or VAR=sha256:image-id: {pair}", file=sys.stderr)
            return 2
        bindings[variable] = ref
    generated = build(references(tracked()), bindings)
    if args.check:
        current = json.loads(INVENTORY.read_text(encoding="utf-8"))
        if current != generated:
            print("scan inventory is out of date; run tools/release/inventory.py", file=sys.stderr)
            return 1
        print(json.dumps({"targets": len(generated["targets"]), "references": len(generated["references"])}))
        return 0
    INVENTORY.write_text(json.dumps(generated, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"targets": len(generated["targets"]), "references": len(generated["references"]),
                      "unbound": [r for r in generated["references"] if "${" in r and variable_of(r) not in bindings]}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
