"""007 T007 to T009 · DCK-03 and the US1 first proof on the Core stack.

An ordinary authorised write reaches a healthy synthetic origin exactly once. A
denied write (baseline rule 942100) is stopped at the gateway and never reaches the
origin. A control write after the denial succeeds once. Each outcome is observed
independently: the gateway decision from its audit record, the origin receipt
from the origin's own log, and a peer on another network that must not reach the
origin directly.

IPv6 is not exercised: the Docker daemon has IPv6 disabled and enabling it is a
host change outside this task. That part of DCK-03 stays open.

Needs Docker and OpenSSL (an absence is an error, never a skip). Run:
python3 -m unittest -v tests/007-docker/test_core_traffic.py
"""
import http.client
import json
import os
import shutil
import socket
import ssl
import sys
import time
import uuid
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import test_core_gateway as core  # noqa: E402  (shared harness: material, bundle, stack control)
from test_core_gateway import HOSTNAME, PROJECT, ROOT, run  # noqa: E402

ORIGIN_NAME = "app.internal.example"
ORIGIN_PORT = 8443
PYTHON = ("python:3.14-slim@sha256:"
          "f184ac0582d6fbb935f7398493e0e2dc0a378afb0ee0ce9fe9cf42529e419f76")
OVERLAY = HERE / "compose.origin.yaml"
ORDINARY = {"method": "POST", "path": "/orders", "body": b'{"name":"O\'Brien"}',
            "headers": {"Content-Type": "application/json"}}
DENIED = {"method": "POST", "path": "/orders", "body": b'<r><a x="1\' OR \'1\'=\'1"/></r>',
          "headers": {"Content-Type": "application/xml"}}
DENY_RULE = 942100


class Traffic(core.Harness):
    def setUp(self):
        super().setUp()
        self.issue_origin()
        self.site = self.site_with_origin()

    def tearDown(self):
        run("docker", "compose", "-p", PROJECT, "-f", str(self.out / "compose.core.yaml"),
            "-f", str(OVERLAY), "down", "--volumes", "--remove-orphans", "--timeout", "3",
            env=self.env())
        shutil.rmtree(self.dir, ignore_errors=True)

    def issue_origin(self):
        """A certificate for the origin name, signed by the same synthetic authority."""
        stem = self.dir / "origin"
        ext = self.dir / "origin.ext"
        ext.write_text(f"subjectAltName=DNS:{ORIGIN_NAME}\nextendedKeyUsage=serverAuth\n"
                       "basicConstraints=CA:FALSE\nauthorityKeyIdentifier=keyid\n")
        self.openssl("req", "-newkey", "rsa:2048", "-nodes", "-subj", f"/CN={ORIGIN_NAME}",
                     "-keyout", f"{stem}.key", "-out", f"{stem}.csr")
        self.openssl("x509", "-req", "-days", "2", "-in", f"{stem}.csr",
                     "-CA", str(self.dir / "ca.crt"), "-CAkey", str(self.dir / "ca.key"),
                     "-CAcreateserial", "-extfile", ext, "-out", f"{stem}.crt")
        os.chmod(f"{stem}.key", 0o644)

    def site_with_origin(self):
        document = json.loads((ROOT / "tests/007-docker/expected/site-valid.json").read_text())
        site = document["sites"][0]
        site["hostname"] = HOSTNAME
        site["origin"] = {"address": ORIGIN_NAME, "port": ORIGIN_PORT, "expectedName": ORIGIN_NAME,
                          "trustRef": "secret:trust/origin-ca", "verifyTls": True}
        path = self.dir / "site-traffic.json"
        path.write_text(json.dumps(document, indent=2))
        return path

    def env(self):
        return {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": "/nonexistent",
                "RUN_DIR": str(self.dir), "ORIGIN_DIR": str(HERE / "origin"),
                "OPENWAF_PUBLIC_IP": "127.0.0.1"}

    def both(self, *args, timeout=900):
        return run("docker", "compose", "-p", PROJECT, "-f", str(self.out / "compose.core.yaml"),
                   "-f", str(OVERLAY), *args, timeout=timeout, env=self.env())

    def start(self):
        first = self.first_run(self.site)
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        up = self.both("up", "-d", "--quiet-pull")
        self.assertEqual(up.returncode, 0, up.stdout + up.stderr)
        self.assertTrue(self.wait_live(), "gateway not live")
        self.assertTrue(self.wait_origin(), "origin not running")
        self.assertTrue(self.wait_upstream(), "the gateway cannot get a 200 from the origin")

    def wait_upstream(self, seconds=90):
        """The origin is live when the gateway, on its network, gets an answer from it."""
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            probe = self.both("exec", "-T", "gateway", "curl", "-sk", "-m", "3", "-o", "/dev/null",
                              "-w", "%{http_code}", f"https://{ORIGIN_NAME}:{ORIGIN_PORT}/")
            if probe.stdout.strip() == "200":
                return True
            time.sleep(1)
        return False

    def wait_origin(self, seconds=60):
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            if "origin" in self.both("ps", "--services", "--status", "running").stdout.split():
                return True
            time.sleep(1)
        return False

    def send(self, operation, host=HOSTNAME):
        """One request through the gateway, verified against the synthetic authority."""
        case = uuid.uuid4().hex
        context = ssl.create_default_context(cafile=str(self.dir / "ca.crt"))
        raw = socket.create_connection(("127.0.0.1", 443), timeout=20)
        connection = http.client.HTTPSConnection("127.0.0.1", 443, timeout=20, context=context)
        try:
            connection.sock = context.wrap_socket(raw, server_hostname=HOSTNAME)
            headers = {"Host": host, "X-Case-Id": case, **operation["headers"]}
            connection.request(operation["method"], operation["path"], operation["body"], headers)
            response = connection.getresponse()
            body = response.read()
            return response.status, dict(response.getheaders()), body, case
        finally:
            connection.close()
            raw.close()

    def receipts(self, case):
        """Origin receipts for one case, read from the origin's own log."""
        text = self.both("logs", "--no-log-prefix", "origin").stdout.splitlines()
        found = [json.loads(line[len("RECEIPT "):]) for line in text if line.startswith("RECEIPT ")]
        return [r for r in found if r["case"] == case]

    def gateway_rules(self, request_id):
        """Rule identifiers the gateway's audit record gives for one transaction."""
        audit = self.both("exec", "-T", "gateway", "sh", "-c",
                          "cat /var/log/openwaf/audit.log 2>/dev/null || true").stdout.splitlines()
        rules = []
        for line in audit:
            if line.startswith('{"transaction"'):
                transaction = json.loads(line)["transaction"]
                if transaction["unique_id"] == request_id:
                    rules += [int(m["details"]["ruleId"]) for m in transaction["messages"]]
        return rules

    def origin_address(self):
        found = run("docker", "inspect", "--format",
                    "{{range .NetworkSettings.Networks}}{{.IPAddress}} {{end}}",
                    f"{PROJECT}-origin-1")
        addresses = found.stdout.split()
        self.assertTrue(addresses, "origin container has no address: " + found.stderr)
        return addresses[0]

    def peer_reaches_origin(self, address, network="bridge"):
        """A container on the default bridge, which is not on the gateway's network."""
        done = run("docker", "run", "--rm", "--network", network, PYTHON, "python3", "-c",
                   "import socket,sys; socket.create_connection((sys.argv[1], int(sys.argv[2])), 5)",
                   address, str(ORIGIN_PORT), timeout=120)
        return done.returncode == 0


