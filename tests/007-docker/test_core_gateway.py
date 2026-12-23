"""007 T003 · DCK-01: the Core stack starts only the gateway, and missing inputs prevent exposure.

Isolated Docker integration test. Project name openwaf-007-test, loopback only.
Needs Docker with Compose, OpenSSL and the 002 gateway image; an absence is an
error, never a skip. Every negative case runs only after the positive control
has shown the gateway live with the same procedure, so a refusal cannot pass
merely because nothing started.

Run: python3 -m unittest -v tests/007-docker/test_core_gateway.py
"""
import json
import os
import shutil
import socket
import ssl
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
TOOL = ROOT / "deploy/docker/openwaf_docker.py"
PROJECT = "openwaf-007-test"
PINNED_GATEWAY = ("ghcr.io/coreruleset/modsecurity-crs@sha256:"
                  "f53985c6fe56a4fc93abd6cb3c4f0753b5c8c9c469445b72dbf50c7f26195ad1")
HOSTNAME = "www.example.org"
sys.path.insert(0, str(ROOT / "deploy/gateway/validation"))
sys.path.insert(0, str(ROOT / "deploy/gateway/tls"))
sys.path.insert(0, str(ROOT / "deploy/gateway/upstream"))


def run(*command, timeout=900, env=None):
    return subprocess.run(command, capture_output=True, text=True, timeout=timeout, env=env)


def require(tool):
    if shutil.which(tool) is None:
        raise RuntimeError(f"required tool missing: {tool} (an error, not a skip)")


