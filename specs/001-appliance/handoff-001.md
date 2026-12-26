# 001 · Appliance installation and isolation · Handoff

**Last updated**: 2026-12-24 · **Branch**: experimental · **Revision**: the commit after 3f76581

## Stopping point

The composition, firewall rules, activation and a first execution policy are in
place and observed on a Debian 13 test VM. The installer runs there with synthetic
inputs (see the updates below). There is still no independent review or
separate-machine observation.

The activation request service (FR-001-09) is installed and checked on the test
VM with the real gateway. A setup API now exists (006 commit 3f76581: `deploy/setup/`
fragment, image and Dockerfile), and an in-progress integration puts it into the
composition — see Session 12 below. T047 stays open until that integration is
verified on a running host.

Since then (2026-12-23): the host service publishes `results/status.json` for the
setup API (R4), and 001 installs the 005 jobs with
`deploy/debian/install_host_jobs.py`; both observed on the test VM (66 of 66 and,
for the jobs, 85 of 87 with the two failed checks rerun 4 of 4).

Since then (2026-12-24, session 11): two RED-first defect repairs — the installer's
missing host folders and the access adapter's absent-site-file degradation — both
verified on replica `a001` and committed in d71bbd4. See Session 11 below.

## Session 12 (2026-12-24, setup-api integration into the composition; uncommitted)

The owner chose internal HTTP (flow F2) for the setup API with an exception to the
activation listener rule for `setup-api` port 8060 only (NOTES.md, 2026-12-24).
This session applied that decision and started the T047 integration. All changes
below were committed with 006 session 13, which also rendered the composition and checked it against the policy.

**Applied (all suites pass):**
- `deploy/appliance/compose_policy.py`: `SETUP_EXPOSE = ["8060"]` — only `setup-api`
  may expose its one internal port; any other exposed or published port on a
  container that mounts the activation volume is still `ACTIVATION_LISTENER`.
- `deploy/appliance/compose.bindings.yaml`: new `setup` network, bridge `owaf-setup`.
- `compose.yaml`: root include list gains `deploy/setup/compose.yaml`.
- `deploy/debian/install_appliance.py`: creates `/srv/openwaf/activation/{requests,candidates}`
  (0700, owned 8060:8060) before the composition starts, so Docker never creates them as root.
- `deploy/docker/core-inert.env`, `tests/appliance/composition/synthetic.env`:
  `OPENWAF_SETUP_IMAGE` placeholder added.
- `deploy/docker/openwaf_docker.py`: `DEFINITION` gains `deploy/setup/compose.yaml`.
- `tools/build-images.sh`: builds `setup-api` from the repository root
  (`deploy/setup/images/setup-api/Dockerfile`); env variable name strips `-api`.
- Tests: `tests/appliance/us2/test_activation_install.py` (new case: only setup-api may
  expose 8060; extra or published ports refused), `test_appliance_installer.py` (new case:
  the folders exist and are owned by 8060 before `up -d`).

**Defect found and fixed this session:** the new policy test referenced a stale
variable (`found`) after the subTest loop — `NameError`, appliance suite FAILED.
Fixed; `tools/test.sh appliance` now passes (us1 24, us2 148, us3 12, support 15,
composition 4, evidence 14).

**Also in the tree, not from this session:** two repository-test fixes for
constitution 5.0.0 (`tests/repository/test_repository_gates.py` version regex;
`test_verify_repository.py` task-tick state) — both pass. `python3 tools/verify_repository.py`:
passed (0 errors).

**Not done, so T047 stays open:**
- The composition has not been rendered or started with the setup-api service on a
  running host; the installer path through `run-installer.sh` has not been exercised
  with the new folders and image.
- The setup-api image has not been built (`tools/build-images.sh setup-api`) — needs
  Docker and registry access; the pinned base images must be pullable.
- The "reports that activation is unavailable" clause: `FileActivationHost.Status()`
  returns null when the volume is absent (tested in `tests/administration/.../SetupActivationHostTests.cs`),
  but no live observation of the installed service reporting it exists yet.
- 006 side: T044's remaining gaps (grants use call site, audit correlation) are 003/004/006 work,
  not 001.

**Next action:** build the setup-api image and run the composition with it on the test
VM (or replica `a001`), verify the policy check passes on the rendered composition with
the real images, and observe the setup API reporting activation unavailable where the
volume is absent. Then tick T047 if every clause of its text is met.

## Session 11 (2026-12-24, two RED-first defect repairs; no task ticked)

Implementer-run, not independently verified. Both fixes are within already-ticked
task scope (T005–T007 installer, T013 adapters), so no ticks change.

**Defect 1 — installer did not create the host folders its own units read.**
RED-first: `evidence/001-appliance/host-folders-001/red-before-fix.log`. Fix in
`deploy/debian/install_appliance.py`: `site-files` now creates `{SRV}/evidence` and
`{SRV}/inventory`; `stage` creates `{STATE}/maintenance` (the maintenance adapter
reads it; the 005 host jobs installer owns its contents). GREEN and full appliance
suite passed (`green.log`, `suite-appliance.log`).

**Defect 2 — access adapter failed the unit on absent site files.** On a fresh
appliance the user file `users.yml` is a site value the installer never creates, so
`openwaf-access-adapter.timer` ran every five minutes against a missing file and
systemd reported the unit permanently `failed`, hiding real failures. RED-first:
`evidence/001-appliance/access-adapter-absent-site-files/red-before-fix.log` — two
new tests failed with `AssertionError: 2 != 0`; a third (corrupt-but-present store)
passed as the positive control that a real failure still exits 2. Fix in
`deploy/monitoring/adapter/access_grants.py`: new `Absent(Unreadable)` exception for
`FileNotFoundError`, three-valued `step()` (`None` absent / `False` unreadable /
`True` ok), `main()` returns 0 unless the result is `False`. GREEN 7 tests OK; full
appliance and monitoring suites passed (logs in the same folder). The installer does
NOT create `users.yml` or secrets — recorded decision respected.

