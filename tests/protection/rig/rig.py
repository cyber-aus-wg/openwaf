"""Disposable gateway plus origins, driven only through the product commands.

Needs Docker and OpenSSL; their absence is an error, never a skip.
"""
import http.client
import json
import os
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import time
import uuid
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
HERE = Path(__file__).resolve().parent
for folder in ("deploy/gateway/validation", "deploy/gateway/sites", "deploy/gateway/tls", "deploy/gateway/upstream",
               "tools"):
    sys.path.insert(0, str(ROOT / folder))

import activate  # noqa: E402
import bundle  # noqa: E402
import stage  # noqa: E402

HOSTS = {"site-a": "a.example.test", "site-b": "b.example.test"}
MARKER = {"X-OpenWAF-Marker": "synthetic-deny"}


def run(*command, check=True, **kwargs):
    done = subprocess.run(command, capture_output=True, text=True, timeout=600, **kwargs)
    if check and done.returncode:
        raise RuntimeError(f"{' '.join(map(str, command))}\n{done.stdout}\n{done.stderr}")
    return done


class Material:
    """Synthetic authority, certificates and signing key for one run."""

    def __init__(self):
        self.dir = Path(tempfile.mkdtemp(prefix="openwaf-002-"))
        self.dir.chmod(0o755)
        # The approved Core Rule Set, staged from the pinned image for this run only.
        self.upstream = self.dir / "upstream"
        stage.stage(self.upstream)
        self.previous_upstream = os.environ.get("OPENWAF_UPSTREAM_RULES")
        os.environ["OPENWAF_UPSTREAM_RULES"] = str(self.upstream)
        self.secrets = self.dir / "secrets"
        for folder in ("tls", "trust"):
            (self.secrets / folder).mkdir(parents=True)
        self.authority("ca")
        for site, host in HOSTS.items():
            self.issue(self.secrets / "tls" / site, host)
            name = site.replace("site", "origin")
            self.issue(self.dir / name, f"{name}.example.test")
            shutil.copy(self.dir / "ca.crt", self.secrets / "trust" / f"{name}.crt")
        self.key, self.pub = self.dir / "sign.key", self.dir / "sign.pub"
        run("openssl", "genpkey", "-algorithm", "ed25519", "-out", self.key)
        run("openssl", "pkey", "-in", self.key, "-pubout", "-out", self.pub)

    def authority(self, name):
        run("openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2",
            "-subj", f"/CN=fixture-a {name}", "-addext", "keyUsage=critical,keyCertSign",
            "-keyout", self.dir / f"{name}.key", "-out", self.dir / f"{name}.crt")

    def issue(self, stem, host, days="2", authority="ca"):
        ext = Path(f"{stem}.ext")
        ext.write_text(f"subjectAltName=DNS:{host}\nextendedKeyUsage=serverAuth\n"
                       "basicConstraints=CA:FALSE\nauthorityKeyIdentifier=keyid\n")
        run("openssl", "req", "-newkey", "rsa:2048", "-nodes", "-subj", f"/CN={host}",
            "-keyout", f"{stem}.key", "-out", f"{stem}.csr")
        run("openssl", "x509", "-req", "-days", days, "-in", f"{stem}.csr",
            "-CA", self.dir / f"{authority}.crt", "-CAkey", self.dir / f"{authority}.key",
            "-CAcreateserial", "-extfile", ext, "-out", f"{stem}.crt")
        os.chmod(f"{stem}.key", 0o644)          # synthetic, read by unprivileged containers

    def policy(self, name="policy-a", revision="p1", marker=True, extra=(), **changes):
        """Build and sign a bundle from the repository sources."""
        folder = self.dir / "bundles" / f"{name}-{revision}-{uuid.uuid4().hex[:6]}"
        sources = [ROOT / "policies/gateway/baseline"]
        if marker:
            sources.append(ROOT / "policies/gateway/test-only")
        sources += extra
        bundle.build(folder, sources, name, revision, self.key, approver="fixture-approver",
                     approved_at="2026-12-01T00:00:00Z", **changes)
        return folder

    def site(self, site, policy="policy-a", proxies=(), origin=None, body=65536):
        name = origin or site.replace("site", "origin")
        limits = {"bodyBytes": body, "connectSeconds": 2, "readSeconds": 3}
        return {"id": site, "hostname": HOSTS[site], "certificateRef": f"secret:tls/{site}",
                "origin": {"address": f"{name}.example.test", "port": 8443,
                           "expectedName": f"{name}.example.test",
                           "trustRef": f"secret:trust/{name}", "verifyTls": True},
                "trustedProxies": list(proxies), "limits": limits, "policyRef": policy}

    def close(self):
        # Later materials replace the variable; restore the one that was current, so no test
        # reads a folder another test has already removed.
        if os.environ.get("OPENWAF_UPSTREAM_RULES") == str(self.upstream):
            if self.previous_upstream is None:
                os.environ.pop("OPENWAF_UPSTREAM_RULES", None)
            else:
                os.environ["OPENWAF_UPSTREAM_RULES"] = self.previous_upstream
        shutil.rmtree(self.dir, ignore_errors=True)


