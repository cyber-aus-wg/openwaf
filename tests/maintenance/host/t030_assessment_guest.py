"""T028 and T030 (VUL-11) on a test VM: the ops/systemd assessment units with real Trivy.

Runs as root inside a disposable VM set up by run-t030.sh. Advisories and the vendor report are
synthetic and signed with a throwaway key; the Trivy findings are real.
    python3 -I t030_assessment_guest.py OUTDIR IMAGE@sha256:...
"""
import json
import shutil
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

OUT, IMAGE = Path(sys.argv[1]), sys.argv[2]
STATE = Path("/var/lib/openwaf/maintenance")
ETC = Path("/etc/openwaf")
STAMP = "%Y-%m-%dT%H:%M:%SZ"
RESULTS = {"checks": {}}


def run(*command, **kwargs):
    return subprocess.run(command, capture_output=True, text=True, **kwargs)


def check(name, ok, detail=None):
    RESULTS["checks"][name] = {"passed": bool(ok), "detail": detail}
    print(("PASS " if ok else "FAIL ") + name, "" if detail is None else detail, flush=True)


def stamp(delta=timedelta()):
    return (datetime.now(timezone.utc) + delta).strftime(STAMP)


def load(path):
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return None


def wait_for(condition, seconds=1800):
    end = time.monotonic() + seconds
    while time.monotonic() < end:
        value = condition()
        if value:
            return value
        time.sleep(2)
    return None


def idle():
    return run("systemctl", "is-active", "assessment.service").stdout.strip() not in ("activating", "active")


def report_after(moment):
    def ready():
        report = load(STATE / "scan-coverage.json")
        return report if report and report["assessedAt"] > moment and idle() else None
    return wait_for(ready)


def assessment_config(kernel_running):
    return {"owner": "synthetic-owner", "requiredSources": ["synthetic-advisories"], "assets": [
        {"assetId": "gateway-image", "classes": ["online-service"], "kind": "image", "target": IMAGE},
        {"assetId": "vm-filesystem", "classes": ["internal-server-os", "online-service"], "kind": "rootfs",
         "target": "/usr", "osPackages": False,
         "components": [{"component": "linux-kernel", "running": kernel_running, "installed": kernel_running},
                        {"component": "unmanaged-agent", "running": "1.0", "installed": "1.0"}]},
        {"assetId": "vm-packages", "classes": ["internal-server-os"], "kind": "rootfs", "target": "/"},
        {"assetId": "vm-sbom", "classes": ["other-application"], "kind": "sbom",
         "target": "/etc/openwaf/sbom.cdx.json"},
        {"assetId": "customer-host", "classes": ["exposed-server-os"], "kind": "vendor",
         "target": "/etc/openwaf/absent-host-report.json"},
        {"assetId": "switch-firmware", "classes": ["exposed-device-os"], "kind": "vendor",
         "target": "/etc/openwaf/firmware-report.json"}]}


def setup(kernel):
    ETC.mkdir(exist_ok=True)
    mirror = ETC / "mirror"
    mirror.mkdir(exist_ok=True)
    key = ETC / "synthetic-signing.key"
    run("openssl", "genpkey", "-algorithm", "ed25519", "-out", str(key), check=True)
    public = run("openssl", "pkey", "-in", str(key), "-pubout", check=True).stdout
    released = stamp(timedelta(hours=-72))
    advisories = [{"id": "SYNTH-0001", "component": "linux-kernel", "affected": [kernel], "severity": "critical",
                   "exploit": False, "releasedAt": released, "fixAvailable": True},
                  {"id": "SYNTH-0002", "component": "unmanaged-agent", "affected": ["1.0"], "severity": "high",
                   "exploit": False, "releasedAt": released, "fixAvailable": True}]
    (mirror / "advisories.json").write_text(json.dumps(
        {"source": "synthetic-advisories", "publishedAt": stamp(timedelta(hours=-1)),
         "expiresAt": stamp(timedelta(days=7)), "advisories": advisories}))
    run("openssl", "pkeyutl", "-sign", "-inkey", str(key), "-rawin", "-in", str(mirror / "advisories.json"),
        "-out", str(mirror / "advisories.json.sig"), check=True)
    key.unlink()
    (ETC / "advisories.json").write_text(json.dumps({"sources": [
        {"source": "synthetic-advisories", "location": str(mirror), "publicKey": public}]}))
    (ETC / "firmware-report.json").write_text(json.dumps(
        {"assetId": "switch-firmware", "assessedAt": stamp(timedelta(minutes=-5)), "supported": False,
         "findings": []}))
    made = run("trivy", "rootfs", "--quiet", "--format", "cyclonedx", "--skip-db-update", "--skip-java-db-update",
               "--offline-scan",
               "--cache-dir", str(STATE / "trivy"), "--output", str(ETC / "sbom.cdx.json"), "/")
    check("an SBOM is generated for the SBOM asset", made.returncode == 0, made.stderr[-300:])
    (ETC / "assessment.json").write_text(json.dumps(assessment_config(kernel)))
    run("systemctl", "daemon-reload", check=True)


