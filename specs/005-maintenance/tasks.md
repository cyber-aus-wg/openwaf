# 005 · Updates, backup and recovery · Implementation tasks

OpenWAF · 21 December 2026 · Release engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

Use the [specification](spec.md) and [plan](plan.md). Paths are proposed targets relative to the repository root. Track tasks by feature and local task number. Only tasks marked `[P]` may proceed together within a phase once their inputs exist. Each story can start against the shared examples. Use real producer output before signing off.

## 1. Interfaces and test data

- [ ] T001 Confirm the Wave 0 contract with the supplying teams. Record versions, assumptions and independently reviewed results in `tests/maintenance/contracts/`. Use the 001 installation operation, 002 validator, 003 identity and content state and 004 audit format. The recovery custodian and approval reviewer operate independently.
- [X] T002 [P] Create the positive fixtures in `tests/maintenance/fixtures/valid/` using two release manifests, advisory snapshots, a restore set and current revocations.
- [X] T003 [P] Create separate negative fixtures in `tests/maintenance/fixtures/invalid/` covering a stale feed, a wrong platform, a prohibited rollback, a concurrent edit and an incomplete recovery set.
- [ ] T004 Connect the fixture suites to the shared local and CI commands. Show that incorrect inputs fail for the expected reason. Compare the approved release with host and container observations, a separately controlled repository, clean restore and fresh external probes. Independently reproduce local and CI outcomes.

## 2. Build by story

Phase 3 work can start as soon as its listed dependencies exist. Complete the relevant work orders before closing each story. The story check here covers the functional slice.

### US1 · Find exposed components and assign deadlines

- [X] T005 [US1] Write failing assertions under `tests/maintenance/us1/` for `FR-005-01`, `FR-005-02`. Cover `MAINT-01`, `SEC-03`, `MAINT-04`. Use controlled-clock inventories for both profiles, one outdated running kernel, an offline feed and overlapping asset classifications.
- [X] T006 [US1] `tools/maintenance/assessment/` — Implement advisory ingestion, coverage reconciliation, deadline calculation and owner escalation with a controlled clock.
- [X] T007 [US1] `deploy/maintenance/` — Coordinate refresh and assessment jobs with 001 host timers. Record skipped runs, locks, retry limits and last success.
- [ ] T008 [US1] Check SC-005-01. Assert exact UTC deadlines for overlapping classes, leap years, overdue and unknown inputs. Report every missing asset or source. Clear stale status only after successful reassessment. Store the redacted run and failure history under the feature evidence reference. **Open (review.md H-09):** the redacted run and failure history from a real producer on a host is not stored. The fixture history alone does not meet this task.

### US2 · Restore before automating changes

- [ ] T009 [US2] Write failing assertions under `tests/maintenance/us2/` for `FR-005-03`, `FR-005-04`, `FR-005-05`. Cover `OPS-01`, `MAINT-03`. Use an independent restic worker, protected recovery material and a clean isolated deployment.
- [X] T010 [US2] `tools/recovery/` — Produce a versioned export manifest and consistent state set. Validate integrity and eligibility before importing to an isolated host.
- [X] T011 [US2] `docs/maintenance/recovery/` — Document the independent restic worker, custody, restore order, revocation reconciliation, elapsed time and recovered data-age measurement.
- [ ] T012 [US2] Check SC-005-02. Time the restore from declared incident start to verified service. Measure the age of the latest consistent recovered data at the incident point. Compare both with approved targets and preserve negative restore evidence. Store the redacted run and failure history under the feature evidence reference.

### US3 · Activate an eligible update and recover interruptions

- [ ] T013 [US3] Write failing assertions under `tests/maintenance/us3/` for `FR-005-06`, `FR-005-07`, `FR-005-08`. Cover `UPD-01`, `MAINT-02`, `MAINT-01`, `MAINT-04`, `UPD-02`. Exercise staged candidates on a disposable site with controllable process termination and independently observed traffic.
- [X] T014 [US3] `tools/maintenance/selection/` — Validate signed manifests, platform and immutable identities. Reuse site validation and reject an outdated base revision.
- [X] T015 [US3] `tools/maintenance/activation/` — Persist and resume each phase, coordinate 001 operations, compare actual state and preserve current revocations. Gate unattended operation on completed restore proof.
- [X] T016 [US3] `tests/maintenance/activation/` — Interrupt before and after each durable change. Include rollback across schema changes, a prohibited downgrade and a failed functional check.
- [ ] T017 [US3] Check SC-005-03. Exercise one successful update and each rejection. Inspect actual state after restart, exercise both request outcomes again and retain the original due time on incomplete remediation. Store the redacted run and failure history under the feature evidence reference.

