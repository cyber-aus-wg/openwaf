"""FR-009-03 / CON-03: fail before the build context reaches the assembler.

Every fixture is generated at test time in a temporary directory outside the
checkout. Each seeded defect is injected into its own copy of a clean export,
so each rejection is attributable to exactly one cause.
"""
import hashlib
import os
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/consolidation"))

import context  # noqa: E402

BASE = "example.invalid/runtime@sha256:" + "c" * 64
APPROVED = {BASE}
ALLOWLIST = ["bin/app", "etc/config.json"]
PAYLOADS = {"bin/app": b"synthetic runtime binary\n", "etc/config.json": b'{"synthetic": true}\n'}


def sha256(data):
    return hashlib.sha256(data).hexdigest()


def clean_recipe(*extra):
    lines = [f"FROM {BASE}", "COPY bin/app /bin/app", "COPY etc/config.json /etc/config.json",
             'ENTRYPOINT ["/bin/app"]', *extra]
    return "\n".join(lines) + "\n"


class ContextTests(unittest.TestCase):

    def setUp(self):
        self._dir = tempfile.TemporaryDirectory()
        self.root = Path(self._dir.name)
        self.export = self.root / "export"
        self.export.mkdir()
        for relative, data in PAYLOADS.items():
            target = self.export / relative
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
        self.context_dir = self.root / "context"
        self.context_dir.mkdir()

    def tearDown(self):
        self._dir.cleanup()

    def prepare(self, recipe=None):
        return context.prepare_context(self.export, ALLOWLIST, recipe or clean_recipe(),
                                       self.context_dir, APPROVED)

    def assert_rejected_nothing_submitted(self, recipe=None):
        with self.assertRaises(context.ContextRejected):
            self.prepare(recipe)
        self.assertEqual(list(self.context_dir.iterdir()), [],
                         "context content was produced for a rejected input")

    # Clean run: the submitted inventory is closed over the approved inputs.

    def test_clean_context_inventory_is_closed_over_approved_inputs(self):
        inventory = self.prepare()
        expected = sorted(
            [{"path": "Dockerfile", "sha256": sha256(clean_recipe().encode()),
              "size": len(clean_recipe().encode())}]
            + [{"path": p, "sha256": sha256(d), "size": len(d)} for p, d in PAYLOADS.items()],
            key=lambda item: item["path"])
        self.assertEqual(sorted(inventory, key=lambda item: item["path"]), expected)
        on_disk = sorted(str(p.relative_to(self.context_dir)) for p in self.context_dir.rglob("*")
                         if p.is_file())
        self.assertEqual(on_disk, sorted(["Dockerfile", *ALLOWLIST]))
        self.assertEqual(context.verify_context(self.context_dir, ALLOWLIST), inventory)

    def test_extra_file_added_after_preparation_fails_verification(self):
        self.prepare()
        (self.context_dir / "extra.txt").write_text("added after the inventory\n")
        with self.assertRaises(context.ContextRejected):
            context.verify_context(self.context_dir, ALLOWLIST)

    # Injected defects: each rejected before any context is submitted.

    def test_unlisted_export_file_fails_before_submission(self):
        (self.export / "bin/unlisted.txt").write_text("not on the allow-list\n")
        self.assert_rejected_nothing_submitted()

    def test_symlink_escaping_the_export_fails_before_submission(self):
        outside = self.root / "outside-secret"
        outside.write_text("outside the export\n")
        (self.export / "etc/link").symlink_to(outside)
        self.assert_rejected_nothing_submitted()

    def test_allowlisted_symlink_fails_before_submission(self):
        (self.export / "bin/app").unlink()
        (self.export / "bin/app").symlink_to(self.export / "etc/config.json")
        self.assert_rejected_nothing_submitted()

    def test_hard_link_to_a_file_outside_the_export_fails(self):
        outside = self.root / "outside-hardlink-source"
        outside.write_bytes(b"outside\n")
        os.link(outside, self.export / "etc/hardlinked")
        self.assert_rejected_nothing_submitted()

    def test_remote_add_fails_before_submission(self):
        recipe = clean_recipe("ADD https://downloads.invalid/tool /usr/local/bin/tool")
        self.assert_rejected_nothing_submitted(recipe)

    def test_hidden_build_stage_fails_before_submission(self):
        recipe = clean_recipe(f"FROM {BASE} AS build")
        self.assert_rejected_nothing_submitted(recipe)

    def test_copy_from_another_stage_fails_before_submission(self):
        recipe = clean_recipe("COPY --from=build /usr/local/bin/tool /usr/local/bin/tool")
        self.assert_rejected_nothing_submitted(recipe)

    def test_run_instruction_fails_before_submission(self):
        self.assert_rejected_nothing_submitted(clean_recipe("RUN apk add --no-cache curl"))

    def test_onbuild_instruction_fails_before_submission(self):
        self.assert_rejected_nothing_submitted(clean_recipe("ONBUILD COPY . /src"))

    def test_copy_source_outside_the_allowlist_fails(self):
        recipe = clean_recipe("COPY ../outside-secret /secret")
        self.assert_rejected_nothing_submitted(recipe)

    def test_unlisted_copy_source_inside_the_export_fails(self):
        (self.export / "bin/other").write_bytes(b"present but not approved\n")
        self.assert_rejected_nothing_submitted(clean_recipe("COPY bin/other /bin/other"))

    def test_base_that_is_not_digest_pinned_and_approved_fails(self):
        recipe = clean_recipe().replace(BASE, "example.invalid/runtime:latest")
        self.assert_rejected_nothing_submitted(recipe)

    def test_base_metadata_with_inherited_onbuild_trigger_fails(self):
        inspect = [{"Config": {"OnBuild": ["RUN echo inherited"]}}]
        with self.assertRaises(context.ContextRejected):
            context.check_base_metadata(inspect)

    def test_base_metadata_without_triggers_is_accepted(self):
        self.assertIsNone(context.check_base_metadata([{"Config": {"OnBuild": None}}]))


if __name__ == "__main__":
    unittest.main()
