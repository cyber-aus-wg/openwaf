#!/usr/bin/env python3
"""Turn Trivy output or a vendor report into one coverage report per asset (VUL-11).

An image, filesystem ("rootfs") or SBOM asset is scanned by Trivy without
updating its database. A "vendor" asset is read from a report file. A scan that
cannot be trusted is `failed`; one that saw only part of the asset is not
`supported`. Neither is ever an empty, clean result.
"""
import json
import subprocess
from datetime import datetime, timezone
from pathlib import Path

import assessment

KINDS = ("image", "rootfs", "sbom")


def run(command):
    return subprocess.run(command, check=True, capture_output=True, text=True, timeout=1200).stdout


def published(value):
    """The scanner's publication date in UTC, or None when it cannot be trusted."""
    try:
        parsed = datetime.fromisoformat(value)
    except (ValueError, TypeError):
        return None
    return assessment.stamp(parsed.astimezone(timezone.utc)) if parsed.tzinfo else None


def failed(asset, now, reason):
    return {"assetId": asset["assetId"], "assessedAt": now, "status": "failed", "supported": False,
            "reason": reason, "findings": []}


def scan(asset, execute, now, feed_digest):
    kind, target = asset["kind"], asset["target"]
    if kind not in KINDS:
        return failed(asset, now, "UNKNOWN_KIND")
    if kind == "image" and "@sha256:" not in target:
        return failed(asset, now, "UNPINNED_TARGET")
    try:
        version = json.loads(execute(["trivy", "--version", "--format", "json"]))
        output = json.loads(execute(["trivy", kind, "--format", "json", "--quiet", "--scanners", "vuln",
                                     "--list-all-pkgs", "--skip-db-update", "--skip-java-db-update",
                                     "--offline-scan", target]))
        metadata, results = output.get("Metadata", {}), output.get("Results") or []
        digests = [d.rsplit("@", 1)[-1] for d in metadata.get("RepoDigests") or []]
        if kind == "image" and target.rsplit("@", 1)[1] not in digests:
            return failed(asset, now, "WRONG_DIGEST")
        classes = {r.get("Class") for r in results if r.get("Packages")}
        findings = [{"id": v["VulnerabilityID"], "component": v["PkgName"], "installed": v["InstalledVersion"],
                     "severity": None if v["Severity"] == "UNKNOWN" else v["Severity"].lower(),
                     "fixAvailable": bool(v.get("FixedVersion")), "class": r["Class"],
                     "publishedAt": published(v.get("PublishedDate"))}
                    for r in results for v in r.get("Vulnerabilities") or []]
        updated = version["VulnerabilityDB"]["UpdatedAt"][:19] + "Z"
        scanner = version["Version"]
    except (OSError, ValueError, KeyError, TypeError, AttributeError, subprocess.SubprocessError):
        return failed(asset, now, "SCANNER_ERROR")
    supported = bool(classes) and not metadata.get("OS", {}).get("EOSL")
    if asset.get("osPackages", True):
        supported = supported and "os-pkgs" in classes
    return {"assetId": asset["assetId"], "assessedAt": now, "status": "ok", "supported": supported,
            "source": "trivy", "scannerVersion": scanner, "dataUpdatedAt": updated, "feedSha256": feed_digest,
            "classes": sorted(c for c in classes if c), "findings": findings}


def vendor(asset, now):
    """None when there is no report: the asset stays uncovered."""
    path = Path(asset["target"])
    if not path.exists():
        return None
    try:
        report = json.loads(path.read_text())
        if report["assetId"] != asset["assetId"] or assessment.moment(report["assessedAt"]) > assessment.moment(now):
            return failed(asset, now, "REPORT_NOT_FOR_THIS_RUN")
        findings = [{**{k: f[k] for k in ("id", "component", "installed", "severity", "exploit", "releasedAt",
                                          "fixAvailable")}, "class": "vendor"} for f in report["findings"]]
        return {"assetId": asset["assetId"], "assessedAt": report["assessedAt"], "status": "ok",
                "supported": report["supported"] is True, "source": "vendor", "classes": ["vendor"],
                "findings": findings}
    except (OSError, ValueError, KeyError, TypeError):
        return failed(asset, now, "BAD_VENDOR_REPORT")