class OrdinaryAndDenied(Traffic):
    def test_ordinary_write_reaches_the_origin_exactly_once(self):
        self.start()
        status, headers, body, case = self.send(ORDINARY)
        self.assertEqual(status, 200, body)
        receipts = self.receipts(case)
        self.assertEqual(len(receipts), 1, f"origin receipts for the ordinary write: {receipts}")
        self.assertEqual((receipts[0]["method"], receipts[0]["path"]), ("POST", "/orders"))

    def test_denied_write_is_stopped_by_its_rule_and_never_reaches_the_origin(self):
        self.start()
        status, headers, body, case = self.send(DENIED)
        self.assertEqual(status, 403, body)
        self.assertIn(DENY_RULE, self.gateway_rules(headers["X-Request-Id"]))
        self.assertEqual(self.receipts(case), [], "the denied write reached the origin")
        # Control: an ordinary write after the denial still reaches the origin once.
        status, headers, body, control = self.send(ORDINARY)
        self.assertEqual(status, 200, body)
        self.assertEqual(len(self.receipts(control)), 1)

    def test_an_unlisted_host_is_not_forwarded_to_the_origin(self):
        self.start()
        status, headers, body, case = self.send(ORDINARY, host="unlisted.example.net")
        self.assertNotEqual(status, 200, "a request for an unlisted host was answered")
        self.assertEqual(self.receipts(case), [], "an unlisted host reached the origin")


class DirectAccessAndRestart(Traffic):
    def test_a_peer_on_another_network_cannot_reach_the_origin_directly(self):
        self.start()
        address = self.origin_address()
        # Positive control: the gateway, on the origin's network, does reach it.
        control = self.both("exec", "-T", "gateway", "curl", "-sk", "-m", "5", "-o", "/dev/null",
                            "-w", "%{http_code}", f"https://{address}:{ORIGIN_PORT}/")
        self.assertEqual(control.stdout.strip(), "200", "control: the gateway cannot reach the origin")
        # Positive control for the probe itself: on the origin's network it must get through.
        self.assertTrue(self.peer_reaches_origin(address, network=f"{PROJECT}_back"),
                        "control: the peer probe cannot reach the origin even on its network")
        self.assertFalse(self.peer_reaches_origin(address), "a peer reached the origin directly")

    def test_restart_keeps_the_origin_isolated_and_the_log_path_bounded(self):
        self.start()
        restarted = self.both("restart", "gateway")
        self.assertEqual(restarted.returncode, 0, restarted.stderr)
        self.assertTrue(self.wait_live(), "gateway not live after restart")
        address = self.origin_address()
        self.assertFalse(self.peer_reaches_origin(address), "a peer reached the origin after restart")
        status, headers, body, case = self.send(ORDINARY)
        self.assertEqual(status, 200, body)
        self.assertEqual(len(self.receipts(case)), 1)
        volume = run("docker", "volume", "inspect", f"{PROJECT}_gateway-logs", "--format",
                     "{{json .Options}}")
        self.assertIn("size=64m", volume.stdout, "the gateway log volume is not bounded")


if __name__ == "__main__":
    import unittest
    unittest.main()
