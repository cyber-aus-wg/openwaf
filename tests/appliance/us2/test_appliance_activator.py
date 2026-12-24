"""T046: activation through the 002 validator and the 001 staged path (FR-001-09).

The validator is a stand-in command. The activation controller is the real one
over the stand-in host of the network tests.
"""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[3] / "deploy/appliance/activation"))
sys.path.insert(0, str(Path(__file__).resolve().parent))

sys.path.append(str(Path(__file__).resolve().parents[3] / "deploy/gateway/validation"))

import activate  # noqa: E402
import bundle  # noqa: E402
import appliance_activator  # noqa: E402

ROOT = Path(__file__).resolve().parents[3]
from test_network import CONFIG, FakeHost  # noqa: E402


class Activator(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        tmp = Path(holder.name)
        self.gateway, self.work = tmp / "gateway", tmp / "work"
        self.release("revision-a")
        self.host = FakeHost()
        self.control = activate.Controller(tmp / "appliance", self.host,
                                           snapshot=lambda revision: {"revision": revision, "blocked": []})
        self.control.stage({**CONFIG, "approvedRevision": "revision-a"}, None)
        self.control.activate()
        self.verdict, self.commands = (0, []), []
        self.target = appliance_activator.ApplianceActivator(
            self.control, self.gateway, self.work, ["/approved/bundle"], "/secrets", "/sign.pub",
            compose=["-p", "openwaf"], run=self.run_validator)

    def release(self, revision):
        folder = self.gateway / "releases" / f"{revision}-r"
        folder.mkdir(parents=True, exist_ok=True)
        (folder / "release.json").write_text(
            json.dumps({"revision": revision, "digest": "d", "release": folder.name}))
        current = self.gateway / "current"
        current.unlink(missing_ok=True)
        current.symlink_to(f"releases/{folder.name}")

    def run_validator(self, command):
        self.commands.append(command)
        if command[0] == "docker":  # the running gateway: it serves what `current` names
            return 0, (self.gateway / "current/release.json").read_text()
        site = json.loads(Path(command[command.index("--site") + 1]).read_text())
        code, reasons = self.verdict
        if code == 0:
            self.release(site["revision"])
        return code, json.dumps({"reasons": reasons}) if code != 2 else "could not run"

    def document(self, revision="revision-b"):
        return {"revision": revision, "expectedActiveRevision": "revision-a"}

    def test_reads_revision_and_approved_origins(self):
        self.assertEqual("revision-a", self.target.active())
        self.assertEqual({("203.0.113.30", 8443)}, self.target.origins())

    def test_active_site_is_the_served_document_or_nothing(self):
        fixture = json.loads((ROOT / "tests/fixtures/site/v1/valid/candidate-b.json").read_text())
        document = {**fixture, "revision": "revision-a"}
        path = self.gateway / "current/site.json"
        self.assertIsNone(self.target.site(), "no document")
        path.write_text(json.dumps(document))
        self.assertEqual(document, self.target.site())
        path.write_text(json.dumps({**document, "revision": "revision-z"}))
        self.assertIsNone(self.target.site(), "another revision")
        leaked = json.loads(json.dumps(document))
        leaked["sites"][0]["origin"]["trustRef"] = "-----BEGIN PRIVATE KEY-----"
        path.write_text(json.dumps(leaked))
        self.assertIsNone(self.target.site(), "not a reference")
        path.write_text(json.dumps(document))
        self.release("revision-z")
        self.assertIsNone(self.target.site(), "gateway and admission disagree")

    def test_trust_references_are_names_of_current_authorities(self):
        root = Path(self.gateway).parent / "secrets"
        (root / "trust").mkdir(parents=True)
        (root / "tls").mkdir()
        subprocess.run(["openssl", "req", "-x509", "-newkey", "ed25519", "-nodes", "-subj", "/CN=origin-a",
                        "-keyout", root / "origin-a.key", "-out", root / "trust/origin-a.crt", "-days", "1"],
                       check=True, capture_output=True)
        # A fixed certificate that expired in 2020, with its key discarded: OpenSSL
        # before 3.4 cannot set validity dates in the past.
        shutil.copy(Path(__file__).with_name("expired-origin.crt"), root / "trust/expired.crt")
        (root / "trust/broken.crt").write_text("not a certificate")
        self.target.secrets = root
        self.assertEqual(["secret:trust/origin-a"], self.target.trust_references())

    def test_reports_only_bundles_signed_by_the_approved_key(self):
        root = Path(self.gateway).parent
        for name in ("approved", "other"):
            subprocess.run(["openssl", "genpkey", "-algorithm", "ed25519", "-out", root / f"{name}.key"],
                           check=True, capture_output=True)
        subprocess.run(["openssl", "pkey", "-in", root / "approved.key", "-pubout", "-out", root / "sign.pub"],
                       check=True, capture_output=True)
        source = root / "source"
        (source / "rules").mkdir(parents=True)
        (source / "rules/a.conf").write_text(
            'SecRule ARGS:x "@streq y" "id:200001,phase:2,deny,status:403"\n')
        (source / "probes.json").write_text(json.dumps({"probes": [
            {"name": "deny", "expect": "deny", "ruleId": 200001, "path": "/?x=y"},
            {"name": "allow", "expect": "allow", "path": "/"}]}))
        for name, key in (("web-standard", "approved"), ("web-unsigned", "other")):
            bundle.build(root / name, [source], name, "policy-1", root / f"{key}.key", "fixture-approver")
        self.target.bundles = [str(root / "web-standard"), str(root / "web-unsigned"), str(root / "absent")]
        self.target.public_key = str(root / "sign.pub")
        found = self.target.policies()
        self.assertEqual([("web-standard", "policy-1", "enforce")],
                         [(p["name"], p["revision"], p["mode"]) for p in found])
        self.assertRegex(found[0]["digest"], "^sha256:[0-9a-f]{64}$")
        self.assertIsNone(found[0]["limits"], "no approved limits are signed")
        limits = {"defaults": {"bodyBytes": 10, "connectSeconds": 1, "readSeconds": 2},
                  "maximums": {"bodyBytes": 20, "connectSeconds": 3, "readSeconds": 4}}
        for name, settings, mode, expected in (
                ("web-limits", {"rate": None, "limits": limits}, "enforce", limits),
                ("web-broken", {"rate": None, "limits": {**limits, "maximums": {"bodyBytes": 1}}}, "enforce", "absent"),
                ("web-detect", {"rate": None}, "detect", "absent")):
            bundle.build(root / name, [source], name, "policy-1", root / "approved.key", "fixture-approver",
                         mode=mode)
            (root / name / "settings.json").write_text(json.dumps(settings))
            bundle.refresh(root / name, root / "approved.key")
            self.target.bundles = [str(root / name)]
            offered = self.target.policies()
            self.assertEqual(expected, offered[0]["limits"] if offered else "absent", name)
        self.target.bundles = [str(root / "web-standard")] * 2
        self.assertEqual([], self.target.policies(), "the validator refuses a repeated name")

    def test_disagreement_between_gateway_and_appliance_is_no_revision(self):
        self.release("revision-z")
        self.assertIsNone(self.target.active())

    def test_validates_with_the_approved_inputs_then_admits(self):
        self.assertEqual(("applied", []), self.target.activate(self.document()))
        command = self.commands[0]
        for expected in ("/approved/bundle", "/secrets", "/sign.pub"):
            self.assertIn(expected, command)
        self.assertNotIn("--allow-detection", command)
        self.assertNotIn("--allow-test-rules", command)
        self.assertEqual(["--compose", "-p", "openwaf"], command[-3:])
        self.assertEqual(("revision-b", True), (self.target.active(), self.host.gate))

    def test_validator_rejection_changes_nothing(self):
        self.verdict = (1, ["PROBE:x"])
        self.assertEqual(("refused", ["PROBE:x"]), self.target.activate(self.document()))
        self.assertEqual(("revision-a", True), (self.target.active(), self.host.gate))

    def test_validator_that_cannot_run_is_an_error(self):
        self.verdict = (2, [])
        with self.assertRaises(RuntimeError):
            self.target.activate(self.document())

    def test_an_admission_is_signalled_to_the_maintenance_jobs(self):
        folder = self.control.path.parent / "maintenance"
        self.target.activate(self.document())
        self.assertFalse(folder.exists(), "nothing to signal where the jobs are not installed")
        folder.mkdir()
        self.release("revision-b")
        self.host.ready = False
        self.control.stage({**CONFIG, "approvedRevision": "revision-c"}, "revision-b")
        self.control.activate()
        self.assertFalse((folder / "release.json").exists(), "a refused admission is no release")
        self.host.ready = True
        self.control.stage({**CONFIG, "approvedRevision": "revision-c"}, "revision-b")
        self.control.activate()
        self.assertEqual("revision-c", json.loads((folder / "release.json").read_text())["revision"])

    def test_failed_admission_isolates(self):
        self.host.ready = False
        self.assertEqual("isolated", self.target.activate(self.document())[0])
        self.assertFalse(self.host.gate)

    def test_a_failed_admission_restores_the_previous_revision(self):
        self.host.readiness = lambda revision: revision == "revision-a"
        state, reasons = self.target.activate(self.document())
        self.assertEqual(("refused", ["POST_SWITCH_FAILED", "RESTORED"]), (state, reasons))
        self.assertEqual("revision-a", self.target.active())
        self.assertTrue(self.host.gate)
        self.assertTrue(any(c[0] == "docker" and "reload" in c for c in self.commands), "the gateway reloads")

    def test_a_predecessor_without_a_snapshot_is_not_restored(self):
        for path in self.control.snapshots.glob("*.json"):
            path.unlink()
        self.host.readiness = lambda revision: revision == "revision-a"
        self.assertEqual("isolated", self.target.activate(self.document())[0])
        self.assertFalse(self.host.gate)

    def test_the_gateway_mount_is_the_one_the_releases_are_rendered_for(self):
        rendered = (ROOT / "deploy/gateway/sites/render.py").read_text()
        self.assertIn(f'MOUNT = "{appliance_activator.MOUNT}"', rendered)

    def test_nothing_admitted_means_no_change(self):
        self.control.isolate()
        self.assertEqual("refused", self.target.activate(self.document())[0])
        self.assertEqual([], self.commands)

    def test_reconcile(self):
        self.assertEqual("unchanged", self.target.reconcile("revision-a", "revision-b"))
        self.target.activate(self.document())
        self.assertEqual("applied", self.target.reconcile("revision-a", "revision-b"))
        self.release("revision-z")
        self.assertEqual("isolated", self.target.reconcile("revision-a", "revision-b"))
        self.assertFalse(self.host.gate)


if __name__ == "__main__":
    unittest.main()