class Harness(unittest.TestCase):
    """Synthetic authority, site certificate, signing key and a site declaration.

    ADDRESS is the loopback listener the tests use: 127.0.0.1 for IPv4, ::1 for IPv6
    (the IPv6 cases run inside the disposable replica, see docs/test-vm.md).
    """
    ADDRESS = "127.0.0.1"

    @classmethod
    def setUpClass(cls):
        for tool in ("docker", "openssl"):
            require(tool)
        if not TOOL.is_file():
            raise AssertionError(f"007 Core first-run tool missing: {TOOL.relative_to(ROOT)}")

    def setUp(self):
        self.dir = Path(tempfile.mkdtemp(prefix="openwaf-007-"))
        self.secrets = self.dir / "secrets"
        (self.secrets / "tls").mkdir(parents=True)
        (self.secrets / "trust").mkdir(parents=True)
        self.state = self.dir / "state"
        self.out = self.dir / "out"
        self.issue_material()
        self.bundle = self.build_bundle()
        # The approved Core Rule Set, staged from the pinned image (002 stage.py), read by
        # activation and mounted by the gateway. Its path is passed to both through the environment.
        self.upstream = self.dir / "upstream"
        import stage  # 002 product code: copies the rule set out of the pinned image
        stage.stage(self.upstream)
        self.saved_upstream = os.environ.get("OPENWAF_UPSTREAM_RULES")
        os.environ["OPENWAF_UPSTREAM_RULES"] = str(self.upstream)

    def tearDown(self):
        run("docker", "compose", "-p", PROJECT, "down", "--volumes", "--remove-orphans",
            "--timeout", "3")
        if self.saved_upstream is None:
            os.environ.pop("OPENWAF_UPSTREAM_RULES", None)
        else:
            os.environ["OPENWAF_UPSTREAM_RULES"] = self.saved_upstream
        shutil.rmtree(self.dir, ignore_errors=True)

    def openssl(self, *args):
        done = run("openssl", *args)
        if done.returncode:
            raise RuntimeError(done.stderr)
        return done

    def issue_material(self):
        ca = self.dir / "ca"
        self.openssl("req", "-x509", "-newkey", "rsa:2048", "-nodes", "-days", "2",
                     "-subj", "/CN=synthetic authority", "-addext", "keyUsage=critical,keyCertSign",
                     "-keyout", f"{ca}.key", "-out", f"{ca}.crt")
        stem = self.secrets / "tls" / "site-cert"
        ext = self.dir / "site.ext"
        ext.write_text(f"subjectAltName=DNS:{HOSTNAME}\nextendedKeyUsage=serverAuth\n"
                       "basicConstraints=CA:FALSE\nauthorityKeyIdentifier=keyid\n")
        self.openssl("req", "-newkey", "rsa:2048", "-nodes", "-subj", f"/CN={HOSTNAME}",
                     "-keyout", f"{stem}.key", "-out", f"{stem}.csr")
        self.openssl("x509", "-req", "-days", "2", "-in", f"{stem}.csr", "-CA", f"{ca}.crt",
                     "-CAkey", f"{ca}.key", "-CAcreateserial",
                     "-extfile", ext, "-out", f"{stem}.crt")
        shutil.copy(f"{ca}.crt", self.secrets / "trust" / "origin-ca.crt")
        self.key, self.pub = self.dir / "sign.key", self.dir / "sign.pub"
        self.openssl("genpkey", "-algorithm", "ed25519", "-out", str(self.key))
        self.openssl("pkey", "-in", str(self.key), "-pubout", "-out", str(self.pub))

    def build_bundle(self):
        """A signed bundle from the repository's baseline sources (no test-only rules)."""
        import bundle  # 002 product code: builds and signs a policy bundle
        folder = self.dir / "bundles" / "baseline-b1"
        bundle.build(folder, [ROOT / "policies/gateway/baseline"], "baseline", "b1", self.key,
                     approver="synthetic-approver", approved_at="2026-12-01T00:00:00Z")
        return folder

    def site_declaration(self, **changes):
        """The canonical site 1.0.0 document; changes remove or alter one required input."""
        document = json.loads((ROOT / "tests/007-docker/expected/site-valid.json").read_text())
        site = document["sites"][0]
        site["hostname"] = HOSTNAME
        for key, value in changes.items():
            if value is None:
                site.pop(key, None)
            else:
                site[key] = value
        path = self.dir / "site.json"
        path.write_text(json.dumps(document, indent=2))
        return path

    def first_run(self, site, bundles=None, drop_trust=False):
        if drop_trust:
            (self.secrets / "trust" / "origin-ca.crt").unlink()
        command = ["python3", "-I", str(TOOL), "first-run", "--variant", "core",
                   "--site", str(site), "--secrets", str(self.secrets),
                   "--public-key", str(self.pub), "--state", str(self.state),
                   "--out", str(self.out), "--public-ip", self.ADDRESS, "--gid", str(os.getgid())]
        for folder in (bundles if bundles is not None else [self.bundle]):
            command += ["--bundle", str(folder)]
        return run(*command)

    def compose(self, *args, timeout=900):
        return run("docker", "compose", "-p", PROJECT, "-f", str(self.out / "compose.core.yaml"),
                   *args, timeout=timeout, env={"PATH": "/usr/bin:/bin:/usr/local/bin",
                                                "HOME": "/nonexistent",
                                                "OPENWAF_PUBLIC_IP": self.ADDRESS})

    def wait_live(self, seconds=90):
        """Poll until the loopback listener answers; a start that never answers is a failure."""
        deadline = time.monotonic() + seconds
        while time.monotonic() < deadline:
            if self.tls_answers():
                return True
            time.sleep(1)
        return False

    def running_services(self):
        done = self.compose("ps", "--services", "--status", "running")
        return set(done.stdout.split())

    def tls_answers(self):
        """True only if the loopback listener completes a TLS handshake for the site name."""
        try:
            raw = socket.create_connection((self.ADDRESS, 443), timeout=3)
        except OSError:
            return False
        try:
            context = ssl.create_default_context(cafile=str(self.secrets / "trust" / "origin-ca.crt"))
            with context.wrap_socket(raw, server_hostname=HOSTNAME):
                return True
        except (OSError, ssl.SSLError):
            return False
        finally:
            raw.close()


