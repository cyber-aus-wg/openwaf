"""US1: inventory, host evidence and composition policy.

FR-001-01, FR-001-02, FR-001-03; cases HOST-02, HOST-01, NET-02; TEST-INV-10, TEST-INV-11.
"""
import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
FIXTURES = ROOT / "tests/appliance/fixtures"
for folder in ("tools", "tools/inventory", "deploy/appliance"):
    sys.path.insert(0, str(ROOT / folder))

import compose_policy  # noqa: E402
import contracts  # noqa: E402
import inventory  # noqa: E402

NOW = "2026-12-22T01:00:00Z"


def load(name):
    return json.loads((FIXTURES / name).read_text())


def names(records):
    return sorted(record["component"] for record in records)


class Reconcile(unittest.TestCase):
    def setUp(self):
        self.register = load("valid/register.json")
        self.first = load("valid/inventory-revision-1.json")

    def run_once(self, observed, previous=None, now=NOW):
        return inventory.reconcile(self.register, observed, now, previous)

    def test_a_clean_observation_matches_and_satisfies_the_shared_contract(self):
        result = self.run_once(self.first)
        for finding in ("missing", "unexpected", "changed", "stale", "unsupported", "supportUnknown"):
            self.assertEqual(result["findings"][finding], [], finding)
        self.assertEqual(contracts.check("asset", result["inventory"], {}), [])

    def test_optional_component_follows_add_and_removal(self):
        added = self.run_once(load("valid/inventory-revision-2.json"))
        self.assertIn("extension", [c["id"] for c in added["inventory"]["components"]])
        removed = self.run_once(self.first, previous=added["inventory"])
        self.assertNotIn("extension", [c["id"] for c in removed["inventory"]["components"]])
        self.assertEqual(removed["findings"]["missing"], [])

    def test_unexpected_package_and_removed_image_are_reported_separately(self):
        observed = load("invalid/unapproved-binary.json")
        observed["sources"]["images"]["items"] = []
        findings = self.run_once(observed)["findings"]
        self.assertEqual(names(findings["unexpected"]), ["synthetic-unapproved"])
        self.assertEqual(names(findings["missing"]), ["gateway"])

    def test_an_unregistered_host_is_reported_and_nothing_is_matched(self):
        observed = copy.deepcopy(self.first)
        observed["assetId"] = "synthetic-host"
        result = self.run_once(observed)
        self.assertEqual(result["findings"]["unknownAsset"], ["synthetic-host"])
        self.assertEqual(result["inventory"]["components"], [])

    def test_changed_version_and_digest(self):
        observed = copy.deepcopy(self.first)
        observed["sources"]["dpkg"]["items"][0]["version"] = "3.5.0-1"
        observed["sources"]["images"]["items"][0]["digest"] = "sha256:" + "f" * 64
        self.assertEqual(names(self.run_once(observed)["findings"]["changed"]), ["gateway", "openssl"])

    def test_collector_outage_keeps_prior_records_as_stale(self):
        previous = self.run_once(self.first)["inventory"]
        observed = copy.deepcopy(self.first)
        observed["sources"]["images"] = {"status": "failed", "observedAt": NOW, "items": []}
        result = self.run_once(observed, previous=previous)
        self.assertEqual(names(result["findings"]["stale"]), ["gateway"])
        self.assertEqual(result["findings"]["missing"], [])
        kept = [c for c in result["inventory"]["components"] if c["id"] == "gateway"]
        self.assertEqual((kept[0]["stale"], kept[0]["lastObserved"]), (True, "2026-12-22T00:00:00Z"))

    def test_outage_without_history_is_incomplete_not_absent(self):
        observed = copy.deepcopy(self.first)
        del observed["sources"]["images"]
        findings = self.run_once(observed)["findings"]
        self.assertEqual(findings["failedSources"], ["images"])
        self.assertEqual(findings["missing"], [])

    def test_support_expiry_and_unknown_date(self):
        expired = self.run_once(self.first, now="2028-07-01T00:00:00Z")["findings"]
        self.assertEqual(names(expired["unsupported"]), ["gateway", "linux", "openssl"])
        self.register["components"][0]["supportEnds"] = None
        self.assertEqual(names(self.run_once(self.first)["findings"]["supportUnknown"]), ["openssl"])

    def test_projection_is_published_only_after_clean_reconciliation(self):
        projected = inventory.project(self.run_once(self.first))
        self.assertEqual([c["id"] for c in projected["components"]], ["gateway"])
        self.assertNotIn("digest", json.dumps(projected))
        with self.assertRaises(inventory.NotReconciled):
            inventory.project(self.run_once(load("invalid/unapproved-binary.json")))


