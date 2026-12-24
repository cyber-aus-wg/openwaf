"""Tests for the artwork notice and constitution amendment checks in tools/verify_repository.py.

Each mutation happens in a temporary copy of the checkout. Nothing in the real tree changes.
"""
import re
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import verify_repository  # noqa: E402

CONSTITUTION = ".specify/memory/constitution.md"
IMAGES = ("logo.png", "logo-dark.png", "cyber-aus-wg.png", "cyber-aus-wg.jpg", "cyber-aus-wg-badge.png")


def amendment(version, owner_row, reviewer_row="| Independent reviewer | | | |"):
    return (
        f"# Constitution amendment for the test\n\n"
        f"**Applied as constitution {version} on 2026-12-23**, on the repository owner's instruction.\n\n"
        "## Approval\n\n"
        "| Role | Decision | Date |\n"
        "| --- | --- | --- |\n"
        f"{owner_row}\n"
        f"{reviewer_row}\n"
    )


class RepositoryGateTests(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.copy = Path(holder.name) / "checkout"
        shutil.copytree(ROOT, self.copy, ignore=shutil.ignore_patterns(*verify_repository.SKIP_DIRS))

    def write(self, rel, content):
        (self.copy / rel).parent.mkdir(parents=True, exist_ok=True)
        (self.copy / rel).write_text(content, encoding="utf-8")

    def set_version(self, version):
        text = (self.copy / CONSTITUTION).read_text(encoding="utf-8")
        match = re.search(r"\*\*Version\*\*: \d+\.\d+\.\d+", text)
        self.assertIsNotNone(match, "the constitution declares a version")
        self.write(CONSTITUTION, text.replace(match.group(0), f"**Version**: {version}", 1))

    def errors(self):
        return verify_repository.verify(self.copy).errors

    def errors_with(self, *fragments):
        # Link errors also name NOTICE.md; the checks under test are matched on their own wording.
        return [e for e in self.errors() if all(f in e for f in fragments)]

    def notice_errors(self):
        return self.errors_with("NOTICE", "image")

    # Artwork notice ---------------------------------------------------------------

    def test_intact_copy_has_no_notice_error(self):
        self.assertEqual([], self.notice_errors())

    def test_missing_notice_while_images_are_present_is_error(self):
        (self.copy / "artwork/NOTICE.md").unlink()
        self.assertTrue(self.notice_errors())

    def test_notice_not_required_when_artwork_has_no_images(self):
        for name in IMAGES:
            (self.copy / "artwork" / name).unlink(missing_ok=True)
        (self.copy / "artwork/NOTICE.md").unlink()
        self.assertEqual([], self.notice_errors())

    def test_empty_notice_is_error(self):
        self.write("artwork/NOTICE.md", "\n")
        self.assertTrue(self.notice_errors())

    # Constitution versus amendment files --------------------------------------------

    def test_version_without_amendment_file_is_error(self):
        self.set_version("9.9.9")
        self.assertTrue(self.errors_with(CONSTITUTION, "9.9.9", "amendment"))

    def test_amendment_with_filled_owner_approval_passes(self):
        self.set_version("9.9.9")
        self.write("design/constitution-amendment-test.md",
                   amendment("9.9.9", "| Repository owner | Accepted | 2026-12-23 |"))
        self.assertEqual([], self.errors_with("9.9.9"))

    def test_blank_reviewer_row_does_not_block_when_owner_row_is_filled(self):
        self.set_version("9.9.9")
        self.write("design/constitution-amendment-test.md",
                   amendment("9.9.9", "| Repository owner | Accepted | 2026-12-23 |",
                             "| Independent reviewer | | |"))
        self.assertEqual([], self.errors_with("9.9.9"))

    def test_blank_owner_approval_is_error(self):
        self.set_version("9.9.9")
        self.write("design/constitution-amendment-test.md",
                   amendment("9.9.9", "| Repository owner | | |"))
        self.assertTrue(self.errors_with("9.9.9", "approval"))

    def test_amendment_without_approval_table_is_error(self):
        self.set_version("9.9.9")
        self.write("design/constitution-amendment-test.md",
                   "**Applied as constitution 9.9.9 on 2026-12-23**, with no approval table.\n")
        self.assertTrue(self.errors_with("9.9.9", "approval"))

    def test_approval_for_another_version_does_not_count(self):
        self.set_version("9.9.9")
        self.write("design/constitution-amendment-test.md",
                   amendment("9.9.8", "| Repository owner | Accepted | 2026-12-23 |"))
        self.assertTrue(self.errors_with("9.9.9", "amendment"))


if __name__ == "__main__":
    unittest.main()
