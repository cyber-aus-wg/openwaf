#!/usr/bin/env python3
"""HOST-04 on the test VM: the activation request service with the real gateway.

    activation_proof.py install | admit | cases | start-interrupted | after-interrupt
Requests are written as user 8060, the reserved setup API identity; there is no
setup API yet. Client and origin are network namespaces on this VM.
"""
import copy
import hashlib
import json
import sys
import time
from pathlib import Path

import proof  # VM setup, composition, writes and receipts
from proof import APP, ENV_FILE, HERE, MATERIAL, record, results, sh, write

VOLUME = Path("/srv/openwaf/activation")
JOURNAL = Path("/var/lib/openwaf-activation/journal")
RELEASE = Path("/srv/openwaf/gateway/current/release.json")
ATTACK = "<script>alert(1)</script>"
AS_API = "setpriv --reuid 8060 --regid 8060 --clear-groups"


def served():
    return json.loads(RELEASE.read_text())["revision"]


def admitted():
    done = sh(f"python3 -I {proof.guest.APP} inspect", check=False)
    return json.loads(done.stdout)["state"]


def writes(stage):
    record("HOST-04", f"{stage}: authorised write reaches the origin once", "200 receipts=1", write("first"))
    record("HOST-04", f"{stage}: denied write never arrives", "403 receipts=0", write(ATTACK))
    record("HOST-04", f"{stage}: control write reaches the origin once", "200 receipts=1", write("control"))


def site():
    return json.loads((MATERIAL / "site.json").read_text())["sites"][0]


def put(path, data):
    """Write as the setup API does: a temporary name, then rename."""
    source = Path("/tmp/outgoing")
    source.write_bytes(data)
    source.chmod(0o644)
    sh(f"{AS_API} cp {source} {path}.part && {AS_API} mv {path}.part {path}")


def candidate(revision, expected, entry=None):
    data = json.dumps({"schemaVersion": "1.0.0", "revision": revision, "expectedActiveRevision": expected,
                       "sites": [entry or site()]}).encode()
    digest = hashlib.sha256(data).hexdigest()
    put(VOLUME / "candidates" / f"{digest}.json", data)
    return f"sha256:{digest}"


def request(operation, expected, digest, **extra):
    put(VOLUME / "requests" / f"{operation}.json", json.dumps(
        {"schemaVersion": "1.0.0", "operationId": operation, "expectedActiveRevision": expected,
         "draftDigest": digest, **extra}).encode())


def consumed(operation, seconds=900):
    for _ in range(seconds):
        if not (VOLUME / "requests" / f"{operation}.json").exists() and \
                sh("systemctl is-active openwaf-activation.service", check=False).stdout.strip() != "activating":
            return True
        time.sleep(1)
    return False


def result(operation):
    path = VOLUME / "results" / f"{operation}.json"
    return json.loads(path.read_text()) if path.exists() else None


def outcome(operation):
    found = result(operation)
    return f"{found['state']} {','.join(found['codes'])}".strip() if found else "no result"


def logged(operation, code):
    log = sh("journalctl -u openwaf-activation.service --no-pager -o cat", check=False).stdout
    return "yes" if f'"operationId": "{operation}"' in log and code in log else "no"


def status():
    return json.loads((VOLUME / "results/status.json").read_text())


def status_checks():
    record("HOST-04", "status: published for the served revision", served(), str(status()["activeRevision"]))
    valid = sh(f"python3 -I /opt/openwaf/tools/contracts.py activation-status {VOLUME}/results/status.json",
               check=False)
    record("HOST-04", "status: meets its contract", "accepted", valid.stdout.strip())
    record("HOST-04", "status: approved origin and policy named", "203.0.113.30:8443 1",
           " ".join(f"{o['address']}:{o['port']}" for o in status()["origins"]) + f" {len(status()['policies'])}")
    read = sh(f"{AS_API} cat {VOLUME}/results/status.json", check=False)
    record("HOST-04", "status: the request writer can read it", "0", str(read.returncode))
    record("HOST-04", "status: names the served site and its trust reference", f"{served()} True",
           f"{(status()['activeSite'] or {}).get('revision')} "
           f"{site()['origin']['trustRef'] in status()['trustReferences']}")
    record("HOST-04", "status: no limits are offered where none are signed", "[None]",
           str([p["limits"] for p in status()["policies"]]))
    other = sh(f"setpriv --reuid 65534 --regid 65534 --clear-groups cat {VOLUME}/results/status.json", check=False)
    record("HOST-04", "status: another user cannot read it", "refused", "refused" if other.returncode else "allowed")
    for label, command in (("write", f"{AS_API} sh -c 'echo x >> {VOLUME}/results/status.json'"),
                           ("remove", f"{AS_API} rm -f {VOLUME}/results/status.json")):
        record("HOST-04", f"status: the request writer cannot {label} it", "refused",
               "refused" if sh(command, check=False).returncode else "allowed")


