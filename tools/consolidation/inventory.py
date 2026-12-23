"""009 · FR-009-01 · CON-01 · inventory of shipped and mounted runtime identities.

Standard library only. An inventory is an approved JSON document listing each
shipped image, its ordered layers, each mounted or downloaded executable and the
origin, licence, version, support, platform, digest, purpose and owner of each.

  validate   refuse an inventory with missing, placeholder or malformed values
  check      validate, observe the actual identities read-only and compare them

Every difference names the inventory entry it concerns. Unknown or missing values
are problems; nothing is defaulted. A failed or missing observation is a problem,
never a clean result.

  python3 tools/consolidation/inventory.py validate FILE
  python3 tools/consolidation/inventory.py check FILE [--image ID=REFERENCE] [--file ID=PATH]

Exit status: 0 no problems, 1 problems found, 2 usage error.
"""
import argparse
import datetime
import hashlib
import json
import re
import subprocess
import sys
from pathlib import Path

SCHEMA = "openwaf.inventory/1"
KINDS = {"image", "layer", "mounted-binary", "downloaded-executable"}
BINARY_KINDS = {"mounted-binary", "downloaded-executable"}
TEXT_FIELDS = ["origin", "licence", "version", "platform", "purpose", "owner"]
PLACEHOLDERS = {"", "unknown", "unrecorded", "none", "tbd", "todo", "latest", "n/a",
                "na", "-", "default", "null"}
ID_PATTERN = re.compile(r"^[a-z0-9][a-z0-9-]*$")
DIGEST_PATTERN = re.compile(r"^sha256:[0-9a-f]{64}$")
PLATFORM_PATTERN = re.compile(r"^linux/(amd64|arm64)$")
COMMON_KEYS = {"id", "kind", "origin", "licence", "version", "support", "platform",
               "digest", "purpose", "owner"}


def problem(entry, kind, detail):
    return {"entry": entry, "problem": kind, "detail": detail}


def is_placeholder(value):
    return not isinstance(value, str) or value.strip().lower() in PLACEHOLDERS


def valid_date(value):
    try:
        datetime.date.fromisoformat(value)
        return True
    except (TypeError, ValueError):
        return False


