#!/usr/bin/env python3
"""On-host checks for 001 US2. Runs as root inside the disposable test VM only.

    guest.py setup | paths | after-boot-unready | cut-egress | after-boot-ready
"""
import json
import os
import subprocess
import sys
import time
from pathlib import Path

HERE = Path("/opt/openwaf-test")
APP = "/opt/openwaf/deploy/appliance/activation/activate.py"
READY = Path("/var/lib/openwaf-test/ready")
CONFIG = {
    "publicInterface": "wan0", "managementInterface": "mgmt0", "bridgePrefix": "owaf",
    "families": {"ipv4": {
        "serviceAddress": "192.0.2.10", "managementAddress": "198.51.100.10",
        "adminSources": ["198.51.100.20/32"],
        "jumpHosts": [{"interface": "enp0s2", "source": "10.0.2.2/32", "address": "10.0.2.15"}],
        "origins": [{"address": "203.0.113.30", "port": 8443}],
        "egress": [{"purpose": "resolver", "address": "10.0.2.3", "port": 53, "protocol": p, "scope": "host"}
                   for p in ("udp", "tcp")]}, "ipv6": None},
    "redirectPort80": False, "approvedRevision": "revision-a"}
results = []


def sh(command, check=True):
    done = subprocess.run(command, shell=True, capture_output=True, text=True, timeout=600)
    if check and done.returncode:
        raise RuntimeError(f"{command}\n{done.stdout}{done.stderr}")
    return done


def fetch(namespace, url, source=None):
    """ok:<body>, dropped (timed out) or error:<curl code>."""
    bind = f"--interface {source}" if source else ""
    done = sh(f"ip netns exec {namespace} curl -g -s -m 6 {bind} '{url}'", check=False)
    return f"ok:{done.stdout[:60]}" if done.returncode == 0 else (
        "dropped" if done.returncode == 28 else f"error:{done.returncode}")


def record(case, name, expected, observed):
    results.append({"case": case, "check": name, "expected": expected, "observed": observed,
                    "passed": observed.startswith(expected)})


def activate(*args):
    done = sh(f"set -a; . /etc/openwaf/activation.env; python3 -I {APP} {' '.join(args)}", check=False)
    text = done.stdout or done.stderr
    return done.returncode, text


SERVICE, MANAGEMENT = "http://192.0.2.10:443", "http://198.51.100.10:443"


def setup():
    Path("/opt/openwaf-test/origin").mkdir(parents=True, exist_ok=True)
    (HERE / "origin/index.html").write_text("origin-reply")
    Path("/etc/systemd/network/05-openwaf-static.network").write_text(
        "[Match]\nName=enp0s2\n[Network]\nAddress=10.0.2.15/24\nGateway=10.0.2.2\nDNS=10.0.2.3\n"
        "LinkLocalAddressing=no\nIPv6AcceptRA=no\n")
    Path("/etc/systemd/resolved.conf.d").mkdir(exist_ok=True)
    Path("/etc/systemd/resolved.conf.d/openwaf.conf").write_text("[Resolve]\nLLMNR=no\nMulticastDNS=no\n")
    Path("/etc/ssh/sshd_config.d/openwaf.conf").write_text("ListenAddress 10.0.2.15\n")
    Path("/etc/systemd/system/ssh.service.d").mkdir(exist_ok=True)
    Path("/etc/systemd/system/ssh.service.d/address.conf").write_text(
        "[Unit]\nAfter=network-online.target\nWants=network-online.target\n"
        "[Service]\nRestart=always\nRestartSec=2\n")
    Path("/etc/systemd/system/openwaf-test-peers.service").write_text(
        "[Unit]\nAfter=network.target\nBefore=docker.service\n[Service]\nType=oneshot\nRemainAfterExit=yes\n"
        "KillMode=none\nExecStart=/bin/sh /opt/openwaf-test/peers.sh\n[Install]\nWantedBy=multi-user.target\n")
    Path("/etc/openwaf").mkdir(exist_ok=True)
    (HERE / "ready.sh").write_text('#!/bin/sh\n[ "$(cat /var/lib/openwaf-test/ready 2>/dev/null)" = "$1" ]\n')
    (HERE / "ready.sh").chmod(0o755)
    Path("/etc/openwaf/activation.env").write_text(f"OPENWAF_READINESS={HERE}/ready.sh\n")
    READY.parent.mkdir(parents=True, exist_ok=True)
    READY.write_text("revision-a")
    (HERE / "network.json").write_text(json.dumps(CONFIG))
    sh(f"cp {os.environ.get('OPENWAF_SOURCE', '/opt/openwaf')}/deploy/debian/systemd/openwaf-* /etc/systemd/system/")
    sh("systemctl daemon-reload && systemctl restart systemd-resolved")
    sh("systemctl enable openwaf-test-peers.service")


