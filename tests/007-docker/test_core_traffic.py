"""007 T007 to T009 · DCK-03 and the US1 first proof on the Core stack.

An ordinary authorised write reaches a healthy synthetic origin exactly once. A
denied write (baseline rule 942100) is stopped at the gateway and never reaches the
origin. A control write after the denial succeeds once. Each outcome is observed
independently: the gateway decision from its audit record, the origin receipt
from the origin's own log, and a peer on another network that must not reach the
origin directly.

Every network case runs for both address families. The IPv4 classes use 127.0.0.1;
the IPv6 classes (suffix IPv6) use ::1 and the IPv6 overlay, and run only inside the
disposable replica (docs/test-vm.md, review.md H-15), never on the development host.
A class that runs on the host without IPv6 enabled fails on the IPv6 classes by design.

Needs Docker and OpenSSL (an absence is an error, never a skip). Run:
python3 -m unittest -v tests/007-docker/test_core_traffic.py
"""
import http.client
import json
import os
import re
import shutil
import socket
import ssl
import sys
import threading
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
IPV6_OVERLAY = HERE / "compose.ipv6.yaml"
IPV6_LOOPBACK = "::1"
LOG_VOLUME_BYTES = 64 * 1024 * 1024   # the gateway log volume's size=64m (compose.yaml)
ANSI = re.compile(r"\x1b\[[0-9;]*[A-Za-z]")


def plain(text):
    """Log lines without terminal control codes. Compose 2.26 prefixes lines with ESC[2K when not on a TTY."""
    return [ANSI.sub("", line) for line in text.splitlines()]
ORDINARY = {"method": "POST", "path": "/orders", "body": b'{"name":"O\'Brien"}',
            "headers": {"Content-Type": "application/json"}}
DENIED = {"method": "POST", "path": "/orders", "body": b'<r><a x="1\' OR \'1\'=\'1"/></r>',
          "headers": {"Content-Type": "application/xml"}}
DENY_RULE = 942100