class SyftJoin(unittest.TestCase):
    """T016: a release SBOM from Syft becomes the expected register, joined
    against a host-side observation on site, asset, component and version."""

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.dir = Path(self.tmp.name)

    def write_sbom(self, artifacts):
        path = self.dir / "release.sbom.json"
        path.write_text(json.dumps({"artifacts": artifacts}))
        return path

    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-I", str(ROOT / "tools/inventory/inventory.py"), *args],
                              capture_output=True, text=True)

    def test_register_from_sbom_file_writes_a_register(self):
        sbom = self.write_sbom([
            {"name": "openssl", "version": "3.5.1-1", "type": "deb"},
            {"name": "wheel", "version": "1", "type": "python"}])
        out = self.dir / "register.json"
        result = self.run_cli("register-from-sbom", str(sbom), "--deployment", "fixture-a",
                              "--site", "fixture-site", "--asset", "asset-a", "--release", "release-a",
                              "--owner", "Maryanne Lynch", "--exposure", "internal",
                              "--support-ends", "2028-06-30", "--output", str(out))
        self.assertEqual(result.returncode, 0, result.stderr)
        register = json.loads(out.read_text())
        self.assertEqual((register["deployment"], register["site"], register["assetId"],
                          register["release"]), ("fixture-a", "fixture-site", "asset-a", "release-a"))
        self.assertEqual(register["components"], [
            {"component": "openssl", "kind": "package", "version": "3.5.1-1",
             "owner": "Maryanne Lynch", "exposure": "internal", "supportEnds": "2028-06-30",
             "managed": False, "optional": False}])

    def test_join_reports_missing_and_unexpected_separately(self):
        sbom = self.write_sbom([
            {"name": "openssl", "version": "3.5.1-1", "type": "deb"},
            {"name": "nginx", "version": "1.30.9", "type": "deb"}])
        register = inventory.register_from_sbom_file(sbom, "fixture-a", "fixture-site", "asset-a",
                                                     "release-a", "Maryanne Lynch", "internal", "2028-06-30")
        observed = {"site": "fixture-site", "assetId": "asset-a", "sources": {
            "dpkg": {"status": "ok", "observedAt": NOW, "items": [
                {"component": "openssl", "kind": "package", "version": "3.5.1-1"},
                {"component": "vim", "kind": "package", "version": "9.1"}]},
            "kernel": {"status": "failed", "observedAt": NOW, "items": []}}}
        result = inventory.reconcile(register, observed, NOW)
        self.assertEqual(names(result["findings"]["missing"]), ["nginx"])
        self.assertEqual(names(result["findings"]["unexpected"]), ["vim"])
        record = next(c for c in result["inventory"]["components"] if c["id"] == "openssl")
        self.assertEqual((record["owner"], record["exposure"], record["supportEnds"],
                          record["source"], record["lastObserved"]),
                         ("Maryanne Lynch", "internal", "2028-06-30", "dpkg", NOW))

    def test_register_from_sbom_rejects_a_deb_without_version(self):
        sbom = self.write_sbom([{"name": "openssl", "type": "deb"}])
        result = self.run_cli("register-from-sbom", str(sbom), "--deployment", "d", "--site", "s",
                              "--asset", "a", "--release", "r", "--owner", "o", "--exposure", "internal",
                              "--support-ends", "2028-06-30")
        self.assertEqual(result.returncode, 2)

    def test_syft_scan_of_a_real_image_yields_a_register(self):
        if not shutil.which("syft"):
            self.skipTest("syft not installed")
        images = subprocess.run(["docker", "images", "--format", "{{.Repository}}:{{.Tag}}"],
                                capture_output=True, text=True)
        candidates = [line for line in images.stdout.splitlines()
                      if line.startswith("openwaf/") and ":local" in line]
        for target in candidates:
            sbom = inventory.syft_scan(f"image:{target}")
            register = inventory.register_from_sbom(sbom, "Maryanne Lynch", "internal", "2028-06-30")
            if register:
                self.assertTrue(sbom["artifacts"])
                return
        self.skipTest("no Debian openwaf/*:local image to scan")