def paths():
    sh(f"docker compose -f {HERE}/compose.yaml up -d")
    for _ in range(60):  # both stand-ins must answer before any control is meaningful
        if all(fetch("admin", url).startswith("ok") for url in (SERVICE, MANAGEMENT)):
            break
        time.sleep(3)
    # Positive controls before any OpenWAF rule exists: each later denial has a live route and target.
    record("NET-01", "control: client reaches management before restriction", "ok:alive", fetch("client", MANAGEMENT))
    record("NET-02", "control: unapproved source on management network reaches it before restriction",
           "ok:alive", fetch("admin", MANAGEMENT, "198.51.100.66"))
    record("NET-02", "control: container reaches unapproved peer port before restriction",
           "ok:connected", fetch("client", SERVICE + "/egress/203.0.113.30/9999"))
    six = subprocess.Popen(["python3", "-I", "-m", "http.server", "8081", "--bind", "fd00:2::10",
                            "--directory", str(HERE / "origin")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)
    record("NET-02", "control: IPv6 listener reachable before restriction", "ok:", fetch("client", "http://[fd00:2::10]:8081/"))

    sh(f"python3 -I {APP} --state /var/lib/openwaf stage {HERE}/network.json --expected none")
    six.terminate()
    six.wait()
    code, text = activate("activate")
    record("NET-02", "activation admits the revision", '"state": "admitted"' if code == 0 else "-",
           '"state": "admitted"' if '"admitted"' in text else text[-900:])
    record("NET-01", "client reaches the service", "ok:alive", fetch("client", SERVICE))
    record("NET-01", "service reaches the approved origin", "ok:origin-reply", fetch("client", SERVICE + "/origin"))
    record("NET-01", "client cannot reach management", "dropped", fetch("client", MANAGEMENT))
    record("NET-01", "approved administrator reaches management", "ok:alive", fetch("admin", MANAGEMENT))
    record("NET-02", "unapproved source on the management network is dropped", "dropped",
           fetch("admin", MANAGEMENT, "198.51.100.66"))
    record("NET-02", "container cannot reach an undeclared peer port", "ok:blocked",
           fetch("client", SERVICE + "/egress/203.0.113.30/9999"))
    record("NET-02", "undeclared peer port is still live", "ok:", fetch("origin", "http://203.0.113.30:9999/"))
    record("NET-02", "container cannot reach the internet", "ok:blocked", fetch("client", SERVICE + "/egress/1.1.1.1/443"))
    six = subprocess.Popen(["python3", "-I", "-m", "http.server", "8081", "--bind", "fd00:2::10",
                            "--directory", str(HERE / "origin")], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2)
    record("NET-02", "disabled IPv6 family drops the client", "dropped", fetch("client", "http://[fd00:2::10]:8081/"))
    code, text = activate("assess")
    record("HOST-03", "an unexpected listener is drift and closes the route", "1:", f"{code}:{text[:300]}")
    record("HOST-03", "client is dropped while drifted", "dropped", fetch("client", SERVICE))
    six.terminate()
    six.wait()
    code, _ = activate("boot")
    record("HOST-03", "route returns once drift is removed", "ok:alive", fetch("client", SERVICE))
    sh("iptables -w -I OPENWAF-FORWARD 1 -j ACCEPT")
    code, text = activate("assess")
    record("HOST-03", "an added accept rule closes the route", "1:", f"{code}:{text[:300]}")
    record("HOST-03", "rules are reported as the reason", "True", str("rules:" in text))
    activate("boot")
    activate("isolate")
    record("RES-03", "isolation drops the client", "dropped", fetch("client", SERVICE))
    record("RES-03", "isolation keeps private administration", "ok:alive", fetch("admin", MANAGEMENT))
    activate("boot")
    record("RES-03", "admission restores the client", "ok:alive", fetch("client", SERVICE))
    sh("systemctl enable openwaf-isolate.service openwaf-admit.service openwaf-assess.timer")
    READY.write_text("not-ready")


def started(unit, field):
    return int(sh(f"systemctl show -p {field} --value {unit}").stdout.strip() or 0)


def boot_order():
    closed = started("openwaf-isolate.service", "ExecMainExitTimestampMonotonic")
    docker = started("docker.service", "ExecMainStartTimestampMonotonic")
    record("RES-03", "rules were closed before Docker started", "True", str(0 < closed < docker))


def after_boot_unready():
    time.sleep(20)
    boot_order()
    record("RES-03", "containers restarted", "2", str(len(sh("docker ps -q").stdout.split())))
    record("RES-03", "no route opens without readiness", "dropped", fetch("client", SERVICE))
    record("RES-03", "management stays private", "dropped", fetch("client", MANAGEMENT))
    record("RES-03", "administrator still has management", "ok:alive", fetch("admin", MANAGEMENT))
    READY.write_text("revision-a")
    sh("systemctl restart openwaf-admit.service", check=False)
    record("RES-03", "route opens once ready", "ok:alive", fetch("client", SERVICE))


def cut_egress():
    path = Path("/etc/systemd/network/05-openwaf-static.network")
    path.write_text(path.read_text().replace("Gateway=10.0.2.2\n", ""))


def capture(label):
    """Listener and kernel firewall records, kept beside the peer observations."""
    for command in ("ss -lntup", "iptables -w -nvL", "iptables -w -t nat -nvL", "ip6tables -w -nvL", "ip route"):
        print(f"--- {label}: {command}\n{sh(command).stdout}")


def after_boot_ready():
    for _ in range(30):
        if fetch("client", SERVICE).startswith("ok"):
            break
        time.sleep(3)
    boot_order()
    record("NET-05", "restarted without any internet route", "True",
           str(sh("ip route get 1.1.1.1", check=False).returncode != 0))
    record("RES-03", "approved revision is admitted after restart", "ok:alive", fetch("client", SERVICE))
    record("RES-03", "management stays private after restart", "dropped", fetch("client", MANAGEMENT))
    code, _ = activate("boot")
    record("NET-05", "activation works without internet", "0", str(code))
    record("NET-05", "local service works", "ok:origin-reply", fetch("client", SERVICE + "/origin"))
    record("NET-05", "local management works", "ok:alive", fetch("admin", MANAGEMENT))
    report = json.loads(sh(f"python3 -I -c \"import sys,json;sys.path.insert(0,'/opt/openwaf/deploy/appliance/activation');"
                           "import activate;print(json.dumps(activate.Controller('/var/lib/openwaf',None).inspect(advisoriesAt=None)))\"").stdout)
    record("NET-05", "stale advisories are reported", "True", str(report["advisoriesStale"]))
    capture("after restart without egress")


if __name__ == "__main__":
    {"setup": setup, "paths": paths, "after-boot-unready": after_boot_unready,
     "after-boot-ready": after_boot_ready,
     "cut-egress": cut_egress}[sys.argv[1]]()
    print("RESULTS " + json.dumps(results))
