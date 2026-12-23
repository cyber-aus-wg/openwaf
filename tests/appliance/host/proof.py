#!/usr/bin/env python3
"""First proof on the test VM: allowed write once, denied write never, control write once.

    proof.py install | prove | after-boot
Real composition, gateway activation, firewall rules and readiness. The client
and origin are network namespaces on the same VM; the origin is synthetic.
"""
import json
import subprocess
import sys
import time
import uuid
from pathlib import Path

import guest  # shares the VM setup, network configuration and probes

HERE, APP = guest.HERE, Path("/opt/openwaf")
MATERIAL = HERE / "material"
RECEIPTS = HERE / "receipts.log"
results = guest.results
record, sh, fetch = guest.record, guest.sh, guest.fetch
ENV_FILE = "/etc/openwaf/compose.env"
COMPOSE = f"docker compose --env-file {ENV_FILE} -f {APP}/compose.yaml"


def install():
    guest.setup()
    env = (APP / "tests/appliance/composition/synthetic.env").read_text()
    Path(ENV_FILE).write_text(env + "OPENWAF_GID=101\n")
    Path("/etc/openwaf/activation.env").write_text("")
    guest.CONFIG["approvedRevision"] = "site-r1"
    (HERE / "network.json").write_text(json.dumps(guest.CONFIG))
    peers = (HERE / "peers.sh").read_text().split("for port in")[0]
    (HERE / "peers.sh").write_text(peers + f"""ip netns exec origin env ORIGIN_NAME=origin-a setsid sh -c \\
    'exec python3 -I -u {HERE}/origin.py >>{RECEIPTS} 2>&1' &
""")
    origin = (HERE / "origin.py")
    origin.write_text(origin.read_text().replace('"/tls/origin.crt", "/tls/origin.key"',
                                                 f'"{MATERIAL}/origin-a.crt", "{MATERIAL}/origin-a.key"'))
    sh("mkdir -p /srv/openwaf/gateway && chgrp 101 /srv/openwaf /srv/openwaf/gateway")
    done = sh(f"OPENWAF_GID=101 python3 {APP}/deploy/gateway/validation/activate.py --state /srv/openwaf/gateway "
              f"--site {MATERIAL}/site.json --bundle {MATERIAL}/bundle --secrets {MATERIAL}/secrets "
              f"--public-key {MATERIAL}/sign.pub --allow-test-rules", check=False)
    record("WAF-01", "gateway candidate accepted on the appliance", "True",
           str(done.returncode == 0) if done.returncode == 0 else done.stdout[-500:] + done.stderr[-500:])


def write(word, headers=""):
    case = uuid.uuid4().hex
    done = sh(f"ip netns exec client curl -s -m 10 --cacert {MATERIAL}/ca.crt --resolve a.example.test:443:192.0.2.10 "
              f"-H 'X-Case-Id: {case}' -H 'Content-Type: application/json' {headers} -d '{{\"word\":\"{word}\"}}' "
              "-o /dev/null -w '%{http_code}' https://a.example.test/goat", check=False)
    time.sleep(1)
    received = sum(f'"test": "{case}"' in line for line in RECEIPTS.read_text().splitlines())
    return f"{done.stdout if done.returncode == 0 else 'curl ' + str(done.returncode)} receipts={received}"


def writes(stage):
    record("WAF-01", f"{stage}: authorised write reaches the origin once", "200 receipts=1", write("first"))
    record("WAF-01", f"{stage}: marked write is denied and never arrives", "403 receipts=0",
           write("denied", "-H 'X-OpenWAF-Marker: synthetic-deny'"))
    record("WAF-01", f"{stage}: control write reaches the origin once", "200 receipts=1", write("control"))


def activation(*arguments):
    return sh(f"set -a; . /etc/openwaf/activation.env; OPENWAF_READINESS='/usr/bin/python3 -I "
              f"{APP}/deploy/appliance/activation/readiness.py' python3 -I {guest.APP} " + " ".join(arguments),
              check=False)


def prove():
    sh(f"python3 -I {guest.APP} stage {HERE}/network.json --expected none")
    sh(f"{COMPOSE} up -d gateway")
    for _ in range(60):
        if '"healthy"' in sh(f"{COMPOSE} ps --format json gateway", check=False).stdout:
            break
        time.sleep(3)
    record("RES-03", "a healthy gateway is not reachable before admission", "curl 28 receipts=0", write("early"))
    done = activation("activate")
    record("T011", "activation admits the running policy", "0", str(done.returncode) + done.stdout[-600:])
    writes("admitted")
    record("NET-01", "client cannot reach the origin around the gateway", "dropped",
           fetch("client", "https://203.0.113.30:8443/goat"))
    sh(f"{COMPOSE} stop gateway")
    record("RES-01", "with the gateway stopped nothing reaches the origin", "curl 28 receipts=0", write("stopped"))
    done = activation("assess")
    record("HOST-03", "a stopped gateway closes the route", "1", str(done.returncode))
    sh(f"{COMPOSE} up -d gateway")
    for _ in range(40):
        if activation("boot").returncode == 0:
            break
        time.sleep(3)
    writes("recovered")
    sh("systemctl enable openwaf-isolate.service openwaf-admit.service openwaf-assess.timer")


def after_boot():
    for _ in range(60):
        if '"admitted"' in sh(f"python3 -I {guest.APP} inspect", check=False).stdout:
            break
        time.sleep(3)
    guest.boot_order()
    writes("after restart")


if __name__ == "__main__":
    {"install": install, "prove": prove, "after-boot": after_boot}[sys.argv[1]]()
    print("RESULTS " + json.dumps(results))