class CoreStartsOnlyTheGateway(Harness):
    def test_positive_control_starts_only_the_gateway_with_the_pinned_image(self):
        first = self.first_run(self.site_declaration())
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        up = self.compose("up", "-d", "--quiet-pull")
        self.assertEqual(up.returncode, 0, up.stdout + up.stderr)
        self.assertEqual(self.running_services(), {"gateway"})
        inspected = run("docker", "inspect", "--format", "{{.Config.Image}}", f"{PROJECT}-gateway-1")
        self.assertEqual(inspected.stdout.strip(), PINNED_GATEWAY)
        self.assertTrue(self.wait_live(), "gateway did not complete a TLS handshake for the site name")
        ready = self.compose("exec", "-T", "gateway", "curl", "-sf", "http://127.0.0.1:8081/ready")
        self.assertEqual(ready.returncode, 0, ready.stderr)
        served = json.loads(ready.stdout)["release"]
        activated = json.loads((self.state / "current" / "release.json").read_text())["release"]
        self.assertEqual(served, activated, "the gateway serves a release other than the one activated")
        identity = json.loads((self.state / "current" / "identity.json").read_text())
        self.assertIn("baseline", json.dumps(identity), "the expected policy is not in the release")

    def test_rendered_upstream_mount_is_the_set_activation_checked(self):
        # Red until the renderer passes OPENWAF_UPSTREAM_RULES to the model: otherwise the gateway
        # mounts the default /srv path while activation checked the staged set.
        first = self.first_run(self.site_declaration())
        self.assertEqual(first.returncode, 0, first.stdout + first.stderr)
        rendered = json.loads((self.out / "compose.core.yaml").read_text())
        mounts = [v["source"] for v in rendered["services"]["gateway"]["volumes"]
                  if v.get("target") == "/opt/openwaf/upstream"]
        self.assertEqual(mounts, [str(self.upstream)], "the gateway mounts a rule set other than the one checked")

    def test_missing_trust_prevents_exposure(self):
        self.positive_control()
        self.stop_stack()
        self.fresh_deployment()
        refused = self.first_run(self.site_declaration(), drop_trust=True)
        self.assertEqual(refused.returncode, 1, refused.stdout + refused.stderr)
        self.assertIn('"SECRET:', refused.stdout)
        self.assertEqual(self.running_services(), set())
        self.assertFalse(self.tls_answers())

    def test_missing_policy_prevents_exposure(self):
        self.positive_control()
        self.stop_stack()
        self.fresh_deployment()
        refused = self.first_run(self.site_declaration(), bundles=[])
        self.assertEqual(refused.returncode, 1, refused.stdout + refused.stderr)
        self.assertIn('"UNKNOWN_POLICY"', refused.stdout)
        self.assertEqual(self.running_services(), set())
        self.assertFalse(self.tls_answers())

    def test_missing_hostname_prevents_exposure(self):
        self.positive_control()
        self.stop_stack()
        self.fresh_deployment()
        refused = self.first_run(self.site_declaration(hostname=None))
        self.assertEqual(refused.returncode, 1, refused.stdout + refused.stderr)
        self.assertIn('"SCHEMA"', refused.stdout)
        self.assertEqual(self.running_services(), set())
        self.assertFalse(self.tls_answers())

    def positive_control(self):
        """Same procedure with every input present; the negative case is meaningful only after this."""
        first = self.first_run(self.site_declaration())
        self.assertEqual(first.returncode, 0, "positive control failed: " + first.stderr)
        up = self.compose("up", "-d", "--quiet-pull")
        self.assertEqual(up.returncode, 0, up.stderr)
        self.assertTrue(self.wait_live(), "positive control: gateway not live")

    def fresh_deployment(self):
        """A refused case starts from an empty state; reusing the control's state would refuse it as stale."""
        self.state = self.dir / "state-refused"
        self.out = self.dir / "out-refused"

    def stop_stack(self):
        self.compose("down", "--volumes", "--remove-orphans", "--timeout", "3")


if __name__ == "__main__":
    unittest.main()