def manual_change_updates_status():
    """A change outside the request path is published without any request."""
    before = (VOLUME / "results/status.json").stat().st_mtime_ns
    proof.activation("isolate")
    for _ in range(60):
        if (VOLUME / "results/status.json").stat().st_mtime_ns != before:
            break
        time.sleep(1)
    record("HOST-04", "status: republished after a manual isolation", "True",
           str((VOLUME / "results/status.json").stat().st_mtime_ns != before))


def install():
    proof.install()  # the test peers come up at the next boot


def admit():
    sh(f"python3 -I {proof.guest.APP} stage {HERE}/network.json --expected none")
    sh(f"{proof.COMPOSE} up -d gateway")
    for _ in range(90):
        if proof.activation("activate").returncode == 0:
            break
        time.sleep(3)
    sh(f"cp {APP}/deploy/debian/systemd/openwaf-activation.* /etc/systemd/system/")
    sh(f"systemd-tmpfiles --create {APP}/deploy/debian/tmpfiles.d/openwaf-activation.conf")
    Path("/etc/openwaf/activation-requests.env").write_text(
        "OPENWAF_STATE=/srv/openwaf/gateway\n"
        f"OPENWAF_SECRETS={MATERIAL}/secrets\nOPENWAF_POLICY_KEY={MATERIAL}/sign.pub\n"
        f"OPENWAF_BUNDLES=--bundle {MATERIAL}/bundle\n"
        f"OPENWAF_COMPOSE=--env-file {ENV_FILE} -f {APP}/compose.yaml\n")
    sh("systemctl daemon-reload")
    sh("systemctl enable openwaf-isolate.service openwaf-admit.service openwaf-assess.timer")
    sh("systemctl enable --now openwaf-activation.path openwaf-activation.service")
    record("HOST-04", "the gateway is admitted on site-r1", "admitted site-r1", f"{admitted()} {served()}")


def refusal(label, operation, code, expected_outcome=None):
    record("HOST-04", f"{label}: request is consumed", "True", str(consumed(operation)))
    record("HOST-04", f"{label}: refused", expected_outcome or f"refused {code}", outcome(operation))
    record("HOST-04", f"{label}: active revision unchanged and admitted", "admitted site-r2", f"{admitted()} {served()}")