def valid_timestamp(value):
    if not isinstance(value, str):
        return False
    try:
        datetime.datetime.fromisoformat(value.replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def validate_support(entry_id, support):
    problems = []
    if not isinstance(support, dict):
        return [problem(entry_id, "unknown-value", "support must be an object with a status")]
    extra = set(support) - {"status", "until"}
    if extra:
        problems.append(problem(entry_id, "unexpected-key", f"support has {sorted(extra)}"))
    status = support.get("status")
    if status not in {"supported", "unsupported"}:
        problems.append(problem(entry_id, "unknown-value", f"support.status is {status!r}"))
    if status == "supported" and not valid_date(support.get("until")):
        problems.append(problem(entry_id, "unknown-value",
                                f"support.until is {support.get('until')!r}, need YYYY-MM-DD"))
    return problems


def validate_inventory(document):
    """Return problems with an inventory document. An empty list means it is complete."""
    problems = []
    if not isinstance(document, dict):
        return [problem("document", "unknown-value", "inventory must be a JSON object")]
    if set(document) - {"schema", "approval", "entries"}:
        problems.append(problem("document", "unexpected-key",
                                f"unexpected keys {sorted(set(document) - {'schema', 'approval', 'entries'})}"))
    if document.get("schema") != SCHEMA:
        problems.append(problem("document", "unknown-value", f"schema is {document.get('schema')!r}"))

    approval = document.get("approval")
    if not isinstance(approval, dict):
        problems.append(problem("approval", "missing-field", "approval record is required"))
    else:
        for field in ["approvedBy", "reference"]:
            if is_placeholder(approval.get(field)):
                problems.append(problem("approval", "unknown-value", f"{field} is {approval.get(field)!r}"))
        if not valid_timestamp(approval.get("approvedAt")):
            problems.append(problem("approval", "unknown-value",
                                    f"approvedAt is {approval.get('approvedAt')!r}"))

    entries = document.get("entries")
    if not isinstance(entries, list) or not entries:
        problems.append(problem("document", "missing-field", "entries must be a non-empty list"))
        return problems

    by_id = {}
    for item in entries:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            problems.append(problem("document", "unknown-value", "every entry needs a string id"))
            continue
        if item["id"] in by_id:
            problems.append(problem(item["id"], "duplicate-entry", "id appears more than once"))
        by_id[item["id"]] = item

    for item in entries:
        if not isinstance(item, dict) or not isinstance(item.get("id"), str):
            continue
        entry_id = item["id"]
        if not ID_PATTERN.match(entry_id):
            problems.append(problem(entry_id, "unknown-value", "id must be lowercase letters, digits and hyphens"))
        kind = item.get("kind")
        if kind not in KINDS:
            problems.append(problem(entry_id, "unknown-value", f"kind is {kind!r}"))
            continue

        allowed = COMMON_KEYS | ({"layers"} if kind == "image" else set()) | (
            {"path"} if kind in BINARY_KINDS else set())
        if set(item) - allowed:
            problems.append(problem(entry_id, "unexpected-key", f"keys {sorted(set(item) - allowed)}"))
        for field in sorted(COMMON_KEYS - {"id", "kind", "support", "digest", "platform"}):
            if field not in item:
                problems.append(problem(entry_id, "missing-field", f"{field} is required"))
        for field in TEXT_FIELDS:
            if field in item and is_placeholder(item[field]):
                problems.append(problem(entry_id, "unknown-value", f"{field} is {item[field]!r}"))
        if "support" not in item:
            problems.append(problem(entry_id, "missing-field", "support is required"))
        else:
            problems.extend(validate_support(entry_id, item["support"]))
        if not isinstance(item.get("digest"), str) or not DIGEST_PATTERN.match(item["digest"]):
            problems.append(problem(entry_id, "unknown-value",
                                    f"digest is {item.get('digest')!r}, need sha256:<64 hex>"))
        if not isinstance(item.get("platform"), str) or not PLATFORM_PATTERN.match(item["platform"]):
            problems.append(problem(entry_id, "unknown-value", f"platform is {item.get('platform')!r}"))

        if kind == "image":
            layers = item.get("layers")
            if not isinstance(layers, list) or not layers:
                problems.append(problem(entry_id, "missing-field", "image needs an ordered layers list"))
            else:
                for layer_id in layers:
                    target = by_id.get(layer_id)
                    if target is None or target.get("kind") != "layer":
                        problems.append(problem(entry_id, "unknown-value",
                                                f"layer {layer_id!r} is not a layer entry"))
        elif "layers" in item:
            problems.append(problem(entry_id, "unexpected-key", "only images list layers"))

        if kind in BINARY_KINDS:
            path = item.get("path")
            if not isinstance(path, str) or not path.startswith("/") or ".." in path.split("/"):
                problems.append(problem(entry_id, "unknown-value", f"path is {path!r}"))
        elif "path" in item:
            problems.append(problem(entry_id, "unexpected-key", "only binaries list a path"))
    return problems


def compare_inventories(approved, observed):
    """Compare an approved inventory with observed identities keyed by entry id."""
    problems = validate_inventory(approved)
    if problems:
        return problems
    entries = approved["entries"]
    by_id = {item["id"]: item for item in entries}

    for item in entries:
        entry_id = item["id"]
        kind = item["kind"]
        if kind == "layer":
            continue  # layers are checked through the image that lists them
        seen = observed.get(entry_id)
        if seen is None:
            problems.append(problem(entry_id, "not-observed", "no observation supplied"))
            continue
        if "error" in seen:
            problems.append(problem(entry_id, "observation-failed", str(seen["error"])))
            continue
        if seen.get("digest") != item["digest"]:
            problems.append(problem(entry_id, "digest-mismatch",
                                    f"approved {item['digest']}, observed {seen.get('digest')!r}"))
        if kind == "image":
            if seen.get("platform") != item["platform"]:
                problems.append(problem(entry_id, "field-mismatch",
                                        f"approved platform {item['platform']}, observed {seen.get('platform')!r}"))
            observed_layers = seen.get("layers")
            if not isinstance(observed_layers, list):
                problems.append(problem(entry_id, "not-observed", "layers were not observed"))
                continue
            expected_layers = [by_id[layer_id]["digest"] for layer_id in item["layers"]]
            layer_set_differs = False
            for layer_id in item["layers"]:
                if by_id[layer_id]["digest"] not in observed_layers:
                    layer_set_differs = True
                    problems.append(problem(layer_id, "omitted",
                                            f"layer {by_id[layer_id]['digest']} is absent from image {entry_id}"))
            for digest in observed_layers:
                if digest not in expected_layers:
                    layer_set_differs = True
                    problems.append(problem(entry_id, "unapproved-layer", f"layer {digest} is not approved"))
            if not layer_set_differs and observed_layers != expected_layers:
                problems.append(problem(entry_id, "layer-order",
                                        f"approved order {expected_layers}, observed {observed_layers}"))

    for entry_id in observed:
        if entry_id not in by_id:
            problems.append(problem(entry_id, "unapproved-entry", "observed but not in the approved inventory"))
    return problems


def observe_image(reference):
    """Read an image's digest, platform and ordered layers with read-only docker inspect."""
    result = subprocess.run(["docker", "image", "inspect", reference],
                            capture_output=True, text=True, timeout=120)
    if result.returncode != 0:
        raise RuntimeError(f"docker image inspect {reference} failed: {result.stderr.strip()}")
    records = json.loads(result.stdout)
    if len(records) != 1:
        raise RuntimeError(f"{reference} matched {len(records)} images")
    record = records[0]
    return {
        "digest": record["Id"],
        "platform": f"{record['Os']}/{record['Architecture']}",
        "layers": list(record["RootFS"]["Layers"]),
    }


def observe_file(path):
    """Return the sha256 digest of a file's exact bytes. A missing file raises."""
    return {"digest": "sha256:" + hashlib.sha256(Path(path).read_bytes()).hexdigest()}


def parse_pairs(values):
    pairs = {}
    for value in values or []:
        if "=" not in value:
            raise ValueError(f"expected ID=VALUE, got {value!r}")
        key, target = value.split("=", 1)
        pairs[key] = target
    return pairs


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def emit(problems):
    print(json.dumps({"problems": problems}, indent=2, sort_keys=True))
    return 1 if problems else 0


def check(args):
    approved = load_json(args.inventory)
    problems = validate_inventory(approved)
    if problems:
        return emit(problems)
    observed = {}
    images = parse_pairs(args.image)
    files = parse_pairs(args.file)
    for item in approved["entries"]:
        entry_id = item["id"]
        try:
            if item["kind"] == "image" and entry_id in images:
                observed[entry_id] = observe_image(images[entry_id])
            elif item["kind"] in BINARY_KINDS and entry_id in files:
                observed[entry_id] = observe_file(files[entry_id])
        except (OSError, RuntimeError, KeyError, ValueError) as error:
            observed[entry_id] = {"error": str(error)}
    for entry_id in set(images) | set(files):
        if entry_id not in observed and entry_id not in {i["id"] for i in approved["entries"]}:
            observed[entry_id] = {}
    return emit(compare_inventories(approved, observed))


def main(argv):
    parser = argparse.ArgumentParser(description="009 inventory of runtime identities")
    commands = parser.add_subparsers(dest="command", required=True)
    validate = commands.add_parser("validate", help="validate an approved inventory")
    validate.add_argument("inventory")
    checker = commands.add_parser("check", help="compare an inventory with observed identities")
    checker.add_argument("inventory")
    checker.add_argument("--image", action="append", metavar="ID=REFERENCE")
    checker.add_argument("--file", action="append", metavar="ID=PATH")
    try:
        args = parser.parse_args(argv)
    except SystemExit:
        return 2
    try:
        if args.command == "validate":
            return emit(validate_inventory(load_json(args.inventory)))
        return check(args)
    except (OSError, ValueError) as error:
        print(f"inventory: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