class Profiles(unittest.TestCase):
    def test_profile_declarations_match_the_evidence_reader(self):
        folder = ROOT / "deploy/appliance/profiles"
        profiles = {p.stem: json.loads(p.read_text()) for p in folder.glob("*.json")}
        self.assertEqual(sorted(profiles), ["customer-host", "managed-debian"])
        self.assertEqual(profiles["customer-host"]["requiredObservations"], list(inventory.HOST_OBSERVATIONS))

    def test_a_release_sbom_supplies_expected_packages(self):
        sbom = {"artifacts": [{"name": "openssl", "version": "3.5.1-1", "type": "deb"},
                              {"name": "wheel", "version": "1", "type": "python"}]}
        entries = inventory.register_from_sbom(sbom, "fixture-owner", "internal", "2028-06-30")
        self.assertEqual([(e["component"], e["version"]) for e in entries], [("openssl", "3.5.1-1")])


class HostEvidence(unittest.TestCase):
    """HOST-02."""

    def evaluate(self, report, **changes):
        expected = {"deployment": "fixture-a", "assetId": "asset-a", "release": "release-a",
                    "now": NOW, "maxAgeSeconds": 86400, "retired": [], **changes}
        return inventory.evaluate_host_report(report, expected)

    def test_valid_report_is_accepted_for_host_scope(self):
        self.assertEqual(self.evaluate(load("valid/customer-report.json")),
                         {"host": "accepted", "reasons": []})

    def test_each_defect_is_refused_for_its_own_reason(self):
        for name, reason in (("report-missing-boot", "MISSING_OBSERVATION"),
                             ("report-wrong-asset", "ASSET_MISMATCH"), ("report-stale", "STALE")):
            with self.subTest(name):
                result = self.evaluate(load(f"invalid/{name}.json"))
                self.assertEqual(result, {"host": "rejected", "reasons": [reason]})

    def test_release_mismatch_and_retired_deployment(self):
        report = load("valid/customer-report.json")
        self.assertEqual(self.evaluate(report, release="release-b")["reasons"], ["RELEASE_MISMATCH"])
        self.assertEqual(self.evaluate(report, retired=["fixture-a"])["reasons"], ["RETIRED"])

    def test_no_host_report_leaves_the_host_check_open(self):
        self.assertEqual(self.evaluate(None), {"host": "open", "reasons": ["NO_HOST_REPORT"]})

    def test_the_age_limit_has_no_default(self):
        with self.assertRaises(KeyError):
            inventory.evaluate_host_report(load("valid/customer-report.json"), {"now": NOW})


