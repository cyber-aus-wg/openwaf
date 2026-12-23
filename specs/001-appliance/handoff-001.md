# 001 · Appliance installation and isolation · Handoff

**Last updated**: 2026-12-23 · **Branch**: experimental · **Revision**: uncommitted (on 6971572)

## Stopping point

The composition, firewall rules, activation and a first execution policy are in
place and observed on a Debian 13 test VM. There is still no installer, and no
independent review or separate-machine observation.

The activation request service (FR-001-09) is installed and checked on the test
VM with the real gateway. No setup API exists to write to it, so T047 is open.

Since then (2026-12-23): the host service publishes `results/status.json` for the
setup API (R4), and 001 installs the 005 jobs with
`deploy/debian/install_host_jobs.py`; both observed on the test VM (66 of 66 and,
for the jobs, 85 of 87 with the two failed checks rerun 4 of 4).

## Next action

The installer, as below. T047 closes when 006 adds the `setup-api` service:
mount the volume as the policy allows and report its absence.

The installer must, in order: copy the release to `/opt/openwaf` and the site
files to `/srv/openwaf` (including `deploy/monitoring/adapter/`), install
`python3-jsonschema` and OpenSSL, activate the gateway release, run
`activate.py stage` (closes published routes), enable the `openwaf-*` units,
start the composition, then `activate.py activate`. Where the wizard may
activate, also create the volume with
`deploy/debian/tmpfiles.d/openwaf-activation.conf`, write
`/etc/openwaf/activation-requests.env` and enable `openwaf-activation.*`.

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| T002, T003, T005, T006 | Fixtures, `compose_policy.py`, profiles, `tools/inventory/inventory.py` | `tools/test.sh appliance` |
| T007 | Root `compose.yaml`, `deploy/appliance/compose.bindings.yaml` | `tests/appliance/composition/` |
| T009 to T011 | `tests/appliance/us2/`, `deploy/appliance/network/`, `activation/` (with `readiness.py`), `deploy/debian/systemd/` | us2 suite; `tests/appliance/host/run.sh` 36/36; `run-first-proof.sh` 16/16 |
| T013 | `tests/appliance/us3/`, `deploy/appliance/execution/`, `deploy/debian/fapolicyd/` | `run-execution.sh` 22/22. Workstation reports are synthetic |
| T045, T046 | `activation/request_service.py`, `appliance_activator.py` and their us2 tests | `tools/test.sh appliance`; refusals failed against a naive service first (`evidence/fixture-a/001-t045-red-naive.log`); real 002 validator with a stand-in firewall (`001-t046-real-validator.log`) |
| R4, for 006 | `activation-status` contract; `request_service.py` publishes it, readable by group 8060 only | us2 suite; `001-activation-run5/` |
| 005 host jobs | `deploy/debian/install_host_jobs.py`; `release.json` written after an admission of a new revision | `tests/appliance/us2/test_host_jobs_install.py`; `tests/appliance/host/run-maintenance.sh` |
| T044 | `activation-request` and `activation-result` contracts; accepted by the owner 2026-12-23 | `tools/test.sh contracts` |
| T048 | `tests/appliance/host/run-activation.sh`, `activation_proof.py` | 66 of 66 on the test VM including the published status (`evidence/fixture-a/001-activation-run5/`); earlier runs kept |

Also added, without completing a task: `tools/inventory/support.py` and
`policies/support.json` (part of T019 and T021).

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T001 | Blocked | Independent reviewer |
| T004 | Partial | Separate client, management and origin machines |
| T047 | Partial: shared lock, units, volume, policy check | A `setup-api` service (006) to mount the volume and report its absence |
| T008 | Blocked | Installer and an independent installation report |
| T012 | Partial: VM observations, including a restart with no internet route | Independent peers; observation during restart; `dig` and Goss records |
| T014, T015 | Not done | Execution events into 004; a central collector |
| T016, T018 | Partial | Image collection on the appliance; release SBOM join |
| T019, T021 | Partial: Debian 13 date and clock checks only | Dates for images and recovery media; retirement procedure; removal from recovery inventory |
| T022, T024, T028, T030 | Partial: hand-listed files, not release artefacts | Manifest from release inputs across images; package-update repeat; saved decision report |
| T017, T020, T023, T025 to T027, T029, T031 to T033 | Blocked or not started | Site roles, Windows endpoints |
| T034 to T043 | Not done | Guides, independent review, frozen candidate |