def cases():
    writes("before")
    status_checks()
    for label, command in (("replace a folder", f"{AS_API} mv {VOLUME}/results {VOLUME}/gone"),
                           ("write a result", f"{AS_API} touch {VOLUME}/results/x.json"),
                           ("read the host journal", f"{AS_API} ls {JOURNAL}")):
        record("HOST-04", f"the request writer cannot {label}", "refused",
               "refused" if sh(command, check=False).returncode else "allowed")

    digest = candidate("site-r2", "site-r1")
    request("op-accept-0001", "site-r1", digest)
    record("HOST-04", "valid request is consumed", "True", str(consumed("op-accept-0001")))
    record("HOST-04", "valid request applies", "applied", outcome("op-accept-0001"))
    record("HOST-04", "the new revision is served and admitted", "admitted site-r2", f"{admitted()} {served()}")
    record("HOST-04", "status: follows the accepted change", "site-r2", str(status()["activeRevision"]))
    writes("after the accepted change")
    releases = sorted(p.name for p in RELEASE.parent.parent.joinpath("releases").iterdir())
    first = result("op-accept-0001")

    request("op-accept-0001", "site-r1", digest)
    record("HOST-04", "replay is consumed", "True", str(consumed("op-accept-0001")))
    record("HOST-04", "replay returns the first result", "True", str(result("op-accept-0001") == first))
    request("op-accept-0001", "site-r2", candidate("site-r9", "site-r2"))
    record("HOST-04", "changed replay is consumed", "True", str(consumed("op-accept-0001")))
    record("HOST-04", "changed replay keeps the first result", "True", str(result("op-accept-0001") == first))
    record("HOST-04", "changed replay is reported", "yes", logged("op-accept-0001", "OPERATION_CONFLICT"))

    request("op-stale-00001", "site-r1", candidate("site-r3", "site-r1"))
    refusal("stale revision", "op-stale-00001", "STALE_REVISION")

    digest = candidate("site-r3", "site-r2")
    put(VOLUME / "candidates" / f"{digest[7:]}.json", b"{}")
    request("op-altered-001", "site-r2", digest)
    refusal("altered candidate", "op-altered-001", "DIGEST_MISMATCH")

    request("op-unknown-001", "site-r2", candidate("site-r3", "site-r2"), command="revert")
    record("HOST-04", "unknown field: consumed", "True", str(consumed("op-unknown-001")))
    record("HOST-04", "unknown field: reported", "yes", logged("op-unknown-001", "REQUEST_INVALID"))
    put(VOLUME / "requests" / "op-oversize-01.json", b" " * 5000)
    record("HOST-04", "oversized request: consumed", "True", str(consumed("op-oversize-01")))
    record("HOST-04", "oversized request: reported", "yes", logged("op-oversize-01", "REQUEST_UNREADABLE"))

    linked = "0" * 64
    sh(f"{AS_API} ln -s /etc/shadow {VOLUME}/candidates/{linked}.json")
    request("op-linked-0001", "site-r2", f"sha256:{linked}")
    refusal("linked candidate", "op-linked-0001", "CANDIDATE_UNREADABLE")

    other = copy.deepcopy(site())
    other["origin"]["address"] = "203.0.113.99"
    request("op-origin-0001", "site-r2", candidate("site-r3", "site-r2", other))
    refusal("unapproved origin", "op-origin-0001", "ORIGIN_NOT_APPROVED")

    wrong = {**site(), "hostname": "wrong.example.test"}
    request("op-cert-000001", "site-r2", candidate("site-r3", "site-r2", wrong))
    refusal("validator rejection", "op-cert-000001", "CERTIFICATE")

    record("HOST-04", "no refusal left a new release", "True",
           str(releases == sorted(p.name for p in RELEASE.parent.parent.joinpath("releases").iterdir())))
    writes("after the refusals")


def start_interrupted():
    """Submit, and return as soon as the intent is journalled so the VM can be restarted."""
    request("op-reboot-0001", "site-r2", candidate("site-r3", "site-r2"))
    for _ in range(300):
        if (JOURNAL / "op-reboot-0001.json").exists():
            break
        time.sleep(0.2)
    record("HOST-04", "restart: interrupted while the operation was unfinished", "True",
           str(result("op-reboot-0001") is None and (JOURNAL / "op-reboot-0001.json").exists()))
    sh("sync")


def settled(stage, operation):
    record("HOST-04", f"{stage}: request is consumed", "True", str(consumed(operation)))
    state, revision, found = admitted(), served(), outcome(operation)
    record("HOST-04", f"{stage}: ends admitted on a verified revision or isolated", "True",
           str((state == "admitted" and revision in ("site-r2", "site-r3", "site-r4")) or state == "isolated"))
    results.append({"case": "HOST-04", "check": f"{stage}: observed", "expected": "", "passed": True,
                    "observed": f"{found}; {state}; serving {revision}"})
    if state == "admitted":
        writes(stage)
    else:
        record("HOST-04", f"{stage}: isolated route admits nothing", "curl 28 receipts=0", write("isolated"))
    return state, revision


def after_interrupt():
    for _ in range(120):
        if result("op-reboot-0001"):
            break
        time.sleep(3)
    state, revision = settled("after restart", "op-reboot-0001")

    # The harsher window: the gateway has switched and admission has not happened.
    if state == "admitted":
        request("op-killed-0001", revision, candidate("site-r4", revision))
        for _ in range(9000):
            if served() == "site-r4":
                break
            time.sleep(0.05)
        sh("systemctl kill -s KILL openwaf-activation.service", check=False)
        record("HOST-04", "kill: the gateway had switched", "site-r4", served())
        for _ in range(120):
            if result("op-killed-0001"):
                break
            time.sleep(3)
        settled("after a kill", "op-killed-0001")

    manual_change_updates_status()
    sh("systemctl disable --now openwaf-activation.path openwaf-activation.service")
    revision, state = served(), admitted()
    request("op-removed-001", revision, candidate("site-r5", revision))
    time.sleep(30)
    record("HOST-04", "removed service: nothing happens", f"no result {state} {revision}",
           f"{outcome('op-removed-001')} {admitted()} {served()}")


if __name__ == "__main__":
    {"install": install, "admit": admit, "cases": cases, "start-interrupted": start_interrupted,
     "after-interrupt": after_interrupt}[sys.argv[1]]()
    print("RESULTS " + json.dumps(results))