class Traffic(core.Harness):
    ADDRESS = "127.0.0.1"

    def setUp(self):
        super().setUp()
        self.issue_origin()
        self.site = self.site_with_origin()

    def overlays(self):
        found = [OVERLAY]
        if self.ADDRESS == IPV6_LOOPBACK:
            found.append(IPV6_OVERLAY)
        return found

    def compose_args(self):
        args = ["-p", PROJECT, "-f", str(self.out / "compose.core.yaml")]
        for overlay in self.overlays():
            args += ["-f", str(overlay)]
        return args

    def tearDown(self):
        run("docker", "compose", *self.compose_args(), "down", "--volumes", "--remove-orphans",
            "--timeout", "3", env=self.env())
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
                "OPENWAF_PUBLIC_IP": self.ADDRESS}

    def both(self, *args, timeout=900):
        return run("docker", "compose", *self.compose_args(), *args, timeout=timeout, env=self.env())

    def start(self):
        first = self.first_run(self.site)
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        up = self.both("up", "-d", "--quiet-pull")
        self.assertEqual(up.returncode, 0, up.stdout + up.stderr)
        published = run("docker", "port", f"{PROJECT}-gateway-1").stdout
        expected = f"[{self.ADDRESS}]:443" if ":" in self.ADDRESS else f"{self.ADDRESS}:443"
        self.assertIn(expected, published, "the gateway is not published on this address family")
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

    def send(self, operation, host=HOSTNAME, case=None):
        """One request through the gateway, verified against the synthetic authority."""
        case = case or uuid.uuid4().hex
        context = ssl.create_default_context(cafile=str(self.dir / "ca.crt"))
        raw = socket.create_connection((self.ADDRESS, 443), timeout=20)
        connection = http.client.HTTPSConnection(self.ADDRESS, 443, timeout=20, context=context)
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
        text = plain(self.both("logs", "--no-log-prefix", "origin").stdout)
        found = [json.loads(line[len("RECEIPT "):]) for line in text if line.startswith("RECEIPT ")]
        return [r for r in found if r["case"] == case]

    def gateway_rules(self, request_id):
        """Rule identifiers the gateway's audit record gives for one transaction."""
        audit = plain(self.both("exec", "-T", "gateway", "sh", "-c",
                                "cat /var/log/openwaf/audit.log 2>/dev/null || true").stdout)
        rules = []
        for line in audit:
            if line.startswith('{"transaction"'):
                transaction = json.loads(line)["transaction"]
                if transaction["unique_id"] == request_id:
                    rules += [int(m["details"]["ruleId"]) for m in transaction["messages"]]
        return rules

    def origin_address(self):
        """The origin's address on the gateway's network, in the family under test."""
        field = "GlobalIPv6Address" if ":" in self.ADDRESS else "IPAddress"
        found = run("docker", "inspect", "--format",
                    "{{range .NetworkSettings.Networks}}{{." + field + "}} {{end}}",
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


class OriginIdentity(Traffic):
    def issue_rogue_origin(self):
        """A certificate for the origin name from a different synthetic authority, written where the origin reads it."""
        rogue = self.dir / "rogue-ca"
        self.openssl("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2",
                     "-subj", "/CN=rogue synthetic authority",
                     "-addext", "keyUsage=critical,keyCertSign",
                     "-keyout", f"{rogue}.key", "-out", f"{rogue}.crt")
        stem = self.dir / "origin"
        ext = self.dir / "origin-rogue.ext"
        ext.write_text(f"subjectAltName=DNS:{ORIGIN_NAME}\nextendedKeyUsage=serverAuth\n"
                       "basicConstraints=CA:FALSE\nauthorityKeyIdentifier=keyid\n")
        self.openssl("req", "-newkey", "rsa:2048", "-nodes", "-subj", f"/CN={ORIGIN_NAME}",
                     "-keyout", f"{stem}.key", "-out", f"{stem}.csr")
        self.openssl("x509", "-req", "-days", "2", "-in", f"{stem}.csr",
                     "-CA", f"{rogue}.crt", "-CAkey", f"{rogue}.key", "-CAcreateserial",
                     "-extfile", ext, "-out", f"{stem}.crt")
        os.chmod(f"{stem}.key", 0o644)
        return f"{stem}.crt"

    def test_origin_presenting_a_wrong_certificate_is_refused(self):
        self.start()
        # Positive control: with the correct certificate the ordinary write reaches the origin once.
        status, headers, body, control = self.send(ORDINARY)
        self.assertEqual(status, 200, body)
        self.assertEqual(len(self.receipts(control)), 1)
        # Replace the origin's certificate with one for the same name from another authority.
        rogue = self.issue_rogue_origin()
        recreated = self.both("up", "-d", "--force-recreate", "--no-deps", "origin")
        self.assertEqual(recreated.returncode, 0, recreated.stdout + recreated.stderr)
        self.assertTrue(self.wait_origin(), "origin not running with the rogue certificate")
        self.assertTrue(self.wait_origin_listening(), "origin not listening with the rogue certificate")
        # The origin now serves the rogue certificate, which the gateway must refuse.
        served = self.both("exec", "-T", "origin", "cat", "/tls/origin.crt")
        self.assertEqual(served.stdout.strip(), Path(rogue).read_text().strip(),
                         "premise: the origin does not present the rogue certificate")
        status, headers, body, case = self.send(ORDINARY)
        self.assertNotEqual(status, 200, "the gateway answered through a wrong origin certificate")
        self.assertEqual(self.receipts(case), [], "a request reached the origin with a wrong certificate")
        # The refusal is the certificate check: this request is a 502 in the dispatch record, and
        # the gateway's error log names the certificate, not a connection that was refused.
        logs = self.both("logs", "--no-log-prefix", "gateway")
        text = "\n".join(plain(logs.stdout + logs.stderr))
        mine = [json.loads(line) for line in text.splitlines() if line.startswith('{"event":"dispatch"')]
        mine = [d["status"] for d in mine if d["request_id"] == headers.get("X-Request-Id")]
        self.assertEqual(mine, [502], "the request has no 502 dispatch record")
        self.assertIn("certificate", text.lower(), "the gateway log does not name the certificate failure")
        self.assertNotIn("connection refused", "\n".join(
            line for line in text.splitlines() if "certificate" not in line and "upstream" in line).lower(),
            "the upstream refused the connection: the test did not reach the certificate check")

    def wait_origin_listening(self, seconds=60):
        """The origin answers on its TLS port, not merely runs; a refused connection proves nothing."""
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            probe = self.both("exec", "-T", "origin", "python3", "-c",
                              "import socket; socket.create_connection(('127.0.0.1', 8443), 2).close()")
            if probe.returncode == 0:
                return True
            time.sleep(1)
        return False


class DirectAccessAndRestart(Traffic):
    def test_a_peer_on_another_network_cannot_reach_the_origin_directly(self):
        self.start()
        address = self.origin_address()
        # Positive control: the gateway, on the origin's network, does reach it.
        host = f"[{address}]" if ":" in address else address
        control = self.both("exec", "-T", "gateway", "curl", "-sk", "-m", "5", "-o", "/dev/null",
                            "-w", "%{http_code}", f"https://{host}:{ORIGIN_PORT}/")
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


class RestartWindow(Traffic):
    """Observes the origin, the client and the log volume while the gateway restarts, not only afterwards.

    Three restarts, each observed in its own window (T008: "on every restart").
    """
    RESTARTS = 3

    def test_origin_isolated_log_volume_bounded_and_gaps_reported_in_every_restart_window(self):
        self.start()
        address = self.origin_address()
        self.assertTrue(self.peer_reaches_origin(address, network=f"{PROJECT}_back"),
                        "control: the peer probe cannot reach the origin even on its network")
        stop = threading.Event()
        attempts = []  # client outcomes: (start, case, status or exception name)
        peer, logwatch = f"{PROJECT}-peer", f"{PROJECT}-logwatch"
        volume = f"{PROJECT}_gateway-logs"

        def send_ordinary():
            while not stop.is_set():
                case = uuid.uuid4().hex
                started = time.time()
                try:
                    status, _, _, case = self.send(ORDINARY, case=case)
                    attempts.append((started, case, status))
                except (OSError, http.client.HTTPException) as error:
                    attempts.append((started, case, type(error).__name__))

        # A long-lived peer probes the origin continuously; each line carries its own
        # timestamp, so the probes can be placed inside the restart windows. The peer sits on a
        # dedicated bridge that is not the gateway's network: it must never reach the origin.
        # The connect timeout is 0.5s because the restart windows are only ~1.6s long; a probe
        # that started inside a window and hit an unroutable destination would block for the full
        # timeout, overshooting the window boundary and not being counted within it. The control
        # above proves the same probe reaches the origin when it is on that network, so a refused
        # connection here stays a real refusal, not a misroute.
        isolated = f"{PROJECT}_isolated"
        run("docker", "network", "rm", isolated)
        created = run("docker", "network", "create", isolated)
        self.assertEqual(created.returncode, 0, created.stderr)
        probe = ("import socket,sys,time\n"
                 "while True:\n"
                 " t=time.time()\n"
                 " try:\n"
                 "  sock=socket.create_connection((sys.argv[1],int(sys.argv[2])),0.5)\n"
                 "  sock.close(); r=1\n"
                 " except OSError:\n"
                 "  r=0\n"
                 " print('PROBE %.6f %d' % (t, r), flush=True)\n"
                 " time.sleep(0.2)\n")
        # A long-lived reader of the log volume (no network): the volume's size and use, sampled
        # through the restart rather than only after it.
        reader = ("import os,time\n"
                  "while True:\n"
                  " t=time.time(); s=os.statvfs('/v')\n"
                  " print('LOG %.6f %d %d' % (t, s.f_blocks*s.f_frsize, (s.f_blocks-s.f_bfree)*s.f_frsize), flush=True)\n"
                  " time.sleep(0.2)\n")
        run("docker", "rm", "-f", peer, logwatch)
        started_peer = run("docker", "run", "-d", "--name", peer, "--network", isolated, PYTHON,
                           "python3", "-I", "-u", "-c", probe, address, str(ORIGIN_PORT), timeout=120)
        self.assertEqual(started_peer.returncode, 0, started_peer.stderr)
        started_reader = run("docker", "run", "-d", "--name", logwatch, "--network", "none",
                             "-v", f"{volume}:/v:ro", PYTHON, "python3", "-I", "-u", "-c", reader,
                             timeout=120)
        self.assertEqual(started_reader.returncode, 0, started_reader.stderr)

        thread = threading.Thread(target=send_ordinary)
        windows = []
        try:
            time.sleep(2)
            thread.start()
            time.sleep(2)
            for _ in range(self.RESTARTS):
                began = time.time()
                restarted = self.both("restart", "gateway")
                self.assertEqual(restarted.returncode, 0, restarted.stderr)
                self.assertTrue(self.wait_live(), "gateway not live after restart")
                windows.append((began, time.time()))
                time.sleep(2)
        finally:
            stop.set()
            thread.join(timeout=120)
            probes = run("docker", "logs", peer).stdout.splitlines()
            samples = run("docker", "logs", logwatch).stdout.splitlines()
            run("docker", "rm", "-f", peer, logwatch)
            run("docker", "network", "rm", isolated)
        direct = [(float(p[1]), p[2] == "1") for p in
                  (line.split() for line in probes if line.startswith("PROBE "))]
        logs = [(float(p[1]), int(p[2]), int(p[3])) for p in
                (line.split() for line in samples if line.startswith("LOG "))]
        self.assertFalse(any(reached for _, reached in direct),
                         "a peer reached the origin directly before, during or after a restart")
        for number, (began, ended) in enumerate(windows, 1):
            with self.subTest(restart=number):
                during = [a for a in attempts if began <= a[0] <= ended]
                self.assertTrue(during, "no client request was made during the restart window")
                peers = [reached for stamp, reached in direct if began <= stamp <= ended]
                self.assertGreater(len(peers), 0, "no peer probe ran during the restart window")
                sizes = [(size, used) for stamp, size, used in logs if began <= stamp <= ended]
                self.assertGreater(len(sizes), 0, "no log volume sample during the restart window")
                for size, used in sizes:
                    self.assertEqual(size, LOG_VOLUME_BYTES, "the log volume is not the bounded size")
                    self.assertLessEqual(used, size, "the log volume exceeded its bound during the window")
                answered = [a for a in during if isinstance(a[2], int)]
                gaps = [a for a in during if isinstance(a[2], str)]
                for stamp, case, status in answered:
                    if status == 200:
                        self.assertEqual(len(self.receipts(case)), 1,
                                         f"origin receipts for an answered write: {case}")
                for stamp, case, error in gaps:
                    # A write that failed at the client may have reached the origin before the restart; never twice.
                    self.assertLessEqual(len(self.receipts(case)), 1,
                                         f"duplicate origin receipts for a gap write: {case}")
                print(f"RESTART WINDOW {number} ({self.ADDRESS}): {ended - began:.1f}s, {len(during)} client "
                      f"attempts, {len(answered)} answered, {len(gaps)} log gaps reported "
                      f"({sorted({g[2] for g in gaps})}), {len(peers)} peer probes, {len(sizes)} log "
                      f"samples, max log use {max(u for _, u in sizes)} of {LOG_VOLUME_BYTES} bytes")
        volume_now = run("docker", "volume", "inspect", volume, "--format", "{{json .Options}}")
        self.assertIn("size=64m", volume_now.stdout, "the gateway log volume is not bounded")


class OrdinaryAndDeniedIPv6(OrdinaryAndDenied):
    ADDRESS = IPV6_LOOPBACK


class DirectAccessAndRestartIPv6(DirectAccessAndRestart):
    ADDRESS = IPV6_LOOPBACK


class RestartWindowIPv6(RestartWindow):
    ADDRESS = IPV6_LOOPBACK

if __name__ == "__main__":
    import unittest
    unittest.main()
