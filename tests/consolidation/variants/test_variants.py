"""Consolidated variant inventory tests (FR-009-15, CON-15; T044 RED, T045 GREEN).

Expected result: every supported combination runs only its approved services,
extra authority is rejected, and the rendered variant set matches the plan.

Independent expectations are hand-written in expected/variants.json from
specs/009-consolidation/plan.md. The renderer (007) is read, never edited.
"""
import importlib.util
import json
import sys
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "tools" / "consolidation"))
import variants  # noqa: E402

EXPECTED = json.loads((HERE / "expected" / "variants.json").read_text())
RUNTIME = json.loads((HERE / "fixtures" / "runtime-extra-authority.json").read_text())


def load_renderer_variants():
    """Read the VARIANTS table of the 007 renderer without running it."""
    path = ROOT / "deploy" / "docker" / "openwaf_docker.py"
    spec = importlib.util.spec_from_file_location("openwaf_docker_readonly", path)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module.VARIANTS


class RenderedVariantSetTests(unittest.TestCase):
    """The 007 renderer must offer the four variants of the plan with the approved services."""

    def setUp(self):
        self.rendered = load_renderer_variants()

    def test_renderer_offers_every_planned_variant(self):
        self.assertEqual(sorted(EXPECTED["variants"]), sorted(self.rendered),
                         "renderer VARIANTS must be exactly core, standard, monitored and full")

    def test_core_services_match_plan(self):
        self.assertEqual(EXPECTED["variants"]["core"]["services"], self.rendered["core"])

    def test_standard_services_match_plan(self):
        self.assertEqual(EXPECTED["variants"]["standard"]["services"], self.rendered["standard"])

    def test_monitored_services_match_plan_without_optional_grafana(self):
        self.assertEqual(EXPECTED["variants"]["monitored"]["services"],
                         [s for s in self.rendered["monitored"] if s != "grafana"])

    def test_monitored_grafana_is_optional_not_required(self):
        self.assertNotIn("grafana", EXPECTED["variants"]["monitored"]["services"])
        self.assertIn("grafana", EXPECTED["variants"]["monitored"]["optional"])
        self.assertNotIn("grafana", self.rendered["monitored"],
                         "Grafana must be omittable: the renderer requires it in Monitored")


class ExtraAuthorityTests(unittest.TestCase):
    """Compare the injected runtime inventory with the independent manifest."""

    def test_inventory_comparison_names_each_changed_entry(self):
        findings = variants.compare_variant_inventory(RUNTIME, EXPECTED)
        text = " ".join(str(f) for f in findings)
        self.assertIn("orphan-test-container", text)
        self.assertIn("/legacy-admin/", text)
        self.assertIn("9090/tcp", text)
        self.assertIn("maintenance-once", text)

    def test_extra_authority_is_rejected(self):
        findings = variants.reject_extra_authority(RUNTIME, EXPECTED)
        self.assertGreaterEqual(len(findings), 4)

    def test_clean_inventory_passes(self):
        clean = json.loads(json.dumps(RUNTIME))
        clean["services"] = [s for s in clean["services"]
                             if s["name"] not in ("orphan-test-container",)]
        clean["services"] = [dict(s, publishedPorts=(["443/tcp"] if s["name"] == "gateway" else []))
                             for s in clean["services"]]
        clean["routes"] = [r for r in clean["routes"] if r["path"] == "/api/"]
        clean["transientJobs"] = []
        self.assertEqual([], variants.compare_variant_inventory(clean, EXPECTED))


if __name__ == "__main__":
    unittest.main()