### US4 · Release the exact candidate that passed

- [ ] T018 [US4] Write failing assertions under `tests/maintenance/us4/` for `FR-005-09`, `FR-005-10`, `FR-005-11`. Cover `SEC-01`, `SEC-02`, `SEC-03`, `SEC-04`, `SEC-05`, `SEC-06`, `OPS-01`. Use a controlled candidate with seeded faulty reports. Run identical local and CI decision logic, repair fixtures and compare the final installation. **Open (session 3):** the H-08 scan coverage, freshness, fixable and carried-findings gates (`tools/release/scan_gate.py`), the SBOM licence check (`tools/release/licence_gate.py`) and the acceptance ledger (`tools/release/ledger.py`) are built and tested in `tests/release/`; they block on the real checkout. SEC-01 to SEC-03 and OPS-01 remain unrun on a frozen candidate.
- [X] T019 [US4] `schemas/release-manifest.schema.json` — Bind commit, dependency locks, supported platforms, component identities, configuration, rules, portal, recovery assets, licence review and evidence digests.
- [X] T020 [US4] `tests/release/` — Implement the shared decision function and mutation fixtures. Verify scan coverage, correction lineage, installed identities and independence of exception approval.
- [ ] T021 [US4] Check SC-005-04. Match local and CI outcomes for every positive and negative fixture. Compare actual per-platform digests and activation evidence with the approved manifest. Any unexplained difference blocks promotion. Store the redacted run and failure history under the feature evidence reference.

## 3. Control implementation and operator verification

Use the order IDs for cross-feature dependencies. Each order binds a product or integration deliverable, customer work and an independently checkable result. For an external control, implement the evidence intake and verify the site outcome separately. A fixture alone cannot satisfy the site obligation. Store evidence under the protected deployment and run prefix. A filename below is the evidence leaf.

### VUL-10 · Check advisory and scanner freshness

FR-005-01 · Security engineer · Depends on `INV-10`.

**Statement references** — `E8-ML2-APP-02`, `E8-ML2-OS-02`

- [ ] T022 [US1] VUL-10 · `ops/advisories`, `tests/fixtures/advisories` — Record source, publication time, last successful refresh, feed hash and scanner version. Refresh every 6 hours from the approved upstream or signed offline mirror. Flag feed errors immediately. Default to incomplete after 24 hours without successful synchronisation, on evidence of a newer unprocessed feed or if the provider expiry passes earlier. **Open (review.md H-09):** the approved upstream or signed offline mirror is not named (T023). The timer and signature checks are fixture evidence only.
- [ ] T023 [US1] VUL-10 · Vulnerability manager — Designate a feed owner and an offline import path. Supply vendor fixes and support dates for components outside scanner coverage.
- [X] T024 [US1] TEST-VUL-10 · Use pytest with a fake feed and clock. Freeze time, simulate a failed refresh and feed expiry. Ensure the last successful time is unchanged and the affected scan cannot return clean. A verified refresh restores eligibility. Save `feed-health.json`. Every refresh and before each assessment.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

### BAK-10 · Create a consistent recovery set

FR-005-03 · Platform engineer · Depends on `INV-10`.

**Statement references** — `E8-ML2-BAK-01`, `E8-ML2-BAK-02`, `E8-ML2-BAK-03`

- [ ] T025 [US2] BAK-10 · `tools/recovery/`, `schemas/recovery-set.json` — Implement a backup job using a consistent application export or native database snapshot and matching configuration, policy revisions, software release digest, migration version and protected key references. Make the export available only to the scoped backup worker. Have that worker write an encrypted snapshot and an integrity-checked manifest. Mark the set complete only after all members succeed.
- [ ] T026 [US2] BAK-10 · Independent backup custodian — Set approved RPO, RTO and retention by business criticality. Schedule backups within the RPO and before risky changes. Preserve recovery keys and exact release artefacts separately from the host. Monitor the last complete set from outside the appliance.
- [ ] T027 [US2] TEST-BAK-10 · Use Native data export and restic. Write a labelled test record during backup and validate recovery to the declared cut. Omit one member. The incomplete snapshot cannot replace the last complete reference and the job alerts. Save `backup-manifest.json`. Per approved schedule and before migration or major upgrade. **Open (review.md H-09, session 3):** the run on test VM b005 is recorded (`evidence/maintenance/t027-b005-20261223T082450Z/`: labelled write during backup, prefix recovery to the cut, omitted member, alert, last complete set kept). The clause "per approved schedule" stays open: the schedule is not approved (T026), so the task is not ticked.

