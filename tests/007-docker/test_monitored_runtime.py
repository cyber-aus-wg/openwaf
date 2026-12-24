"""007 T014 (in part) · DCK-06: the rendered Monitored stack, run with synthetic peers.

The stack is the renderer's compose.monitored.yaml. Test overlays add the synthetic
origin (007), the synthetic collector and alert recipient (004 peers, internal
networks only) and point the monitoring configuration mounts at a temporary folder.
Nothing real is contacted. Each gateway decision is checked at the origin, in the
appliance's own records and at the collector, by the gateway's request ID.

Monitored has no identity service, so the identity cases of DCK-06 (approved
integration, stopping identity, authenticated dashboard access) are not covered.

Needs Docker, OpenSSL and the local monitoring images; an absence is an error.
Run: python3 -m unittest -v tests/007-docker/test_monitored_runtime.py
"""
import json
import os
import shutil
import sys
import time
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
sys.path.insert(1, str(HERE.parents[0] / "monitoring"))
import rig  # noqa: E402  (004 test rig: certificate helpers and peer definitions)
import test_core_traffic as traffic  # noqa: E402
from test_core_gateway import PROJECT, ROOT, TOOL, run  # noqa: E402

MONITORING = ROOT / "deploy/monitoring"
PEERS = ROOT / "tests/monitoring"
# Services whose sockets must not be reachable without authentication, and their ports.
PRIVATE_PORTS = {"grafana": 3000, "prometheus": 9090, "exporter": 9514}
OVERLAY = """services:
  logging:
    volumes: ["{site}/tls:/etc/openwaf/tls:ro"]
  adapter:
    volumes: ["{site}/adapter:/app:ro"]
  exporter:
    volumes:
      - "{site}/exporter:/app:ro"
      - "{site}/tls:/etc/openwaf/tls:ro"
      - "{site}/verification:/var/lib/openwaf-verification:ro"
  prometheus:
    volumes: ["{site}/prometheus:/etc/prometheus:ro"]
  grafana:
    volumes:
      - "{site}/grafana:/etc/openwaf/grafana:ro"
      - "{site}/grafana/dashboards:/etc/openwaf/dashboards:ro"
"""


def local_image(name):
    done = run("docker", "image", "inspect", "--format", "{{index .RepoDigests 0}}", f"openwaf/{name}:local")
    if done.returncode or "@sha256:" not in done.stdout:
        raise RuntimeError(f"required image missing: openwaf/{name}:local (tools/build-images.sh {name})")
    return done.stdout.strip()


