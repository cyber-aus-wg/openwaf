#!/usr/bin/env python3
"""Scan every inventory target with Trivy, using only the cached vulnerability database (H-08).

    collect_scan.py INVENTORY.json OUT.json [--now UTC]

Writes the `scan` part of the gate input: one raw result per target, the Trivy
version and the database date. The database is never downloaded here; an
image the scanner cannot read is `failed`, which the gate treats as incomplete.
"""
import argparse
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

STAMP = "%Y-%m-%dT%H:%M:%SZ"
SKIP = ["--skip-db-update", "--skip-java-db-update", "--offline-scan"]


def run(command):
    return subprocess.run(command, check=True, capture_output=True, text=True, timeout=1800).stdout


def severity(value):
    return None if value in (None, "", "UNKNOWN") else value.lower()


def collect_target(target, execute, now):
    """One result for one target. Any scanner or parsing error makes the result `failed`, never clean."""
    base = {"name": target["name"], "ref": target["ref"], "assessedAt": now}
    try:
        version = json.loads(execute(["trivy", "--version", "--format", "json"]))
        database = {"updatedAt": version["VulnerabilityDB"]["UpdatedAt"][:19] + "Z", "version": version["Version"]}
        report = json.loads(execute(["trivy", "image", "--format", "json", "--quiet", "--scanners", "vuln",
                                     "--list-all-pkgs", *SKIP, target["ref"]]))
        results = report.get("Results") or []
        packages = sum(len(r.get("Packages") or []) for r in results)
        findings = [{"id": v["VulnerabilityID"], "component": v["PkgName"], "installed": v["InstalledVersion"],
                     "severity": severity(v.get("Severity")), "fixAvailable": bool(v.get("FixedVersion")),
                     "fixedVersion": v.get("FixedVersion") or "", "class": r.get("Class", "")}
                    for r in results for v in r.get("Vulnerabilities") or []]
        digests = [d.rsplit("@", 1)[-1] for d in (report.get("Metadata") or {}).get("RepoDigests") or []]
        if "@sha256:" in target["ref"] and target["ref"].rsplit("@", 1)[1] not in digests:
            return {**base, "status": "failed", "reason": "WRONG_DIGEST", "database": database,
                    "packages": 0, "supported": False, "findings": []}
        eosl = bool((report.get("Metadata") or {}).get("OS", {}).get("EOSL"))
        return {**base, "status": "ok", "database": database, "scanner": version["Version"], "packages": packages,
                "supported": packages > 0 and not eosl, "findings": findings}
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
        return {**base, "status": "failed", "reason": "SCANNER_ERROR", "packages": 0, "supported": False,
                "findings": []}


def collect(inventory, execute, now):
    results = [collect_target(target, execute, now) for target in inventory["targets"]]
    stamps = [r["database"]["updatedAt"] for r in results if "database" in r]
    database = {"updatedAt": min(stamps)} if stamps else {}
    return {"database": database, "results": results}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("inventory")
    parser.add_argument("out")
    parser.add_argument("--now", default=datetime.now(timezone.utc).strftime(STAMP))
    args = parser.parse_args(argv)
    try:
        inventory = json.loads(Path(args.inventory).read_text(encoding="utf-8"))
        scan = collect(inventory, run, args.now)
    except (OSError, ValueError, KeyError, TypeError) as error:
        print(f"ERROR {type(error).__name__}: {error}", file=sys.stderr)
        return 2
    Path(args.out).write_text(json.dumps(scan, indent=2) + "\n", encoding="utf-8")
    failed = [r["name"] for r in scan["results"] if r["status"] != "ok"]
    print(json.dumps({"targets": len(scan["results"]), "failed": failed, "database": scan["database"]}))
    return 0 if not failed else 1


if __name__ == "__main__":
    sys.exit(main())