**Failure response** — Preserve the last complete protected set. Isolate any failed restore, alert the backup owner and re-test from a verified set before reconnecting.

### VUL-11 · Schedule component and operating system assessments

FR-005-01 · Platform engineer · Depends on `VUL-10`.

**Statement references** — `E8-ML2-APP-03`, `E8-ML2-APP-04`, `E8-ML2-APP-05`, `E8-ML2-OS-03`, `E8-ML2-OS-04`

- [ ] T028 [US1] VUL-11 · `ops/systemd/assessment.timer`, `tools/assess` — Run a persistent 12-hour timer and an event job on release or change. Use Trivy on enrolled image digests, supported filesystems and SBOMs. Match active OS builds and unmanaged software to vendor advisories. Emit a per-asset coverage result, missed update list and next due time. Deduplicate overlapping classifications by earliest deadline.
- [ ] T029 [US1] VUL-11 · Vulnerability manager — Supply endpoint and network device reports where equivalent local inventory cannot be obtained. Enforce maximum age of one day for online services and exposed OS, seven days for office suites, browsers and extensions, email clients, PDF readers and security tools, 14 days for the rest.
- [ ] T030 [US1] TEST-VUL-11 · Use Trivy, systemd and vendor report adapter. Provide a current container report alongside a missing host report and an unsupported firmware report. Host and firmware remain uncovered. With a stopped timer the independent monitor flags overdue assets. Save `scan-coverage.json`. Every 12 hours, after changes and after remediation.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

### BAK-11 · Separate backup custody from production

FR-005-04 · Backup administrator · Depends on `BAK-10`.

**Statement references** — `E8-ML2-BAK-03`, `E8-ML2-BAK-05`, `E8-ML2-BAK-06`, `E8-ML2-BAK-07`, `E8-ML2-BAK-08`

- [ ] T031 [US2] BAK-11 · `deploy/backup-receiver/`, `tests/backup-roles` — Provide an isolated backup target such as an independently administered restic repository. Use a dedicated backup worker with scoped access. Pull from a restricted application export on the host. Keep repository credentials, pruning authority and recovery secrets off the production host. Retain an independently protected recovery copy. Test actual repository permissions, including read isolation.
- [ ] T032 [US2] BAK-11 · Independent backup custodian — Separate backup administrator, ordinary, application administrator and production service roles. Configure independent retention and immutable or offline protection. Restrict production users from reading others’ backups and from altering or deleting stored sets.
- [ ] T033 [US2] TEST-BAK-11 · Use Isolated test repository and role fixtures. Use disposable snapshots for two test tenants. Verify ordinary users and non-backup admins cannot read the other set, change or delete protected sets. Prove the backup administrator can perform an authorised restore. Append-only storage alone does not prove read isolation. Save `backup-access-matrix.json`. At deployment, permission and storage changes, and recovery exercises.

**Failure response** — Preserve the last complete protected set. Isolate any failed restore, alert the backup owner and re-test from a verified set before reconnecting.

### VUL-12 · Implement the patch deadline calculator

FR-005-02 · Application engineer · Depends on `VUL-11`.

**Statement references** — `E8-ML2-APP-06`, `E8-ML2-APP-07`, `E8-ML2-APP-08`, `E8-ML2-APP-09`, `E8-ML2-OS-05`, `E8-ML2-OS-06`, `E8-ML2-OS-07`

- [X] T034 [US1] VUL-12 · `tools/patch-deadlines`, `tests/deadlines` — Use UTC vendor release time. Assign 48 hours for critical OR working-exploit cases on online services or exposed device/server OS. Use 14 days for confirmed non-critical cases there without a working exploit. Use 14 days for office suites, browsers, browser extensions, email clients, PDF readers and security products, one calendar month for remaining applications and internal OS. Clamp month-end. Keep the earliest applicable due date. Re-evaluate severity changes without resetting the clock. Escalate unknowns immediately.
- [ ] T035 [US1] VUL-12 · Vulnerability manager — Define the on-call destination. Alert at 75% elapsed, on first discovery past that point, and at a missed deadline. Escalate conflicts with change windows before expiry.
- [X] T036 [US1] TEST-VUL-12 · Use xUnit or pytest with injected clock. Table-test both urgent triggers independently, overlapping categories, unknown severity and late discovery. A 1 March 09:00 UTC release seen 19 hours later is due 3 March 09:00 UTC. At the deadline accept verified activation at that instant. One second late retains a breach. January 31 maps to February 28 or 29. Save `patch-deadlines.json`. Each feed or inventory change and hourly for pending cases.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

### BAK-12 · Restore onto a clean host and measure recovery

