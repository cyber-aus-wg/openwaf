#!/usr/bin/env python3
"""A disposable private management stack with synthetic identities.

    rig.py [run COMMAND...]    start, run COMMAND with OPENWAF_E2E_* set, remove

Uses the shipped images, fragment, proxy template and identity configuration.
Test-only differences: enrolment codes go to a file, the state volume is
created here, and addresses are loopback.
"""
import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FRAGMENT = ROOT / "deploy/management/compose.yaml"
HOST = "portal.openwaf.test"
sys.path[:0] = [str(ROOT / "portal"), str(ROOT / "tools")]
import build  # noqa: E402


def run(*command, **options):
    done = subprocess.run(command, capture_output=True, text=True, timeout=600, **options)
    if done.returncode:
        raise RuntimeError(f"{' '.join(map(str, command))}\n{done.stdout}\n{done.stderr}")
    return done.stdout


def free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


class Stack:
    def __enter__(self):
        self.folder = Path(tempfile.mkdtemp(prefix="openwaf-003-"))
        self.folder.chmod(0o755)
        self.project = "openwaf-003-test"
        self.port = free_port()
        self.url = f"https://{HOST}:{self.port}"
        try:
            self._prepare()
            self.compose("up", "-d")
            self._wait()
        except BaseException:
            self.__exit__(None, None, None)
            raise
        return self

    def __exit__(self, *_):
        if hasattr(self, "env"):
            subprocess.run([*self._base(), "down", "--volumes", "--remove-orphans"],
                           env=self.env, capture_output=True, timeout=300)
            subprocess.run(["docker", "volume", "rm", "-f", self.volume], capture_output=True, timeout=60)
        shutil.rmtree(self.folder, ignore_errors=True)

    def _base(self):
        return ["docker", "compose", "-p", self.project, "-f", str(FRAGMENT),
                "-f", str(self.folder / "override.yaml")]

    def compose(self, *arguments):
        return run(*self._base(), *arguments, env=self.env)

    def _prepare(self):
        site = self.folder / "site"
        for part in ("management/tls", "identity/users", "identity/secrets", "portal"):
            (site / part).mkdir(parents=True)
        shutil.copy(ROOT / "deploy/management/nginx.conf.template", site / "management")
        shutil.copy(ROOT / "deploy/identity/configuration.yml", site / "identity")
        (site / "identity/notifier.yml").write_text(
            "notifier:\n  filesystem:\n    filename: '/state/notification.txt'\n")
        self._certificates(site / "management/tls")
        for name in ("session_secret", "storage_key", "reset_secret", "smtp_password"):
            (site / "identity/secrets" / name).write_text(secrets.token_hex(48))
        self.password = secrets.token_urlsafe(24)
        self.site = site
        lines = run(str(ROOT / "tools/build-images.sh"), "management", "identity").splitlines()
        built = dict(line.removeprefix("export ").split("=", 1) for line in lines)
        self.images = {"identity": built["OPENWAF_IDENTITY_IMAGE"]}
        self.write_users({"admin-a": ["openwaf-admins"], "user-a": ["staff"]})
        self._portal(site / "portal")
        for path in [site, *site.rglob("*")]:
            if not path.is_symlink():
                path.chmod(0o755 if path.is_dir() else 0o644)
        self.volume = f"{self.project}-state"
        (self.folder / "override.yaml").write_text(
            f"volumes:\n  identity-state:\n    name: {self.volume}\n    external: true\n")
        self.env = {k: v for k, v in os.environ.items() if not k.startswith("OPENWAF_")}
        self.env.update(built)
        self.env.update(OPENWAF_ROOT=str(site), OPENWAF_PORTAL_HOST=HOST, OPENWAF_PORTAL_URL=self.url,
                        OPENWAF_MANAGEMENT_ADDRESS="127.0.0.1", OPENWAF_MANAGEMENT_PORT=str(self.port),
                        OPENWAF_NTP_ADDRESS="udp://127.0.0.1:123", OPENWAF_SMTP_SENDER="openwaf@openwaf.test",
                        OPENWAF_SMTP_ADDRESS="submission://smtp.openwaf.test:587", OPENWAF_SMTP_USERNAME="openwaf")
        config = json.loads(run("docker", "compose", "-f", str(FRAGMENT), "config", "--format", "json", env=self.env))
        self.images = {name: service["image"] for name, service in config["services"].items()}
        run("docker", "volume", "create", self.volume)
        run("docker", "run", "--rm", "--network", "none", "--user", "0", "-v", f"{self.volume}:/state",
            "--entrypoint", "chown", self.images["management"], "8000:8000", "/state")

    def _certificates(self, folder):
        ca_key, ca = self.folder / "ca.key", self.folder / "ca.crt"
        self.ca = ca
        run("openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "1", "-keyout", ca_key,
            "-out", ca, "-subj", "/CN=Synthetic test CA")
        request, extensions = self.folder / "portal.csr", self.folder / "san.cnf"
        extensions.write_text(f"subjectAltName=DNS:{HOST}\nextendedKeyUsage=serverAuth\n")
        run("openssl", "req", "-newkey", "rsa:2048", "-nodes", "-keyout", folder / "portal.key",
            "-out", request, "-subj", f"/CN={HOST}")
        run("openssl", "x509", "-req", "-in", request, "-CA", ca, "-CAkey", ca_key, "-CAcreateserial",
            "-days", "1", "-extfile", extensions, "-out", folder / "portal.crt")
        public = run("openssl", "x509", "-in", folder / "portal.crt", "-pubkey", "-noout")
        der = subprocess.run(["openssl", "pkey", "-pubin", "-outform", "der"], input=public.encode(),
                             capture_output=True, check=True).stdout
        digest = subprocess.run(["openssl", "dgst", "-sha256", "-binary"], input=der,
                                capture_output=True, check=True).stdout
        self.spki = __import__("base64").b64encode(digest).decode()

    def write_users(self, groups):
        if not hasattr(self, "hash"):
            image = self.images["identity"]
            output = run("docker", "run", "--rm", "--network", "none", "--entrypoint", "authelia", image,
                         "crypto", "hash", "generate", "argon2", "--password", self.password)
            self.hash = output.split("Digest: ")[1].strip()
        users = {"users": {name: {"disabled": False, "displayname": name, "password": self.hash,
                                  "email": f"{name}@openwaf.test", "groups": member}
                           for name, member in groups.items()}}
        build.write_json(self.site / "identity/users/users.yml", users)  # JSON is valid YAML
        (self.site / "identity/users/users.yml").chmod(0o644)

    def _portal(self, out):
        publish = self.folder / "web"
        run("dotnet", "publish", str(ROOT / "src/CyberAus.OpenWAF.Web"), "-c", "Release", "-o", str(publish))
        docs = self.folder / "docs"
        build.copy_tree(ROOT / "docs/administration", docs)
        fixtures = ROOT / "tests/administration/fixtures/valid"
        build.copy_tree(fixtures / "guides", docs)
        metadata = json.loads((ROOT / "portal/data/components.json").read_text())
        metadata["extension"] = json.loads((fixtures / "extension-metadata.json").read_text())
        inventory = json.loads((ROOT / "tests/administration/fixtures/valid/inventory-release-a.json").read_text())
        build.publish(inventory, metadata, docs, out, {"extension.openwaf.test"}, publish / "wwwroot")

    def curl(self, path, *arguments, host=HOST, address="127.0.0.1"):
        """Return (curl exit code, HTTP status, response headers and body)."""
        done = subprocess.run(
            ["curl", "-sS", "-i", "--max-time", "20", "--cacert", str(self.ca), "--noproxy", "*",
             "--resolve", f"{host}:{self.port}:{address}", "-w", "\n%{http_code}", *arguments,
             f"https://{host}:{self.port}{path}"], capture_output=True, text=True, timeout=60)
        body, _, status = done.stdout.rpartition("\n")
        return done.returncode, int(status or 0), body

    def _wait(self):
        deadline = time.monotonic() + 90
        while time.monotonic() < deadline:
            if self.curl("/auth/api/health")[1] == 200:
                return
            time.sleep(1)
        raise RuntimeError("identity service did not become ready\n" + self.compose("logs", "--no-color"))


def main(argv):
    if not argv or argv[0] != "run":
        print(__doc__, file=sys.stderr)
        return 2
    with Stack() as stack:
        env = {**os.environ, "OPENWAF_E2E_URL": stack.url, "OPENWAF_E2E_SPKI": stack.spki,
               "OPENWAF_E2E_PASSWORD": stack.password, "OPENWAF_E2E_SITE": str(stack.site),
               "OPENWAF_E2E_PROJECT": stack.project, "OPENWAF_E2E_ROOT": str(ROOT)}
        code = subprocess.run(argv[1:], env=env).returncode
        if code:
            print(stack.compose("logs", "--no-color", "--tail", "40"))
        return code


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
