"""US2: ledgers across saturation and restart, and where each service sends (FR-004-03, -04, -05).

Every rig network is internal. A default route is added inside the observed
namespaces so that an attempt to leave shows up as a lookup for the address.
The record is written under evidence/monitoring/delivery/.
"""
import ipaddress
import json
import subprocess
import sys
import time
import unittest
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path[:0] = [str(HERE.parent), str(ROOT / "deploy/monitoring")]
import reconcile  # noqa: E402
import rig  # noqa: E402

TEMPLATE = json.loads((HERE.parent / "fixtures/valid/producer.jsonl").read_text().splitlines()[5])
PROJECT = "openwaf-004-test"
HOLDER = "python:3.14-slim@sha256:f184ac0582d6fbb935f7398493e0e2dc0a378afb0ee0ce9fe9cf42529e419f76"
OBSERVED = ("logging", "exporter", "prometheus", "grafana")
REPLAY_BATCH = 50
CONTROL_ADDRESS, CONTROL_NAME = "203.0.113.9", "control.example.invalid"
# The only places each service may connect to: (compose service, port).
ALLOWED = {"logging": {("collector", 6514)}, "exporter": {("collector", 6514)},
           "prometheus": {("exporter", 9514)}, "grafana": {("prometheus", 9090), ("sink", 8080)}}
NAMES = {"collector": "collector.example.test", "sink": "sink.example.test"}


def capture_override(fragment):
    """Run each observed service inside a holder that records what it sends. A
    shared namespace takes the holder's resolver settings, so they are copied
    from the rendered fragment."""
    services = {}
    for name in OBSERVED:
        service = fragment["services"][name]
        holder = {"image": HOLDER, "command": ["python3", "-I", "-u", "/app/capture.py", f"/out/{name}"],
                  "read_only": True, "cap_drop": ["ALL"], "cap_add": ["NET_RAW"],
                  "volumes": [f"{HERE}:/app:ro", "${RIG_DIR:?}/capture:/out"],
                  "networks": {network: {"aliases": [name]} for network in service["networks"]}}
        if "dns_search" in service:
            holder["dns_search"] = service["dns_search"]
        services[f"netns-{name}"] = holder
    lines = ["services:"]
    for name in OBSERVED:
        lines += [f"  {name}:", f"    network_mode: service:netns-{name}", "    networks: !reset []",
                  "    dns_search: !reset []", f"  netns-{name}: {json.dumps(services[f'netns-{name}'])}"]
    return "\n".join(lines) + "\n"


def records(prefix, count):
    return [{**TEMPLATE, "eventId": f"{prefix}-{n}", "correlationId": f"{prefix}-{n}"} for n in range(count)]


def lines(items):
    return "".join(json.dumps(item) + "\n" for item in items)


