"""Wave 0: the packaged gateway image behaves as the design requires.

Needs Docker and OpenSSL; their absence is an error, never a skip. Uses a
disposable Compose project, synthetic certificates and loopback only.
"""
import json
import os
import shutil
import ssl
import subprocess
import tempfile
import time
import unittest
import urllib.error
import urllib.request
from pathlib import Path

HERE = Path(__file__).resolve().parent


def run(*command, check=True, **kwargs):
    done = subprocess.run(command, capture_output=True, text=True, timeout=600, **kwargs)
    if check and done.returncode:
        raise RuntimeError(f"{' '.join(command)}\n{done.stdout}\n{done.stderr}")
    return done


def certificate(folder, name, host):
    """Issue a leaf certificate for host from the run's private authority."""
    ext = folder / f"{name}.ext"
    ext.write_text(f"subjectAltName=DNS:{host}\nextendedKeyUsage=serverAuth\n"
                   "basicConstraints=CA:FALSE\nauthorityKeyIdentifier=keyid\n")
    run("openssl", "req", "-newkey", "rsa:2048", "-nodes", "-subj", f"/CN={host}",
        "-keyout", str(folder / f"{name}.key"), "-out", str(folder / f"{name}.csr"))
    run("openssl", "x509", "-req", "-days", "2", "-in", str(folder / f"{name}.csr"),
        "-CA", str(folder / "ca.crt"), "-CAkey", str(folder / "ca.key"), "-CAcreateserial",
        "-extfile", str(ext), "-out", str(folder / f"{name}.crt"))
    # Synthetic, per-run keys that the unprivileged containers must read.
    (folder / f"{name}.key").chmod(0o644)


class Gateway:
    def __init__(self, origin_host):
        self.dir = Path(tempfile.mkdtemp(prefix="openwaf-packaged-"))
        self.dir.chmod(0o755)
        run("openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2",
            "-subj", "/CN=fixture-a test authority", "-addext", "keyUsage=critical,keyCertSign",
            "-keyout", str(self.dir / "ca.key"), "-out", str(self.dir / "ca.crt"))
        certificate(self.dir, "gateway", "localhost")
        certificate(self.dir, "origin", origin_host)
        (self.dir / "plugins").mkdir(mode=0o755)
        shutil.copy(HERE / "marker-before.conf", self.dir / "plugins/openwaf-marker-before.conf")
        self.env = {**os.environ, "RUN_DIR": str(self.dir)}
        self.tls = ssl.create_default_context(cafile=str(self.dir / "ca.crt"))
        self.sequence = 0

    def compose(self, *args, check=True):
        return run("docker", "compose", "-f", str(HERE / "compose.yaml"), *args,
                   check=check, env=self.env)

    def start(self):
        self.compose("up", "-d", "--quiet-pull")
        port = self.compose("port", "gateway", "8443").stdout.strip().rsplit(":", 1)[1]
        self.url = f"https://localhost:{port}"
        for _ in range(60):
            try:
                if urllib.request.urlopen(self.url + "/healthz", context=self.tls, timeout=2).status == 200:
                    break
            except OSError:
                time.sleep(1)
        else:
            raise RuntimeError("gateway not ready:\n" + self.logs("gateway"))
        for _ in range(30):
            if self.compose("exec", "-T", "origin", "python3", "-I", "-c",
                            "import socket;socket.create_connection(('127.0.0.1',8443),2)",
                            check=False).returncode == 0:
                return
            time.sleep(1)
        raise RuntimeError("origin not ready:\n" + self.logs("origin"))

    def stop(self):
        self.compose("down", "--volumes", "--remove-orphans", check=False)
        shutil.rmtree(self.dir, ignore_errors=True)

    def write(self, marker=None):
        self.sequence += 1
        ident = f"request-{self.sequence}"
        headers = {"Content-Type": "application/json", "X-Request-Id": ident, "User-Agent": "openwaf-check"}
        if marker:
            headers["X-OpenWAF-Marker"] = marker
        request = urllib.request.Request(self.url + "/items", b'{"name":"synthetic"}', headers, method="POST")
        try:
            status = urllib.request.urlopen(request, context=self.tls, timeout=20).status
        except urllib.error.HTTPError as error:
            status = error.code
            error.close()
        time.sleep(0.5)
        return ident, status

    def logs(self, service):
        return self.compose("logs", "--no-log-prefix", service, check=False).stdout

    def receipts(self, ident):
        return self.logs("origin").splitlines().count(f"RECEIPT {ident}")

    def upstream(self, ident):
        lines = [l for l in self.logs("gateway").splitlines() if l.startswith(f"DISPATCH id={ident} ")]
        assert len(lines) == 1, f"expected one dispatch record for {ident}, found {lines}"
        return lines[0].split("upstream=", 1)[1]

    def rules(self, ident):
        found = []
        for line in self.logs("gateway").splitlines():
            if line.startswith('{"transaction"'):
                transaction = json.loads(line)["transaction"]
                if transaction["request"]["headers"].get("X-Request-Id") == ident:
                    found += [m["details"]["ruleId"] for m in transaction["messages"]]
        return found


