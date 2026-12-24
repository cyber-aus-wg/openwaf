#!/usr/bin/env python3
"""007 Docker distribution: first run of a variant, rendered from the 001 service definition.

    openwaf_docker.py first-run --variant core --site SITE.json --bundle DIR... \\
        --secrets DIR --public-key sign.pub --state DIR --out DIR \\
        --public-ip ADDRESS [--gid N] [--values FILE]

--values names the operator values of the variant (KEY=VALUE lines). Core needs none.
Monitored needs every value its services use; a missing one is refused before any
activation.

1. Activates the site and policy candidate with the 002 validator, unchanged.
   A refused candidate exits 1 and renders nothing.
2. Renders OUT/compose.core.yaml from the root compose.yaml, keeping only the
   services the variant names, plus the networks and volumes they use. Nothing
   is copied or edited by hand; the output is the resolved model of 001.

Exit 0 rendered, 1 refused (a named refusal, JSON on stdout), 2 could not run (any other failure, including a crash).
"""
import argparse
import json
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
for folder in ("deploy/gateway/validation", "deploy/gateway/sites", "deploy/gateway/tls", "tools"):
    sys.path.insert(0, str(ROOT / folder))

import activate  # noqa: E402  (002 product code, used unchanged)

# The 001 definition. Every variant is a selection from these files.
DEFINITION = ["compose.yaml", "deploy/gateway/compose.yaml", "deploy/management/compose.yaml",
              "deploy/setup/compose.yaml",
              "deploy/monitoring/compose.yaml", "deploy/appliance/compose.bindings.yaml"]
INERT = Path(__file__).with_name("core-inert.env")
VARIANTS = {
    "core": ["gateway"],
    # Monitored: gateway, 004 delivery, adapter, exporter, Prometheus and Grafana. The
    # identity adapter is not included: Monitored has no identity integration.
    "monitored": ["gateway", "logging", "adapter", "exporter", "prometheus", "grafana"],
}
# Set by the operator for this installation; never taken from the inert file.
OPERATOR = ("OPENWAF_PUBLIC_IP", "OPENWAF_STATE", "OPENWAF_GID")
PLACEHOLDER = "inert-not-used-by-variant"
PINNED_IMAGE = re.compile(r"^[^@\s]+@sha256:[0-9a-f]{64}$")
REQUIRED_VAR = re.compile(r"\$\{([A-Z_][A-Z0-9_]*):\?")


def required_names():
    names = set()
    for path in DEFINITION:
        names.update(REQUIRED_VAR.findall((ROOT / path).read_text()))
    return names


def inert_values():
    values = {}
    for line in INERT.read_text().splitlines():
        if line and not line.startswith("#"):
            key, _, value = line.partition("=")
            values[key] = value
    return values


