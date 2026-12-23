"""Tests for tools/tick_report.py. The report is read-only and never fails a build."""
import hashlib
import io
import contextlib
import sys
import tempfile
import unittest
from pathlib import Path

sys.dont_write_bytecode = True
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "tools"))

import tick_report  # noqa: E402

TASKS = """# Tasks

- [X] T001 Create the fixtures in `tests/x/`.
- [X] T002 Build the gateway.
- [X] T010 Build a thing with no handoff line.
- [ ] T020 Not ticked, so never listed.
- [X] T045 [US2] Refusals for the activation service.
- [X] T046 Real validator.
"""

HANDOFF = """# Handoff

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| T001 | `tests/x/` | `tools/test.sh appliance` |
| T002 | gateway build | none yet |
| T045, T046 | `activation/request_service.py` | `evidence/fixture-a/001-t045-red-naive.log` |
| T1 | only a short mention with `evidence/fixture-a/t1.log` | none |
"""


class TickReportTests(unittest.TestCase):
    def setUp(self):
        holder = tempfile.TemporaryDirectory()
        self.addCleanup(holder.cleanup)
        self.root = Path(holder.name)
        (self.root / "specs/001-appliance").mkdir(parents=True)
        (self.root / "specs/001-appliance/tasks.md").write_text(TASKS, encoding="utf-8")
        (self.root / "specs/001-appliance/handoff-001.md").write_text(HANDOFF, encoding="utf-8")

    def unlisted(self):
        return tick_report.report(self.root)["001-appliance"]

    def test_ticked_task_with_evidence_reference_is_not_listed(self):
        self.assertNotIn("T001", self.unlisted())

    def test_ticked_task_with_handoff_row_but_no_evidence_is_listed(self):
        self.assertIn("T002", self.unlisted())

    def test_ticked_task_with_no_handoff_row_is_listed(self):
        self.assertIn("T010", self.unlisted())

    def test_unticked_task_is_never_listed(self):
        self.assertNotIn("T020", self.unlisted())

    def test_one_row_can_name_several_tasks(self):
        listed = self.unlisted()
        self.assertNotIn("T045", listed)
        self.assertNotIn("T046", listed)

    def test_task_id_matches_whole_word_only(self):
        # T1 in the handoff must not satisfy T10 or T001.
        self.assertIn("T010", self.unlisted())

    def test_missing_handoff_lists_every_ticked_task(self):
        (self.root / "specs/001-appliance/handoff-001.md").unlink()
        listed = self.unlisted()
        for ident in ("T001", "T002", "T010", "T045", "T046"):
            self.assertIn(ident, listed)

    def test_report_is_read_only_and_exits_zero(self):
        def digest():
            return {p.relative_to(self.root).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in self.root.rglob("*") if p.is_file()}

        before = digest()
        out = io.StringIO()
        with contextlib.redirect_stdout(out):
            code = tick_report.main(self.root)
        self.assertEqual(0, code)
        self.assertEqual(before, digest())
        self.assertIn("T010", out.getvalue())
        self.assertIn("001-appliance", out.getvalue())


if __name__ == "__main__":
    unittest.main()
