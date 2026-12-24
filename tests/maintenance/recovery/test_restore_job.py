"""BAK-12 (T037), FR-005-05, MAINT-03: the isolated restore job.

Uses the real restic binary with a disposable local repository; a missing restic
is an error. These tests show the job's decisions on one machine. They do not
show a clean host, custody separation or approved targets: the targets here are
synthetic. The fresh-VM run is tests/maintenance/recovery/host/run-t037.sh.
"""
import json
import sqlite3
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "tools/recovery"))
import recovery  # noqa: E402
import restore_job  # noqa: E402

CREATED = "2026-12-22T00:00:00Z"
INCIDENT = "2026-12-22T02:00:00Z"
VERIFIED = "2026-12-22T02:05:00Z"
PYTHON = sys.executable


def python(code):
    return [PYTHON, "-I", "-c", code]


PASS = python("raise SystemExit(0)")
FAIL = python("raise SystemExit(1)")
# Passes only if the restored permissions already carry the revocation: proves the order.
REVOKED_FIRST = python(
    "import json,os,sys;"
    "g={x['grant']:x['revokedAt'] for x in json.load(open(os.environ['RESTORED']+'/permissions'))['grants']};"
    "sys.exit(0 if g['grant-removed'] and g['grant-kept'] is None else 1)")
# The stand-in for admitting traffic: records what the permissions were at that moment.
ADMIT = python(
    "import os,shutil;"
    "s=os.environ['RESTORE_STATE'];"
    "open(s+'/admit-calls','a').write('x');"
    "shutil.copy(os.environ['RESTORED']+'/permissions', s+'/permissions-at-admission.json')")


