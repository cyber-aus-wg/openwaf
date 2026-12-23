"""Disposable Compose project around the real 004 fragment, with synthetic peers.

Needs Docker and OpenSSL; their absence is an error. No port is published and
no real collector or notification endpoint is contacted.
"""
import json
import os
import secrets
import shutil
import subprocess
import tempfile
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
DEPLOY = ROOT / "deploy/monitoring"
IMAGE = "openwaf-004-rsyslog:test"


def run(*command, check=True, **kwargs):
    done = subprocess.run(command, capture_output=True, text=True, timeout=600, **kwargs)
    if check and done.returncode:
        raise RuntimeError(f"{' '.join(command)}\n{done.stdout}\n{done.stderr}")
    return done


def built(*names):
    """Return the fragment's image variables for the project's own images.

    An image already present as openwaf/NAME:local is used by its digest and never
    rebuilt or retagged here: a rebuild would move a tag other work relies on.
    Only a missing image is built, through tools/build-images.sh.
    """
    values, missing = {}, []
    for name in names:
        inspected = run("docker", "image", "inspect", "--format", "{{index .RepoDigests 0}}",
                        f"openwaf/{name}:local", check=False)
        if inspected.returncode == 0 and inspected.stdout.strip():
            # The digest is what the composition policy requires; the tag may move under us.
            values[f"OPENWAF_{name.upper()}_IMAGE"] = inspected.stdout.strip()
        else:
            missing.append(name)
    if missing:
        lines = run(str(ROOT / "tools/build-images.sh"), *missing).stdout.splitlines()
        values.update(dict(line.removeprefix("export ").split("=", 1) for line in lines))
    return values


def wait_for(condition, seconds=40, what="condition"):
    deadline = time.monotonic() + seconds
    while True:
        value = condition()
        if value:
            return value
        if time.monotonic() > deadline:
            raise AssertionError(f"timed out waiting for {what}")
        time.sleep(1)


def authority(folder, name):
    run("openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2", "-subj", f"/CN={name}",
        "-addext", "keyUsage=critical,keyCertSign", "-keyout", str(folder / f"{name}.key"),
        "-out", str(folder / f"{name}.crt"))


def leaf(folder, ca, name, host, usage):
    ext = folder / f"{name}.ext"
    ext.write_text(f"subjectAltName=DNS:{host}\nextendedKeyUsage={usage}\nbasicConstraints=CA:FALSE\n"
                   "authorityKeyIdentifier=keyid\n")
    run("openssl", "req", "-newkey", "rsa:2048", "-nodes", "-subj", f"/CN={host}",
        "-keyout", str(folder / f"{name}.key"), "-out", str(folder / f"{name}.csr"))
    run("openssl", "x509", "-req", "-days", "2", "-in", str(folder / f"{name}.csr"), "-extfile", str(ext),
        "-CA", str(folder / f"{ca}.crt"), "-CAkey", str(folder / f"{ca}.key"), "-CAcreateserial",
        "-out", str(folder / f"{name}.crt"))