def by_asset(report):
    return {a["assetId"]: a["covered"] for a in report["assets"]}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    kernel = run("uname", "-r").stdout.strip()
    setup(kernel)
    refreshed = run("systemctl", "start", "advisories.service")
    check("the signed synthetic feed is refreshed by advisories.service", refreshed.returncode == 0,
          run("journalctl", "-u", "advisories.service", "--no-pager", "-o", "cat").stdout[-500:])

    started = stamp(timedelta(seconds=-1))
    run("systemctl", "enable", "--now", "assessment.timer", check=True)
    first = report_after(started)
    check("the 12-hour timer starts the assessment without a manual start", first is not None)
    if first is None:
        return finish()
    shutil.copy(STATE / "scan-coverage.json", OUT / "scan-coverage.json")
    covered = by_asset(first)
    reports = {r["assetId"]: r for r in first["reports"]}
    RESULTS["reports"] = {k: {x: v.get(x) for x in ("status", "supported", "source", "scannerVersion",
                                                      "dataUpdatedAt", "reason")} for k, v in reports.items()}
    for asset in ("gateway-image", "vm-filesystem", "vm-packages", "vm-sbom"):
        check(f"{asset} has a current Trivy report and is covered", covered.get(asset) is True,
              RESULTS["reports"].get(asset))
    check("the missing host report leaves the host uncovered",
          covered["customer-host"] is False and "customer-host:NO_REPORT" in first["gaps"])
    check("the unsupported firmware report leaves the firmware uncovered",
          covered["switch-firmware"] is False and "switch-firmware:UNSUPPORTED" in first["gaps"])
    check("the run is neither complete nor clean", first["complete"] is False and first["clean"] is False,
          first["gaps"])
    findings = {f["id"]: f for f in first["findings"]}
    kernel_finding = findings.get("SYNTH-0001/vm-filesystem", {})
    agent = findings.get("SYNTH-0002/vm-filesystem", {})
    check("the running OS build and the unmanaged software match vendor advisories",
          kernel_finding.get("state") == "open" and agent.get("state") == "open")
    release = datetime.strptime(kernel_finding["releasedAt"], STAMP)
    check("overlapping classes give one finding due at the earliest deadline (48 hours)",
          sum(f.startswith("SYNTH-0001/") for f in findings) == 1
          and kernel_finding["dueAt"] == (release + timedelta(hours=48)).strftime(STAMP), kernel_finding.get("dueAt"))
    check("the missed update list names the overdue finding", "SYNTH-0001/vm-filesystem" in first["missedUpdates"])
    check("each asset has a next due time 12 hours after the assessment",
          {a["nextDueAt"] for a in first["assets"]} ==
          {(datetime.strptime(first["assessedAt"], STAMP) + timedelta(hours=12)).strftime(STAMP)})
    timer = run("systemctl", "show", "assessment.timer", "-p", "Persistent", "-p", "TimersCalendar").stdout
    check("the timer is persistent on a 12-hour calendar", "Persistent=yes" in timer and "00/12:00:00" in timer,
          timer.strip())

    # A release change and then a remediation, each picked up by the path unit, not the timer.
    run("systemctl", "enable", "--now", "assessment.path", check=True)
    time.sleep(2)
    (STATE / "release.json").write_text(json.dumps({"release": "release-b"}))
    second = report_after(first["assessedAt"])
    check("a release change starts an event assessment", second is not None,
          second and second["assessedAt"])
    time.sleep(2)
    (ETC / "assessment.json").write_text(json.dumps(assessment_config(kernel + "+fixed")))
    third = report_after((second or first)["assessedAt"])
    state = third and {f["id"]: f["state"] for f in third["findings"]}
    check("after remediation the event assessment closes only the fixed finding",
          third is not None and state["SYNTH-0001/vm-filesystem"] == "closed"
          and state["SYNTH-0002/vm-filesystem"] == "open", third and third["assessedAt"])

    run("systemctl", "disable", "--now", "assessment.timer", "assessment.path", check=True)
    shutil.copy(STATE / "scan-coverage.json", OUT / "scan-coverage-final.json")
    shutil.copy(ETC / "assessment.json", OUT / "assessment.json")
    check("the timer is stopped", run("systemctl", "is-active", "assessment.timer").stdout.strip() == "inactive")
    return finish()


def finish():
    (OUT / "unit-journal.txt").write_text(run("journalctl", "-u", "assessment.service", "--no-pager").stdout)
    RESULTS["versions"] = {"trivy": run("trivy", "--version").stdout, "kernel": run("uname", "-r").stdout.strip(),
                           "debian": Path("/etc/debian_version").read_text().strip()}
    RESULTS["ok"] = all(c["passed"] for c in RESULTS["checks"].values())
    (OUT / "results.json").write_text(json.dumps(RESULTS, indent=2) + "\n")
    print("RESULT", "pass" if RESULTS["ok"] else "fail", flush=True)
    return 0 if RESULTS["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
