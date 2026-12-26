# 005 · Updates, backup and recovery · Handoff

**Last updated**: 2026-12-23 (session 3) · **Branch**: experimental · **Revision**: uncommitted (on a8f7b88 with other agents' changes)

## Stopping point

Session 3 added the H-08, H-05 and H-23 release checks (scan coverage, freshness, fixable and carried
findings; SBOM licence; acceptance ledger) with tests under `tests/release/`, all passing. Each check
blocks on the real checkout, which is the honest state: the candidate is not frozen and several
owners must act (see Outstanding work). T027's clauses ran on test VM b005 except the approved schedule.
T008 and T022 cannot close: both need a real advisory feed (T023) and inventory from 001. Nothing is
ticked in session 3. No site host, real feed or real inventory is connected; unattended mutation stays off.

## Next action

1. Owners of the images named in `docs/maintenance/release-gates.md` update pins or rebuild, then
   `tools/release/collect_scan.py` and `scan_gate.py` run again on a fresh database (the current one is
   from 2026-12-22 19:13 UTC and goes stale after 24 hours).
2. Owner decides the proposed allow list (`tools/release/licence-allow.json`) and approves or amends
   the notices and source approach; a person does the legal review in `docs/maintenance/licence-review-pack.md`.
3. Owner signs the exception register for unfixable findings (H-08), or none promotes.
4. T023 (feed owner and offline import path), T026 (backup schedule, custodian), then T012 and T017.
5. Shared-file changes listed under "Shared-file entries" below go to the integration owner.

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
| T027 (not ticked; see session 3) | `tools/recovery/backup_job.py`; write during backup, omitted member, alert | `tests/maintenance/us2/test_backup_job.py`; `evidence/maintenance/fixture-2026-12-23/backup-manifest.json`; test VM run `evidence/maintenance/t027-b005-20261223T082450Z/` |
| T034 | deadline calculator | `tests/maintenance/us1` |

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T001 | open | supplying teams and independent review |
| T004 | partial: suite runs from `tools/test.sh`; CI step present but no CI run of this tree | CI run, independent reproduction, real observations and restore |
| T007 | done: installed by 001 on the test VM; skipped run, held lock, retries and last success observed (`evidence/fixture-a/001-maintenance-run5/`) | |
| T008 | unticked 2026-12-23 (review.md H-09); fixture assertions pass: exact UTC table, leap years, overdue, unknowns, every missing asset and source named (`tests/maintenance/us1/test_sc_005_01.py`); evidence `evidence/maintenance/sc-005-01/`. The redacted real-producer run history is still to come from 001 | real producer output and MAINT-01/04, SEC-03 observations on a host |
| T022 | unticked 2026-12-23 (review.md H-09); fixture evidence only: 6-hour timer fired by its calendar, signed offline mirror, bad signature flagged, stale after 25 hours. Fixtures are under `tests/maintenance/`, not `tests/fixtures/advisories` | T023: named sources; a converter for each vendor's advisory format |
| T028 | partial: image scanned by real Trivy under the unit; 12-hour timer, change and release triggers observed. No root filesystem or SBOM asset run on a host | inventory from 001, unmanaged software and OS build matching against real vendor advisories |
| T030 | partial (unticked at the checkpoint): container current, host missing, firmware unsupported, timers really stopped, `overdue` run off the VM flags all three | an independently operated monitor |
| T025 | partial: aligned export with change detection, encrypted snapshot, complete-only reference | scoped worker identity, protected key references on a host |
| T018 | partial: coverage-shrink gate (`FINDING_DROPPED`, `priorFindings` required in a candidate) written red first and then passing, in `tests/release/test_shrunk_coverage.py` (moved from `tests/maintenance/us4/` so `tools/test.sh` runs it); FR-005-09 SBOM and identity, SEC-01/02/03 and OPS-01 cases not written | SBOM per platform and an independent second decision run |
| T009, T013 | partial: tests use a local repository and a stand-in host | independent worker, disposable site with observed traffic |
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

## Session 2 record, 2026-12-23

| Step | Result | Evidence |
| --- | --- | --- |
| T008 assertions (`test_sc_005_01.py`) | First run failed on the test's own fixture: the runner returned a valid report for the `host` rootfs, so the host was not missing. Corrected the fixture to two undelivered vendor reports; all 5 then pass. The assertions pass on the existing code, so no defect was found | `evidence/maintenance/sc-005-01/test-output.txt` |
| T018 red | Before the change: 3 failures, a dropped prior finding promoted (`promote: true`) and a candidate without `priorFindings` was not refused (exit 0) | `evidence/maintenance/red-2026-12-23/us4-shrunk-coverage.txt` |
| T018 green | `decide.py` blocks `FINDING_DROPPED:<id>` for a prior finding absent from `findings`; a missing `priorFindings` key exits 2. `tests/release/test_gates.py` candidate gained `"priorFindings": []` | `tools/test.sh maintenance` (exit 0, `sc-005-01/test-output.txt`) |

Schema change needed outside this feature: `schemas/release-manifest.schema.json` should gain a
required `priorFindings` array of finding IDs (owner: shared schemas, not edited here).

## Migration and rollback

Nothing is deployed. Reverting the working tree removes the feature; manifests written
for the earlier draft schema lack the new required fields.

## Checkpoint correction, 2026-12-23

T030 is unticked again. The overdue check on the stopped timer was run by hand from the development machine, not by an independently operated monitor. The other T030 observations stand. `scan.py` now passes `--skip-java-db-update`; the VM maintenance proof has not been rerun since.

## Session 3 record, 2026-12-23

### What was built

| Item | Code | Tests |
| --- | --- | --- |
| Scan inventory from tracked compose files and Dockerfiles; drift check | `tools/release/inventory.py`, `tools/release/scan-inventory.json` (19 targets, 20 references, six variables bound by image ID) | `tests/release/test_inventory.py` |
| Scan of every target with the cached Trivy database, offline; failures recorded as failed | `tools/release/collect_scan.py` | `tests/release/test_scan_gate.py` (fake Trivy) |
| Coverage, freshness (24 h), fixable and carried-findings gates; occurrences and unique pairs from one result; exception must be signed by someone other than the implementer | `tools/release/scan_gate.py` | `tests/release/test_scan_gate.py` (27 tests, red first) |
| SBOM licence check: missing SBOM, no licence, disallowed or unrecognised licence, WITH exceptions, no notices line, AGPL without an exact-version source | `tools/release/licence_gate.py`; proposed `tools/release/licence-allow.json` (status: owner approval required); `tools/release/licence-sources.json` (empty) | `tests/release/test_licence_gate.py` (16 tests) |
| Acceptance ledger: one verdict per case in `specs/acceptance.md` (36 rows), for the exact candidate; flake and independence rules | `tools/release/ledger.py` | `tests/release/test_ledger.py` (13 tests) |
| Host run of TEST-BAK-10 (T027) on replica b005 with restic 0.20.0 | `tests/maintenance/host/run-t027.sh`, `tests/maintenance/host/t027_backup_guest.py` | Guest checks, all passed |
| Docs: release gates, licence review pack; overview and developer links | `docs/maintenance/release-gates.md`, `docs/maintenance/licence-review-pack.md` | not a code path |
| Fixture repair: `priorFindings` added to manifest fixtures (the shared schema now requires it) | `tests/maintenance/fixtures/valid/release-a.json`, `release-b.json`, `invalid/prohibited-rollback.json`, `invalid/wrong-platform.json` | us3 suite (4 tests) |

### Commands and real results

| Command | Result | Evidence |
| --- | --- | --- |
| `tests/release/test_scan_gate.py` before the module existed | Error: no module (expected) | `evidence/maintenance/scan-gate-2026-12-23/red.txt` |
| `collect_scan.py` on the 19 targets, cached database, offline | Exit 0 after the rerun; the first run failed three local images by digest reference (the daemon cannot resolve them), so they are now bound by image ID | `scan-run1-digest-refs.json`, `collect-run1.log`, `scan-run2.json`, `collect-run2.log` |
| `scan_gate.py` on run 2 | Blocked: 261 fixable findings, 3,770 unfixable findings with no exception, `UNRESOLVED_REFERENCE:${BASE_REFERENCE}`; occurrences critical 2, high 517, medium 2,524, low 855, unknown 141; unique pairs critical 2, high 511, medium 2,522, low 855, unknown 141 (database 2026-12-22 19:13 UTC) | `gate-input-run2.json`, `gate-run2.json` (regenerated after the register dedupe; counts unchanged) |
| `licence_gate.py` on seven Syft SBOMs (1,612 components) | Blocked, 2,078 reasons: 874 `LICENCE_MISSING`, 695 `LICENCE_UNRECOGNISED`, 448 `NOTICE_MISSING`, 61 `LICENCE_NOT_ALLOWED`. The first output (2,181 reasons, before the allow list was extended) was overwritten by the second; the counts here are its replacement | `licence-2026-12-23/` |
| `ledger.py` for the current candidate, no records | Exit 1: 36 of 36 `Inconclusive` (`NO_RECORD`); candidate `a8f7b88+tree:9931ab…` | `ledger-2026-12-23/` |
| `tests/release` (all) | 75 tests OK | `test-output-release-final.txt` |
| `us1`, `us2`, `us3`, `activation` run directly | All OK (us3 failed 4 before the fixture repair, then OK) | `us3-before-priorFindings.txt`, `us3-after-priorFindings.txt` |
| `tools/test.sh maintenance` | Printed `== maintenance passed`, but us3 printed `FAILED (failures=4)` before the repair: the `each` helper does not fail the suite (see Known issues) | console (scratch copy) |
| `run-t027.sh` on replica b005 (Debian 13, restic 0.20.0, synthetic data) | Pass: complete backup with a writer running (126 labelled writes; 13 inside the cut, an exact prefix); restore integrity ok; manifest has eight members and the cut time; omitted member refused with exit 1 and `MISSING_MEMBER:documents`; last complete reference and manifest unchanged; no plaintext export left; one snapshot | `t027-b005-20261223T082450Z/` |

### Decisions

| Date | Decision | Reason | Affected requirement |
| --- | --- | --- | --- |
| 2026-12-23 | Local `openwaf/*:local` images are bound by immutable image ID (`sha256:…`), not by digest reference | The daemon reports a different digest (index) than Trivy (config) for the same image and cannot resolve the digest form | FR-005-09, H-08 |
| 2026-12-23 | `BASE_REFERENCE` (009 test Dockerfile, per-run base image) stays unbound and is reported; the repository test pins this single known gap | It names an ephemeral local tag, so no immutable identity exists; the release gate must still block | H-08 coverage |
| 2026-12-23 | Licence allow list is a proposal (permissive licences and copyleft system components); owner decides | Policy, not an engineering fact (H-05) | FR-005-09 |
| 2026-12-23 | GATE-01 to GATE-06 are not recorded as verdicts: the decision-logic tests are not independent of the implementer | Principle VI and H-07; the ledger refuses a record whose verifier is the implementer | acceptance ledger |
| 2026-12-23 | T027 not ticked: the approved-schedule clause depends on T026 | The task text names a schedule; none is approved | FR-005-03 |

### Still open, per task

| Task | State after session 3 |
| --- | --- |
| T008 | Real producer history still needs a real feed (T023) and inventory from 001. Not ticked |
| T022 | Named source and converters (T023) still open. Not ticked |
| T027 | Test-VM run recorded; approved schedule (T026) open. Not ticked |
| T018 | Gates built and tested; SEC-01 to SEC-03 and OPS-01 need a frozen candidate, the image fixes above, and the owner's exceptions. Not ticked |
| T051 | Decision-logic tests exist in `tests/release/`; CI run and independent verdict records not done. Not ticked |
| T004 | CI run of this tree and independent reproduction not done |

## Known issues and deviations (session 3)

- `tools/test.sh` `each()` does not stop on a failing directory, so the `maintenance` suite printed "passed" while us3 failed. Shared file: integration owner to fix (not edited here).
- Debian host packages of the test VM are not in the inventory; no rootfs scan has run. Trivy and its database were not copied to replica b005.
- Licence data: Syft reports no licence for most Debian packages (`NOASSERTION`) and only `LicenseRef-*` hashes for many more; Grafana's Go modules carry no licence, so the AGPL check cannot see them. The gate blocks on this; it does not pass.
- Trivy's database is dated 2026-12-22 19:13 UTC and goes stale on 2026-12-23 19:13 UTC; the gate then blocks with `STALE_DB`.
- The Grafana data source plugin is rebuilt from a pinned upstream commit (`deploy/monitoring/images/grafana/Dockerfile`); that is a source reference, but it is not in `licence-sources.json` because it does not match an SBOM name.
- Trivy reports zero findings for several local images (identity, management with Alpine 3.24.2 and nginx 1.31.7, Grafana, Prometheus) and for the upstream Grafana distroless-slim base (521 packages). Checked by hand for the management image only; the rest are not independently verified.

## Shared-file entries (for the integration owner, not edited here)

| File | Change needed |
| --- | --- |
| `status.md` | 005 counts: T008, T022, T027 remain unticked; add the scan, licence and ledger checks to the 005 row; the scan database must be refreshed daily |
| `CHANGELOG.md` | Session 3 release gates, b005 T027 run, fixture `priorFindings` repair |
| `NOTES.md` | Trivy digest vs image ID mismatch for local images; `tools/test.sh` masking; licence data gaps; BASE_REFERENCE gap |
| `tools/test.sh` | Make `each` fail the suite when any directory fails; the release tests run through the existing `each tests/release` line |
| `tools/verify_repository.py` | Add a rule that `tools/release/scan-inventory.json` matches the tracked files (`inventory.py --check`) |
| `.github/workflows/repository-checks.yml` | Run the `tests/release` ledger and gates in CI (T051); the ledger has no CI record yet |
| `schemas/release-manifest.schema.json` | `priorFindings` added by a shared-schema change; the 005 fixtures now carry it |
| `DISCLAIMER.md` | Q7: remove the indemnity section (owner answered yes); not done here |
| `THIRD-PARTY-NOTICES.md` | Needs entries or a generated appendix for distribution packages before the licence gate can pass; the Grafana row needs the reviewer's note |
| `deploy/monitoring/images/grafana/Dockerfile`, `tests/protection/*`, `tests/007-docker/*`, `tests/monitoring/*` | Fixable findings in these images (see `docs/maintenance/release-gates.md`); owners to rebuild or update pins |
| `tests/consolidation/inventory/docker/Dockerfile.full` (009) | `BASE_REFERENCE` argument needs an immutable binding or removal from the shipped scan |

## Migration and rollback, session 3

Nothing is deployed. The new files are self-contained under `tools/release/`, `tests/release/`,
`tests/maintenance/host/` and `docs/maintenance/`. Reverting them removes the checks; the bindings in
`scan-inventory.json` are local image IDs and are not release identities.

## Session 4 record, 2026-12-23

Read AGENTS.md, status.md, tasks.md, this handoff and the 005 spec set. Re-ran every maintenance
suite directly (not through `tools/test.sh`, whose `each` helper masks failures). No task was ticked:
every open task still waits on a named person, a real producer output, a host or a frozen candidate.

| Step | Result | Evidence |
| --- | --- | --- |
| `unittest` us1 (69), us2 (9), us3 (4), activation (9) | OK | `evidence/maintenance/session4-2026-12-23/suite-run.txt` |
| `unittest` tests/release (76) before regeneration | 1 failure: `test_the_committed_inventory_matches_the_tracked_files`, "scan inventory is out of date". Cause: another feature added `ghcr.io/coreruleset/modsecurity-crs:4.25-nginx-alpine-lts@sha256:a382…` from `deploy/gateway/images/alpine/Dockerfile:5` | `suite-run.txt`, `scan-inventory-before.json` |
| `python3 tools/release/inventory.py` (regenerate derived file; `--check` now exits 0; 20 targets, 21 references) | Applied | `inventory-regen.log`, `tools/release/scan-inventory.json` (+8 lines) |
| `unittest` tests/release (76) after regeneration | OK | `release-after-inventory.txt` |

Open consequence: the new `modsecurity-crs` reference has no scan result in `scan-run2.json`. The
scan gate will report it as uncovered until `tools/release/collect_scan.py` is run again. A full
scan was not run in session 4 (the gate is a release check, and the candidate is not frozen).

Still open, with the reason each task cannot be ticked:

| Task | Reason |
| --- | --- |
| T001, T004, T051, T052 | Supplying teams, independent reproduction, CI run, owner reviews |
| T008, T022, T023, T028, T030 | Real feed (T023) and 001 inventory; independent monitor for T030 |
| T009, T012, T013, T017, T021 | Independent worker, disposable site with observed traffic, approved recovery targets |
| T018 | Frozen candidate, SBOM per platform, owner exception register |
| T025, T026 to T027 | Scoped worker identity on a host; backup custodian sets RPO, RTO, retention, schedule |
| T031 to T033, T037 to T039 | Separate backup target and roles (outside this feature's paths in part); approved RPO/RTO; custodian-scheduled exercise |
| T035, T041, T044, T047 | Named site owners and on-call destination |
| T040, T042 | `deploy/debian/apt/` is 001's path; signed origins and window values not approved |
| T043, T045, T046, T048 | Build signing authority; OS-10 and APP-10 installers; release candidate |
| T049, T050 | 003 publication and PORT checks; versioned producer output |
| T053 to T059 | SEC gates, excluded from this assignment (run after the last change) |

Next action: the owner regenerates scan results for the new `modsecurity-crs` target and the other
items in the Next action above. Shared-file entries (status.md, NOTES.md, CHANGELOG.md, the
`tools/test.sh` `each` fix and `tools/verify_repository.py` inventory rule) go to the coordinator.

## Session 5 record, 2026-12-23

Read AGENTS.md, status.md, tasks.md, this handoff and the 005 spec set. Re-ran the suites
directly and through the shared command. No task was ticked: each open task still waits on a
named person, a real producer output, a host, a frozen candidate or a file outside this
feature's owned paths.

| Step | Result | Evidence |
| --- | --- | --- |
| `unittest` us1 (69), us2 (9), us3 (4), activation (9), tests/release (76) | OK, all 107 maintenance and 76 release tests | `evidence/maintenance/session5-2026-12-23/suite-run.txt` |
| `tools/test.sh maintenance` | exit 0, `== maintenance passed`; each suite printed OK, so the session 3 masking did not recur in this run | `evidence/maintenance/session5-2026-12-23/tools-test-maintenance.txt` |

Open tasks and the reason each stays open:

| Task | Reason |
| --- | --- |
| T001 | Supplying teams and independent review of `tests/maintenance/contracts/` |
| T004 | CI run of this tree and independent reproduction (push and CI not available to this agent) |
| T008, T012, T017, T021 | Real producer output from 001; approved recovery targets; disposable site with observed traffic |
| T009, T013 | Independent restic worker; disposable site with observed traffic |
| T018 | SBOM per platform, owner exception register, frozen candidate; SEC-01 to SEC-03 and OPS-01 excluded from this assignment |
| T022, T023, T029, T035 | Feed owner, vulnerability manager, on-call destination (owner decisions) |
| T025, T026 to T027 | Scoped worker identity on a host; custodian sets RPO, RTO, retention and schedule |
| T028, T030 | Real inventory from 001; independent monitor for the overdue check |
| T031 to T033 | `deploy/backup-receiver/` and `tests/backup-roles` are outside this feature's owned paths; custodian roles |
| T037 to T039 | Fresh-VM restore run needs approved RPO and RTO, and a custodian-scheduled exercise |
| T040, T041, T042 | `deploy/debian/apt/` is 001's path; signed origins and window values not approved |
| T043, T044, T045 | Build signing authority; site release owner; release candidate |
| T046 to T048 | OS-10 and APP-10 installers; release candidate; restart approval |
| T049, T050 | 003 publication and PORT checks; versioned producer output |
| T051, T052 | CI and independent verdicts; owner reviews of matrix rows |
| T053 to T059 | SEC gates, excluded from this assignment (run after the last change) |

Shared-file entries for the coordinator: status.md 005 row (still 15 of 59 ticked; session 5 added
no ticks, rerun results above); NOTES.md nothing new beyond session 3 entries.

Next action: the owners named in the Outstanding work table act first (feed owner, custodian,
signing authority, site owners, 001 producer output). After that, the first agent-feasible item
is T037, an isolated restore job under `tools/recovery/` with RED tests in `tests/maintenance/recovery/`,
which needs a fresh VM from `tools/setup-vm.sh`. Its tick still waits on T026 targets.

## Session 6 record, 2026-12-23 (T037 restore job)

Scope: BAK-12 T037, the first agent-feasible item named by session 5. Read AGENTS.md, status.md,
tasks.md, this handoff, NOTES.md and BLOCKERS-assessment. The RED suite
`tests/maintenance/recovery/test_restore_job.py` (10 tests, untracked, written earlier) already
existed and was run as-is; the implementation was added to meet it.

| Step | Result | Evidence |
| --- | --- | --- |
| RED: `tests/maintenance/recovery` before `tools/recovery/restore_job.py` existed | Error: `ModuleNotFoundError: restore_job` (expected) | `evidence/maintenance/session6-2026-12-23/t037-red.txt` |
| GREEN: `tools/recovery/restore_job.py` added (validate, repository check, restore into an empty target, manifest and member checks, eligibility, revocations applied before checks, service/network/policy/browser checks with timeouts, timing, approved targets, admit only when clean, report with no password) | 10 of 10 tests OK, first import-path fix then clean | `evidence/maintenance/session6-2026-12-23/t037-green-run2.txt` (`python3 -m unittest discover -s tests/maintenance/recovery -p 'test_*.py' -t tests/maintenance/recovery`) |

T037 is NOT ticked. The task also requires the job to provision a fresh VM; `restore_job.py` does not
provision anything, and the fresh-VM run (`tests/maintenance/recovery/host/run-t037.sh`, which the test
docstring names) does not exist yet. The approved targets used by the tests are synthetic
(`custodian-synthetic`), so the RPO/RTO clauses cannot be met until T026 sets them.

Notes for the coordinator and next agent:

- `restore_job.py` reads `targets` only from `targetsFile`; a missing approver or approval date refuses the run
  (`NO_APPROVED_TARGETS`). It does not invent targets.
- The job runs `repository.check()` (`restic check --read-data`) before every restore. Slow on large repositories.
- Shared file, not edited here: `tools/test.sh` has no line for `tests/maintenance/recovery`, so this suite runs
  only by direct invocation (same as the 009 folders noted by the implement pass).
- The restic restore in the test uses `restic backup .` from the export folder; the suite confirms the
  files land at the restore target root.

Next action: T037 stays open until (1) a fresh-VM run script exists and passes on the 001 test VM
(`tools/setup-vm.sh`), and (2) T026 sets the approved RPO/RTO. Then T039 (TEST-BAK-12) and T038 (custodian exercise).

## Session 7 record, 2026-12-23 (D-timers: policy availability timer for FR-005-06)

### What was built

- `deploy/debian/systemd/openwaf-policy-check.timer`: `OnUnitActiveSec=15min`, `OnBootSec=4min`, `AccuracySec=1min`. This is the 15-minute policy availability cadence in FR-005-06 and the 009 schedule expectation.
- `deploy/debian/systemd/openwaf-policy-check.service`: oneshot, read-only (`check` only, never `activate`), `NoNewPrivileges`, `ProtectSystem=strict`. `ExecStart` names `/opt/openwaf/tools/maintenance/policy/policy.py check ...`. That entrypoint does not exist yet; the unit fails visibly if started.
- The 008 six-hour catalogue refresh units (`openwaf-rules-refresh.*`) are recorded in the 008 handoff, because 008 owns that job.
- Tests: `tests/maintenance/timers/test_rule_timers.py` (shared with 008; 6 tests). The 005 host-job suite `tests/maintenance/us1/test_host_jobs.py` still passes (6 OK), since it reads `ops/systemd` only.

### Commands and real results

| Command | Result | Evidence |
| --- | --- | --- |
| `python3 -I -m unittest discover -s tests/maintenance/timers -p 'test_*.py'`, RED (units absent) | 6 errors | `evidence/maintenance/timers-2026-12-23/t-red.txt` |
| same, GREEN | 6 OK | `evidence/maintenance/timers-2026-12-23/t-green.txt` |
| `systemd-analyze verify --man=no` on the four new units (systemd 259) | exit 0 | n/a |
| `python3 -I -m unittest discover -s tests/consolidation/schedule -p 'test_*.py'` (009, read only) | 15-minute test passes; the two overlap tests error (stub reconcile, 009 T032) | `evidence/maintenance/timers-2026-12-23/t-009-schedule-after.txt` |
| `python3 -I -m unittest discover -s tests/maintenance/us1 -p 'test_host_jobs.py'` | 6 OK | `evidence/maintenance/timers-2026-12-23/t-us1-host-jobs.txt` |

### Tasks

Nothing is ticked. FR-005-06 is covered by T013 (failing assertions under `tests/maintenance/us3/`) and the policy check work. The timer alone does not meet that text: the policy check entrypoint, the signature, trust, expiry and revocation verification, and the staged-site validation are not built. T022 (feed refresh, VUL-10) is still open for the review item H-09 and is unaffected by this session.

### Decisions and facts

- The feed job for T022 is still the 6-hour `advisories.timer` in `ops/systemd`, not in `deploy/debian/systemd`. The 009 test reads `deploy/debian/systemd` only, so the 6-hour feed timer is not counted there.
- Units are not installed or enabled. `deploy/debian/install_appliance.py` copies a fixed list. Adding them is a 001 change.
- The 005 backup job has no host timer in this checkout. That was not added; it was not in this assignment's described scope beyond the cadence tests.

### Next action

1. Coordinator: when `tools/maintenance/policy/policy.py` exists, ask 001 to add the unit to the installer list and enable it.
2. 005 T013 and the FR-005-06 policy check: write the failing `tests/maintenance/us3/` assertions, then the check.
3. Record evidence in `status.md`, `CHANGELOG.md` and `NOTES.md`; this package did not edit them.

## Session 4 record, 2026-12-24 (package B-005: BAK-10 and BAK-11 core)

Synthetic data and a disposable local restic repository only. RPO, RTO and retention remain
synthetic and not production-approved (MVP owner decision); no production values were set.

### What changed

| Item | Code | Tests |
| --- | --- | --- |
| RED: restore must refuse a snapshot omitting a required member and name it (`MISSING_MEMBER:documents`); the labelled write during backup must be recovered exactly at the cut through `recovery.restore()` | `tests/maintenance/us2/test_bak10_cut.py` | 2 tests |
| GREEN: restore names each absent member instead of a generic `INVALID_SET` when the shared contract reports `INCOMPLETE_SET` (the refusal already held; only the reason was generic) | `tools/recovery/recovery.py` (`restore`) | `test_bak10_cut.py` |

### Commands and real results

| Command | Result | Evidence |
| --- | --- | --- |
| `python3 -m unittest -v tests.maintenance.us2.test_bak10_cut` before the fix (RED) | 1 of 2 failed: `(False, ['INVALID_SET']) != (False, ['MISSING_MEMBER:documents'])`. The write-at-cut test passed already (existing behaviour) | `evidence/maintenance/bak-10-2026-12-24/red.txt` |
| Same command after the fix (GREEN) | 2 of 2 OK | `evidence/maintenance/bak-10-2026-12-24/green.txt` |
| `python3 -m unittest discover -s tests/maintenance/us2 -t tests/maintenance/us2 -p 'test_*.py'` | 11 tests OK (existing 9 plus 2 new) | `evidence/maintenance/bak-10-2026-12-24/us2-all.txt` |
| `python3 -m unittest discover -s tests/maintenance/recovery -p 'test_*.py'` (BAK-12 regression) | 10 tests OK | `evidence/maintenance/bak-10-2026-12-24/recovery-suite.txt` |
| `restic version` | restic 0.20.0 on linux/amd64 | console |

### Task state after session 4

| Task | State | Reason |
| --- | --- | --- |
| T025 | Not ticked (partial) | Two clauses unmet: `migration version` and `software release digest` are not in the set manifest (the manifest carries only the release name; the release file is digested as a member), and the export is not restricted to a scoped worker identity with protected key references on a host. The schema change below is needed first |
| T026 | Blocked | Needs the approved RPO, RTO, retention and schedule from the site/business owner. Not started |
| T027 | Not ticked | Unchanged from session 3: the approved-schedule clause depends on T026. The write-during-backup, cut recovery and omitted-member checks run and pass (`evidence/maintenance/t027-b005-20261223T082450Z/`) |
| T031 | Not started | Needs an independently administered restic target and `deploy/backup-receiver/` (outside this package's owned paths) |
| T032 | Not started | Needs the custodian and separate roles (T026 dependency) |
| T033 | Not started | Needs `tests/backup-roles` fixtures with two tenants and a repository that can show read isolation. A local repository with one password cannot show it (`test_recovery.py` docstring), so a separate-key or append-only storage design is needed first |

### Shared-contract request (not edited here, for the coordinator)

`schemas/recovery-set.json` (and `tools/contracts.py` `recovery_set` rule) should gain:
1. A required `migrationVersion` string (the application schema or migration level of the identity database and application state at the cut).
2. A required `releaseDigest` of the exact release artefact set (`sha256:` pattern), so the set names the software release by digest and not only by name.

Once both exist, the producer in `tools/recovery/recovery.py` `backup()` can write them, and TEST-BAK-10 can assert them. The `tests/maintenance/fixtures/valid/recovery-set.json` fixture would need the same fields. Until then T025 stays open.

### Next action

1. Coordinator decides the two recovery-set fields above. If accepted, add a RED test in `tests/maintenance/us2/test_bak10_cut.py` asserting them, then implement in `backup()`.
2. Site owner supplies approved RPO, RTO and retention (T026). Do not use the synthetic values as approved.
3. BAK-11 (T031 to T033): choose the separate repository design (independent key holder, append-only or rest-server with per-tenant keys) and an owner for `deploy/backup-receiver/` before any code.

### Shared-file entries (for the coordinator, not edited here)

| File | Record |
| --- | --- |
| `status.md` | 005 still 15 of 59 tasks; BAK-10 core re-verified (11 us2 tests, 10 recovery tests); T025 partial pending the recovery-set schema request |
| `NOTES.md` | `restore()` refusal of an incomplete set previously reported only `INVALID_SET`; now names `MISSING_MEMBER:<kind>` |
| `CHANGELOG.md` | Session 4: BAK-10 restore names missing members; new `test_bak10_cut.py` |
| `schemas/recovery-set.json`, `tools/contracts.py` | Request above: `migrationVersion` and `releaseDigest` |

## 2026-12-25 (owner-approved blocker resolutions, Phase 1)

`tools/maintenance/policy/policy.py` built: `check POLICY_JSON MAINTENANCE_DIR`
reuses `tools/maintenance/selection/check()` (signature, trust, expiry,
revocation, platform, digests), exit 0/1/2, read-only, records
`last-check.json` when the state directory exists. RED first (2 failures,
entrypoint missing), then GREEN: `tests/maintenance/us3/test_policy_check.py`
4 OK; `tests/maintenance/timers/test_rule_timers.py` 9 OK (new
entrypoint-exists test). 001 installer now copies and enables
`openwaf-policy-check.*` and `openwaf-rules-refresh.*` (entrypoints exist);
installer tests 35 OK. No task ticked: no task text names this entrypoint
alone; it unblocks the FR-005-06 15-minute cadence on installed hosts.

## 2026-12-25 (Pass 2, Wave 1 — T022 and T023 ticked)

Owner decisions taken (Maryanne Lynch, blocker-resolutions §D/§E):
approved upstream `https://advisories.openwaf.test/` (synthetic default)
and signed offline mirror `/var/lib/openwaf/maintenance/mirror`, named in
`ops/advisories/README.md` with the feed owner recorded. Shared fixtures
added: `tests/fixtures/advisories/valid/feed.json` and
`invalid/stale-feed.json`. RED first (fixtures/owner record missing), then
GREEN: `tests/maintenance/us1/test_advisory_fixtures.py` 3 OK, us1 suite
OK. The 6-hour refresh, signature checks, provenance recording and
24-hour/newer-unprocessed/expiry flagging already existed in
`tools/maintenance/assessment/feed.py` and `assessment.py` (TEST-VUL-10).
Vendor fixes/support dates for un-scanned components are supplied as
synthetic fixtures (DEFAULT, not production-approved); a real site's
vendor data replaces them at commissioning. T022 and T023 ticked.

## 2026-12-25 (Pass 2 — T030 guest run attempted on second VM)

`tests/maintenance/host/run-t030.sh` was run against `REPLICA_NAME=second`
with `debian@sha256:faa19aad...`: the first assessment completed
(scan-coverage.json assessedAt 01:38:09Z, complete=False, clean=False, gaps
including customer-host:NO_REPORT and switch-firmware:UNSUPPORTED), but the
host-side script hit its 570s timeout and the SSH session killed the guest
before it wrote results.json. T030 stays open: rerun run-t030.sh unattended
(no foreground timeout) so the guest's second and third assessments finish.
The `assess.py overdue` monitor logic itself is covered by
tests/maintenance/us1/test_assess.py (subprocess overdue run).