class Monitored(traffic.Traffic):
    def setUp(self):
        super().setUp()
        certs, self.monitoring = self.dir / "certs", self.dir / "monitoring"
        for folder in (certs, self.monitoring / "tls", self.monitoring / "verification",
                       self.dir / "receipts", self.dir / "sink"):
            folder.mkdir(parents=True)
        for name in ("adapter", "exporter", "prometheus", "grafana"):
            shutil.copytree(MONITORING / name, self.monitoring / name)
        rig.authority(certs, "ca")
        rig.leaf(certs, "ca", "client", "appliance.example.test", "clientAuth")
        rig.leaf(certs, "ca", "server", "collector.example.test", "serverAuth")
        for name in ("ca.crt", "client.crt", "client.key"):
            shutil.copy(certs / name, self.monitoring / "tls" / name)
        (self.monitoring / "grafana/oidc-client-secret").write_text("synthetic-unused\n")
        self.dir.chmod(0o755)
        for path in [certs, self.monitoring, *certs.rglob("*"), *self.monitoring.rglob("*")]:
            path.chmod(0o755 if path.is_dir() else 0o644)
        for name in ("receipts", "sink"):
            (self.dir / name).chmod(0o777)   # written by an unprivileged synthetic peer
        (self.dir / "overlay.yaml").write_text(OVERLAY.format(site=self.monitoring))

    def compose_args(self):
        return ["-p", PROJECT, "-f", str(self.out / "compose.monitored.yaml"), "-f", str(traffic.OVERLAY),
                "-f", str(PEERS / "peers.yaml"), "-f", str(self.dir / "overlay.yaml")]

    def env(self):
        return {**super().env(), "RIG_DIR": str(self.dir), "RIG_PEERS": str(PEERS / "peers")}

    def first_run(self, site):
        values = {
            "COLLECTOR_HOST": "collector.example.test", "COLLECTOR_PORT": "6514",
            "COLLECTOR_NAME": "collector.example.test", "QUEUE_MESSAGES": "1000", "QUEUE_BYTES": "2m",
            "EXPECTED_SOURCES": "gateway", "SOURCE_STALE_SECONDS": "300",
            "VERIFICATION_STALE_SECONDS": "3600", "AUTH_FAILURE_THRESHOLD": "10",
            "GRAFANA_OIDC_ENABLED": "false", "OIDC_ISSUER": "https://identity.example.test",
            "ALERT_WEBHOOK_URL": "http://sink.example.test:8080/alert", "ALERT_OWNER": "fixture-owner",
            "OPENWAF_RSYSLOG_IMAGE": local_image("rsyslog"), "OPENWAF_EXPORTER_IMAGE": local_image("exporter"),
            "OPENWAF_PROMETHEUS_IMAGE": local_image("prometheus"),
            "OPENWAF_GRAFANA_IMAGE": local_image("grafana"),
        }
        path = self.dir / "monitoring.env"
        path.write_text("".join(f"{k}={v}\n" for k, v in values.items()))
        return run("python3", "-I", str(TOOL), "first-run", "--variant", "monitored", "--site", str(site),
                   "--secrets", str(self.secrets), "--public-key", str(self.pub), "--state", str(self.state),
                   "--out", str(self.out), "--public-ip", self.ADDRESS, "--gid", str(os.getgid()),
                   "--bundle", str(self.bundle), "--values", str(path))

    # Observations

    def records(self, request_id):
        """This request's records in the appliance's own accepted ledger (local audit)."""
        done = self.both("exec", "-T", "logging", "sh", "-c",
                         "cat /var/lib/openwaf-logs/accepted.jsonl 2>/dev/null || true")
        return [json.loads(line) for line in done.stdout.splitlines() if request_id in line]

    def received(self, request_id):
        path = self.dir / "receipts/received.jsonl"
        lines = path.read_text().splitlines() if path.exists() else []
        return [json.loads(line) for line in lines if request_id in line]

    def metrics(self):
        done = self.both("exec", "-T", "exporter", "python3", "-I", "-c",
                         "import urllib.request as u;"
                         "print(u.urlopen('http://127.0.0.1:9514/metrics').read().decode())")
        return dict((line.rsplit(" ", 1)[0], float(line.rsplit(" ", 1)[1]))
                    for line in done.stdout.splitlines() if line)

    def both_decisions(self):
        """One ordinary write (once at the origin) and one denied write (never); their request IDs."""
        status, headers, body, case = self.send(traffic.ORDINARY)
        self.assertEqual(status, 200, body)
        self.assertEqual(len(self.receipts(case)), 1)
        allowed = headers["X-Request-Id"]
        status, headers, body, case = self.send(traffic.DENIED)
        self.assertEqual(status, 403, body)
        self.assertEqual(self.receipts(case), [])
        return allowed, headers["X-Request-Id"]

    def recorded(self, ids, where, seconds=90):
        for request_id, result in zip(ids, ("allowed", "denied")):
            rig.wait_for(lambda: where(request_id), seconds, f"a record of the {result} request")
            self.assertEqual({r["result"] for r in where(request_id)}, {result})

    def stop_services(self, *names):
        done = self.both("stop", "--timeout", "5", *names)
        self.assertEqual(done.returncode, 0, done.stderr)
        running = set(self.both("ps", "--services", "--status", "running").stdout.split())
        self.assertFalse(running & set(names), "a service that should be stopped is running")

    def container_address(self, service):
        done = run("docker", "inspect", "--format",
                   "{{range .NetworkSettings.Networks}}{{.IPAddress}} {{end}}", f"{PROJECT}-{service}-1")
        return done.stdout.split()[0]

    def test_no_dashboard_or_metrics_port_is_published_or_reachable_by_a_peer(self):
        self.start()
        for service in ("logging", "adapter", "exporter", "prometheus", "grafana"):
            with self.subTest(service=service):
                self.assertEqual(run("docker", "port", f"{PROJECT}-{service}-1").stdout.strip(), "")
        for service, port in PRIVATE_PORTS.items():
            with self.subTest(service=service):
                # Control: the port listens, seen from a container on the monitoring network.
                probe = ("import socket,sys,time\n"
                         "for _ in range(60):\n"
                         "    try:\n"
                         "        socket.create_connection((sys.argv[1], int(sys.argv[2])), 2); sys.exit(0)\n"
                         "    except OSError: time.sleep(1)\n"
                         "sys.exit(1)")
                inside = self.both("exec", "-T", "exporter", "python3", "-I", "-c", probe, service, str(port))
                self.assertEqual(inside.returncode, 0, f"{service} never listened: {inside.stderr}")
                outside = run("docker", "run", "--rm", "--network", "bridge", traffic.PYTHON, "python3", "-c",
                              "import socket,sys; socket.create_connection((sys.argv[1], int(sys.argv[2])), 3)",
                              self.container_address(service), str(port), timeout=120)
                self.assertNotEqual(outside.returncode, 0, f"a peer reached {service}:{port}")

    def test_collector_outage_is_reported_and_receipts_reconcile_on_return(self):
        self.start()
        first = self.both_decisions()
        self.recorded(first, self.received)
        rig.wait_for(lambda: self.metrics().get("openwaf_collector_reachable") == 1, 60, "collector reachable")
        self.stop_services("collector")
        during = self.both_decisions()                      # enforcement continues
        self.recorded(during, self.records)                 # local audit continues
        rig.wait_for(lambda: self.metrics().get("openwaf_collector_reachable") == 0, 60, "the loss reported")
        for request_id in during:
            self.assertEqual(self.received(request_id), [], "a record arrived at a stopped collector")
        self.assertEqual(self.both("start", "collector").returncode, 0)
        # Receipts must reconcile without waiting for further traffic. Observed 2026-12-24: the records
        # stay with the 004 forwarder until a later request is made, with the queue reading 0.
        self.recorded(during, self.received)                # receipts reconcile
        for request_id in (*first, *during):
            self.assertEqual({r["eventId"] for r in self.records(request_id)},
                             {r["eventId"] for r in self.received(request_id)})

    def test_enforcement_and_records_continue_without_metrics_and_notifications(self):
        self.start()
        self.recorded(self.both_decisions(), self.received)
        for names in (("prometheus",), ("grafana", "sink"), ("exporter",)):
            with self.subTest(stopped=names):
                self.stop_services(*names)
                ids = self.both_decisions()
                self.recorded(ids, self.records)
                self.recorded(ids, self.received)
                self.assertEqual(self.both("start", *names).returncode, 0)


if __name__ == "__main__":
    unittest.main()