class Ledgers(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        r = cls.rig = rig.Rig(PROJECT, queue_messages=100, queue_bytes="128k")
        cls.addClassCleanup(r.stop)
        (r.dir / "capture").mkdir()
        (r.dir / "capture").chmod(0o777)
        fragment = json.loads(r.compose("config", "--format", "json").stdout)
        (r.dir / "capture.yaml").write_text(capture_override(fragment))
        r.files += ["-f", str(r.dir / "capture.yaml")]
        holders = [f"netns-{name}" for name in OBSERVED]
        r.compose("up", "-d", "--quiet-pull", *holders, "collector", "sink")
        rig.built("identity")  # has an `ip` command; the tag survives a concurrent rebuild
        route = "openwaf/identity:local"
        for name in OBSERVED:
            rig.run("docker", "run", "--rm", "--network", f"container:{cls.container(f'netns-{name}')}",
                    "--cap-add", "NET_ADMIN", "--user", "0", "--entrypoint", "ip", route,
                    "route", "replace", "default", "dev", "eth0")
            rig.wait_for(lambda: "ready" in cls.captured(name), what=f"capture for {name}")
        r.start(*OBSERVED)

    @classmethod
    def container(cls, service):
        return cls.rig.compose("ps", "-q", service).stdout.strip()

    @classmethod
    def addresses(cls, service):
        holder = f"netns-{service}" if service in OBSERVED else service
        found = json.loads(rig.run("docker", "inspect", cls.container(holder)).stdout)[0]
        return {n["IPAddress"] for n in found["NetworkSettings"]["Networks"].values()}

    @classmethod
    def captured(cls, name):
        path = cls.rig.dir / "capture" / name
        return path.read_text().splitlines() if path.exists() else []

    def destinations(self, name):
        return [(p, a, int(n)) for p, a, n in (l.split(" ") for l in self.captured(name) if l != "ready")]

    def undeclared(self, name):
        """Destinations outside the allow list, as strings."""
        allowed = {(address, port) for service, port in ALLOWED[name] for address in self.addresses(service)}
        names = {NAMES.get(service, service) for service, _ in ALLOWED[name]}
        # Anyone inside the rig may be looked up: replies to inbound probes need it.
        inside = set().union(*(self.addresses(s) for s in (*OBSERVED, "collector", "sink")))
        found = []
        for protocol, target, port in self.destinations(name):
            if protocol == "dns" and target in names:
                continue
            if protocol == "tcp" and (target, port) in allowed:
                continue
            if protocol == "arp" and target in inside:
                continue
            found.append(f"{protocol} {target} {port}")
        return found

    def test_ledgers_reconcile_across_saturation_and_restart(self):
        r = self.rig
        r.compose("stop", "collector")
        sent = records("flood", 1000)
        r.emit(lines(sent))
        rig.wait_for(lambda: len(r.record_file("accepted.jsonl").splitlines()) == 1000, what="local records")
        rig.wait_for(lambda: r.metrics().get("openwaf_queue_discarded_total", 0) > 0, what="visible loss")
        time.sleep(5)
        depth, discarded = (r.metrics()[f"openwaf_queue_{n}"] for n in ("messages", "discarded_total"))
        r.compose("restart", "logging")
        r.compose("start", "collector")
        rig.wait_for(lambda: len(r.received()) > 0, seconds=60, what="drain")
        previous = -1
        while previous != len(r.received()):  # until the queue has stopped draining
            previous = len(r.received())
            time.sleep(12)
        ledger = [json.loads(line) for line in r.record_file("accepted.jsonl").splitlines()]
        gap = reconcile.reconcile(ledger, r.received())["unexplained"]
        base = {"recordedAt": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "input": 1000, "queueMessagesLimit": 100, "queueBytesLimit": "128k",
                "queueDepthBeforeRestart": depth, "discardedCounter": discarded, "missingIds": gap}
        type(self).record = base
        self.write()
        self.assertGreater(len(gap), 0)
        # With the disk queue full, a restart cannot save what is held in memory: those
        # records are lost without being counted, so only the ledger identifies them.
        self.assertLessEqual(len(gap), discarded + 100 + 10, "loss beyond discards, memory queue and in-flight")
        # Replay in batches smaller than the queue, or the replay is discarded in turn.
        for start in range(0, len(gap), REPLAY_BATCH):
            batch = gap[start:start + REPLAY_BATCH]
            r.emit(reconcile.replay(ledger, batch), "replay.log")
            rig.wait_for(lambda: set(batch) <= set(r.received_ids()), seconds=60, what="replay of a batch")
        final = reconcile.reconcile(sent, r.received())
        type(self).record = {**base, "replayBatch": REPLAY_BATCH, "afterReplay": final}
        self.write()
        self.assertEqual((final["received"], final["unexplained"], final["unknown"]), (1000, [], []))

    def test_services_send_only_to_declared_destinations(self):
        r = self.rig
        rig.wait_for(lambda: r.alerts(), seconds=150, what="an alert delivery")
        time.sleep(30)  # several scrapes, rule evaluations and background tasks
        found = {name: self.undeclared(name) for name in OBSERVED}
        seen = {name: [" ".join(map(str, d)) for d in self.destinations(name)] for name in OBSERVED}
        type(self).destinations_seen = {"observed": seen, "undeclared": found}
        self.write()
        for name in OBSERVED:
            with self.subTest(name):
                self.assertEqual(found[name], [])
        for name, (service, port) in (("logging", ("collector", 6514)), ("prometheus", ("exporter", 9514)),
                                      ("grafana", ("prometheus", 9090)), ("grafana", ("sink", 8080))):
            self.assertTrue(any(("tcp", a, port) in self.destinations(name) for a in self.addresses(service)),
                            f"the capture did not see {name} reach {service}")

    def test_zz_the_capture_does_see_an_attempt_to_leave(self):
        probe = ("import socket\nfor attempt in (lambda: socket.create_connection((%r, 443), 3),"
                 " lambda: socket.getaddrinfo(%r, 443)):\n  try: attempt()\n  except OSError: pass"
                 % (CONTROL_ADDRESS, CONTROL_NAME))
        for name in OBSERVED:
            self.rig.exec(f"netns-{name}", "python3", "-I", "-c", probe)
        time.sleep(2)
        for name in OBSERVED:
            with self.subTest(name):
                found = " ".join(self.undeclared(name))
                self.assertIn(f"arp {CONTROL_ADDRESS}", found)
                self.assertIn(f"dns {CONTROL_NAME}", found)

    record, destinations_seen = None, None

    @classmethod
    def write(cls):
        folder = ROOT / "evidence/monitoring/delivery"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "delivery.json").write_text(json.dumps(
            {"candidate": "uncommitted", "rig": "component, synthetic", "ledgers": cls.record,
             "destinations": cls.destinations_seen}, indent=1) + "\n")


if __name__ == "__main__":
    unittest.main()
