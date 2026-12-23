# 005 · Updates, backup and recovery · Handoff

**Last updated**: 2026-12-23 · **Branch**: experimental · **Revision**: uncommitted (on bde589d)

## Stopping point

Feed refresh, scanning, the assessment run, the backup job and the host units exist and pass
on synthetic fixtures. 001 has since installed and run the two jobs on its test VM; nothing is on a site host, no real feed or inventory
is connected and unattended mutation is not enabled.

## Next action

The 001 test VM run is done (T007, T022, T030). Remaining for T028: inventory assets from
001 and real vendor advisories. In `tools/maintenance/assessment/scan.py`, pass
`--skip-java-db-update` or manage Trivy's Java database (without it an image holding Java
archives reports `SCANNER_ERROR` where there is no route).

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| T002, T003 | `tests/maintenance/fixtures/valid/`, `invalid/` | used by the suites below |
| T005, T006 | assessment: deadlines, ingestion, coverage, escalation | `tests/maintenance/us1` |
| T010, T011 | `tools/recovery/`, `docs/maintenance/recovery/` | `tests/maintenance/us2` |
| T014 | `tools/maintenance/selection/` | `tests/maintenance/us3` |
| T015, T016 | `tools/maintenance/activation/`, stand-in host | `tests/maintenance/activation` |
| T019, T020 | release manifest fields; `tools/maintenance/release/decide.py` | contracts suite, `tests/release` |
| T024, T036 | controlled-clock tests; `feed-health.json`, `patch-deadlines.json` | `evidence/maintenance/fixture-run/` (ignored, synthetic) |
| T027 | `tools/recovery/backup_job.py`; write during backup, omitted member, alert | `tests/maintenance/us2/test_backup_job.py`; `evidence/maintenance/fixture-2026-12-23/backup-manifest.json` |
| T034 | deadline calculator | `tests/maintenance/us1` |

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T001 | open | supplying teams and independent review |
| T004 | partial: suite runs from `tools/test.sh`; CI step present but no CI run of this tree | CI run, independent reproduction, real observations and restore |
| T007 | done: installed by 001 on the test VM; skipped run, held lock, retries and last success observed (`evidence/fixture-a/001-maintenance-run5/`) | |
| T008 | partial: missing sources and assets named; stale coverage clears only on reassessment | real producer output, MAINT-01/04 and SEC-03 observations, run history |
| T022 | done on fixtures: 6-hour timer fired by its calendar, signed offline mirror, bad signature flagged, stale after 25 hours. Fixtures are under `tests/maintenance/`, not `tests/fixtures/advisories` | T023: named sources; a converter for each vendor's advisory format |
| T028 | partial: image scanned by real Trivy under the unit; 12-hour timer, change and release triggers observed. No root filesystem or SBOM asset run on a host | inventory from 001, unmanaged software and OS build matching against real vendor advisories |
| T030 | partial (unticked at the checkpoint): container current, host missing, firmware unsupported, timers really stopped, `overdue` run off the VM flags all three | an independently operated monitor |
| T025 | partial: aligned export with change detection, encrypted snapshot, complete-only reference | scoped worker identity, protected key references on a host |
| T009, T013, T018 | partial: tests use a local repository and a stand-in host | independent worker, disposable site with observed traffic |
| T012, T017, T021 | open | real producer output and approved recovery targets |
| T026 | not started | backup custodian: RPO, RTO, retention, schedule, outside monitor |
| T031 to T033 | not started | separately administered backup target and roles; `deploy/backup-receiver/` path ownership |
| T023, T029, T035, T038, T041, T044, T047 | blocked | named site owners and their decisions |
| T037, T039, T042, T045, T048 | not started | Debian test VM, release build, signed package fixture |
| T040 | not started | names `deploy/debian/apt/` (001's path); site window (T041); test VM |
| T043 | not started | `build/release/` and signing authority |
| T046 | not started | OS-10 and APP-10 installers |
| T049 | partial: `docs/maintenance/` overview, recovery, operations, how-to, developer | publication and portal entry by 003 |
| T050 to T059 | open | a final candidate and other features |

## Interfaces and dependencies

| Interface | Direction | Contract version | Real or stand-in |
| --- | --- | --- | --- |
| Host operation (`isolate`, `apply`, `apply_revocations`, `observe`, `check`, `admit`) | consumes 001 | unversioned | stand-in `tests/maintenance/activation/host.py` |
| Site validation | consumes 002 | site 1.0.0 | shared `tools/contracts.py` |
| Identity database and permissions | consumes 003 | unversioned | stand-in files |
| Release manifest | provides | 1.0.0 draft, fields added | real schema |
| Recovery set | provides and consumes | 1.0.0 | real schema |
| Asset list (`assessment.json`: running version, image digest, `changedAt`) | consumes 001 | unversioned | synthetic |
| Advisory feed (`advisories.json` + Ed25519 signature) | consumes site | unversioned | synthetic |
| Host jobs fragment | provides 001 | unversioned | `deploy/maintenance/host-jobs.json` |

## Decisions

| Date | Decision | Reason | Affected requirement |
| --- | --- | --- | --- |
| 2026-12-22 | Added required `sequence`, `expiresAt`, `recoveryAssets`, `licenceReview`, `evidence` to the draft manifest | ordering, expiry and T019 bindings | FR-005-06, FR-005-09 |
| 2026-12-22 | Detached Ed25519 signature over the manifest bytes, checked with OpenSSL | no new dependency | FR-005-06 |
| 2026-12-22 | Rollback only to a release the candidate lists in `restoreCompatibleWith`, otherwise stay isolated | the candidate may have migrated state | FR-005-08 |
| 2026-12-22 | Any finding not `fixed` blocks automatic promotion | no waiver promotes automatically | FR-005-10, FR-005-11 |
| 2026-12-23 | A report made before an asset change or against other advisory data is a gap | stale status clears only on reassessment | FR-005-01 |
| 2026-12-23 | R1 as corrected (`NOTES.md`): without a signed-feed or vendor release time, due is the earlier of discovery and scanner publication date plus the period; flagged. A due time already set never moves later | unknown data never gives a longer deadline | FR-005-02 |
| 2026-12-23 | The Trivy databases are downloaded by the six-hour feed job from configured OCI repositories only; scans never download | no invented upstream | FR-005-01 |
| 2026-12-23 | Only a successful, supported scan covering the same package class closes a scanner finding | shrinking coverage must not remove a finding | FR-005-08, FR-005-10 |
| 2026-12-22 | An unknown release time sets the deadline to discovery time | unknown data never lengthens a deadline | FR-005-02 |

## Configuration and usage

Needs Python 3 with `jsonschema`, OpenSSL 3, restic (0.20.0 used), `systemd-analyze` for the
suite, and Trivy 0.77.0 on a host. See `docs/maintenance/`.

```
tools/test.sh maintenance
python3 tests/maintenance/record_evidence.py
```

## Tests executed

| Date | Command or case | Result | Candidate | Evidence |
| --- | --- | --- | --- | --- |
| 2026-12-22 | us1 (21), us2 (5), us3 (4), activation (9), release (11) | Passed, fixtures only | uncommitted on 6971572 | console |
| 2026-12-22 | `tools/test.sh` (existing suites) | Passed | same working tree, including other features' changes | console |
| 2026-12-22 | GATE-01 to GATE-06 in CI | Skipped | none | not wired (T051) |
| 2026-12-23 | New us1 and us2 assertions before implementation | Failed as expected (16 errors in us1; missing `backup_job`) | on bde589d | `evidence/maintenance/red-2026-12-23/` |
| 2026-12-23 | `tools/test.sh maintenance`: us1 (51), us2 (9), us3 (4), activation (9), release (11) | Passed, fixtures only | uncommitted on bde589d | `evidence/maintenance/fixture-2026-12-23/` |
| 2026-12-23 | R1 and scanner database assertions before implementation | Failed as expected (3 failures, 9 errors) | on bde589d | `evidence/maintenance/red-2026-12-23/r1-and-scanner-db.txt` |
| 2026-12-23 | `tools/test.sh maintenance repository`: us1 (63), us2 (9), us3 (4), activation (9), release (11), repository (25) | Passed, fixtures only | same working tree | `evidence/maintenance/fixture-2026-12-23/test-output-r1.txt` |
| 2026-12-23 | R1 correction assertions before the change | Failed as expected | on bde589d | `evidence/maintenance/red-2026-12-23/r1-correction.txt` |
| 2026-12-23 | `tools/test.sh maintenance repository contracts` and website tests after the correction | Passed, fixtures only | same working tree | `evidence/maintenance/fixture-2026-12-23/test-output-final.txt` |
| 2026-12-23 | `tools/test.sh repository contracts`; website tests | Passed | same working tree, including others' changes | console |
| 2026-12-23 | `scan.py` with real Trivy 0.77.0, cached database, offline, on a synthetic SBOM and two local images | Reports parsed; adapter check only, not an assessment of a candidate | none | console |
| 2026-12-23 | `tests/appliance/host/run-maintenance.sh` on the 001 test VM (synthetic feed, assets and owner) | 85 of 87; the two failed checks were a harness error, fixed, and that phase alone rerun 4 of 4. Three earlier runs failed (missing Java database, SSH timeout, harness race) and are kept | uncommitted on bde589d | `evidence/fixture-a/001-maintenance-run5/` |
| 2026-12-22 | UPD-01, UPD-02, OPS-01, MAINT-01 to 04, SEC-01 to 06 on a running system | Skipped | none | no host or candidate |

## Known issues and deviations

- First red run of the five suites failed only on missing modules. Later additions
  (ingestion, job, rollback compatibility, installed identity) failed on behaviour or
  absence before they passed.
- Tests use `unittest`, not pytest or xUnit. Code is under `tools/maintenance/`, not the
  `ops/` and `tools/patch-deadlines` paths the work orders name.
- Trivy's `PublishedDate` is usually the CVE/NVD publication date, not the vendor's release, so
  without a feed entry a finding is due no later than discovery. Workable triage needs signed
  feeds that carry vendor release times.
- The database download has only run against a fake Trivy; no registry was contacted.
- Alerts are written to `scan-coverage.json`; nothing delivers them (T035, 004).
- A change during a running assessment may not retrigger the path unit; the next report then
  shows `REPORT_PREDATES_CHANGE` or the 12-hour timer covers it.
- `website/build.py` does not list the three new maintenance guides.
- Version matching is exact against the advisory's affected list; no distribution
  version comparison or backport check.
- The restored manifest is protected by restic's repository authentication and member
  digests; it is not separately signed.
- The 001 `openwaf-assess` timer is a daily drift check, not the 005 `assessment.timer`.

## Migration and rollback

Nothing is deployed. Reverting the working tree removes the feature; manifests written
for the earlier draft schema lack the new required fields.

## Checkpoint correction, 2026-12-23

T030 is unticked again. The overdue check on the stopped timer was run by hand from the development machine, not by an independently operated monitor. The other T030 observations stand. `scan.py` now passes `--skip-java-db-update`; the VM maintenance proof has not been rerun since.
