#!/usr/bin/env python3
"""T008 on the test VM: the installer, then the first proof and the host adapter.

    installer_proof.py install | prove | after-boot
The installer (deploy/debian/install_appliance.py) is run as the operator would run it,
with synthetic inputs and only the gateway started (the other release images are not
built yet). Client and origin are network namespaces on this VM, as in proof.py.
"""
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

import proof  # VM network, origin, writes and receipts
from proof import HERE, MATERIAL, record, results, sh, write

SOURCE = Path("/opt/openwaf-src")
INSTALLED = Path("/opt/openwaf")
NETWORK = HERE / "network-installer.json"
ENVIRONMENT = HERE / "synthetic.env"
RESULTS_DIR = Path("/srv/openwaf/activation/results")
PRODUCER = Path("/srv/openwaf/producer-logs/management.log")
FIXTURE = SOURCE / "tests/fixtures/activation-result/v1/valid/applied.json"


def origin_setup():
    """The origin of proof.py's install step, with the synthetic certificate."""
    peers = (HERE / "peers.sh").read_text().split("for port in")[0]
    (HERE / "peers.sh").write_text(peers + f"""ip netns exec origin env ORIGIN_NAME=origin-a setsid sh -c \\
    'exec python3 -I -u {HERE}/origin.py >>{proof.RECEIPTS} 2>&1' &
""")
    origin = HERE / "origin.py"
    origin.write_text(origin.read_text().replace('"/tls/origin.crt", "/tls/origin.key"',
                                                 f'"{MATERIAL}/origin-a.crt", "{MATERIAL}/origin-a.key"'))


def setup():
    """Host network, SSH and origin configuration. The host is rebooted before install applies it."""
    proof.guest.setup()
    origin_setup()


def install():
    # The peers service creates the service and management addresses at boot; start it if not running.
    sh("systemctl start openwaf-test-peers.service")
    NETWORK.write_text(json.dumps({**proof.guest.CONFIG, "approvedRevision": "site-r1"}))
    command = ["python3", "-I", str(SOURCE / "deploy/debian/install_appliance.py"),
               "--source", str(SOURCE), "--network", str(NETWORK), "--environment", str(ENVIRONMENT),
               "--gateway-site", str(MATERIAL / "site.json"), "--gateway-bundle", str(MATERIAL / "bundle"),
               "--gateway-secrets", str(MATERIAL / "secrets"), "--policy-key", str(MATERIAL / "sign.pub"),
               "--expected", "none", "--service", "gateway", "--allow-test-rules", "--apply"]
    done = subprocess.run(command, capture_output=True, text=True, check=False)
    print(done.stdout, done.stderr, file=sys.stderr)
    record("T008", "installer completes every step in order", "0",
           "0" if done.returncode == 0 else f"{done.returncode}: {(done.stdout + done.stderr)[-900:]}")
    if done.returncode:
        return
    enabled = sh("systemctl is-enabled openwaf-isolate.service openwaf-admit.service "
                 "openwaf-assess.timer openwaf-activation-adapter.path", check=False).stdout.split()
    record("T008", "isolation, admission, assessment and adapter units are enabled", "enabled enabled enabled enabled",
           " ".join(enabled) if len(enabled) == 4 and set(enabled) == {"enabled"} else " ".join(enabled))
    record("T008", "the activation state is admitted", "admitted", inspect())
    record("T008", "installed release matches the source", "True", str(same_release()))


def inspect():
    done = sh(f"python3 -I {INSTALLED}/deploy/appliance/activation/activate.py --state /var/lib/openwaf inspect",
              check=False)
    try:
        return json.loads(done.stdout)["state"]
    except (ValueError, KeyError):
        return (done.stdout + done.stderr)[-200:]


def same_release():
    names = ("compose.yaml", "deploy/appliance/activation/activate.py", "deploy/debian/install_appliance.py")
    return all((INSTALLED / n).read_bytes() == (SOURCE / n).read_bytes() for n in names)


def adapter_event(operation):
    """A synthetic result, written where the request service writes one, becomes a management event."""
    record_data = json.loads(FIXTURE.read_text())
    record_data["operationId"] = operation
    RESULTS_DIR.mkdir(parents=True, exist_ok=True)
    (RESULTS_DIR / f"{operation}.json").write_text(json.dumps(record_data))
    for _ in range(30):
        if PRODUCER.exists() and f"act-{operation}" in PRODUCER.read_text():
            return "event"
        time.sleep(1)
    return "missing"


def writes(stage):
    record("WAF-01", f"{stage}: authorised write reaches the origin once", "200 receipts=1", write("first"))
    record("WAF-01", f"{stage}: marked write is denied and never arrives", "403 receipts=0",
           write("denied", "-H 'X-OpenWAF-Marker: synthetic-deny'"))
    record("WAF-01", f"{stage}: control write reaches the origin once", "200 receipts=1", write("control"))


def prove():
    writes("installed")
    record("NET-01", "client cannot reach the origin around the gateway", "dropped",
           proof.fetch("client", "https://203.0.113.30:8443/goat"))
    operation = "install-proof-op1"
    record("T008", "host adapter converts an activation result into a management event", "event",
           adapter_event(operation))


def after_boot():
    for _ in range(60):
        if inspect() == "admitted":
            break
        time.sleep(3)
    record("T008", "after restart the activation state is admitted", "admitted", inspect())
    writes("after restart")
    record("T008", "the adapter unit still watches results after restart", "active",
           sh("systemctl is-active openwaf-activation-adapter.path", check=False).stdout.strip())


if __name__ == "__main__":
    {"setup": setup, "install": install, "prove": prove, "after-boot": after_boot}[sys.argv[1]]()
    print("RESULTS " + json.dumps(results))