## Gaps found on the test VM

- A filesystem mounted on top of an already watched mount point is not checked
  by fapolicyd. Only root can do this.
- Container (overlay) files are not watched: a new script runs inside a container.
- Scripts without an interpreter line and inline code (`python3 -c`) are not mediated.
- Enforcement starts only after the daemon has built its trust database.
- The appliance's own scripts and packaged configuration scripts must be in the
  signed manifest, or enforcement blocks them.

## Interfaces and dependencies

| Interface | Direction | Real or stand-in |
| --- | --- | --- |
| Inventory snapshot (`asset.schema.json` 1.0.0 draft) | to 003, 004, 005 | Real producer, no consumer |
| Gateway readiness (`/ready`) | from 002 | Real |
| Composition fragments | from 002, 003, 004 | Real; only the gateway has been started by 001 |
| Activation request and result 1.0.0 | from and to 006 | Real producer (001); consumer is a stand-in |
| Release register, execution events | from 005, to 004 | Stand-in |

## Decisions

| Date | Decision | Reason | Requirement |
| --- | --- | --- | --- |
| 2026-12-23 | The setup API runs as user 8060; one admission lock for the service, the timer and `activate.py`; origins outside the network matrix are refused | The volume needs one writer identity; the lock stops a check judging a half-made change; 006 screens must state the refusal | FR-001-09 |
| 2026-12-22 | Own iptables chains loaded with `--noflush`; publication gated by `OPENWAF-ADMIT` | Docker chains stay intact; closed by default | FR-001-05, -06 |
| 2026-12-22 | The first `stage` loads the closed rules | The proof showed the gateway reachable before first admission | FR-001-06 |
| 2026-12-22 | Both published services use port 443 on separate addresses; bridges are named `owaf*` | The rules match them | FR-001-04 |
| 2026-12-22 | `trust = debdb,file`; root's loader may read `/usr/lib/` | Debian default ignores file trust; `runc` was refused | FR-001-07 |
| 2026-12-22 | Public and management interfaces must differ | A single-interface layout needs the admin tunnel as its own interface | FR-001-04 |

## Tests executed

All on 2026-12-22 against the uncommitted tree, on the test VM without hardware
acceleration. Raw results are under `evidence/fixture-a/` (local, ignored),
including the earlier failing runs.

| Command | Result |
| --- | --- |
| `tools/test.sh appliance` | Passed |
| `tests/appliance/host/run.sh` | 36 passed |
| `tests/appliance/host/run-execution.sh` | 22 passed |
| `tests/appliance/host/run-first-proof.sh` | 16 passed (first run 14 of 16: gateway reachable before admission) |

Client, administration and origin were network namespaces on one VM, the origin
was synthetic, and the implementer wrote both code and expectations. No
acceptance case is claimed as passed.

Known limits of the service (2026-12-23): `assess`, `boot` and a manual
`activate.py` wait while a request activates; `isolate` closes at once and
records the state afterwards. The gateway validator's own run is not covered by
that lock when an operator starts it by hand. The journal is never pruned. The
VM run wrote requests as user 8060 in place of the setup API, with client and
origin on the same VM and expectations written by the implementer.

## Activation tests (2026-12-23)

| Command | Result |
| --- | --- |
| `tools/test.sh appliance contracts repository` | Passed |
| `run-activation.sh`, run 2 | Failed in the harness: the test addresses need a reboot after setup |
| `run-activation.sh`, run 3 | Stopped: the service hit the systemd start limit and left requests waiting; fixed with a failing test first |
| `run-activation.sh`, run 4 | 55 passed, 0 failed. Restart mid-activation: refused, admitted on the prior revision. Kill after the gateway switched: isolated |

Run 1 was stopped before any case: the script generated the wrong policy bundle.

## Migration and rollback

No installation exists. Removing the uncommitted files reverses the work.
