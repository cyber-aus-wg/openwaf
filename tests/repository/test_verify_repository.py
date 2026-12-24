"""Tests for tools/verify_repository.py. Every mutation happens in a temporary copy."""
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import verify_repository  # noqa: E402

MATRIX = "specs/control-matrix.json"
CROSSWALK = "specs/006-007-controls.md"
RULE_PLAN = "specs/008-rule-updates/plan.md"
CON_PLAN = "specs/009-consolidation/plan.md"


class VerifyRepositoryTests(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.copy = Path(holder.name) / "checkout"
        shutil.copytree(ROOT, self.copy, ignore=shutil.ignore_patterns(*verify_repository.SKIP_DIRS))

    def text(self, rel):
        return (self.copy / rel).read_text(encoding="utf-8")

    def write(self, rel, content):
        (self.copy / rel).parent.mkdir(parents=True, exist_ok=True)
        (self.copy / rel).write_text(content, encoding="utf-8")

    def replace(self, rel, old, new):
        content = self.text(rel)
        self.assertIn(old, content, f"fixture text not found in {rel}")
        self.write(rel, content.replace(old, new, 1))

    def edit_matrix(self, change):
        data = json.loads(self.text(MATRIX))
        change(data)
        self.write(MATRIX, json.dumps(data, indent=2, ensure_ascii=False) + "\n")

    def errors(self):
        return verify_repository.verify(self.copy).errors

    def assert_rejected(self, *fragments):
        errors = self.errors()
        self.assertTrue(any(all(f in e for f in fragments) for e in errors),
                        f"no error containing {fragments} in {errors}")

    def git(self, *args):
        subprocess.run(["git", "-C", str(self.copy), *args], check=True, capture_output=True)

    def test_intact_copy_passes(self):
        self.assertEqual([], self.errors())

    def test_missing_file(self):
        (self.copy / "specs/002-protection/plan.md").unlink()
        self.assert_rejected("specs/002-protection/plan.md", "missing")

    def test_nested_agent_file(self):
        self.write("specs/AGENTS.md", "# Extra\n")
        self.assert_rejected("specs/AGENTS.md", "duplicate")

    def test_broken_relative_link(self):
        self.write("docs/probe.md", "[gone](missing.md)\n")
        self.assert_rejected("docs/probe.md", "missing.md")

    def test_link_case_anchor_and_escape(self):
        self.write("docs/probe.md", "[a](../Specs/acceptance.md) [b](../specs/acceptance.md#nope) [c](../../x.md)\n")
        self.assert_rejected("Specs/acceptance.md", "case")
        self.assert_rejected("#nope", "anchor")
        self.assert_rejected("../../x.md", "escapes")

    def test_links_in_code_and_external_urls_are_ignored(self):
        self.write("docs/probe.md", "```\n[x](no.md)\n```\n`[y](no.md)` [z](https://example.invalid/a)\n")
        self.assertEqual([], self.errors())

    def test_duplicate_json_key(self):
        self.replace(MATRIX, "{", '{\n  "project": "again",')
        self.assert_rejected(MATRIX, "duplicate JSON key")

    def test_statement_replaced_by_different_id(self):
        def change(data):
            data["statements"]["E8-ML2-APP-99"] = data["statements"].pop("E8-ML2-APP-03")
        self.edit_matrix(change)
        self.assertEqual(107, len(json.loads(self.text(MATRIX))["statements"]))
        self.assert_rejected("E8-ML2-APP-03", "unknown statement assigned")

    def test_dependency_cycle(self):
        self.edit_matrix(lambda d: d["workOrders"]["INV-10"]["dependsOn"].append("INV-11"))
        self.assert_rejected(MATRIX, "dependency cycle")

    def test_absent_dependency(self):
        self.edit_matrix(lambda d: d["workOrders"]["INV-11"].update(dependsOn=["INV-99"]))
        self.assert_rejected("INV-99", "does not exist")

    def test_unknown_requirement(self):
        self.edit_matrix(lambda d: d["selectedISM"]["ISM-1863"]["linkedRequirements"].append("FR-003-99"))
        self.assert_rejected("ISM-1863", "unknown requirement FR-003-99")

    def test_requirement_without_task(self):
        self.replace("specs/002-protection/tasks.md", "`FR-002-02`, ", "")
        self.assert_rejected("FR-002-02", "no implementation task")

    def test_duplicate_local_task_id(self):
        self.replace("specs/001-appliance/tasks.md", "] T002 ", "] T001 ")
        self.assert_rejected("specs/001-appliance/tasks.md", "T001", "duplicate task")

    def test_same_task_number_in_two_features(self):
        # Either state is valid: a task is ticked once its evidence exists, and the number may repeat across features.
        for feature in ("001-appliance", "002-protection"):
            self.assertRegex(self.text(f"specs/{feature}/tasks.md"), r"(?m)^- \[[ X]\] T001 ")
        self.assertEqual([], self.errors())

    def test_missing_security_gate(self):
        self.replace("specs/004-monitoring/tasks.md", "SEC-04 ·", "Repair ·")
        self.assert_rejected("specs/004-monitoring/tasks.md", "SEC-04")

    def test_missing_registered_feature(self):
        shutil.rmtree(self.copy / "specs/007-docker")
        self.assert_rejected("specs/007-docker/spec.md", "missing")

    def test_missing_wizard_task(self):
        self.write("specs/006-wizard/tasks.md",
                   self.text("specs/006-wizard/tasks.md").replace("FR-006-02", "the requirement"))
        self.assert_rejected("FR-006-02", "no implementation task")

    def test_broken_docker_case(self):
        self.replace("specs/007-docker/spec.md", "| DCK-01 | [Inherited]", "| DCK-99 | [Inherited]")
        self.assert_rejected("FR-007-01", "unknown test case DCK-99")

    def test_missing_inherited_control_row(self):
        row = next(line for line in self.text(CROSSWALK).splitlines() if line.startswith("| FR-006-03 |"))
        self.replace(CROSSWALK, row + "\n", "")
        self.assert_rejected(CROSSWALK, "FR-006-03", "no inherited control row")

    def test_missing_inherited_control_link(self):
        self.replace("specs/007-docker/spec.md", "DCK-02 | [Inherited](../006-007-controls.md)", "DCK-02 | none")
        self.assert_rejected("FR-007-02", "does not link the control crosswalk")

    def test_unknown_inherited_work_order(self):
        self.replace(CROSSWALK, "| INV-10 |\n", "| INV-99 |\n")
        self.assert_rejected(CROSSWALK, "unknown work order INV-99")

    def test_inherited_case_differs_from_specification(self):
        self.replace(CROSSWALK, "| FR-007-01 | DCK-01 |", "| FR-007-01 | DCK-02 |")
        self.assert_rejected(CROSSWALK, "FR-007-01", "case differs")

    def test_missing_rule_update_feature_file(self):
        (self.copy / "specs/008-rule-updates/plan.md").unlink()
        self.assert_rejected("specs/008-rule-updates/plan.md", "missing")

    def test_missing_rule_update_task(self):
        self.write("specs/008-rule-updates/tasks.md",
                   self.text("specs/008-rule-updates/tasks.md").replace("FR-008-02", "the requirement"))
        self.assert_rejected("FR-008-02", "no implementation task")

    def test_broken_rule_update_case(self):
        self.replace("specs/008-rule-updates/spec.md", "| RULE-01 | [Inherited]", "| RULE-99 | [Inherited]")
        self.assert_rejected("FR-008-01", "unknown test case RULE-99")

    def test_missing_rule_update_control_row(self):
        row = next(line for line in self.text(RULE_PLAN).splitlines() if line.startswith("| FR-008-03 |"))
        self.replace(RULE_PLAN, row + "\n", "")
        self.assert_rejected(RULE_PLAN, "FR-008-03", "no inherited control row")

    def test_unknown_rule_update_work_order(self):
        self.replace(RULE_PLAN, "| INV-10 EXE-10 |", "| INV-99 EXE-10 |")
        self.assert_rejected(RULE_PLAN, "unknown work order INV-99")

    def test_missing_consolidation_feature_file(self):
        (self.copy / "specs/009-consolidation/plan.md").unlink()
        self.assert_rejected("specs/009-consolidation/plan.md", "missing")

    def test_missing_consolidation_task(self):
        self.write("specs/009-consolidation/tasks.md",
                   self.text("specs/009-consolidation/tasks.md").replace("FR-009-17", "the requirement"))
        self.assert_rejected("FR-009-17", "no implementation task")

    def test_broken_consolidation_case(self):
        self.replace("specs/009-consolidation/spec.md", "| CON-01 | [Inherited]", "| CON-99 | [Inherited]")
        self.assert_rejected("FR-009-01", "unknown test case CON-99")

    def test_missing_consolidation_control_row(self):
        row = next(line for line in self.text(CON_PLAN).splitlines() if line.startswith("| FR-009-03 |"))
        self.replace(CON_PLAN, row + "\n", "")
        self.assert_rejected(CON_PLAN, "FR-009-03", "no inherited control row")

    def test_unknown_consolidation_work_order(self):
        self.replace(CON_PLAN, "| INV-10 INV-11 |", "| INV-99 INV-11 |")
        self.assert_rejected(CON_PLAN, "unknown work order INV-99")

    def test_non_square_logo(self):
        header = b"\x89PNG\r\n\x1a\n\x00\x00\x00\rIHDR" + (2).to_bytes(4, "big") + (1).to_bytes(4, "big")
        (self.copy / "artwork").mkdir(exist_ok=True)
        (self.copy / "artwork/logo.png").write_bytes(header)
        self.assert_rejected("artwork/logo.png", "equal")

    def test_git_publication_boundary(self):
        self.git("init", "-q")
        self.write(".env", "SYNTHETIC=1\n")
        self.assertEqual([], self.errors())
        self.git("add", "-f", ".env")
        self.assert_rejected(".env", "SENSITIVE")

    def test_public_file_ignored(self):
        self.git("init", "-q")
        self.write(".gitignore", self.text(".gitignore") + "*.json\n")
        self.assert_rejected(MATRIX, "unexpectedly ignored")


if __name__ == "__main__":
    unittest.main()
