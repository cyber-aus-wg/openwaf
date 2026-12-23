"""T027 (RULE-11, FR-008-11): retention and restore of rule revisions.

Expectations are hand-written from spec.md RULE-11. Revisions are listed oldest first. The active
revision is never a candidate for removal. Three prior verified revisions are kept by default. A
protected revision (in flight or a recovery reference) is never removed. A revoked revision is never
restored. Independent backups live in another folder and are never touched by a cleanup.
"""
import shutil
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/maintenance/rule_updates"))
import retention  # noqa: E402

REVISIONS = ["r1", "r2", "r3", "r4", "r5"]  # r5 is the fifth installed revision
ACTIVE = "r5"


class Retention(unittest.TestCase):
    def test_fifth_revision_keeps_three_prior_and_removes_oldest(self):
        plan = retention.plan_retention(REVISIONS, ACTIVE, protected=[], revoked=[])
        self.assertEqual(sorted(plan["keep"]), ["r2", "r3", "r4", "r5"])
        self.assertEqual(plan["remove"], ["r1"])
        self.assertEqual(plan["blocked"], [])

    def test_protected_revision_is_not_removed(self):
        plan = retention.plan_retention(REVISIONS, ACTIVE, protected=["r1"], revoked=[])
        self.assertNotIn("r1", plan["remove"])
        self.assertIn("r1", plan["keep"])

    def test_revoked_retained_revision_removed_and_never_restored(self):
        plan = retention.plan_retention(REVISIONS, ACTIVE, protected=[], revoked=["r4"])
        self.assertIn("r4", plan["remove"])
        self.assertNotIn("r4", plan["keep"])
        candidates = retention.restore_candidates(REVISIONS, ACTIVE, revoked=["r4"])
        self.assertNotIn("r4", candidates)
        self.assertEqual(candidates[:1], ["r3"])

    def test_restore_of_older_state_picks_only_eligible(self):
        candidates = retention.restore_candidates(REVISIONS, ACTIVE, revoked=["r4", "r2"])
        self.assertEqual(candidates, ["r3", "r1"])

    def test_blocked_cleanup_reported_not_silent(self):
        plan = retention.plan_retention(REVISIONS, ACTIVE, protected=["r1"], revoked=["r1"])
        self.assertIn("r1", plan["blocked"])
        self.assertNotIn("r1", plan["remove"])

    def test_active_never_removed(self):
        plan = retention.plan_retention(REVISIONS, ACTIVE, protected=[], revoked=[ACTIVE])
        self.assertNotIn(ACTIVE, plan["remove"])

    def test_cleanup_leaves_independent_backups_untouched(self):
        root = Path(tempfile.mkdtemp(prefix="openwaf-008-retention-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        revisions_dir = root / "revisions"
        backups = root / "backups"
        for name in REVISIONS:
            (revisions_dir / name).mkdir(parents=True)
            (revisions_dir / name / "rules.conf").write_text("# synthetic\n")
        backups.mkdir()
        (backups / "r1.tar").write_text("independent backup\n")
        plan = retention.plan_retention(REVISIONS, ACTIVE, protected=[], revoked=[])
        retention.apply_plan(revisions_dir, plan)
        self.assertFalse((revisions_dir / "r1").exists())
        self.assertTrue((revisions_dir / "r5").exists())
        self.assertEqual((backups / "r1.tar").read_text(), "independent backup\n")


    def test_restore_rechecks_eligibility_on_use(self):
        # T028: a revision approved when retained but no longer eligible at use is not restored.
        eligible = lambda r: ["APPROVAL_REVOKED"] if r == "r3" else []
        candidates = retention.restore_candidates(REVISIONS, ACTIVE, revoked=[], eligible=eligible)
        self.assertNotIn("r3", candidates)
        self.assertEqual(candidates, ["r4", "r2", "r1"])

    def test_restore_without_recheck_keeps_existing_behaviour(self):
        candidates = retention.restore_candidates(REVISIONS, ACTIVE, revoked=[])
        self.assertEqual(candidates, ["r4", "r3", "r2", "r1"])

    def test_storage_failure_during_cleanup_is_reported_and_continues(self):
        # T027: a removal that fails (for example on a full or read-only volume) is reported with
        # its reason, the remaining surplus is still handled, and the active revision is untouched.
        root = Path(tempfile.mkdtemp(prefix="openwaf-008-retention-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        revisions_dir = root / "revisions"
        for name in REVISIONS:
            (revisions_dir / name).mkdir(parents=True)
        plan = {"keep": ["r2", "r3", "r5"], "remove": ["r1", "r4"], "blocked": []}
        real_rmtree = shutil.rmtree

        def failing_rmtree(path, *args, **kwargs):
            if Path(path).name == "r1":
                raise OSError(28, "No space left on device")
            return real_rmtree(path, *args, **kwargs)

        original = retention.shutil.rmtree
        retention.shutil.rmtree = failing_rmtree
        try:
            report = retention.apply_plan(revisions_dir, plan)
        finally:
            retention.shutil.rmtree = original
        self.assertEqual(report["removed"], ["r4"])
        self.assertIn("r1", report["failed"])
        self.assertTrue((revisions_dir / "r1").exists())
        self.assertFalse((revisions_dir / "r4").exists())
        self.assertTrue((revisions_dir / "r5").exists())

    def test_apply_plan_refuses_to_remove_active(self):
        root = Path(tempfile.mkdtemp(prefix="openwaf-008-retention-"))
        self.addCleanup(shutil.rmtree, root, ignore_errors=True)
        revisions_dir = root / "revisions"
        for name in REVISIONS:
            (revisions_dir / name).mkdir(parents=True)
        report = retention.apply_plan(
            revisions_dir, {"active": ACTIVE, "keep": [], "remove": [ACTIVE], "blocked": []})
        self.assertIn(ACTIVE, report["failed"])
        self.assertTrue((revisions_dir / ACTIVE).exists())


if __name__ == "__main__":
    unittest.main()