FR-005-05 · Recovery lead · Depends on `BAK-10`, `BAK-11`.

**Statement references** — `E8-ML2-BAK-02`, `E8-ML2-BAK-04`

- [ ] T037 [US2] BAK-12 · `tools/recovery/`, `tests/maintenance/recovery/` — Build an isolated restore job that provisions a fresh VM, checks manifest integrity and release eligibility, restores the aligned snapshot and applies current revocations before admitting traffic. Measure elapsed time and recovered data age. Run service, network, policy and browser checks where applicable.
- [ ] T038 [US2] BAK-12 · Independent backup custodian — Schedule a full disaster recovery exercise with the operator. Confirm the recovered business transaction, measured loss, duration and closure of failed objectives. Approve the next exercise date.
- [ ] T039 [US2] TEST-BAK-12 · Use Disposable VM, restic, Goss and Playwright Chromium where applicable. Recover a labelled transaction, configuration and policy at one point in time. Verify revoked access remains blocked. Refuse a mismatched or corrupt set. Fail if recovered age exceeds RPO, elapsed time exceeds RTO or a required workflow fails. Save `disaster-recovery-report.json`. During commissioning, after restore-format changes and on the approved exercise schedule.

**Failure response** — Preserve the last complete protected set. Isolate any failed restore, alert the backup owner and re-test from a verified set before reconnecting.

### OS-10 · Install approved Debian security updates

FR-005-07 · Platform engineer · Depends on `VUL-12`.

**Statement references** — `E8-ML2-OS-05`, `E8-ML2-OS-06`, `E8-ML2-OS-07`

- [ ] T040 [US3] OS-10 · `deploy/debian/apt/`, `ops/systemd/patch-window.timer` — Ship an APT configuration drop-in with approved signed origins and an unattended-upgrades policy. Configure one scheduler for index refresh every 6 hours and approved installs within the window. Coordinate native APT timers, use a persistent timer for missed runs and handle lock contention with bounded retries. Include an expedited path for deadlines that cannot wait for the next window. Disable unscheduled automatic reboots.
- [ ] T041 [US3] OS-10 · Customer host administrator — Bind the release codename, mirrors, emergency window and maintenance notification target. For customer-managed hosts provide the equivalent host procedure and an import adapter. Never give the app container host package-manager access.
- [ ] T042 [US3] TEST-OS-10 · Use Debian VM, APT, unattended-upgrades and systemctl. Use a disposable Debian VM and a controlled signed package fixture. Confirm refresh alone leaves the installed version unchanged. Confirm eligible update, rejection of an unapproved origin, recovery after lock contention and idempotence on a second run. Save `apt-transactions.json`. At installation, every scheduled cycle and on urgent notification.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

### APP-10 · Rebuild and replace application releases

FR-005-06 · Release engineer · Depends on `VUL-12`.

**Statement references** — `E8-ML2-APP-06`, `E8-ML2-APP-07`, `E8-ML2-APP-08`, `E8-ML2-APP-09`

- [ ] T043 [US3] APP-10 · `build/release/`, `schemas/release-manifest.schema.json` — Update affected package locks or base image digest. Rebuild once, generate an SBOM, verify provenance and signatures, and stage the candidate by immutable digest. Run the application smoke test and relevant security controls before switching traffic. Keep separate records for security rules, browser runners, host utilities and other non-image packages.
- [ ] T044 [US3] APP-10 · Site release owner — Assign each third-party product and backend a patch owner. Obtain effective version evidence for items outside the shipped release. Retain a vendor reference and validation test for a temporary vendor treatment.
- [ ] T045 [US3] TEST-APP-10 · Use OCI runtime, Syft and curl. An unsigned or altered candidate is refused. A tested candidate with the expected digest takes traffic. Reject an updated tag still resolving to the old runtime digest. A failed smoke test retains or restores an approved release. Save `release-transition.json`. Per release, applicable advisory and rollback.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

### VUL-13 · Verify activation and reopen incomplete fixes

FR-005-08 · Platform engineer · Depends on `OS-10`, `APP-10`.

**Statement references** — `E8-ML2-APP-06`, `E8-ML2-APP-07`, `E8-ML2-APP-08`, `E8-ML2-APP-09`, `E8-ML2-OS-05`, `E8-ML2-OS-06`, `E8-ML2-OS-07`

