"""Migration interruption and recovery (T047 RED, T048 GREEN; FR-009-16, CON-16).

Expected result: resume or restore safely; no restored privilege or policy downgrade; affected
routes isolated when no eligible recovery exists. The clean-host case takes a real restic set
(005 backup) and rebuilds it in a disposable container that holds only the repository, its
password, the code and the schemas, with no network.
"""
import json
import shutil
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "tools" / "consolidation"))
sys.path.insert(0, str(ROOT / "tools" / "recovery"))
import migration  # noqa: E402
import recovery  # noqa: E402

CASES = json.loads((HERE / "fixtures" / "interruptions.json").read_text())
STEPS = ["freeze-writers", "capture-state", "verify-recovery", "switch", "verify-active", "retire-previous"]
PREVIOUS, TARGET = CASES["previous"], CASES["target"]


def decide(in_flight, observed, *, completed=None, candidates=None, target=TARGET,
           revocations=CASES["revocations"]):
    journal = {"previous": PREVIOUS["release"], "target": target["release"],
               "completed": STEPS[:STEPS.index(in_flight)] if completed is None else completed,
               "inFlight": in_flight}
    active = {"previous": PREVIOUS["release"], "target": target["release"]}.get(observed, observed)
    return migration.decide(journal, active, [PREVIOUS, target] if candidates is None else candidates,
                            revocations, CASES["minimumPolicyVersion"], CASES["now"])


class InterruptionTests(unittest.TestCase):
    def test_each_interrupted_transition_resumes_from_observed_state(self):
        for case in CASES["interruptions"]:
            with self.subTest(case=(case["inFlight"], case["observed"])):
                result = decide(case["inFlight"], case["observed"])
                self.assertEqual((case["action"], case["nextStep"]), (result["action"], result["nextStep"]))
                self.assertIn("grant-test-revoked", result["revoked"])

    def test_unknown_active_release_restores_the_eligible_previous(self):
        result = decide("switch", "release-test-unknown", candidates=[PREVIOUS])
        self.assertEqual(("restore", PREVIOUS["release"]), (result["action"], result["release"]))

    def test_switch_is_not_accepted_without_a_verified_recovery(self):
        result = decide(None, "target", completed=["freeze-writers"])
        self.assertEqual(("restore", PREVIOUS["release"]), (result["action"], result["release"]))

    def test_expired_target_is_abandoned_for_the_previous(self):
        expired = dict(TARGET, eligibleUntil=CASES["now"])
        result = decide("switch", "target", target=expired)
        self.assertEqual(("restore", PREVIOUS["release"]), (result["action"], result["release"]))

    def test_no_eligible_recovery_isolates(self):
        for spoil in ({"eligibleUntil": "2026-12-01T00:00:00Z"}, {"verified": False},
                      {"prohibitedContent": True}, {"policyVersion": 6}):
            with self.subTest(spoil=spoil):
                result = decide("switch", "release-test-unknown", candidates=[dict(PREVIOUS, **spoil)])
                self.assertEqual(("isolate", None), (result["action"], result["release"]))
                self.assertTrue(result["reasons"])

    def test_without_current_revocations_nothing_is_restored(self):
        result = decide("switch", "target", revocations=None)
        self.assertEqual(("isolate", ["NO_CURRENT_REVOCATIONS"]), (result["action"], result["reasons"]))

    def test_out_of_order_journal_is_refused(self):
        with self.assertRaises(migration.MigrationError):
            decide("switch", "previous", completed=["switch"])


class CleanHostRebuildTests(unittest.TestCase):
    """A real 005 recovery set rebuilt where nothing of the source installation exists."""

    @classmethod
    def setUpClass(cls):
        temporary = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temporary.cleanup)
        cls.dir = Path(temporary.name)
        site = cls.dir / "site"
        site.mkdir()
        for name in recovery.FILE_MEMBERS:
            (site / name).write_text(f"synthetic {name}\n")
        (site / "permissions").write_text(json.dumps({"grants": [
            {"grant": "grant-test-revoked", "revokedAt": None},
            {"grant": "grant-test-kept", "revokedAt": None}]}))
        database = cls.dir / "identity.sqlite"
        connection = sqlite3.connect(database)
        connection.execute("create table synthetic (id integer)")
        connection.commit()
        connection.close()
        (cls.dir / "password").write_text("synthetic-test-only\n")
        repository = recovery.Repository(cls.dir / "repository", cls.dir / "password")
        repository.init()
        made = recovery.backup(repository, site, database, cls.dir / "export", cls.dir / "last.json",
                               PREVIOUS["release"], "2026-12-24T08:00:00Z", "2026-12-24T08:00:00Z",
                               "secret:recovery/key-test", "schema-test-1")
        assert made["result"] == "complete", made
        cls.snapshot = made["snapshot"]
        shutil.rmtree(site)
        database.unlink()

    def rebuild(self, candidate):
        custody = Path(tempfile.mkdtemp(dir=self.dir))
        shutil.copytree(self.dir / "repository", custody / "repository")
        shutil.copyfile(self.dir / "password", custody / "password")
        request = {"snapshot": self.snapshot, "candidates": [candidate],
                   "revocations": CASES["revocations"], "minimumPolicyVersion": 7,
                   "now": CASES["now"], "incident": "2026-12-24T09:30:00Z",
                   "targets": {"recoveryTimeSeconds": 3600, "dataAgeSeconds": 86400}}
        (custody / "request.json").write_text(json.dumps(request))
        return migration.run_on_clean_host(custody, ROOT)

    def test_rebuild_keeps_revocations_and_admits_the_eligible_set(self):
        result = self.rebuild(PREVIOUS)
        self.assertEqual("serve", result["routes"], result)
        grants = {g["grant"]: g["revokedAt"] for g in result["grants"]}
        self.assertEqual({"grant-test-revoked": CASES["revocations"]["asOf"], "grant-test-kept": None}, grants)
        self.assertFalse(result["sourcePresent"])

    def test_expired_candidate_leaves_routes_isolated(self):
        result = self.rebuild(dict(PREVIOUS, eligibleUntil="2026-12-01T00:00:00Z"))
        self.assertEqual("isolated", result["routes"], result)
        self.assertIn("INELIGIBLE_RELEASE:EXPIRED", result["reasons"])


if __name__ == "__main__":
    unittest.main()
