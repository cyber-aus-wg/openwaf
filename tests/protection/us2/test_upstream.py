"""Upstream Core Rule Set: staged, verified and mounted read-only (008 input, review H-13 row 10).

Covers the staging tool, the activation refusals for a missing or altered
staged set, the compose mount's declaration and the gateway's inability to
write it. The live cases use the real gateway fragment and the pinned image;
their absence is an error, never a skip.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
import unittest.mock
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "rig"))
from rig import ROOT, Material, Rig, run  # noqa: E402

sys.path.insert(0, str(ROOT / "deploy/gateway/upstream"))
sys.path.insert(0, str(ROOT / "deploy/gateway/validation"))
import stage  # noqa: E402
import activate  # noqa: E402

MOUNT = "/opt/openwaf/upstream"
RULE_FILES = 27            # *.conf files in the CRS 4.25.3 release of the pinned image


class Staging(unittest.TestCase):
    """stage.py copies the pinned release out of the image and records what it copied."""

    @classmethod
    def setUpClass(cls):
        cls.dir = Path(tempfile.mkdtemp(prefix="openwaf-002-stage-"))
        cls.addClassCleanup(shutil.rmtree, cls.dir, True)
        cls.out = cls.dir / "upstream"
        cls.staged = stage.stage(cls.out)

    def test_stages_the_approved_release_with_a_manifest(self):
        manifest = json.loads((self.out / "MANIFEST.json").read_text())
        self.assertEqual(manifest["crsVersion"], "4.25.3")
        self.assertEqual(manifest["image"], stage.IMAGE)
        self.assertTrue((self.out / "crs-setup.conf").is_file())
        self.assertEqual(len(list((self.out / "rules").glob("*.conf"))), RULE_FILES)

    def test_manifest_matches_every_staged_file(self):
        manifest = json.loads((self.out / "MANIFEST.json").read_text())
        found = {p.relative_to(self.out).as_posix() for p in self.out.rglob("*")
                 if p.is_file() and p.name != "MANIFEST.json"}
        self.assertEqual(set(manifest["files"]), found)
        for name, digest in manifest["files"].items():
            self.assertEqual("sha256:" + hashlib.sha256((self.out / name).read_bytes()).hexdigest(), digest)

    def test_refuses_a_folder_that_is_not_empty(self):
        busy = self.dir / "busy"
        busy.mkdir()
        (busy / "keep.txt").write_text("not ours")
        with self.assertRaises(RuntimeError):
            stage.stage(busy)
        self.assertEqual((busy / "keep.txt").read_text(), "not ours")


class StageCommandLine(unittest.TestCase):
    """`stage.py --help` prints usage and writes nothing (defect: it staged into a folder named --help)."""

    def test_help_prints_usage_and_stages_nothing(self):
        work = Path(tempfile.mkdtemp(prefix="openwaf-002-help-"))
        self.addCleanup(shutil.rmtree, work, True)
        for flag in ("--help", "-h"):
            with self.subTest(flag=flag):
                result = subprocess.run(
                    [sys.executable, str(ROOT / "deploy/gateway/upstream/stage.py"), flag],
                    cwd=work, capture_output=True, text=True, timeout=120)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertIn("stage.py OUT_DIR", result.stdout + result.stderr)
                self.assertEqual(sorted(p.name for p in work.iterdir()), [],
                                 "nothing may be created in the working folder")


class Refusals(unittest.TestCase):
    """The validator refuses a missing or altered upstream set before anything changes."""

    @classmethod
    def setUpClass(cls):
        cls.material = Material()
        cls.addClassCleanup(cls.material.close)

    def test_missing_manifest_is_refused(self):
        empty = self.material.dir / "no-manifest"
        empty.mkdir()
        self.assertEqual(activate.upstream_check(empty), ["UPSTREAM_MISSING:no staged manifest"])

    def test_altered_file_is_refused(self):
        altered = self.material.dir / "altered"
        shutil.copytree(self.material.upstream, altered)
        target = next((altered / "rules").glob("REQUEST-9*.conf"))
        target.write_text(target.read_text() + "\n# synthetic change\n")
        self.assertEqual(activate.upstream_check(altered), [f"UPSTREAM_CHANGED:rules/{target.name}"])

    def test_intact_release_is_accepted(self):
        self.assertEqual(activate.upstream_check(self.material.upstream), [])

    def test_activation_refuses_when_the_upstream_set_is_absent(self):
        m = self.material
        state = m.dir / "state-absent"
        document = {"schemaVersion": "1.0.0", "revision": "u-absent", "expectedActiveRevision": "none",
                    "sites": [m.site("site-a")]}
        with unittest.mock.patch.dict(os.environ, {"OPENWAF_UPSTREAM_RULES": str(m.dir / "absent")}):
            result = activate.activate(state, document, [m.policy()], m.secrets, m.pub, allow_test_rules=True)
        self.assertEqual(result["result"], "rejected")
        self.assertTrue(any(r.startswith("UPSTREAM_MISSING") for r in result["reasons"]), result["reasons"])
        self.assertEqual(activate.active(state)["revision"], "none")


class Mount(unittest.TestCase):
    """The gateway fragment mounts the staged set read-only, and the gateway cannot write it."""

    @classmethod
    def setUpClass(cls):
        cls.rig = Rig("upstream")
        cls.addClassCleanup(cls.rig.stop)
        bundle = cls.rig.policy()
        result = cls.rig.activate([cls.rig.site("site-a")], [bundle], "u1", expected="none")
        assert result["result"] == "accepted", result
        cls.rig.start()

    def gateway(self, script):
        return self.rig.compose("exec", "-T", "gateway", "sh", "-c", script, check=False)

    def test_fragment_declares_the_mount_read_only(self):
        rendered = run("docker", "compose", "-f", str(ROOT / "deploy/gateway/compose.yaml"), "config",
                       "--format", "json", env={**self.rig.env, "OPENWAF_PUBLIC_IP": "127.0.0.1"})
        volumes = json.loads(rendered.stdout)["services"]["gateway"]["volumes"]
        found = [v for v in volumes if v["target"] == MOUNT]
        self.assertEqual(len(found), 1, volumes)
        self.assertEqual(found[0]["type"], "bind")
        self.assertTrue(found[0].get("read_only"), found[0])
        self.assertEqual(found[0]["source"], os.environ["OPENWAF_UPSTREAM_RULES"])

    def test_positive_control_the_gateway_reads_the_mounted_rules(self):
        done = self.gateway(f"test -r {MOUNT}/crs-setup.conf && ls {MOUNT}/rules/*.conf | wc -l")
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        self.assertEqual(int(done.stdout.strip().splitlines()[-1]), RULE_FILES)

    def test_gateway_cannot_write_the_upstream_rules(self):
        attempts = {
            "create a rule": f"echo x > {MOUNT}/rules/synthetic-write.conf",
            "append to a rule": f"echo x >> {MOUNT}/crs-setup.conf",
            "remove a rule": f"rm {MOUNT}/crs-setup.conf",
            "rename a rule": f"mv {MOUNT}/crs-setup.conf {MOUNT}/moved.conf",
            "create a folder": f"mkdir {MOUNT}/rules/synthetic-dir",
        }
        for label, script in attempts.items():
            with self.subTest(label):
                done = self.gateway(script)
                self.assertNotEqual(done.returncode, 0, f"{label} succeeded: {done.stdout}{done.stderr}")
                # Refused by the mount or by file ownership; the flag itself is checked below.
                self.assertTrue(any(w in done.stderr for w in ("Read-only file system", "Permission denied")),
                                f"{label}: {done.stderr}")
        # The same user can write its own scratch space, so the attempts are not vacuous.
        self.assertEqual(self.gateway("echo x > /tmp/synthetic-write && rm /tmp/synthetic-write").returncode, 0)
        # Nothing changed: the staged set still verifies on the host.
        self.assertEqual(activate.upstream_check(self.rig.upstream), [])

    def test_the_kernel_reports_the_mount_read_only(self):
        done = self.gateway(f"awk '$5 == \"{MOUNT}\" {{ print $6 }}' /proc/self/mountinfo")
        options = done.stdout.strip().split(",")
        self.assertIn("ro", options, f"mount options {done.stdout!r}")

    def test_gateway_has_no_network_route_to_change_the_set(self):
        # The fragment has no network mode for an updater; the gateway service only joins `back`.
        rendered = run("docker", "compose", "-f", str(ROOT / "deploy/gateway/compose.yaml"), "config",
                       "--format", "json", env={**self.rig.env, "OPENWAF_PUBLIC_IP": "127.0.0.1"})
        service = json.loads(rendered.stdout)["services"]["gateway"]
        self.assertEqual(sorted(service.get("networks", {})), ["back"])
        self.assertNotIn("privileged", service)


if __name__ == "__main__":
    unittest.main()
