#!/usr/bin/env python3
"""The 005 jobs installed by 001 on the test VM (T007, T022, T028, T030).

    maintenance_proof.py install | jobs | release | stopped | restarted | scheduled
Runs after activation_proof.py install and a reboot. Feeds, keys, owner and vendor
reports are synthetic fixtures; no site value or real advisory source is used.
"""
import json
import subprocess
import sys
import time
from datetime import datetime, timedelta, timezone
from pathlib import Path

from proof import HERE, record, results, sh

RELEASE = Path("/opt/openwaf-release")
STATE = Path("/var/lib/openwaf/maintenance")
CONFIG = Path("/etc/openwaf")
STAMP = "%Y-%m-%dT%H:%M:%SZ"
INSTALL = f"python3 -I {RELEASE}/deploy/debian/install_host_jobs.py --source {RELEASE}"


def stamp(offset=timedelta()):
    return (datetime.now(timezone.utc) + offset).strftime(STAMP)


def job(name):
    path = STATE / f"{name}.job.json"
    return json.loads(path.read_text()) if path.exists() else {}


def coverage():
    return json.loads((STATE / "scan-coverage.json").read_text())


def show(unit, key):
    return sh(f"systemctl show -P {key} {unit}", check=False).stdout.strip()


def idle(*units, seconds=1800):
    for _ in range(seconds):
        if all(show(u, "ActiveState") != "activating" for u in units):
            return True
        time.sleep(1)
    return False


def start(unit):
    sh(f"systemctl start {unit}", check=False)
    idle(unit)
    return show(unit, "Result")


def journal(unit, since):
    return sh(f"journalctl -u {unit} --since '@{since}' --no-pager -o cat", check=False).stdout


def assessed_after(previous, seconds=900):
    for _ in range(seconds):
        if job("assessment").get("lastAttemptAt", "") > previous and \
                show("assessment.service", "ActiveState") != "activating":
            return True
        time.sleep(1)
    return False


def install():
    unit = Path("/etc/systemd/system/assessment.timer")
    refused = sh(INSTALL, check=False)
    record("T007", "without the pinned scanner nothing is installed", "1 False",
           f"{refused.returncode} {unit.exists()}")
    done = sh(f"{INSTALL} --trivy-archive {HERE}/trivy.tar.gz --enable", check=False)
    record("T007", "installed and enabled", "0", f"{done.returncode} {done.stderr[-300:]}".strip())
    record("T007", "scanner is the pinned release", "0.77.0",
           json.loads(sh("trivy --version --format json").stdout)["Version"])
    for name in ("advisories.timer", "assessment.path", "assessment.timer"):
        record("T007", f"{name} enabled and active", "enabled active",
               f"{show(name, 'UnitFileState')} {show(name, 'ActiveState')}")
    record("T007", "systemd accepts the installed units", "0", str(sh(
        "cd /etc/systemd/system && systemd-analyze verify --man=no advisories.* assessment.*",
        check=False).returncode))
    record("T007", "state is private to root", "700 root", sh(f"stat -c '%a %U' {STATE}").stdout.strip())


def fixtures():
    """Synthetic signed mirror, assets and vendor report."""
    mirror = STATE / "mirror"
    mirror.mkdir(exist_ok=True)
    (mirror / "advisories.json").write_text(json.dumps(
        {"source": "fixture-vendor", "publishedAt": stamp(), "expiresAt": stamp(timedelta(days=7)),
         "advisories": []}))
    sh(f"openssl genpkey -algorithm ed25519 -out {HERE}/feed.key")
    sh(f"openssl pkeyutl -sign -inkey {HERE}/feed.key -rawin -in {mirror}/advisories.json "
       f"-out {mirror}/advisories.json.sig")
    public = sh(f"openssl pkey -in {HERE}/feed.key -pubout").stdout
    CONFIG.mkdir(exist_ok=True)
    (CONFIG / "advisories.json").write_text(json.dumps(
        {"sources": [{"source": "fixture-vendor", "location": str(mirror), "publicKey": public}]}))
    image = sh("docker inspect --format '{{.Config.Image}}' $(docker ps -q | head -1)").stdout.strip()
    digests = json.loads(sh(f"docker image inspect --format '{{{{json .RepoDigests}}}}' {image}").stdout)
    (HERE / "firmware.json").write_text(json.dumps(
        {"assetId": "firmware-1", "assessedAt": stamp(), "supported": False, "findings": []}))
    (CONFIG / "assessment.json").write_text(json.dumps(
        {"owner": "fixture-owner", "requiredSources": ["fixture-vendor"], "assets": [
            {"assetId": "container-1", "classes": ["online-service"], "kind": "image", "target": digests[0]},
            {"assetId": "host-1", "classes": ["exposed-os"], "kind": "vendor", "target": f"{HERE}/host.json"},
            {"assetId": "firmware-1", "classes": ["firmware"], "kind": "vendor",
             "target": f"{HERE}/firmware.json"}]}))