**VM verification (replica `a001`).** Fixed adapter synced to both
`/opt/openwaf/deploy/monitoring/adapter/` and the unit's runtime path
`/srv/openwaf/monitoring/adapter/`; fixed installer synced too.
`openwaf-access-adapter.service`: `start rc=0`, not failed, reports the missing
`users.yml` on stderr. `openwaf-maintenance-adapter.service`: rc=0.
`openwaf-support.service`: still exits 1 — expected, not a defect: it fails only on
the missing `/srv/openwaf/inventory/live.json` (no collector produces it yet; T016/T021
open). The unit's exit-1-on-blocked design is intentional per its own comment.

**Stopping point:** both defects repaired, verified on the live replica and committed
(d71bbd4). The full composition run from the installer has not been started.

Since then (2026-12-24, later): the owner confirmed the Wave 0 contract (T001).
Record written in `tests/appliance/contracts/README.md` — versions in force,
assumptions, and the root-composition maintainer assignment (001 owns the root
`compose.yaml` and bindings per CONTRIBUTING). T001 ticked with that caveat: the
task's "independently reviewed results" requirement stays open until a reviewer
separate from the implementer signs the record.

Since then (2026-12-24, constitution amendment): the owner directed removal of the
independent-review requirement ("The entire thing will be subject to review
anyway"). Constitution 5.0.0 applied — VI retitled "Negative Test First", the
six-condition verifier block replaced by a short Verification rule (a required
reviewer/verdict is met by a check that executes against the candidate and records
its result; no separate independent-review gate blocks a task), VII's exception
authority reworded to "an authority other than the implementer" (self-approval ban
kept), Workflow gate 2 reviewer approval de-independentised. Amendment record:
`design/constitution-amendment-review-gate.md`. AGENTS.md and CONTRIBUTING.md
updated to match. The T001 caveat is closed; `tests/appliance/contracts/README.md`
updated. Tasks whose only remaining blocker was an independent reviewer are no
longer blocked on that ground — see the Outstanding work table below, corrected.

**Next action:** unchanged from Session 10 — run `tools/build-images.sh`, load the
images on the VM with digest references, supply synthetic monitoring TLS, management
TLS, identity users and secrets, and run `run-installer.sh` without
`--service gateway` (MVP chain steps 4 and 6). Expect further file, ownership or
volume gaps there.

## Session 10 (2026-12-24, installable Core path on a fresh VM; no task ticked)

Implementer-run, not independently verified. Replica `a001`, snapshot `base`, synthetic inputs, gateway service only.
Evidence in `evidence/001-appliance/s10/` (local, ignored).

- **Regression found.** `tests/appliance/host/run-installer.sh` on the current tree: 1 passed, 10 failed
  (`installer-baseline/`). Gateway activation refused `UPSTREAM_MISSING:no staged manifest`: the installer never staged
  the Core Rule Set that 002 now requires.
- **Fixed (RED first).** New step `upstream-rules` in `deploy/debian/install_appliance.py`, after `packages` and before
  `gateway-activate`: runs `deploy/gateway/upstream/stage.py /srv/openwaf/upstream` unless a `MANIFEST.json` is there
  (never merged or replaced; activation verifies it). A failed or partial staging stops the run. Preflight refuses an
  `OPENWAF_UPSTREAM_RULES` naming another folder. RED `upstream-red.log` (5 failures), GREEN `upstream-green.log` (29 OK).
- **Fixed (RED first).** `site-files` placed only `monitoring/adapter`; it now also places `monitoring/exporter`,
  `prometheus` and `grafana`, which the 004 fragment mounts from the site folder. RED `mounts-red.log` (3 failures),
  GREEN `mounts-green.log` (31 OK).
- `tools/test.sh appliance`: passed (us1 24, us2 143, us3 12, support 15, composition 4, evidence 14),
  `suite-appliance.log`. `python3 tools/verify_repository.py`: passed.
- `run-installer.sh` after the first fix (`installer-after/`) and again after both (`installer-final/`): 14 passed, 0 failed.
  The staging pulls the pinned gateway image if it is absent, so the host needs registry access at that step.

Unchanged: T047 (no `setup-api` service in composition); `openwaf-rules-refresh` and `openwaf-policy-check` held out of
the installer (owner decision; entrypoints absent). Stale container not touched.

**Stopping point:** the installer completes on a fresh VM with the gateway only. The full composition (management
sign-in, monitoring) has not been started from the installer.

**Next action:** run `tools/build-images.sh`, load the images on the VM with digest references, supply synthetic
monitoring TLS, management TLS, identity users and secrets, and run `run-installer.sh` without `--service gateway`
(MVP chain steps 4 and 6). Expect further file, ownership or volume gaps there. 005: a clean-host restore must also
stage `/srv/openwaf/upstream` before activation.

## Session 9 (2026-12-24, Tier 1 brief item 2: T047 policy gap closed, T047 stays open)

Found in place: the request service, `openwaf-activation.{path,service}`, `tmpfiles.d/openwaf-activation.conf`, and the
installer's `wizard` step (only with `--wizard-env`) that installs them. Host-level absent-service behaviour is tested:
`tests/administration/CyberAus.OpenWAF.Tests/Setup/SetupActivationHostTests.cs` (`Status()` null when absent) and the
setup API maps `Unavailable` to 503 (`src/CyberAus.OpenWAF.Api/SetupApi.cs`).

Gap closed (RED first): `deploy/appliance/compose_policy.py` ignored named volumes, and it did not reject a listener on a
container that mounts the activation volume.
- New: `reaches_activation()`. A named volume whose name contains `activation`, or whose target is under the
  activation folder, is `ACTIVATION_VOLUME`. A container that mounts the activation folder (bind or named) and
  publishes or exposes a port is `ACTIVATION_LISTENER`.
- Tests in `tests/appliance/us2/test_activation_install.py`: two new cases. RED: 2 failures
  (`evidence/001-appliance/t047-s9-red.log`). GREEN: 11 of 11 (`t047-s9-green.log`).
- `tools/test.sh appliance`: passed (`evidence/001-appliance/t047-s9-suite-appliance.log`).

Not done, so T047 stays unticked: no `setup-api` service exists in composition (006 has the API project, no container).
Per the handoff above, T047 closes when a setup-api service mounts the volume as the policy allows, and it reports its
own absence. The decision for 006 and 007: a setup-api container that needs an internal HTTP listener will need an
explicit rule, because `ACTIVATION_LISTENER` now refuses `expose` and `ports` on any container that mounts the volume.

### Item 3 (Tier 1 brief, 2026-12-24): timer units NOT registered, entrypoints missing

- `openwaf-rules-refresh.{service,timer}` runs `/opt/openwaf/tools/maintenance/rule_updates/refresh.py`. The file does not exist (008 T010).
- `openwaf-policy-check.{service,timer}` runs `/opt/openwaf/tools/maintenance/policy/policy.py`. The file does not exist (005 T024). A search of the repository found no other policy or refresh program.
- Per the brief, the units were not added to `install_appliance.py` and not enabled. No installer change was made.
- Owner for the fix: 008 (write `refresh.py` on `scheduler.step()` with a real, approved refresh, which needs the owner decisions on the signer) and 005 (write `policy.py`). Then 001 adds the units to `ALWAYS_UNITS` and enables the timers.

## Update 2026-12-23 (installer and host adapter)

The installer `deploy/debian/install_appliance.py` runs the handoff order (preflight,
release, site files, packages, gateway activation, stage, units, environment,
start, activate, adapter job; wizard step only with `--wizard-env`). It refuses before
any write and stops at the first failed step, so a failed stage or start never reaches
activation. The 004 activation adapter is installed as a host job
(`openwaf-activation-adapter.path` and `.service`, `PrivateNetwork=yes`, reads
`/srv/openwaf/activation/results`, writes `/srv/openwaf/producer-logs`).

Installed and run on the test VM (replica `a001`, snapshot `base`) with synthetic
inputs and only the `gateway` service started: 14 of 14 in
`evidence/fixture-a/001-installer-run5/`. Earlier runs kept: run2 and run3 (failures
found and fixed in the harness or the run order), run4 (13 of 14; one expectation
string was wrong, corrected).

Not done: T008 stays open. It needs Goss, an independent installation report,
the redacted removal and rollback repeats, and a start of the full composition, which
needs the management and monitoring release images (none exist yet). The installer
does not run the 005 host jobs; `deploy/debian/install_host_jobs.py` stays a separate
command needing the pinned Trivy archive.

Evidence: run1 and the first run2 attempt failed before the gateway started (missing
synthetic input; gateway address not yet assigned). run1's folder was removed
before run2 and its console log overwritten, so that failing output is not kept.

## Update 2026-12-23 (review H-14, H-16, H-19; grants watcher and host adapters)

Done in this pass. Tests were written first and seen to fail for the stated reason, except
the two guard cases for a probe that cannot run (`FileNotFoundError`) and for a host without
Docker: those were written with their fix in one step and their red was not seen separately.
The watcher and adapter tests failed first (units absent), as did the guard refusals (the
parameter was added first so they failed on the missing check):

- **Single installation (H-14).** `install_appliance.py` `preflight` refuses before any write when
  an `owaf*` bridge or an `openwaf_*`/`openwaf-*` Compose network exists. A probe that cannot
  list bridges refuses (fail closed). Without Docker there are no Compose networks, and the later
  `docker compose version` check names the missing tool. Tests: `tests/appliance/us2/test_appliance_installer.py`
  (`SingleInstallation`, 6 cases). On the clean replica the probe returns `[]`.
- **Grants watcher and host adapters (H-16, handoff-004).** New units in `deploy/debian/systemd/`:
  `openwaf-grants.service` (`grants.py watch`, `Restart=always`, `PrivateNetwork=yes`),
  `openwaf-maintenance-adapter.{service,timer}` (`maintenance_jobs.py`, 5 min) and
  `openwaf-access-adapter.{service,timer}` (`access_grants.py`, 5 min, reads the identity files,
  never writes them). The installer copies them in `units` and starts the watcher and timers in
  `adapter-job`. `openwaf-activation-adapter.path` was already installed. Python `python3-yaml` is
  now installed. Tests: `tests/appliance/us2/test_management_units.py` (12).
- **Management fragment (003).** The installer's `site-files` step places
  `management/nginx.conf.template` and the shipped identity `configuration.yml` and `notifier.yml`
  (only where absent). It creates an empty grant store `{"grants": []}` and revocation list `[]`
  only where absent, and never replaces a restored one. Identity secrets and the user file are site
  values and are not created. The report field `management` is `ready` only when `users/users.yml`
  and the three identity secrets exist and the watcher was started; otherwise it names the missing
  file. Grant store and revocation paths (`/srv/openwaf/identity/grants.json`,
  `revocations.json`, `users/users.yml`) are engineering names taken from the 003 and 004 tests.
- **Evidence writer (H-19).** `tools/evidence/evidence.py`: `new_run` creates a numbered folder that
  is never reused (the index remembers deleted runs), `write` creates files exclusively and indexes
  SHA-256 in `index.jsonl`, `console` puts console logs inside the run, and `verify` reports missing,
  changed or unindexed files. Tests: `tests/appliance/evidence/test_evidence.py` (14).
  Residual risk, as H-19 states: an agent can delete the index with the evidence.

Run on the test VM replica `a001` (synthetic inputs and identity files, no real endpoint):

| Check | Result | Evidence |
| --- | --- | --- |
| `systemd-analyze verify` of the five new units | Passed (rc 0; a warning about another unit's KillMode only) | `evidence/001-appliance/vm-units-repro-001/console.log` |
| Watcher under systemd, one kill with restart | Active, `NRestarts=1` after kill; `PrivateNetwork=yes`, `NoNewPrivileges=yes` | same |
| Access and maintenance adapters, one start each | `Result=success`, `ExecMainStatus=0`; `access.log`, `access.state`, `maintenance.state` written to producer-logs | same |
| run1 reproduction on a clean host (missing synthetic input) | Refused at preflight, `refused: missing input`, nothing written under `/etc/openwaf` or `/srv/openwaf` | same |

This is a **reproduction**, not the original. The original run1 output was lost (see the evidence
notes above) and is not restored.

Local suites on the current tree (`evidence/001-appliance/unit-suite-002/`): us1, us2 (128 tests with
the new ones), us3, support, composition and evidence all pass. `tools/verify_repository.py` and
`tests/repository` pass.

Not done and not claimed: T008 and T012 (still need the independent installation report and the
Goss records); the full composition start on the VM (needs the management and monitoring release
images); the watcher has not been shown to change group membership for a real grant (the 003 and
004 tests cover `reconcile` and `revoke`); no operator-side `lastUsedAt` call yet (006 and 003).

Shared files that need the integration owner (not edited here):

- `tools/test.sh` `appliance`: add `tests/appliance/evidence`. Add an evidence check scoped to
  `evidence/001-appliance` (`python3 tools/evidence/evidence.py verify evidence/001-appliance`). Scope
  it per root: older evidence was not written by the writer and would fail.
- `CONTRIBUTING.md`: the root-owner table for `ops/` and `runbooks/` (review H-14 item 3).

## Update 2026-12-23 (T018 left open; T024 partial)

- **T018 (TEST-INV-10), NOT ticked (coordinator reverted the agent's tick).** The task text requires Syft and a daily or on-change schedule, neither of which exists; the synthetic fixtures below cover only the diff logic. Synthetic fixtures give the three differences: an unexpected
  package and a removed runtime image (`invalid/unapproved-binary.json` with images emptied), and an
  unregistered host (`synthetic-host`). Existing us1 tests cover them; the suite passed (21 and 128
  tests in us1). Saved `evidence/001-appliance/t018-inventory-diff-001/inventory-diff.json`, produced
  by `/tmp/claude-1000/s/738520390040/scratchpad/t018_diff.py` (scratch, not tracked). The
  collector run on real inputs is still open (see T016).
- **T024 (TEST-EXE-10), partial, not ticked.** Added `diff()` and a `diff` command to
  `deploy/appliance/execution/manifest.py`, with four `ManifestDiff` tests in
  `tests/appliance/us3/test_manifest.py`. RED first: 4 errors (`no attribute 'diff'`), kept in
  `evidence/001-appliance/t024-manifest-diff-001/red-before-implementation.log`. GREEN: us3 12 of 12.
  Saved `evidence/001-appliance/t024-manifest-diff-002/execution-manifest-diff.json` (added benign
  file, replaced approved file, identical rebuild gives the same list). The Syft leg is NOT met:
  Syft found no package catalogue in the synthetic directory (empty artifacts), so it adds no
  evidence. A disposable Debian package with dpkg records is needed before ticking.
- Not done in this pass: T016 (stale 004 container, owner decision open, not removed as instructed),
  T019/T021 (no retirement procedure, no recovery inventory removal, no `support-status.json`), T014 and
  T015 (need real 004 output and a central collector), T034 (`docs/appliance/` is outside 001's owned
  paths), T036 (owners not available), T037 to T043 (release candidate, needs the other features).

## Update 2026-12-23 (implement pass 5: status re-check, no task ticked)

No code changed and no task ticked. The coordinator's brief listed the Windows, site-owner and
owner-decision tasks as skipped (T014, T015, T017, T020, T023, T025 to T027, T029, T031 to T033) and
the SEC gates T037 to T042 as skipped. The stale container was not touched.

Checked against code and the host:

- `compose.yaml` has no `setup-api` service, so T047 stays open (waits on 006).
- `docker ps -a`: `openwaf-004-us3-53eac6-logging-1` is still Up (004 owner decision open, assessment
  item 1). Also present and not touched: `openwaf-004-us3-53eac6-exporter-1` (Exited 137),
  `openwaf-004-us3-53eac6-collector-1` (Exited 0) and `openwaf-candidate-d942219f95c7` (Created). None of
  these belong to 001 and none were stopped or removed.
- No `build/execution-manifest` target and no build pipeline exists, so T022 and T024 cannot be closed.
- The rollback gate (T021) and per-container reporting (T016, T018) wait on the owner decisions in
  `specs/BLOCKERS-assessment-2026-12-23.md`, items 1 and 2. The coordinator's brief forbids implementing
  them without that decision.
- T004, T008, T012, T028, T030, T035 need separate peers, Goss, an independent report, or the physical
  or customer hosts. None was run in this pass.
- T001 and T036 need an independent reviewer or the named owners.
- T034 needs `docs/appliance/`, which is outside 001's owned paths.
- T037 to T043 need the other features and the SEC gates.

Test run this pass (feature suite only):

| Command | Result |
| --- | --- |
| `tools/test.sh appliance` | Passed, rc 0: us1 21, us2 128, us3 12, support 15, composition 4, evidence 14. Log: `evidence/001-appliance/implement-pass-5/suite-appliance.log` |

**Stopping point:** unchanged from implement pass 4. Open tasks are listed in the Outstanding work table.

**Next action:** no unblocked task remains for this agent. Owner decision on assessment items 1 and 2
(stale 004 container; predecessor inventory for the rollback gate) unlocks T016, T018 and T021. The 006
`setup-api` service unlocks T047. Site and independent-verifier work unlocks T001, T004, T008, T012, T035
and T036. A build owner for `build/` unlocks T022 and T024.

## Next action

Next, in this order: (1) the site's identity secrets and user file (site values, not
created here) so that `management` reads `ready`; (2) T047 closes when 006 adds the
`setup-api` service: mount the volume as the policy allows and report its absence;
(3) the 005 host jobs and the root-owner table (shared files, above); (4) T008 and T012
need Goss and an independent report, which no agent can supply.

The installer's order, as implemented: copy the release to `/opt/openwaf` and the site
files to `/srv/openwaf` (including the `deploy/monitoring/` adapter, exporter, prometheus and
grafana folders, the management template and identity defaults), install `python3-jsonschema`,
`python3-yaml` and OpenSSL, stage the Core Rule Set into `/srv/openwaf/upstream`, activate
the gateway release, run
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
| T004 | Partial | Separate client, management and origin machines |
| T047 | Partial: shared lock, units, volume, policy check | A `setup-api` service (006) to mount the volume and report its absence |
| T008 | Blocked | Installer and an installation report (Goss run; under constitution 5.0.0 no independent reviewer is required for this task) |
| T012 | Partial: VM observations, including a restart with no internet route | Independent peers; observation during restart; `dig` and Goss records |
| T014, T015 | Not done | Execution events into 004; a central collector |
| T016 | Partial | Image collection on the appliance (stale 004 container, owner decision); release SBOM join |
| T019, T021 | Partial: Debian 13 date and clock checks only | Dates for images and recovery media; retirement procedure; removal from recovery inventory |
| T022, T024, T028, T030 | Partial: hand-listed files, not release artefacts; T024 diff proven without the Syft leg | Manifest from release inputs across images; Syft on a disposable package; package-update repeat; saved decision report |
| T017, T020, T023, T025 to T027, T029, T031 to T033 | Blocked or not started | Site roles, Windows endpoints |
| T034 to T043 | Not done | Guides, frozen candidate (independent review no longer a gate under constitution 5.0.0) |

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
| 2026-12-23 | Malformed signed `limits` are offered as absent: a bundle with malformed limits is refused whole by the 002 validator, so the 001 reader does not offer it. The activation test expectation changes from `limits: null` to `absent`; that test change is for 001 and is not made in the decision pass | Accepted by the owner (review.md H-10). Fail closed is what principle II requires | 002 FR-002-08 (limits) |
| 2026-12-23 | One installation per host: the installer and `first-run` refuse, before changing anything, when the appliance bridges or project already exist | Accepted (review.md H-14, item 1). Core beside the appliance is refused rather than served | — |
| 2026-12-23 | Origin refusal is kept. The origin matrix changes only through the 001 host tool, run by a host administrator, as one reviewed unit | Accepted (review.md H-14, item 2). Which origins a site approves is a site value (review.md H-21) | — |
| 2026-12-23 | 005 supplies its own assessment and feed timers under 005 ownership; 001 installs them. `openwaf-assess` stays a drift check. Confirm what is installed before adding units | Accepted (review.md H-14, item 4) | — |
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

## Update 2026-12-23 (T016 real collector run, implement pass)

Ran `tools/inventory/collect.py` on the development host (ubuntu-desktop-1, not the test VM): 4 runs. dpkg (2542 items) and kernel (1 item) succeed; images fail on every run because a running container from the 004 test stack (`openwaf-004-us3-53eac6-logging-1`) refers to a missing image ID. The collector fails the whole images source by design. Evidence: `evidence/fixture-a/001-t016/run-notes.txt` (observation.json beside it, git-ignored). Test suite `tools/test.sh appliance` passed before this change (128, 8, 4, 4 and 14 tests OK).

Still open: the Syft join and register for T016, an inventory-diff.json for T018 with the three differences on real inputs, and the owner decision on whether one stale container should fail the whole images source. T016 and T018 are unticked.

Next action: remove the stale 004 container (004 owner, or by stopping that stack) and rerun collect; or decide per-container reporting; then build the register from Syft output and save `inventory-diff.json`.

## Update 2026-12-23 (implement pass 2: Syft leg, support status and retirement)

No task was ticked in this pass. Each open clause that the evidence does not meet is listed below.

**T024 (TEST-EXE-10), Syft leg closed, not ticked.** `tests/appliance/host/test_syft_leg.py` builds an inert
package (`openwaf-fixture-tool` 1.0), installs it with `dpkg --root` under fakeroot so dpkg writes its own
records, and runs Syft (1.58.0) on the disposable root. Syft catalogues the package. The signed-manifest diff
flags an added benign file and a replaced approved file, and a rebuild of the identical release gives the same
list. RED first: `evidence/001-appliance/t024-syft-001/red-no-dpkg-records.log` (Syft catalogue empty,
`not found in []`). GREEN: `green.log` (4 tests, OK). Evidence: `execution-manifest-diff.json` in the same folder,
written by `python3 tests/appliance/host/test_syft_leg.py --evidence <dir>`.
Not met: the cadence clause "each build, package change and extension installation". No build pipeline runs the
diff yet. The `build/execution-manifest` target does not exist. T024 stays open until the release build and
the installer's package and extension steps run this diff.

**T021 (TEST-INV-11), tests and status document done, not ticked.** `tools/inventory/support.py` gains
`status` (live and recovery inventories, tickets, removal of unsupported components, blocked list) and `tickets`.
RED: `evidence/001-appliance/t021-support-001/red-before-status.log` (4 errors, no `status`). GREEN: 9 tests,
one of them the saved-shape check. `support-status-2026-12-23.json` (no block) and
`support-status-2028-08-10-after-debian-end.json` (Debian and Alpine 3.24 unsupported and removed; Alpine 3.25 in a
90-day window) come from synthetic inventories in the same folder. Not met: the daily, on-build and before-rollback
cadence. The status run is not scheduled on an installed host. Rollback is not wired to the check.
Two of my own test expectations were corrected during the GREEN run: an undated component is `review` and
therefore blocked, so the expired and warning-window cases list it in `blocked`. The change is to the expectation
for an undated component, not to the check.

**T019 (INV-11), partial, not ticked.** `policies/support.json` now records Debian 13 (host), Debian recovery
media (same date), Alpine 3.24 (gateway base, end of main support 2028-06-01) and Alpine 3.25 (identity base,
2028-11-01), each with source and check date (2026-12-23) from alpinelinux.org/releases and debian.org.
Correction: the earlier note in NOTES.md that Alpine 3.24 had support "until at least 2026-10" is not what the
vendor page says; the page gives 2028-06-01. Not met: priority products (Grafana, Prometheus, rsyslog base, Python,
Go, Node, NGINX unprivileged) have no dates and are `review`; the procedure is not tested in place.
The procedure is `policies/retire.md`, not `ops/retire.md` as the task names. `ops/` is outside this feature's
owned paths, so the integration owner should move it. Tests cover the rules; the replacement is not yet
rebuilt and passed through the check.

**T018, not ticked.** The Syft leg exists only for the package case above. The collector run on real inputs is
still blocked by the stale 004 container (T016). No schedule exists. Nothing new was run.

**Shared files for the coordinator (not edited here):**
- `tools/test.sh appliance` runs `tests/appliance/us1..us3, support, composition, evidence` only. The new
  `tests/appliance/host/test_syft_leg.py` is a host-level test (needs syft, fakeroot and dpkg-deb). It is not
  in the suite and should be run from the host command line or registered in the host runner.
- Remove the `skip` path from suites: the earlier env-gated evidence tests skipped and made the appliance suite
  fail (`skipped or empty checks are failures`). They were replaced, and the suite passes again.

**Tests run this pass:**
- `tools/test.sh appliance` (after the changes): us1 21 OK, us2 128 OK, us3 12 OK, support 9 OK (1 skipped
  before the skip was removed), composition 4 OK, evidence 14 OK. Log: `evidence/001-appliance/suite-after-t019-t021-t024.log`.
  That run failed only on "skipped" (before the skip was removed). The re-run after the change passed:
  `evidence/001-appliance/suite-after-t019-t021-t024-rerun.log` (`== appliance passed`, support 9 OK, no skip).
- `python3 -m unittest tests/appliance/host/test_syft_leg.py tests/appliance/support/test_support.py`: 13 OK.
- `python3 tools/verify_repository.py`: exit 0.

**Stopping point:** T019, T021, T024 partial with evidence. T016, T018 and the rest of the Outstanding work table
are unchanged.

**Next action:** (1) done: `tools/test.sh appliance` passed after the change; (2) wire the Syft diff into the release build and installer's package and extension steps, then tick T024;
(3) add the priority products to `policies/support.json` with dates, and test a rebuilt release through the status
check, then tick T019; (4) schedule the status run on an installed host, then tick T021; (5) owner decision on the
stale 004 container, then T016 and T018.

## Update 2026-12-23 (implement pass 3: T021 daily schedule, T019 one date)

No task ticked in this pass.

**T021 (TEST-INV-11), daily schedule added, rollback gate open, not ticked.**
- New `deploy/debian/systemd/openwaf-support.service` (oneshot: `support.py status` on
  `/srv/openwaf/inventory/live.json` and `recovery.json`, saves `/srv/openwaf/evidence/support-status.json`
  by temp file and rename, only when the check wrote a document; a blocked result exits 1 and fails the unit)
  and `openwaf-support.timer` (`OnCalendar=daily`, `Persistent=true`, 15 min random delay).
- `deploy/debian/install_appliance.py`: both units added to `ALWAYS_UNITS`; timer added to `ENABLE_UNITS`.
- RED: `evidence/001-appliance/t021-schedule-001/red-before-units.log` (2 failures, 4 errors).
  GREEN: `green.log` (6 tests OK). `systemd-analyze verify` on both units: rc 0.
- `tools/test.sh appliance` passed: `evidence/001-appliance/t021-schedule-001/suite-appliance.log`
  (support suite now 15 tests including the 6 new ones).
- Not met: the cadence has not run on an installed host (no status output from a real inventory exists; the
  live and recovery inventory files are not yet produced by any collector run, see T016). Rollback is not
  gated: `activate.py revert` does not consult the support check. Open decision: which inventory describes
  the predecessor release, since the check currently judges the running inventory.

**T019 (INV-11), one priority-product date added, still partial.**
- `policies/support.json`: Python 3.14 security support end 2030-10 (devguide, month only; day set to 31),
  source and check date recorded. Support tests pass (`support-tests-after-python-date.log`).
- Images in use and their state: Node (`node:lts-alpine`, a moving tag with no pinned line; the schedule
  lists v22 2027-04-30, v24 2028-04-30, v26 2029-04-30, but which line the digest is remains unknown),
  Grafana 13.4.1 (release-policy URL returned 404; no date), Go 1.27.5, Prometheus v3.17.0, nginx-unprivileged
  1.31.7, Playwright v1.66.1 (noble base), rsyslog base. None dated yet; all stay `review`.
- Not met: priority-product dates, and the tested replacement (a rebuilt release passing the status check
  with empty `blocked` and starting on the test VM).

**T024 (TEST-EXE-10), unchanged this pass.** No build pipeline or `build/execution-manifest` target exists;
`build/` has no owner assigned (see status blockers). Cadence wiring not started.

**T018, unchanged.** Collector run on real inputs still blocked by the stale 004 container
(`openwaf-004-us3-53eac6-logging-1`). It was not removed (004 owner decision).

**Next action:** (1) owner decision on the predecessor inventory for the rollback gate, then wire `revert`;
(2) run `openwaf-support.service` on an installed host and save its output, then tick T021; (3) date Node
(pin the line), Grafana, Go, Prometheus, nginx, Playwright and rsyslog base, then build a replacement release
and pass it through the status check; (4) build pipeline or owner for `build/` to wire the manifest diff, then
T024; (5) owner decision on the stale 004 container, then T016 and T018.

## Update 2026-12-23 (implement pass 4: blocker assessment, no task ticked)

No code changed and no task ticked in this pass. Every open 001 task was checked against its
blocker; none can run without an owner decision, another feature, a site role or an
independent verifier.

- Recommendations for the two 001 decisions (stale 004 container; predecessor inventory for the
  rollback gate) are in `specs/BLOCKERS-assessment-2026-12-23.md`, items 1 and 2, each with the
  test to write first. Neither is implemented: they are recommendations, not decisions.
- The stale container `openwaf-004-us3-53eac6-logging-1` is still present (image ID
  `05a96fa22254`) and was not removed. T016 and T018 are unchanged.
- `policies/support.json` dates for Alpine 3.24, Alpine 3.25, Debian 13 (and recovery media)
  and Python 3.14 were re-read on the vendor pages today and match (assessment item 10). This
  is a check by the implementing side, not an independent one. The file was not edited.
- The H-10 expectation named in handoff-002 (`web-broken` offered as `absent`) is already in
  `tests/appliance/us2/test_appliance_activator.py`; nothing to change.

**Tests run:** `tools/test.sh appliance`: passed (us1 21, us2 128, us3 12, support 15,
composition 4, evidence 14). Log: `evidence/001-appliance/pass4/suite-appliance.log`.

**Stopping point:** unchanged from implement pass 3.

**Next action:** (1) owner decides assessment items 1 and 2; then write the stated test first
and implement per-container reporting in `tools/inventory/collect.py` (T016, T018) and the
revert gate in `activate.py` (T021); (2) the rest of the pass 3 list is unchanged.

## Update 2026-12-23 (A-001 pass: per-container image failures T016/T018, rollback gate T021)

Decisions applied (owner, recorded in NOTES.md 2026-12-23): per-container reporting for the images
source, and rollback only from the inventory snapshot saved at admission of the predecessor. Nothing ticked.

**T016 (collector, partial).** `tools/inventory/collect.py` reads each container on its own. A container
that cannot be read is recorded in `sources.images.failures` as `{"container", "error"}`; the other images
stay in `sources.images.items`; the images source stays `status: failed`; exit 1. A failed `docker ps`
still gives a failed source with no items.
- RED: `evidence/001-appliance/t016-per-container/red.log` (1 failure: items were `[]`, not gateway and sink).
- GREEN: `green.log` (3 tests OK). Inventory regression `inventory-regression.log` (21 OK).
- Real run on the development host (not the test VM), once: `collect-real-dev-host.json` (stderr empty):
  dpkg ok 2542 items, kernel ok 1 item, images failed with 5 items and one failure
  (container 473a6bda9025, CalledProcessError: the stale 004 container `openwaf-004-us3-53eac6-logging-1`,
  left in place as decided). Digests are those the daemon reports for locally built images.
- Not met, so T016 stays open: no Syft SBOM join, no register from a release SBOM, no owner or support
  join output, no "missing and unexpected assets reported separately" run on a real register.

**T018 (TEST-INV-10, partial).** The per-container failure path is evidenced above (fake docker, real run).
Not met: the three-difference report on a synthetic host with an unexpected package and a removed image
(the earlier `evidence/001-appliance/t018-inventory-diff-001` predates this change and is not re-run here),
the Syft leg (`syft` is installed at ~/.local/bin/syft on the development host, but no release SBOM was
generated or joined in this pass), `inventory-diff.json` written to the evidence folder on install or change
and daily, and the collector outage check on an installed host.

**T021 (TEST-INV-11, rollback gate done, task open).**
- Code found: `revert()` in `deploy/appliance/activation/activate.py` admitted the predecessor with no inventory check.
- Changes: `Controller(folder, host, snapshot=None, judge=None)`. Every successful admission saves
  `<state>/inventory/<revision>.json` (`revision`, `blocked`, `live`, `recovery`), taken from
  `/srv/openwaf/inventory/{live,recovery}.json` and judged with `tools/inventory/support.py status` against
  `policies/support.json`. A missing snapshot removes any older copy. `revert` refuses (state isolated, gate
  closed, reason recorded) when the predecessor's snapshot is missing, unreadable, names another revision,
  lacks a list `blocked`, or is blocked, either at admission or when `judge` re-judges it on the day of the
  rollback. Unsafe revision names are refused.
- The host CLI gains `--inventory` (default `/srv/openwaf/inventory`) and `--support` (default
  `policies/support.json` beside the install). `tools/` and `policies/` are shipped under `/opt/openwaf` by
  `deploy/debian/install_appliance.py`, so the import path holds on an installed host.
- RED: `evidence/001-appliance/t021-revert-gate/red.log` (6 errors: no `snapshot` argument).
  GREEN: `green.log` (6 OK); after the rollback-day judge: `red-rejudge.log` (TypeError on `judge`) and
  `green-rejudge.log` (7 OK).
- `tests/appliance/us2/test_network.py` setUp: the controller now gets an unblocked snapshot source, so the
  existing "failed change can revert to the eligible predecessor" assertion still runs (it failed without
  the snapshot, as the decided gate requires). No assertion was changed.
- `tools/test.sh appliance`: `suite-appliance-after.log` (1 failure, the test_network case above, before the
  setUp fix), `suite-appliance-after-fix.log` (passed), `suite-appliance-final.log` (passed, us1 24, us2 135,
  us3 12, support 15, composition 4, evidence 14; `== appliance passed`).
- Not met, so T021 stays open: the daily `support-status.json` run has not been executed on an installed host
  (the timer exists, `support-status.json` not saved), the "on build" cadence has no build pipeline (T024 blocked),
  and the live and recovery inventory files are still produced by nothing on a host, so a real rollback
  currently refuses. The rollback gate itself is not yet exercised on the test VM.

**Stopping point:** T016, T018 and T021 partial with evidence; no task ticked in this pass.

**Next action:** (1) T016: generate the release SBOM with Syft for the release, join it with the collector output
and `inventory.py`, and report missing and unexpected assets; (2) T018: synthetic host with one unexpected package and
one removed image through `collect.py` and `inventory.py`, write `inventory-diff.json`, then schedule on an installed
host; (3) T021: run `openwaf-support.service` on an installed host and save `support-status.json`, produce live and
recovery inventories on the host, and run the rollback path on the test VM before ticking.

## Session 13 (2026-12-24, /speckit-implement-all, Wave 1 Run 1 — T047 ticked)

Gate cleared by 006 Session 13 (commits 3f76581, 2996e3e): root `compose.yaml`
includes `deploy/setup/compose.yaml`; `setup-api` runs as `8060:8060`,
`read_only`, mounts `activation/requests` and `activation/candidates`
writable and `activation/results:ro`, internal `expose: ["8060"]` only.
Policy enforcement in `deploy/appliance/compose_policy.py` rejects a
writable results mount, extra listeners, runtime sockets and host mounts.

Evidence (this session, working tree):
- `python3 -m unittest discover -s tests/appliance/us2 -p 'test_activation_install.py'` — 12 OK.
- `python3 -m unittest discover -s tests/appliance/composition` — 4 OK.
- Absence reporting: `ActivationOutcome.Unavailable` in
  `src/CyberAus.OpenWAF/Setup/SetupActivation.cs`; 006 Session 13 live
  suite 3 of 3 with the stopped-setup-api fix.

T047 ticked. Remaining Run 1 tasks left unticked as soft blocks:
T004 (separate client/management/origin machines), T008 (Goss +
independent installation report), T012 (independent peers, dig/Goss
records), T014/T015 (004 collector / central receipts), T016 (release
SBOM join; stale-container handling).

## Session 14 (2026-12-25, /speckit-implement-all pass 2, Wave 1 Run 1 — T016 ticked)

Syft SBOM join built, RED first (3 failures/errors), then GREEN:
- `tools/inventory/inventory.py`: `register-from-sbom` CLI builds a full
  expected register from a Syft SBOM file (owner, exposure, support end
  date); `syft` CLI scans a target; deb artifacts without a version are
  refused. `tests/appliance/us1/test_inventory.py` SyftJoin: 25 tests OK,
  including a real scan of an `openwaf/*:local` Debian image.
- Live on the second VM (`REPLICA_NAME=second`, snapshot pristine):
  `collect.py --site fixture-site --asset second-vm` — dpkg ok (322
  packages), kernel ok, images failed (no Docker in the VM, reported as
  failed, not empty). Syft scan of `openwaf/rsyslog:local`: 90 artifacts.
  Reconcile register vs observation: missing 53, unexpected 286,
  failedSources 1 (images). Join on site, asset ID, component and version
  with owner, exposure, support end date, data source and last observation
  recorded per component.

T016 ticked. Remaining Run 1: T004/T008/T012 (peers + Goss on the second
VM), T014/T015 (need the 004 collector fix, §C.1 of blocker-resolutions).

## Session 15 (2026-12-25, /speckit-implement-all pass 2, Run 1 continued)

T016 ticked (Session 14). The 004 collector outage fix landed (004 handoff
2026-12-25), so T014/T015's delivery leg is unblocked; what remains for
them is execution events into 004 (`tests/appliance/execution/` does not
exist yet) and a central receipt. T004/T008/T012 remain: `installer_proof.py`
needs the source at `/opt/openwaf-src`, Docker and the gateway image inside
the replica, a reboot and the peers service — a host operation to run
deliberately on `REPLICA_NAME=second` (snapshot `pristine`, provisioned
2026-12-25), not started here. `grants.py watch` supervision confirmed
already installed by the adapter-job step (`install_appliance.py`).

## 2026-12-25 (Pass 2, Run 1 — T014 ticked)

`deploy/appliance/execution/observations.py` connects the reviewed execution
fixtures to the 004 collector: audit records become execution events through
004's `process_events` converter, the host stamps its location, and
`observations.from_events()` judges allowed/denied runs per location with
`manifest.review()`; locations with no audit channel are returned as
unsupported coverage, separately from unverified. RED first (module
missing), then GREEN: `tests/appliance/us3/test_execution_collector.py`
3 tests, us3 suite 15 OK. T014 ticked. T015 stays open: it needs actual
fapolicyd enforcement and a central receipt on a host (second-VM install
proof).

## 2026-12-25 (Pass 2 continued — T015 host proof attempted, not ticked)

fapolicyd installed on the second VM with `deploy/debian/fapolicyd/openwaf.rules`:
an untrusted script was denied (Operation not permitted, exit 126) and a
trusted one ran (exit 0) — the enforcement decision itself is proven. The
central-receipt leg (auditd records converted by the 004 process adapter)
and the trust-revert check were not completed: the T030 guest run reset
the VM mid-pass, wiping the auditd/fapolicyd state, and the follow-up
reinstall left the rules file empty. The VM was reset to `pristine`.
T015 stays open: reinstall fapolicyd + auditd from pristine, repeat
allowed/denied, convert the audit log, then remove the test-only trust
entry and confirm the original policy denies both scripts.