- [ ] T046 [US3] VUL-13 · `tools/verify-activation`, `ops/restart-plan.md` — For each deployed class, connect the relevant installer from OS-10 or APP-10, or its site equivalent. Compare expected component versions with active processes, booted kernel and live image digests. Drain traffic or enter the declared maintenance mode before required restarts. Reassess affected components and run a synthetic transaction. Persist release, install, activation and verification times independently.
- [ ] T047 [US3] VUL-13 · Vulnerability manager — Coordinate host restarts or failover. Record remaining exposure after a rollback. A WAF mitigation needs vendor applicability and measured effectiveness before credit as vendor treatment.
- [ ] T048 [US3] TEST-VUL-13 · Use uname, dpkg-query, OCI inspection, Trivy and curl. Install a kernel fixture without activating it. Keep the finding open. After the approved restart, verify the running build, fresh scan and service transaction. A rollback to an affected version reopens the finding and retains the initial deadline. Save `activation-report.json`. After install, restart, treatment, failover or rollback.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

## 4. Integration, portal and operations

003 coordinates the following work. Supply the records for 005 to the same build. The portal cases are defined in [003](../003-administration/spec.md).

| Order | 003 responsibility | Acceptance |
| --- | --- | --- |
| TASK-PORT-01 | Validate the installation inventory and create one sanitised entry per managed component. Reject duplicate IDs, missing versions, unsafe links and secret-bearing input. | PORT-01, PORT-06 |
| TASK-PORT-02 | Build the responsive MudBlazor menu and Hugo guides. Bundle local assets and apply the same approved colours. | PORT-02, PORT-07 |
| TASK-PORT-03 | Package the unprivileged management NGINX service, private routes and Compose fragment. | PORT-03, PORT-04, PORT-05 |
| TASK-PORT-04 | Regenerate on installation, upgrade, removal, reconfiguration, documentation change and rollback. Check local links, destinations and revisions before switching the portal and routes together. | PORT-01, PORT-06 |
| TASK-PORT-05 | Ship pre-installation instructions and a separate recovery bundle covering portal, certificate, identity and configuration failures. | PORT-02, PORT-05, PORT-07 |
| TASK-PORT-06 | Automate browser, protocol, isolation and release checks. Include generated content, dependencies, routes and the final image in security verification. | PORT-01 through PORT-07 |


- [ ] T049 Complete the 005 contribution to TASK-PORT-01 through TASK-PORT-06. Supply version, purpose, dependencies, native or headless administration, local developer, operations and how-to guides plus the upstream destination in `docs/maintenance/`. Check PORT-01 through PORT-07 with 003.
- [ ] T050 Replace stand-ins with versioned producer output. Reconcile installed identities and prove an independent clean restore against the approved recovery targets before enabling automation. Capture effective settings and expiry separately for managed and customer-hosted deployments.
- [ ] T051 [US4] Run GATE-01 through GATE-06 from [shared acceptance](../acceptance.md) in `tests/release/`. Exercise both profiles and compare local and CI verdicts, including invalidated exclusions and absent customer evidence.
- [ ] T052 Review all applicable [matrix rows](../control-matrix.json) with the designated owners. Implement and verify the product duties. Register operator evidence, unsupported paths, treatment, recheck and any time-limited exceptions separately.

## 5. Final candidate and handoff

005 coordinates one decision for the candidate. Each implementing agent must complete the following work on its contribution after the final change, repair findings and provide evidence to 005.

- [ ] T053 SEC-01 · Freeze the candidate from a clean build. Produce `release-manifest.json` and a per-platform SBOM covering images, rules, extensions, portal, generated guides, installer, updater and recovery assets.
- [ ] T054 SEC-02 · Check source, configuration generation, secrets and direct and transitive dependencies. Include packaged browser code and the authorisation, error and redaction paths.
- [ ] T055 SEC-03 · Scan the exact shipped images and rendered deployment. Check host coverage, actual privileges, mounts, listeners, origin restrictions, logging and enforcement on an isolated installation.
- [ ] T056 SEC-04 · Track every confirmed finding to the affected component and owner. Repair the source, dependency, image, rule or configuration. Remove or replace affected functionality where appropriate. Preserve evidence of the original problem.
- [ ] T057 SEC-05 · Add a regression assertion, rebuild from versioned inputs, regenerate the inventory and rescan. Repeat functional, security, update, isolation and recovery checks. Match each correction to evidence on the new candidate.
- [ ] T058 SEC-06 · Require matching local and CI decisions. Prove that stale data, failed or missing checks, changed digests and unresolved findings stop automatic promotion. Promote only the verified candidate and compare deployed digests with approved ones.
- [ ] T059 Complete [the review](checklist.md). Maintain `specs/005-maintenance/handoff-005.md` throughout and finalise it after implementation with actual revisions, commands, observations, residual gaps, site actions and rollback steps. Leave unexecuted checks open.
