# 005 · Updates, backup and recovery · Handoff

**Last updated**: 2026-12-22 · **Branch**: experimental · **Revision**: uncommitted (on 6971572)

## Stopping point

The logic that runs without a host is in place and tested on synthetic fixtures.
Nothing is installed or scheduled, no real producer is connected and unattended
mutation is not enabled.

## Next action

Wire the test command below into `tools/test.sh`, then connect real inputs: an
advisory feed and Trivy adapter for `job.py` to run (T007, T022, T028).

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
| T034 | deadline calculator | `tests/maintenance/us1` |

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T001 | open | supplying teams and independent review |
| T004 | open | `tools/test.sh` and CI (shared files); CI also needs restic |
| T007, T022, T028, T030 | partial: `job.py` only, no feed fetcher, Trivy adapter or timers | implementation, then 001 integration on a host |
| T008, T012, T017, T021 | open | real producer output and approved recovery targets |
| T009, T013, T018 | partial: tests use a local repository and a stand-in host | independent worker, disposable site with observed traffic |
| T025 to T027 | partial: aligned export only; no scoped worker, schedule, outside monitor or write-during-backup case | backup custodian, host |
| T031 to T033 | not started | separately administered backup target and roles |
| T023, T029, T035, T038, T041, T044, T047 | blocked | named site owners and their decisions |
| T037, T039, T040, T042, T045, T046, T048 | not started | Debian test VM, OCI runtime, signed package fixture |
| T043 | not started | `build/release/` and signing authority |
| T049 | partial: `docs/maintenance/` | 003 portal build |
| T050 to T059 | open | a final candidate and other features |

## Interfaces and dependencies

| Interface | Direction | Contract version | Real or stand-in |
| --- | --- | --- | --- |
| Host operation (`isolate`, `apply`, `apply_revocations`, `observe`, `check`, `admit`) | consumes 001 | unversioned | stand-in `tests/maintenance/activation/host.py` |
| Site validation | consumes 002 | site 1.0.0 | shared `tools/contracts.py` |
| Identity database and permissions | consumes 003 | unversioned | stand-in files |
| Release manifest | provides | 1.0.0 draft, fields added | real schema |
| Recovery set | provides and consumes | 1.0.0 | real schema |

## Decisions

| Date | Decision | Reason | Affected requirement |
| --- | --- | --- | --- |
| 2026-12-22 | Added required `sequence`, `expiresAt`, `recoveryAssets`, `licenceReview`, `evidence` to the draft manifest | ordering, expiry and T019 bindings | FR-005-06, FR-005-09 |
| 2026-12-22 | Detached Ed25519 signature over the manifest bytes, checked with OpenSSL | no new dependency | FR-005-06 |
| 2026-12-22 | Rollback only to a release the candidate lists in `restoreCompatibleWith`, otherwise stay isolated | the candidate may have migrated state | FR-005-08 |
| 2026-12-22 | Any finding not `fixed` blocks automatic promotion | no waiver promotes automatically | FR-005-10, FR-005-11 |
| 2026-12-22 | An unknown release time sets the deadline to discovery time | unknown data never lengthens a deadline | FR-005-02 |

## Configuration and usage

Needs OpenSSL 3 and restic (0.20.0 used). See `docs/maintenance/README.md`.

```
for d in tests/maintenance/us1 tests/maintenance/us2 tests/maintenance/us3 tests/maintenance/activation tests/release; do
  python3 -m unittest discover -s "$d" -p 'test_*.py' || exit 1
done
python3 tests/maintenance/record_evidence.py
```

## Tests executed

| Date | Command or case | Result | Candidate | Evidence |
| --- | --- | --- | --- | --- |
| 2026-12-22 | us1 (21), us2 (5), us3 (4), activation (9), release (11) | Passed, fixtures only | uncommitted on 6971572 | console |
| 2026-12-22 | `tools/test.sh` (existing suites) | Passed | same working tree, including other features' changes | console |
| 2026-12-22 | GATE-01 to GATE-06 in CI | Skipped | none | not wired (T051) |
| 2026-12-22 | UPD-01, UPD-02, OPS-01, MAINT-01 to 04, SEC-01 to 06 on a running system | Skipped | none | no host or candidate |

## Known issues and deviations

- First red run of the five suites failed only on missing modules. Later additions
  (ingestion, job, rollback compatibility, installed identity) failed on behaviour or
  absence before they passed.
- Tests use `unittest`, not pytest or xUnit. Code is under `tools/maintenance/`, not the
  `ops/` and `tools/patch-deadlines` paths the work orders name.
- Version matching is exact against the advisory's affected list; no distribution
  version comparison or backport check.
- The restored manifest is protected by restic's repository authentication and member
  digests; it is not separately signed.
- The 001 `openwaf-assess` timer is a daily drift check, not the 005 schedule.

## Migration and rollback

Nothing is deployed. Reverting the working tree removes the feature; manifests written
for the earlier draft schema lack the new required fields.