class Rig(Material):
    def __init__(self, project):
        super().__init__()
        self.project = f"openwaf-002-{project}"
        self.state = self.dir / "state"
        self.env = {**os.environ, "RUN_DIR": str(self.dir), "OPENWAF_STATE": str(self.state),
                    "OPENWAF_PUBLIC_IP": "127.0.0.1", "OPENWAF_GID": str(os.getgid()), "RIG_DIR": str(HERE)}
        self.files = ["-p", self.project, "-f", str(ROOT / "deploy/gateway/compose.yaml"),
                      "-f", str(HERE / "compose.yaml")]
        self.url_port = None

    def compose(self, *args, check=True):
        return run("docker", "compose", *self.files, *args, check=check, env=self.env)

    def activate(self, sites, bundles, revision, expected=None, **options):
        expected = expected or activate.active(self.state)["revision"]
        document = {"schemaVersion": "1.0.0", "revision": revision,
                    "expectedActiveRevision": expected, "sites": sites}
        running = self.url_port is not None
        os.environ.update(self.env)
        return activate.activate(self.state, document, bundles, self.secrets, self.pub,
                                 compose=self.files if running else None,
                                 **{"allow_test_rules": True, **options})

    def start(self):
        self.compose("up", "-d", "--quiet-pull")
        self.url_port = self.port("gateway")
        self.wait_ready()

    def port(self, service):
        return int(self.compose("port", service, "8443").stdout.strip().rsplit(":", 1)[1])

    def wait_ready(self):
        for _ in range(60):
            if self.ready() and all(self.alive(o) for o in ("origin-a", "origin-b")):
                return
            time.sleep(1)
        raise RuntimeError("rig not ready:\n" + self.compose("logs", check=False).stdout[-4000:])

    def alive(self, service):
        return self.compose("exec", "-T", service, "python3", "-I", "-c",
                            "import socket;socket.create_connection(('127.0.0.1',8443),2)",
                            check=False).returncode == 0

    def ready(self):
        done = self.compose("exec", "-T", "gateway", "curl", "-sf", "http://127.0.0.1:8081/ready",
                            check=False)
        return json.loads(done.stdout) if done.returncode == 0 else None

    def stop(self):
        self.compose("down", "--volumes", "--remove-orphans", "--timeout", "3", check=False)
        self.close()

    def request(self, path="/", site="site-a", method="GET", body=None, headers=None, sni=None,
                port=None, timeout=15):
        """One request, no retries. Returns status, headers, body and the case ID."""
        host = HOSTS.get(site, site)
        case = uuid.uuid4().hex
        context = ssl.create_default_context(cafile=str(self.dir / "ca.crt"))
        if sni:
            context.check_hostname = False
        connection = http.client.HTTPSConnection("127.0.0.1", port or self.url_port, timeout=timeout,
                                                 context=context)
        raw = socket.create_connection(("127.0.0.1", port or self.url_port), timeout)
        try:
            connection.sock = context.wrap_socket(raw, server_hostname=sni or host)
            connection.request(method, path, body, {"Host": host, "X-Case-Id": case, **(headers or {})})
            response = connection.getresponse()
            result = response.status, dict(response.getheaders()), response.read(), case
        finally:
            connection.close()
            raw.close()
        time.sleep(0.3)
        return result

    def lines(self, service):
        return self.compose("logs", "--no-log-prefix", service).stdout.splitlines()

    def receipts(self, case, service="origin-a"):
        found = [json.loads(l[8:]) for l in self.lines(service) if l.startswith("RECEIPT ")]
        return [r for r in found if r["test"] == case]

    def dispatches(self):
        return [json.loads(l) for l in self.lines("gateway") if l.startswith('{"event":"dispatch"')]

    def rules(self, request_id):
        found = []
        for line in self.audit_lines():
            if line.startswith('{"transaction"'):
                transaction = json.loads(line)["transaction"]
                if transaction["unique_id"] == request_id:
                    found += [int(m["details"]["ruleId"]) for m in transaction["messages"]]
        return found

    def audit_lines(self):
        """The restricted audit file of the running release."""
        return self.compose("exec", "-T", "gateway", "sh", "-c",
                            "cat /var/log/openwaf/audit.log 2>/dev/null || true").stdout.splitlines()

    def last_dispatch(self, response_headers):
        ident = response_headers["X-Request-Id"]
        found = [d for d in self.dispatches() if d["request_id"] == ident]
        assert len(found) == 1, f"expected one dispatch record, found {found}"
        return found[0]
