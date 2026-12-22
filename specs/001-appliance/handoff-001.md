# 001 · Appliance installation and isolation · Handoff

**Last updated**: 2026-12-22 · **Branch**: experimental · **Revision**: uncommitted (on 0a899cd)

## Stopping point

US1 logic is in place (T002, T003, T005, T006). Nothing is installable: there is
no `compose.yaml` and no service fragment to assemble.

## Next action

T009: write the failing US2 assertions under `tests/appliance/us2/`. T007 waits
for a gateway fragment from 002.

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| T002, T003 | `tests/appliance/fixtures/valid/` and `invalid/` | `tools/test.sh appliance` |
| T005 | `tests/appliance/us1/`; first run failed because the modules did not exist | `tools/test.sh appliance` |
| T006 | `deploy/appliance/profiles/`, `compose_policy.py`, `tools/inventory/inventory.py` (register, host evidence, projection) | `tools/test.sh appliance` |

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T001 | Blocked | An independent reviewer of contract versions and assumptions |
| T004 | In progress: suite wired to local and CI entry points | Separate client, management and origin peers |
| T007 | Deferred | Service fragments from 002 and 003. The policy checker is ready |
| T008 | Blocked | T007 and an installable appliance |
| T016 | In progress: collector and reconciler | Image collection run on a Docker host; SBOM join against a real release (005) |
| T017, T020, T023, T026, T029, T032 | Blocked | Site roles |
| T018 | In progress: run with real `dpkg-query` and `uname` | Syft and runtime-image inventory in the same run |
| Others | Not started | |

## Interfaces and dependencies

| Interface | Direction | Contract version | Real or stand-in |
| --- | --- | --- | --- |
| Inventory snapshot (`schemas/asset.schema.json`) | provides to 003, 004, 005 | 1.0.0 draft, revised for INV-10 | Real producer, no consumer |
| Release register | consumes from 005 | none yet | Stand-in |
| Customer host report | consumes from the site | 1.0.0, checked in `evaluate_host_report` | Stand-in; no schema file yet |

## Decisions

| Date | Decision | Reason | Affected requirement |
| --- | --- | --- | --- |
| 2026-12-22 | The asset contract draft gained site, asset ID, kind, support end, last observation and staleness | INV-10 joins on them and keeps stale records | FR-001-01 |
| 2026-12-22 | Bind mounts are allowed only under `/srv/openwaf/`, read-only | A fixed, narrow root for site files | FR-001-02 |

## Configuration and usage

See [the appliance tests](../../tests/appliance/README.md). The host report age
limit has no default; the site must set it.

## Tests executed

| Date | Command or case | Result | Candidate | Evidence |
| --- | --- | --- | --- | --- |
| 2026-12-22 | `tools/test.sh appliance` (21 tests) | Passed | uncommitted | console |
| 2026-12-22 | TEST-INV-10 partial: replica collection, 322 packages and the kernel; mutated register and unknown host detected | Inconclusive: images source failed (no Docker on the replica), Syft not used | replica, Debian 13 build 20261217-2695 | `evidence/fixture-a/001-inv10-run1/` (local, ignored) |

HOST-01, HOST-02 and NET-02 are exercised only against fixtures. No case is
claimed as passed for an appliance.

## Known issues and deviations

- Fixtures, expectations and code have one author; none is independently reviewed.
- The replica runs without hardware acceleration for this user.
- `compose_policy.py` judges declarations only, not effective listeners.

## Migration and rollback

No installation exists. Removing the uncommitted files reverses the work.