def model(environment):
    """The resolved root model from 001, as JSON."""
    done = subprocess.run(
        ["docker", "compose", "--env-file", "/dev/null", "-f", str(ROOT / "compose.yaml"),
         "config", "--format", "json"],
        capture_output=True, text=True, timeout=120, cwd=ROOT,
        env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": "/nonexistent", **environment})
    if done.returncode:
        raise RuntimeError(done.stderr.strip())
    return json.loads(done.stdout)


def select(resolved, services):
    """Keep the named services and only the networks and volumes they reference."""
    chosen = {name: resolved["services"][name] for name in services}
    networks, volumes = set(), set()
    for service in chosen.values():
        networks.update(service.get("networks", {}))
        for volume in service.get("volumes", []):
            if volume.get("type") == "volume":
                volumes.add(volume["source"])
    out = dict(resolved)
    out["services"] = chosen
    # The root file's top-level name is resolved into every network and volume name.
    # Dropping it lets Compose name them from the project, so two projects never share one.
    out["networks"] = {n: {k: x for k, x in v.items() if k != "name"}
                       for n, v in resolved.get("networks", {}).items() if n in networks}
    out["volumes"] = {n: {k: x for k, x in v.items() if k != "name"}
                      for n, v in resolved.get("volumes", {}).items() if n in volumes}
    return out


def load_values(path):
    values = {}
    for line in Path(path).read_text().splitlines():
        if not line or line.startswith("#"):
            continue
        key, sep, value = line.partition("=")
        if not sep or key not in required_names():
            raise RuntimeError(f"UNKNOWN_VALUE: {key or line!r} is not a value of the 001 definition")
        if key in values:
            raise RuntimeError(f"DUPLICATE_VALUE: {key}")
        if key.endswith("_IMAGE") and not PINNED_IMAGE.match(value):
            raise RuntimeError(f"UNPINNED_IMAGE: {key} must name an image by sha256 digest")
        values[key] = value
    return values


def used_names(variant):
    """The required names that the variant's selected services reference, found by sentinel values."""
    # Compose validates every service's addresses, so each name gets a distinct valid
    # address from the 10.0.0.0/16 range, which is then mapped back to its name.
    names = sorted(required_names())
    sentinel = {name: f"10.0.{i // 256}.{i % 256}" for i, name in enumerate(names)}
    environment = dict(sentinel)
    # Operator names are never reported as missing.
    environment.update({"OPENWAF_PUBLIC_IP": "127.0.0.1", "OPENWAF_STATE": "/nonexistent",
                        "OPENWAF_GID": "1"})
    text = json.dumps(select(model(environment), VARIANTS[variant]))
    by_address = {address: name for name, address in sentinel.items()}
    found = re.findall(r"(?<![0-9.])10\.0\.\d+\.\d+(?![0-9.])", text)
    return {by_address[a] for a in found if a in by_address}


def missing_values(variant, values):
    if variant == "core":
        return []   # Core takes its unused names from the inert file
    return sorted(n for n in used_names(variant) if n not in values and n not in OPERATOR)


def render(variant, out, state, public_ip, gid, values=None):
    values = values or {}
    if public_ip in ("0.0.0.0", "::", ""):
        raise ValueError("refused: a wildcard public address is not an approved binding")
    inert = inert_values()
    environment = {**inert, **{name: PLACEHOLDER for name in required_names() if name not in inert}}
    environment.update(values)
    # Compose reads an IPv6 host address in a port mapping only inside brackets: [::1]:443:8443.
    bracketed = f"[{public_ip}]" if ":" in public_ip else public_ip
    environment.update({"OPENWAF_PUBLIC_IP": bracketed, "OPENWAF_STATE": str(state),
                        "OPENWAF_GID": str(gid),
                        # The rule set that activation checked is the one the gateway mounts.
                        "OPENWAF_UPSTREAM_RULES": str(activate.upstream_path())})
    # Names the variant does not use keep their inert values; the operator values win.
    resolved = select(model(environment), VARIANTS[variant])
    text = json.dumps(resolved, indent=2, sort_keys=True) + "\n"
    unused_inert = [v for k, v in inert.items() if k not in OPERATOR and k not in values and len(v) > 6]
    if PLACEHOLDER in text or any(v in text for v in unused_inert):
        raise RuntimeError("inert values reached the rendered variant")
    out.mkdir(parents=True, exist_ok=True)
    path = out / f"compose.{variant}.yaml"
    path.write_text(text)   # JSON is YAML; Compose reads it directly
    check = subprocess.run(["docker", "compose", "-f", str(path), "config", "--quiet"],
                           capture_output=True, text=True, timeout=120,
                           env={"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": "/nonexistent"})
    if check.returncode:
        raise RuntimeError("rendered variant does not validate: " + check.stderr.strip())
    return path


class Once(argparse.Action):
    """A selection stated twice is a conflict; argparse would silently keep the last one."""

    def __call__(self, parser, namespace, value, option_string=None):
        if getattr(namespace, self.dest) is not None:
            parser.error(f"CONFLICTING_SELECTION: {option_string} given more than once")
        setattr(namespace, self.dest, value)


class Refusal(Exception):
    def __init__(self, code, field):
        super().__init__(f"{code} {field}")
        self.code, self.field = code, field


# Environment names and the YAML keys that carry the same value.
ENV_KEYS = {"OPENWAF_HOSTNAME": "hostname", "OPENWAF_ORIGIN": "origin",
            "OPENWAF_ORIGIN_NAME": "originName", "OPENWAF_TRUST_REF": "trustRef",
            "OPENWAF_TLS": "certificateRef", "OPENWAF_PROFILE": "profile",
            "OPENWAF_BODY_BYTES": "bodyBytes", "OPENWAF_CONNECT_SECONDS": "connectSeconds",
            "OPENWAF_READ_SECONDS": "readSeconds"}
REQUIRED = ("hostname", "origin", "originName", "trustRef", "certificateRef", "profile",
            "bodyBytes", "connectSeconds", "readSeconds")
ENTRY_REQUIRED = REQUIRED[:6]   # the YAML entry keys; limits are checked separately
HOST = re.compile(r"^(?=.{1,253}$)([a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)(\.[a-z0-9]([a-z0-9-]{0,61}[a-z0-9])?)*$")
ORIGIN = re.compile(r"^https://(?P<host>[^/@:?#\s]+):(?P<port>\d{1,5})$")
REFERENCE = {"trustRef": re.compile(r"^secret:trust/[a-z0-9._/-]+$"),
             "certificateRef": re.compile(r"^secret:tls/[a-z0-9._/-]+$")}
PROFILES = {"standard": "baseline"}   # approved profile -> policy name in this build
SITE_LIMITS = ("bodyBytes", "connectSeconds", "readSeconds")


def from_env(text):
    """One site from `NAME=value` lines. Each name is checked, nothing is guessed."""
    values, fields = {}, {}
    for number, line in enumerate(text.splitlines(), 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        name, sep, value = line.partition("=")
        if not sep:
            raise Refusal("INVALID_VALUE", f"line {number}")
        if name in values:
            raise Refusal("DUPLICATE_FIELD", name)
        values[name] = value
    for name in values:
        if name not in ENV_KEYS:
            raise Refusal("UNSUPPORTED_OPTION", name)
    for name, value in values.items():
        if "-----BEGIN" in value:
            raise Refusal("SECRET_IN_INPUT", name)
    for name in ENV_KEYS:
        if name not in values:
            if ENV_KEYS[name] in REQUIRED:
                raise Refusal("MISSING_REQUIRED", name)
    return {ENV_KEYS[name]: value for name, value in values.items()}, lambda key: next(
        n for n, k in ENV_KEYS.items() if k == key)


def from_yaml(text):
    import yaml  # PyYAML, needed only for the YAML list form
    try:
        loaded = yaml.safe_load(text)
    except yaml.YAMLError:
        raise Refusal("INVALID_VALUE", "sites")
    if not isinstance(loaded, dict) or not isinstance(loaded.get("sites"), list) or not loaded["sites"]:
        raise Refusal("INVALID_VALUE", "sites")
    keys = set(ENTRY_REQUIRED) | {"limits"}
    sites = []
    for index, entry in enumerate(loaded["sites"]):
        where = f"sites[{index}]"
        if not isinstance(entry, dict):
            raise Refusal("INVALID_VALUE", where)
        for key in entry:
            if key not in keys:
                raise Refusal("UNSUPPORTED_OPTION", f"{where}.{key}")
        for key in ENTRY_REQUIRED:
            if key not in entry:
                raise Refusal("MISSING_REQUIRED", f"{where}.{key}")
        limits = entry.get("limits")
        if not isinstance(limits, dict):
            limits = {}
        for key in SITE_LIMITS:
            if key not in limits:
                raise Refusal("MISSING_REQUIRED", f"{where}.limits.{key}")
        sites.append({"hostname": entry.get("hostname"), "origin": entry.get("origin"),
                      "originName": entry.get("originName"), "trustRef": entry.get("trustRef"),
                      "certificateRef": entry.get("certificateRef"), "profile": entry.get("profile"),
                      **{k: limits[k] for k in SITE_LIMITS}})
    return sites


def canonical(values, where):
    """One site in the 002 `site` 1.0.0 shape, from checked values."""
    for key in REQUIRED:
        if values.get(key) in (None, ""):
            raise Refusal("MISSING_REQUIRED", where(key))
    host = values["hostname"].lower()
    if not HOST.match(host):
        raise Refusal("INVALID_VALUE", where("hostname"))
    origin = ORIGIN.match(values["origin"])
    if not origin:
        raise Refusal("INVALID_VALUE", where("origin"))
    name = values["originName"].lower()
    if not HOST.match(name):
        raise Refusal("INVALID_VALUE", where("originName"))
    for key, pattern in REFERENCE.items():
        if not pattern.match(values[key]):
            raise Refusal("INVALID_VALUE", where(key))
    if values["profile"] not in PROFILES:
        raise Refusal("UNSUPPORTED_OPTION", where("profile"))
    limits = {}
    for key in SITE_LIMITS:
        raw = str(values[key])
        if not raw.isdigit() or int(raw) < 1:
            raise Refusal("INVALID_VALUE", where(key))
        limits[key] = int(raw)
    port = int(origin["port"])
    if not 1 <= port <= 65535:
        raise Refusal("INVALID_VALUE", where("origin"))
    return {"hostname": host, "certificateRef": values["certificateRef"],
            "origin": {"address": origin["host"], "port": port, "expectedName": name,
                       "trustRef": values["trustRef"], "verifyTls": True},
            "trustedProxies": [], "limits": limits, "policyRef": PROFILES[values["profile"]]}


def site(args):
    """Canonical site 1.0.0 document from one declaration. Refusals write nothing."""
    import contracts  # 002 schema validator, the same check activation uses
    if len(args.input) != 1:
        raise Refusal("CONFLICTING_WRITERS", "sites")
    path = Path(args.input[0])
    text = path.read_text()
    if path.suffix == ".env":
        values, field_name = from_env(text)
        sites = [canonical(values, lambda key: field_name(key) if key in ENV_KEYS.values() else key)]
    elif path.suffix in (".yaml", ".yml"):
        entries = from_yaml(text)
        sites, seen = [], set()
        for index, entry in enumerate(entries):
            where = (lambda i: (lambda key: f"sites[{i}].{key}"))(index)
            built = canonical(entry, where)
            if built["hostname"] in seen:
                raise Refusal("DUPLICATE_HOSTNAME", f"sites[{index}].hostname")
            seen.add(built["hostname"])
            sites.append(built)
    else:
        raise Refusal("UNSUPPORTED_OPTION", str(path.name))
    document = {"schemaVersion": "1.0.0", "revision": "first-run", "expectedActiveRevision": "none",
                "sites": [{"id": f"site-{i + 1}", **s} for i, s in enumerate(sites)]}
    codes = contracts.check("site", document, {"activeRevision": "none"})
    if codes:
        raise Refusal(str(codes[0]).split(":")[0], "sites")
    return document


def site_command(args):
    if args.out and Path(args.out).exists():
        print(json.dumps({"schemaVersion": "1.0.0", "result": "refused", "code": "EXISTING_OUTPUT",
                          "field": str(args.out)}, indent=2))
        return 1
    try:
        document = site(args)
    except Refusal as refused:
        print(json.dumps({"schemaVersion": "1.0.0", "result": "refused", "code": refused.code,
                          "field": refused.field}, indent=2))
        return 1
    text = json.dumps(document, indent=2) + "\n"
    if args.out:
        Path(args.out).write_text(text)
    print(text, end="")
    return 0


def first_run(args):
    if args.variant not in VARIANTS:
        print(f"variant not built: {args.variant}", file=sys.stderr)
        return 2
    gid = os.getgid() if args.gid is None else args.gid
    values = load_values(args.values) if args.values else {}
    missing = missing_values(args.variant, values)
    if missing:
        print("MISSING_VALUE: " + ", ".join(missing), file=sys.stderr)
        return 2   # refused before any activation or output
    document = json.loads(Path(args.site).read_text())
    bundles = [Path(b) for b in args.bundle]
    result = activate.activate(args.state, document, bundles, args.secrets, args.public_key,
                               compose=None, gid=gid, actor="openwaf-docker-first-run")
    print(json.dumps(result, indent=2))
    if result["result"] != "accepted":
        return 1
    path = render(args.variant, Path(args.out), Path(args.state).resolve(), args.public_ip, gid, values)
    print(f"rendered {path}")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    sub = parser.add_subparsers(dest="command", required=True)
    declared = sub.add_parser("site")
    declared.add_argument("--input", action="append", default=[], required=True)
    declared.add_argument("--out")
    declared.set_defaults(handler=site_command)
    run = sub.add_parser("first-run")
    run.add_argument("--variant", required=True, choices=sorted(VARIANTS), action=Once)
    run.add_argument("--values", action=Once)
    run.add_argument("--site", required=True)
    run.add_argument("--bundle", action="append", default=[])
    run.add_argument("--secrets", required=True)
    run.add_argument("--public-key", required=True)
    run.add_argument("--state", required=True)
    run.add_argument("--out", required=True)
    run.add_argument("--public-ip", required=True)
    run.add_argument("--gid", type=int)
    run.set_defaults(handler=first_run)
    args = parser.parse_args(argv)
    try:
        return args.handler(args)
    except Exception as error:   # every uncaught failure is "could not run" (exit 2), never a refusal (exit 1)
        print(f"could not run: {type(error).__name__}: {error}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