def jobs():
    record("T007", "without site files the job fails and records no success", "exit-code None",
           f"{start('assessment.service')} {job('assessment').get('lastSuccessAt')}")
    fixtures()
    record("T022", "signed mirror refresh succeeds", "success", start("advisories.service"))
    feed = json.loads((STATE / "feeds/fixture-vendor.feed.json").read_text())
    record("T022", "source, publication, success time, hash and scanner version recorded", "True",
           str(all(feed.get(k) for k in ("source", "publishedAt", "lastSuccessAt", "feedSha256",
                                          "scannerVersion"))))
    time.sleep(5)
    idle("assessment.service")
    since = int(time.time())
    record("T028", "assessment runs under ProtectSystem=strict", "success", start("assessment.service"))
    record("T028", "the unit is the sandboxed one", "strict", show("assessment.service", "ProtectSystem"))
    report = coverage()
    by_asset = {r["assetId"]: r for r in report["reports"]}
    found = by_asset["container-1"]
    record("T028", "Trivy reads the image from the runtime: ok and supported", "ok True",
           f"{found['status']} {found['supported']} {found.get('reason', '')}".strip())
    covered = {a["assetId"]: a["covered"] for a in report["assets"]}
    record("T030", "container current, host missing, firmware unsupported", "True False False",
           f"{covered['container-1']} {covered['host-1']} {covered['firmware-1']}")
    record("T030", "the report is incomplete and names both gaps", "False True True",
           f"{report['complete']} {any(g.startswith('host-1') for g in report['gaps'])} "
           f"{any(g.startswith('firmware-1') for g in report['gaps'])}")
    results.append({"case": "T028", "check": "observed", "expected": "", "passed": True, "observed":
                    f"gaps={report['gaps']} findings={len(report['findings'])} scanner={found.get('scannerVersion')}"
                    f" data={found.get('dataUpdatedAt')} job={job('assessment')}"})
    record("T028", "no sandbox denial logged", "True",
           str("Read-only file system" not in journal("assessment.service", since)))

    before = job("assessment")["lastAttemptAt"]
    time.sleep(2)
    (CONFIG / "assessment.json").write_text((CONFIG / "assessment.json").read_text())
    record("T028", "an inventory change starts an assessment", "True", str(assessed_after(before)))

    # Nothing else may start a job now: a start that joins a queued run tests nothing.
    sh("systemctl stop assessment.path assessment.timer advisories.timer")
    idle("assessment.service", "advisories.service")
    sh(f"setsid flock {STATE}/assessment.job.json.lock sleep 20 >/dev/null 2>&1 < /dev/null &")
    time.sleep(2)
    locked = STATE / "assessment.job.json.locked"
    had = len(locked.read_text().split()) if locked.exists() else 0
    success = job("assessment")["lastSuccessAt"]
    start("assessment.service")
    record("T007", "a run that finds the lock held is recorded and does nothing", "1 True",
           f"{len(locked.read_text().split()) - had} {job('assessment')['lastSuccessAt'] == success}")
    time.sleep(20)

    signature = STATE / "mirror/advisories.json.sig"
    kept, good = signature.read_bytes(), job("advisories")["lastSuccessAt"]
    signature.write_bytes(b"0" * 64)
    time.sleep(2)
    since = int(time.time())
    start("advisories.service")
    state = job("advisories")
    attempts = journal("advisories.service", since).count('"lastError": "BAD_SIGNATURE"')
    record("T007", "a failing run is retried twice and keeps the last success", "3 failed True",
           f"{attempts} {state['result']} {state['lastSuccessAt'] == good}")
    signature.write_bytes(kept)
    record("T022", "a verified refresh restores the source", "success", start("advisories.service"))
    sh("systemctl start assessment.path assessment.timer advisories.timer")
    time.sleep(5)
    idle("assessment.service", "advisories.service")