class RestoreJob(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.dir = Path(tmp.name)
        self.site = self.dir / "site"
        self.site.mkdir()
        for name in recovery.FILE_MEMBERS:
            (self.site / name).write_text(f"synthetic {name}\n")
        (self.site / "permissions").write_text(json.dumps(
            {"grants": [{"grant": "grant-removed", "revokedAt": None}, {"grant": "grant-kept", "revokedAt": None}]}))
        self.db = self.dir / "identity.sqlite3"
        with sqlite3.connect(self.db) as con:
            con.execute("create table record(label text)")
            con.execute("insert into record values ('labelled-transaction')")
        (self.dir / "password").write_text("synthetic-fixture-only\n")
        self.repo = recovery.Repository(self.dir / "repo", self.dir / "password")
        self.repo.init()
        made = recovery.backup(self.repo, self.site, self.db, self.dir / "export", self.dir / "last-complete.json",
                               "release-a", CREATED, CREATED, "secret:recovery/key-a",
                               "schema-1")
        self.assertEqual(made["result"], "complete")
        self.snapshot = made["snapshot"]
        self.write("revocations.json", {"asOf": "2026-12-22T01:30:00Z", "revoked": ["grant-removed"]})
        self.write("eligibility.json", {"asOf": "2026-12-22T01:45:00Z", "eligible": ["release-a"]})
        self.write("targets.json", {"recoveryTimeSeconds": 600, "dataAgeSeconds": 86400,
                                    "approvedBy": "custodian-synthetic", "approvedAt": "2026-12-01T00:00:00Z"})
        self.n = 0

    def write(self, name, value):
        (self.dir / name).write_text(json.dumps(value))
        return str(self.dir / name)

    def config(self, **changes):
        self.n += 1
        config = {
            "repository": str(self.dir / "repo"), "passwordFile": str(self.dir / "password"),
            "snapshot": self.snapshot, "target": str(self.dir / f"restored-{self.n}"),
            "state": str(self.dir / f"state-{self.n}"), "incident": INCIDENT,
            "revocationsFile": str(self.dir / "revocations.json"),
            "eligibilityFile": str(self.dir / "eligibility.json"),
            "targetsFile": str(self.dir / "targets.json"),
            "checks": [{"name": "service-up", "kind": "service", "command": PASS},
                       {"name": "loopback-only", "kind": "network", "command": PASS},
                       {"name": "revoked-grant-blocked", "kind": "policy", "command": REVOKED_FIRST},
                       {"kind": "browser", "notApplicable": "no portal in this fixture"}],
            "admit": ADMIT,
        }
        config.update(changes)
        return config

    def run_job(self, config, clock=lambda: VERIFIED):
        report = restore_job.run(config, clock)
        state = Path(config["state"])
        self.assertEqual(json.loads((state / "disaster-recovery-report.json").read_text()), report)
        calls = (state / "admit-calls").read_text() if (state / "admit-calls").exists() else ""
        return report, len(calls), state

    def assertIsolated(self, config, reasons, **kwargs):
        report, calls, state = self.run_job(config, **kwargs)
        self.assertEqual((report["admit"], report["reasons"], calls), (False, reasons, 0))
        self.assertFalse((state / "admitted.json").exists())
        return report

    def test_a_sound_set_is_restored_checked_and_only_then_admitted(self):
        report, calls, state = self.run_job(self.config())
        self.assertEqual((report["admit"], report["reasons"], calls), (True, [], 1))
        self.assertEqual((report["elapsedSeconds"], report["dataAgeSeconds"]), (300, 7200))
        self.assertEqual((report["incidentAt"], report["verifiedAt"], report["setCreatedAt"]),
                         (INCIDENT, VERIFIED, CREATED))
        self.assertEqual((report["snapshot"], report["release"]), (self.snapshot, "release-a"))
        self.assertEqual((report["releaseDigest"], report["migrationVersion"]),
                         (recovery.digest(self.site / "release"), "schema-1"))
        self.assertEqual(report["revocations"], {"asOf": "2026-12-22T01:30:00Z", "applied": ["grant-removed"]})
        self.assertEqual(report["targets"]["approvedBy"], "custodian-synthetic")
        results = {c["kind"]: c["result"] for c in report["checks"]}
        self.assertEqual(results, {"service": "passed", "network": "passed", "policy": "passed",
                                   "browser": "not-applicable"})
        self.assertEqual(next(c for c in report["checks"] if c["kind"] == "browser")["detail"],
                         "no portal in this fixture")
        at_admission = json.loads((state / "permissions-at-admission.json").read_text())
        self.assertEqual({g["grant"]: g["revokedAt"] for g in at_admission["grants"]},
                         {"grant-removed": "2026-12-22T01:30:00Z", "grant-kept": None})
        self.assertEqual(json.loads((state / "admitted.json").read_text())["snapshot"], self.snapshot)
        with sqlite3.connect(Path(report["folder"]) / "identity-database") as con:
            self.assertEqual(con.execute("select label from record").fetchall(), [("labelled-transaction",)])

    def test_missing_stale_or_unapproved_inputs_keep_the_host_isolated(self):
        cases = (
            ({"revocationsFile": str(self.dir / "absent.json")}, ["NO_CURRENT_REVOCATIONS"]),
            ({"revocationsFile": self.write("old.json", {"asOf": "2026-12-01T00:00:00Z", "revoked": []})},
             ["REVOCATIONS_OLDER_THAN_SET"]),
            ({"eligibilityFile": str(self.dir / "absent.json")}, ["INELIGIBLE_RELEASE:NO_ELIGIBILITY_RECORD"]),
            ({"eligibilityFile": self.write("other.json", {"asOf": INCIDENT, "eligible": ["release-b"]})},
             ["INELIGIBLE_RELEASE:RELEASE_NOT_ELIGIBLE"]),
            ({"targetsFile": str(self.dir / "absent.json")}, ["NO_APPROVED_TARGETS"]),
            ({"targetsFile": self.write("unapproved.json", {"recoveryTimeSeconds": 600, "dataAgeSeconds": 86400})},
             ["NO_APPROVED_TARGETS"]),
            ({"targetsFile": self.write("fast.json", {"recoveryTimeSeconds": 60, "dataAgeSeconds": 86400,
                                                       "approvedBy": "custodian-synthetic",
                                                       "approvedAt": "2026-12-01T00:00:00Z"})},
             ["RECOVERY_TIME_EXCEEDED"]),
            ({"targetsFile": self.write("fresh.json", {"recoveryTimeSeconds": 600, "dataAgeSeconds": 60,
                                                        "approvedBy": "custodian-synthetic",
                                                        "approvedAt": "2026-12-01T00:00:00Z"})},
             ["DATA_TOO_OLD"]),
        )
        for change, reasons in cases:
            with self.subTest(reasons):
                self.assertIsolated(self.config(**change), reasons)

    def test_a_failed_or_hung_check_keeps_the_host_isolated_and_is_named(self):
        hang = python("import time; time.sleep(30)")
        for command, detail in ((FAIL, "exit 1"), (hang, "timeout"), (["/nonexistent/check"], "could not run")):
            with self.subTest(detail):
                config = self.config(checkTimeoutSeconds=1)
                config["checks"][1] = {"name": "loopback-only", "kind": "network", "command": command}
                report = self.assertIsolated(config, ["CHECK_FAILED:loopback-only", "VERIFICATION_FAILED"])
                failed = next(c for c in report["checks"] if c["kind"] == "network")
                self.assertEqual(failed["result"], "failed")
                self.assertIn(detail, failed["detail"])
                # Every check still ran, so one run reports every failure.
                self.assertEqual(next(c for c in report["checks"] if c["kind"] == "policy")["result"], "passed")

    def test_a_corrupt_or_mismatched_set_is_refused_before_any_check_runs(self):
        export = self.dir / "export"
        (export / "policy").write_text("altered\n")
        altered = self.repo.snapshot(export)
        report = self.assertIsolated(self.config(snapshot=altered), ["CORRUPT_MEMBER:policy"])
        self.assertEqual({c["result"] for c in report["checks"]}, {"not-run"})
        report = self.assertIsolated(self.config(snapshot="0" * 8), ["REPOSITORY_ERROR"])
        self.assertEqual({c["result"] for c in report["checks"]}, {"not-run"})

    def test_a_target_that_is_not_empty_is_refused_untouched(self):
        config = self.config()
        Path(config["target"]).mkdir()
        (Path(config["target"]) / "left-over").write_text("earlier state\n")
        self.assertIsolated(config, ["TARGET_NOT_EMPTY"])
        self.assertEqual(sorted(p.name for p in Path(config["target"]).iterdir()), ["left-over"])

    def test_a_failed_admission_is_not_reported_as_admitted(self):
        report, _, state = self.run_job(self.config(admit=FAIL))
        self.assertEqual((report["admit"], report["reasons"]), (False, ["ADMISSION_FAILED"]))
        self.assertFalse((state / "admitted.json").exists())

    def test_an_earlier_admission_marker_does_not_survive_a_refused_run(self):
        config = self.config()
        self.run_job(config)
        again = self.config(state=config["state"], eligibilityFile=str(self.dir / "absent.json"))
        report = restore_job.run(again, lambda: VERIFIED)
        self.assertFalse(report["admit"])
        self.assertFalse((Path(config["state"]) / "admitted.json").exists())

    def test_every_kind_of_check_must_be_declared_or_the_job_does_not_start(self):
        for kind in restore_job.KINDS:
            with self.subTest(kind):
                config = self.config()
                config["checks"] = [c for c in config["checks"] if c["kind"] != kind]
                path = self.write(f"config-{kind}.json", config)
                done = subprocess.run([PYTHON, "-I", str(ROOT / "tools/recovery/restore_job.py"), path],
                                      capture_output=True, text=True)
                self.assertEqual(done.returncode, 2, done.stderr)
                self.assertIn(f"no {kind} check", done.stderr)
                self.assertFalse(Path(config["target"]).exists())
        config = self.config()
        config["checks"][3] = {"kind": "browser", "notApplicable": ""}
        done = subprocess.run([PYTHON, "-I", str(ROOT / "tools/recovery/restore_job.py"),
                               self.write("config-empty-reason.json", config)], capture_output=True, text=True)
        self.assertEqual(done.returncode, 2, done.stderr)

    def test_command_line_exit_codes_and_real_clock(self):
        # Real clock: the incident is now, so the synthetic one-day data-age target is exceeded only
        # if the set is old. The set is from 2026-12-22T00:00:00Z, so allow a generous age here.
        self.write("targets.json", {"recoveryTimeSeconds": 600, "dataAgeSeconds": 10 ** 9,
                                    "approvedBy": "custodian-synthetic", "approvedAt": "2026-12-01T00:00:00Z"})
        config = self.config()
        del config["incident"]
        done = subprocess.run([PYTHON, "-I", str(ROOT / "tools/recovery/restore_job.py"),
                               self.write("config.json", config)], capture_output=True, text=True)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)
        report = json.loads((Path(config["state"]) / "disaster-recovery-report.json").read_text())
        self.assertTrue(report["admit"])
        self.assertGreaterEqual(report["elapsedSeconds"], 0)
        self.assertLess(report["elapsedSeconds"], 120)
        refused = self.config(eligibilityFile=str(self.dir / "absent.json"))
        done = subprocess.run([PYTHON, "-I", str(ROOT / "tools/recovery/restore_job.py"),
                               self.write("config-refused.json", refused)], capture_output=True, text=True)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)

    def test_the_report_holds_no_repository_password(self):
        report, _, state = self.run_job(self.config())
        self.assertNotIn("synthetic-fixture-only", (state / "disaster-recovery-report.json").read_text())
        self.assertNotIn("passwordFile", report)


if __name__ == "__main__":
    unittest.main()