class Rig:
    def __init__(self, project, peer="collector.example.test", peer_ca="ca", queue_messages=1000,
                 queue_bytes="2m", sources="gateway,identity"):
        self.dir = Path(tempfile.mkdtemp(prefix=f"{project}-"))
        self.dir.chmod(0o755)
        certs = self.dir / "certs"
        site = self.dir / "monitoring"
        for folder in (certs, site, site / "tls", site / "verification", self.dir / "producers",
                       self.dir / "receipts", self.dir / "sink", self.dir / "gateway-logs",
                       self.dir / "gateway-events"):
            folder.mkdir()
            folder.chmod(0o755)
        for name in ("receipts", "sink", "gateway-logs", "gateway-events"):
            (self.dir / name).chmod(0o777)  # written by an unprivileged test container
        for name in ("adapter", "exporter", "prometheus", "grafana"):
            shutil.copytree(DEPLOY / name, site / name)
        authority(certs, "ca")
        authority(certs, "other-ca")
        leaf(certs, "ca", "client", "appliance.example.test", "clientAuth")
        leaf(certs, peer_ca, "server", peer, "serverAuth")
        for name in ("ca.crt", "client.crt", "client.key"):
            shutil.copy(certs / name, site / "tls" / name)
        # Never let an identity mount fall back to a path on the host.
        (self.dir / "identity").mkdir(mode=0o755)
        (self.dir / "identity/configuration.yml").write_text("synthetic-unused\n")
        (self.dir / "identity/configuration.yml").chmod(0o644)
        (site / "grafana/oidc-client-secret").write_text("synthetic-unused\n")
        for path in [*site.rglob("*"), *certs.rglob("*")]:
            path.chmod(0o755 if path.is_dir() else 0o644)
        self.env = {**os.environ, "OPENWAF_SITE": str(self.dir),
                    "OPENWAF_ROOT": str(self.dir), "PRODUCER_LOGS": str(self.dir / "producers"),
                    "GATEWAY_LOGS": str(self.dir / "gateway-logs"),
                    "GATEWAY_EVENTS": str(self.dir / "gateway-events"),
                    **built("exporter", "prometheus", "grafana"),
                    "RIG_DIR": str(self.dir), "RIG_PEERS": str(HERE / "peers"), "OPENWAF_RSYSLOG_IMAGE": IMAGE,
                    "COLLECTOR_HOST": "collector.example.test", "COLLECTOR_PORT": "6514",
                    "COLLECTOR_NAME": "collector.example.test", "QUEUE_MESSAGES": str(queue_messages),
                    "QUEUE_BYTES": queue_bytes, "EXPECTED_SOURCES": sources,
                    "GRAFANA_OIDC_ENABLED": "false", "OIDC_ISSUER": "https://identity.example.test",
                    "ALERT_WEBHOOK_URL": "http://sink.example.test:8080/alert", "ALERT_OWNER": "fixture-owner",
                    "SOURCE_STALE_SECONDS": "30", "VERIFICATION_STALE_SECONDS": "3600",
                    "AUTH_FAILURE_THRESHOLD": "0"}
        # Named volumes outlive an interrupted run, so each rig gets a project of its own.
        # Records left by an earlier run would otherwise be counted as this run's.
        self.project = f"{project}-{secrets.token_hex(3)}"
        self.files = ["-p", self.project, "-f", str(DEPLOY / "compose.yaml"), "-f", str(HERE / "peers.yaml")]

    def compose(self, *args, check=True):
        return run("docker", "compose", *self.files, *args, check=check, env=self.env)

    def start(self, *services):
        run("docker", "build", "-q", "-t", IMAGE, str(DEPLOY / "rsyslog"))
        self.compose("up", "-d", "--quiet-pull", *services)

    def stop(self):
        self.compose("down", "--volumes", "--remove-orphans", check=False)
        if getattr(self, "volume", None):
            run("docker", "volume", "rm", "-f", self.volume, check=False)
        shutil.rmtree(self.dir, ignore_errors=True)

    def add_identity(self, password):
        """The shipped identity service and configuration, with a synthetic user."""
        self.password = password
        identity = self.dir / "identity"
        for folder in (identity / "users", identity / "secrets"):
            folder.mkdir()
        shutil.copy(ROOT / "deploy/identity/configuration.yml", identity)
        (identity / "notifier.yml").write_text("notifier:\n  filesystem:\n    filename: '/state/notification.txt'\n")
        for name in ("session_secret", "storage_key", "reset_secret"):
            (identity / "secrets" / name).write_text(secrets.token_hex(48))
        self.env.update(built("management", "identity"))
        image = self.env["OPENWAF_IDENTITY_IMAGE"]
        digest = run("docker", "run", "--rm", "--network", "none", "--entrypoint", "authelia", image,
                     "crypto", "hash", "generate", "argon2", "--password", password).stdout
        user = {"disabled": False, "displayname": "admin-a", "password": digest.split("Digest: ")[1].strip(),
                "email": "admin-a@openwaf.test", "groups": ["openwaf-admins"]}
        (identity / "users/users.yml").write_text(json.dumps({"users": {"admin-a": user}}))
        for path in [identity, *identity.rglob("*")]:
            path.chmod(0o755 if path.is_dir() else 0o644)
        self.volume = f"{self.files[1]}-identity-state"
        run("docker", "volume", "create", self.volume)
        run("docker", "run", "--rm", "--network", "none", "--user", "0", "-v", f"{self.volume}:/state",
            "--entrypoint", "chown", image, "8000:8000", "/state")
        override = self.dir / "identity.yaml"
        override.write_text(f"volumes:\n  identity-state:\n    name: {self.volume}\n    external: true\n"
                            "networks:\n  identity-egress: {internal: true}\n  management: {internal: true}\n")
        self.env.update(OPENWAF_ROOT=str(self.dir), OPENWAF_PORTAL_HOST="portal.openwaf.test",
                        OPENWAF_PORTAL_URL="https://portal.openwaf.test", OPENWAF_MANAGEMENT_ADDRESS="127.0.0.1",
                        OPENWAF_NTP_ADDRESS="udp://127.0.0.1:123", OPENWAF_SMTP_SENDER="openwaf@openwaf.test",
                        OPENWAF_SMTP_ADDRESS="submission://smtp.openwaf.test:587", OPENWAF_SMTP_USERNAME="openwaf")
        self.files += ["-f", str(ROOT / "deploy/management/compose.yaml"), "-f", str(override)]

    def sign_in(self, user, password):
        """One first-factor attempt, as the management proxy would pass it on."""
        body = json.dumps({"username": user, "password": password, "keepMeLoggedIn": False})
        self.exec("identity", "wget", "-q", "-O", "/dev/null", "--header", "Content-Type: application/json",
                  "--header", "X-Forwarded-Proto: https", "--header", "X-Forwarded-Host: portal.openwaf.test",
                  "--header", "X-Forwarded-For: 192.0.2.7", "--post-data", body,
                  "http://127.0.0.1:9091/auth/api/firstfactor", check=False)

    def emit(self, text, name="gateway.log"):
        path = self.dir / "producers" / name
        with path.open("a") as handle:
            handle.write(text)
        path.chmod(0o644)

    def received(self):
        path = self.dir / "receipts/received.jsonl"
        return [json.loads(line) for line in path.read_text().splitlines()] if path.exists() else []

    def received_ids(self):
        return [record["eventId"] for record in self.received()]

    def alerts(self):
        """Names of alerts the synthetic recipient has been told are firing."""
        path = self.dir / "sink/alerts.jsonl"
        if not path.exists():
            return set()
        return {a["labels"]["alertname"] for line in path.read_text().splitlines()
                for a in json.loads(line)["alerts"] if a["status"] == "firing"}

    def exec(self, service, *command, check=True):
        return self.compose("exec", "-T", service, *command, check=check)

    def record_file(self, name):
        return self.exec("logging", "sh", "-c", f"cat /var/lib/openwaf-logs/{name} 2>/dev/null || true").stdout

    def metrics(self):
        text = self.exec("exporter", "python3", "-I", "-c", "import urllib.request as u;"
                         "print(u.urlopen('http://127.0.0.1:9514/metrics').read().decode())").stdout
        return {line.rsplit(" ", 1)[0]: float(line.rsplit(" ", 1)[1]) for line in text.splitlines() if line}