def release():
    """Run just before an accepted activation; then the check below."""
    time.sleep(5)
    idle("assessment.service")
    (HERE / "before-release").write_text(job("assessment")["lastAttemptAt"])


def released():
    before = (HERE / "before-release").read_text()
    found = json.loads((STATE / "release.json").read_text())["revision"] if (STATE / "release.json").exists() else None
    record("T028", "an admission writes release.json", "site-r2", str(found))
    record("T028", "a release starts an assessment", "True", str(assessed_after(before)))


def stopped():
    """Stop every trigger, then let 25 hours pass on the VM clock."""
    idle("assessment.service")
    sh("systemctl stop systemd-timesyncd", check=False)
    sh("systemctl stop assessment.timer assessment.path advisories.timer")
    before = job("assessment")["lastAttemptAt"]
    (HERE / "coverage-before.json").write_text((STATE / "scan-coverage.json").read_text())
    (HERE / "before-stop").write_text(json.dumps(job("assessment")))
    sh(f"date -u -s '{(datetime.now(timezone.utc) + timedelta(hours=25)).strftime('%Y-%m-%d %H:%M:%S')}'")
    time.sleep(90)
    record("T030", "with the timer stopped no assessment happens", "True",
           str(job("assessment")["lastAttemptAt"] == before))
    print("COVERAGE " + json.dumps({"now": stamp(), "report": coverage(),
                                    "config": json.loads((CONFIG / "assessment.json").read_text())}))


def restarted():
    before = json.loads((HERE / "before-stop").read_text())
    sh("systemctl start assessment.timer")
    record("T028", "a restarted timer runs the missed assessment", "True",
           str(assessed_after(before["lastAttemptAt"])))
    after = job("assessment")
    record("T007", "the missed run is counted", "1", str(after["skippedRuns"] - before["skippedRuns"]))
    report = coverage()
    results.append({"case": "T030", "check": "observed after the gap", "expected": "", "passed": True,
                    "observed": f"gaps={report['gaps']} job={after}"})
    record("T030", "stale scanner data and feed are gaps, never clean", "False True",
           f"{report['clean']} {any('STALE' in g for g in report['gaps'])}")


def scheduled():
    """Both timers fire by their own calendar, with nothing else able to start the jobs."""
    idle("assessment.service", "advisories.service")
    sh("systemctl stop assessment.path advisories.timer assessment.timer")
    for name, hours in (("advisories", 6), ("assessment", 12)):
        sh(f"systemctl start {name}.timer")
        time.sleep(310)  # a run owed at start waits out the randomised delay: let it happen first
        idle(f"{name}.service")
        before = job(name)["lastAttemptAt"]
        now = datetime.now(timezone.utc)
        boundary = now.replace(hour=0, minute=0, second=0, microsecond=0) + timedelta(
            hours=(now.hour // hours + 1) * hours)
        sh(f"date -u -s '{(boundary - timedelta(seconds=20)).strftime('%Y-%m-%d %H:%M:%S')}'")
        time.sleep(5)
        record("T022" if name == "advisories" else "T028", f"{name}: nothing before its time", "True",
               str(job(name)["lastAttemptAt"] == before))
        for _ in range(420):  # the calendar time plus up to 5 minutes of randomised delay
            if job(name)["lastAttemptAt"] >= boundary.strftime(STAMP):
                break
            time.sleep(1)
        record("T022" if name == "advisories" else "T028", f"{name}: the {hours}-hour timer runs it", "True",
               str(job(name)["lastAttemptAt"] >= boundary.strftime(STAMP)))
        idle(f"{name}.service")
        sh(f"systemctl stop {name}.timer")


if __name__ == "__main__":
    {"install": install, "jobs": jobs, "release": release, "released": released, "stopped": stopped,
     "restarted": restarted, "scheduled": scheduled}[sys.argv[1]]()
    print("RESULTS " + json.dumps(results))
