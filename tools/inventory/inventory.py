#!/usr/bin/env python3
"""Reconcile observed components with the expected register, and judge host evidence.

    inventory.py register.json observation.json [--previous inventory.json] [--now UTC]

Prints the reconciled inventory and findings. Exit 0 when there are no findings,
1 when there are, 2 when the check could not run. A collector that failed never
removes records: they are kept and marked stale (FR-001-01).
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path

STAMP = "%Y-%m-%dT%H:%M:%SZ"
SOURCES = {"package": "dpkg", "kernel": "kernel", "image": "images"}
FINDINGS = ("unknownAsset", "failedSources", "missing", "unexpected", "changed",
            "stale", "unsupported", "supportUnknown")
HOST_OBSERVATIONS = ("boot", "kernel", "runtime", "firewallIpv4", "firewallIpv6", "executionPolicy")


class NotReconciled(Exception):
    pass


def moment(text):
    return datetime.strptime(text, STAMP)


def reconcile(register, observed, now, previous=None):
    findings = {name: [] for name in FINDINGS}
    result = {"schemaVersion": "1.0.0", "deployment": register["deployment"], "site": register["site"],
              "release": register["release"], "observedAt": now, "components": []}
    if (observed["site"], observed["assetId"]) != (register["site"], register["assetId"]):
        findings["unknownAsset"].append(observed["assetId"])
        return {"inventory": result, "findings": findings}

    prior = {(c["kind"], c["id"]): c for c in (previous or {}).get("components", [])}
    seen, collected = {}, {}
    for kind, source in SOURCES.items():
        state = observed["sources"].get(source, {"status": "failed"})
        if state["status"] != "ok":
            findings["failedSources"].append(source)
            continue
        collected[kind] = state["observedAt"]
        for item in state["items"]:
            seen[(kind, item["component"])] = item

    for expected in register["components"]:
        key = (expected["kind"], expected["component"])
        summary = {"component": key[1], "kind": key[0]}
        if key[0] not in collected:
            if key in prior:
                result["components"].append({**prior[key], "stale": True})
                findings["stale"].append(summary)
            continue
        item = seen.pop(key, None)
        if item is None:
            if not expected["optional"]:
                findings["missing"].append(summary)
            continue
        if (item["version"], item.get("digest")) != (expected["version"], expected.get("digest")):
            findings["changed"].append({**summary, "expected": expected["version"], "observed": item["version"]})
        record = {"id": key[1], "assetId": register["assetId"], "kind": key[0],
                  "name": expected.get("name", key[1]), "version": item["version"],
                  "source": SOURCES[key[0]], "owner": expected["owner"], "exposure": expected["exposure"],
                  "supportEnds": expected["supportEnds"], "lastObserved": collected[key[0]],
                  "stale": False, "managed": expected["managed"], "optional": expected["optional"]}
        if "digest" in item:
            record["digest"] = item["digest"]
        if expected["managed"]:
            record["purpose"], record["management"] = expected["purpose"], expected["management"]
        result["components"].append(record)

    findings["unexpected"] = [{"component": name, "kind": kind} for kind, name in seen]

    for record in result["components"]:
        ends, summary = record["supportEnds"], {"component": record["id"], "kind": record["kind"]}
        if ends is None:
            record["support"] = "unknown"
            findings["supportUnknown"].append(summary)
        elif ends < now[:10]:
            record["support"] = "unsupported"
            findings["unsupported"].append(summary)
        else:
            record["support"] = "supported"
    return {"inventory": result, "findings": findings}


def project(reconciliation):
    """The sanitised managed components, only when nothing is left unexplained."""
    open_findings = [name for name, items in reconciliation["findings"].items() if items]
    if open_findings:
        raise NotReconciled(", ".join(open_findings))
    inventory = reconciliation["inventory"]
    fields = ("id", "name", "version", "purpose", "management")
    return {"release": inventory["release"],
            "components": [{f: c[f] for f in fields} for c in inventory["components"] if c["managed"]]}


def register_from_sbom(sbom, owner, exposure, support_ends):
    """Expected package entries from a Syft JSON document for one release."""
    entries = []
    for artifact in sbom["artifacts"]:
        if artifact["type"] != "deb":
            continue
        if not artifact.get("version"):
            raise ValueError(f"deb artifact {artifact.get('name')!r} has no version")
        entries.append({"component": artifact["name"], "kind": "package", "version": artifact["version"],
                        "owner": owner, "exposure": exposure, "supportEnds": support_ends,
                        "managed": False, "optional": False})
    return entries


def register_from_sbom_file(path, deployment, site, asset, release, owner, exposure, support_ends):
    """A full expected register for one release, from a Syft SBOM file."""
    return {"deployment": deployment, "site": site, "assetId": asset, "release": release,
            "components": register_from_sbom(json.load(open(path, encoding="utf-8")),
                                             owner, exposure, support_ends)}


def syft_scan(target):
    """Scan a Syft target (e.g. image:openwaf/rsyslog:local) and return its JSON."""
    import subprocess
    done = subprocess.run(["syft", "packages", target, "-o", "json"], capture_output=True, text=True,
                          timeout=600, check=True)
    return json.loads(done.stdout)


def evaluate_host_report(report, expected):
    """Judge a customer-host report. An image report says nothing about the host.

    `expected` carries deployment, assetId, release, now, maxAgeSeconds and the
    retired deployments. The age limit is a site decision and has no default.
    """
    if report is None:
        return {"host": "open", "reasons": ["NO_HOST_REPORT"]}
    limit, now = timedelta(seconds=expected["maxAgeSeconds"]), moment(expected["now"])
    if report.get("schemaVersion") != "1.0.0":
        return {"host": "rejected", "reasons": ["UNSUPPORTED_VERSION"]}
    reasons = set()
    if report.get("profile") != "customer-host":
        reasons.add("PROFILE_MISMATCH")
    for field, code in (("deployment", "DEPLOYMENT_MISMATCH"), ("assetId", "ASSET_MISMATCH"),
                        ("release", "RELEASE_MISMATCH")):
        if report.get(field) != expected[field]:
            reasons.add(code)
    if expected["deployment"] in expected["retired"]:
        reasons.add("RETIRED")
    observations = report.get("observations", {})
    if any(not observations.get(name, {}).get("value") for name in HOST_OBSERVATIONS):
        reasons.add("MISSING_OBSERVATION")
    stamps = [report.get("observedAt")] + [o.get("observedAt") for o in observations.values()]
    try:
        if any(not timedelta(0) <= now - moment(stamp) <= limit for stamp in stamps):
            reasons.add("STALE")
    except (TypeError, ValueError):
        reasons.add("MISSING_OBSERVATION")
    return {"host": "rejected" if reasons else "accepted", "reasons": sorted(reasons)}


def _register_from_sbom_main(argv):
    parser = argparse.ArgumentParser(description="Build an expected register from a Syft SBOM file.")
    parser.add_argument("sbom")
    for name in ("deployment", "site", "asset", "release", "owner", "exposure", "support-ends", "output"):
        parser.add_argument(f"--{name}", required=name != "output")
    args = parser.parse_args(argv)
    try:
        register = register_from_sbom_file(args.sbom, args.deployment, args.site, args.asset,
                                           args.release, args.owner, args.exposure, args.support_ends)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    if args.output:
        Path(args.output).write_text(json.dumps(register, indent=2) + "\n")
    else:
        print(json.dumps(register, indent=2))
    return 0


def _syft_main(argv):
    parser = argparse.ArgumentParser(description="Scan a Syft target and print its SBOM as JSON.")
    parser.add_argument("target")
    parser.add_argument("--output")
    args = parser.parse_args(argv)
    try:
        sbom = syft_scan(args.target)
    except (OSError, ValueError, subprocess.SubprocessError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    if args.output:
        Path(args.output).write_text(json.dumps(sbom, indent=2) + "\n")
    else:
        print(json.dumps(sbom, indent=2))
    return 0


def main(argv=None):
    argv = list(sys.argv[1:] if argv is None else argv)
    if argv[:1] == ["register-from-sbom"]:
        return _register_from_sbom_main(argv[1:])
    if argv[:1] == ["syft"]:
        return _syft_main(argv[1:])
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("register")
    parser.add_argument("observation")
    parser.add_argument("--previous")
    parser.add_argument("--now", default=datetime.now(timezone.utc).strftime(STAMP))
    args = parser.parse_args(argv)
    try:
        load = lambda path: json.load(open(path, encoding="utf-8"))
        previous = load(args.previous) if args.previous else None
        if previous:
            previous = previous.get("inventory", previous)
        moment(args.now)
        result = reconcile(load(args.register), load(args.observation), args.now, previous)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    print(json.dumps(result, indent=2))
    return 1 if any(result["findings"].values()) else 0


if __name__ == "__main__":
    sys.exit(main())
