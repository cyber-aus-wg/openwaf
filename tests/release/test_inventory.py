"""H-08 coverage: the inventory is derived from every tracked compose file and Dockerfile."""
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools/release"))
import inventory  # noqa: E402
import scan_gate  # noqa: E402


class References(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        files = {
            "deploy/app/compose.yaml": 'services:\n  app:\n    image: example.org/app@sha256:' + "a" * 64 + '\n'
                                       '  db:\n    image: "example.org/db:1"  # pinned later\n'
                                       '  web:\n    image: ${OPENWAF_WEB_IMAGE:?release image reference}\n',
            "tests/x/Dockerfile": "ARG BASE\nFROM ${BASE} AS builder\nRUN true\nFROM builder AS final\n"
                                  "FROM scratch\nFROM --platform=linux/amd64 debian:13-slim\n",
            "tests/y/notes.txt": "image: not-a-reference\n",
        }
        for name, text in files.items():
            (self.root / name).parent.mkdir(parents=True, exist_ok=True)
            (self.root / name).write_text(text)

    def test_literal_variable_and_stage_references(self):
        found = inventory.references(list(["deploy/app/compose.yaml", "tests/x/Dockerfile", "tests/y/notes.txt"]),
                                     root=self.root)
        self.assertEqual(sorted(found), ["${BASE}", "${OPENWAF_WEB_IMAGE:?release image reference}",
                                         "debian:13-slim", "example.org/app@sha256:" + "a" * 64, "example.org/db:1"])
        self.assertEqual(found["debian:13-slim"], ["tests/x/Dockerfile:6"])

    def test_bindings_are_kept_on_regeneration_and_unbound_variables_are_listed(self):
        found = inventory.references(["deploy/app/compose.yaml", "tests/x/Dockerfile"], root=self.root)
        bound = inventory.build(found, {"OPENWAF_WEB_IMAGE": "openwaf/web@sha256:" + "b" * 64})
        self.assertIn("openwaf/web@sha256:" + "b" * 64, [t["ref"] for t in bound["targets"]])
        self.assertEqual(bound["bindings"], {"OPENWAF_WEB_IMAGE": "openwaf/web@sha256:" + "b" * 64})
        unbound = inventory.build(found, {})
        self.assertNotIn("openwaf/web@sha256:" + "b" * 64, [t["ref"] for t in unbound["targets"]])

    def test_a_binding_is_resolved_by_the_gate(self):
        found = inventory.references(["deploy/app/compose.yaml"], root=self.root)
        doc = inventory.build(found, {"OPENWAF_WEB_IMAGE": "openwaf/web@sha256:" + "b" * 64})
        scan = {"database": {"updatedAt": "2026-12-23T06:00:00Z"}, "results": [
            {"name": t["name"], "ref": t["ref"], "status": "ok", "supported": True, "packages": 1, "findings": []}
            for t in doc["targets"]]}
        result = scan_gate.evaluate({"implementer": "a", "inventory": doc, "scan": scan, "priorRegister": [],
                                     "exceptions": [], "causes": {}}, "2026-12-23T12:00:00Z")
        self.assertTrue(result["promote"], result)


class Repository(unittest.TestCase):
    def test_the_committed_inventory_matches_the_tracked_files(self):
        done = subprocess.run([sys.executable, "-I", str(ROOT / "tools/release/inventory.py"), "--check"],
                              capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stderr)

    # Known gap, reported by the gate as UNRESOLVED_REFERENCE until closed. 009's test Dockerfile takes a
    # per-run base image tag that is built during the test, so no immutable digest can be bound to it.
    KNOWN_UNBOUND = {"BASE_REFERENCE"}

    def test_every_tracked_reference_is_a_target_or_bound_except_the_known_gap(self):
        current = json.loads((ROOT / "tools/release/scan-inventory.json").read_text())
        targets = {t["ref"] for t in current["targets"]}
        unbound = set()
        for reference in current["references"]:
            if "${" in reference:
                variable = inventory.variable_of(reference)
                if variable not in (current["bindings"] or {}):
                    unbound.add(variable)
            else:
                self.assertIn(reference, targets)
        self.assertEqual(unbound, self.KNOWN_UNBOUND)


if __name__ == "__main__":
    unittest.main()