def candidate(**changes):
    """A rendered service as `docker compose config --format json` prints it."""
    service = {"image": "example.invalid/gateway@sha256:" + "a" * 64, "user": "101:101",
               "read_only": True, "cap_drop": ["ALL"], "security_opt": ["no-new-privileges:true"],
               "deploy": {"resources": {"limits": {"memory": "268435456", "cpus": 1}}},
               "ports": [{"host_ip": "192.0.2.10", "published": "443", "target": 8443, "protocol": "tcp"}],
               "volumes": [{"type": "bind", "source": "/srv/openwaf/site", "target": "/etc/site",
                            "read_only": True}], **changes}
    return {"services": {"gateway": service}}


class Composition(unittest.TestCase):
    """HOST-01 and NET-02 against a rendered candidate."""

    allowed = {("192.0.2.10", "443", "tcp")}

    def codes(self, **changes):
        return sorted({f.split(":")[1] for f in compose_policy.check(candidate(**changes), self.allowed)})

    def test_restricted_candidate_passes(self):
        self.assertEqual(compose_policy.check(candidate(), self.allowed), [])

    def test_each_substitution_is_rejected(self):
        mount = lambda source: [{"type": "bind", "source": source, "target": "/x", "read_only": True}]
        cases = [
            ("RUNTIME_SOCKET", {"volumes": mount("/var/run/docker.sock")}),
            ("RUNTIME_SOCKET", {"volumes": mount("/run")}),
            ("HOST_MOUNT", {"volumes": mount("/")}),
            ("HOST_MOUNT", {"volumes": mount("/etc")}),
            ("WRITABLE_MOUNT", {"volumes": [{"type": "bind", "source": "/srv/openwaf/site", "target": "/x"}]}),
            ("PRIVILEGED", {"privileged": True}),
            ("PRIVILEGED", {"cap_add": ["NET_ADMIN"]}),
            ("HOST_NAMESPACE", {"network_mode": "host"}),
            ("ROOT_USER", {"user": "0"}),
            ("ROOT_USER", {"user": None}),
            ("CAPABILITIES", {"cap_drop": []}),
            ("NEW_PRIVILEGES", {"security_opt": []}),
            ("WRITABLE_ROOT", {"read_only": False}),
            ("NO_LIMITS", {"deploy": {}}),
            ("MUTABLE_IMAGE", {"image": "example.invalid/gateway:latest"}),
            ("UNAPPROVED_PORT", {"ports": [{"published": "443", "target": 8443, "protocol": "tcp"}]}),
            ("UNAPPROVED_PORT", {"ports": [{"host_ip": "192.0.2.10", "published": "9090", "target": 9090,
                                            "protocol": "tcp"}]}),
            ("LITERAL_SECRET", {"environment": {"ADMIN_PASSWORD": "changeme"}}),
        ]
        for code, change in cases:
            with self.subTest(code=code, change=change):
                self.assertEqual(self.codes(**change), [code])

    def test_an_empty_candidate_is_not_a_pass(self):
        self.assertTrue(compose_policy.check({"services": {}}, self.allowed))

    def test_command_exit_codes(self):
        with tempfile.TemporaryDirectory() as folder:
            good, approved = Path(folder) / "c.json", Path(folder) / "a.json"
            good.write_text(json.dumps(candidate()))
            approved.write_text(json.dumps(list(self.allowed)))
            script = str(ROOT / "deploy/appliance/compose_policy.py")
            run = lambda *a: subprocess.run([sys.executable, script, *a], capture_output=True).returncode
            self.assertEqual(run(str(good), str(approved)), 0)
            self.assertEqual(run(str(Path(folder) / "absent"), str(approved)), 2)


class SharedFixtures(unittest.TestCase):
    def test_path_policy_and_unexpected_binding(self):
        self.assertEqual(contracts.check("network-matrix", load("valid/path-policy.json"), {}), [])
        deployment = json.loads((ROOT / "tests/fixtures/deployment/v1/valid/fixture-a.json").read_text())
        self.assertEqual(contracts.check("deployment", deployment, load("invalid/unexpected-binding.json")),
                         ["UNEXPECTED_BINDING"])


if __name__ == "__main__":
    unittest.main()