class Packaged(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.gateway = Gateway("origin.example.test")
        cls.addClassCleanup(cls.gateway.stop)
        cls.gateway.start()

    def allowed_once(self):
        ident, status = self.gateway.write()
        self.assertEqual(status, 200)
        self.assertEqual(self.gateway.receipts(ident), 1)
        self.assertNotEqual(self.gateway.upstream(ident), "-")

    def denied_never(self):
        ident, status = self.gateway.write("synthetic-deny")
        self.assertEqual(status, 403)
        self.assertIn("100001", self.gateway.rules(ident))
        self.assertEqual(self.gateway.upstream(ident), "-")
        self.allowed_once()  # the origin was live when the denial was not received
        self.assertEqual(self.gateway.receipts(ident), 0)

    def test_1_allow_deny_allow(self):
        self.allowed_once()
        self.denied_never()

    def test_2_broken_rules_are_refused_and_the_active_policy_stays(self):
        broken = self.gateway.dir / "plugins/openwaf-marker-before.conf"
        good = broken.read_text()
        self.addCleanup(broken.write_text, good)
        broken.write_text('SecRule REQUEST_HEADERS:X-OpenWAF-Marker "@streq x" "id:100001,phase:1,pass,nosuchaction"\n')
        check = self.gateway.compose("exec", "-T", "gateway", "nginx", "-t", check=False)
        self.assertNotEqual(check.returncode, 0)
        self.assertIn("openwaf-marker-before.conf", check.stderr)
        self.gateway.compose("exec", "-T", "gateway", "nginx", "-s", "reload", check=False)
        time.sleep(2)
        self.denied_never()

    def test_2b_a_misspelt_operator_is_not_caught_by_the_syntax_test(self):
        """Known gap: validation must prove behaviour, not only that rules load."""
        rules = self.gateway.dir / "plugins/openwaf-marker-before.conf"
        good = rules.read_text()
        self.addCleanup(rules.write_text, good)
        rules.write_text(good.replace("@streq", "@streqq"))
        check = self.gateway.compose("exec", "-T", "gateway", "nginx", "-t", check=False)
        self.assertEqual(check.returncode, 0, "the engine now rejects it; revisit the 002 validator note")

    def test_3_only_the_gateway_tls_port_is_published_on_loopback(self):
        containers = [json.loads(l) for l in self.gateway.compose("ps", "--format", "json").stdout.splitlines()]
        published = [(c["Service"], p["URL"], p["TargetPort"]) for c in containers
                     for p in c["Publishers"] or [] if p["PublishedPort"]]
        self.assertEqual(published, [("gateway", "127.0.0.1", 8443)])

    def test_4_component_versions(self):
        def gateway(script):
            return self.gateway.compose("exec", "-T", "gateway", "sh", "-c", script).stdout
        found = gateway("nginx -v 2>&1; ls /usr/local/modsecurity/lib; "
                        "grep -m1 -o \"ver:'OWASP_CRS/[0-9.]*\" /opt/owasp-crs/rules/REQUEST-901-INITIALIZATION.conf; "
                        "grep -a -m1 -o 'ModSecurity-nginx v[0-9.]*' /etc/nginx/modules/ngx_http_modsecurity_module.so")
        for wanted in ("nginx/1.30.9", "libmodsecurity.so.3.0.18", "OWASP_CRS/4.25.2", "ModSecurity-nginx v1.0.5"):
            self.assertIn(wanted, found)


class WrongOriginIdentity(unittest.TestCase):
    def test_a_certificate_for_another_name_is_never_sent_the_request(self):
        gateway = Gateway("other.example.test")
        self.addCleanup(gateway.stop)
        gateway.start()
        ident, status = gateway.write()
        self.assertEqual(status, 502)
        self.assertEqual(gateway.receipts(ident), 0)
        self.assertIn("upstream SSL certificate does not match",
                      gateway.compose("logs", "--no-log-prefix", "gateway").stdout
                      + gateway.compose("logs", "--no-log-prefix", "gateway").stderr)


if __name__ == "__main__":
    unittest.main()
