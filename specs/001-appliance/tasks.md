# 001 · Appliance installation and isolation · Implementation tasks

OpenWAF · 21 December 2026 · Platform engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

Use the [specification](spec.md) and [plan](plan.md). Paths are proposed targets relative to the repository root. Track tasks by feature and local task number. Only tasks marked `[P]` may proceed together within a phase once their inputs exist. Each story can start against the shared examples. Use real producer output before signing off.

## 1. Interfaces and test data

- [X] T001 Confirm the Wave 0 contract with the supplying teams. Record versions, assumptions and independently reviewed results in `tests/appliance/contracts/`. Assign one maintainer to root composition. 005 may request a new revision through the host interface. Only 001 may change the root bindings. (Owner confirmed 2026-12-24; record in `tests/appliance/contracts/README.md`. The independent-review caveat is closed by constitution 5.0.0, amendment `design/constitution-amendment-review-gate.md`.)
- [X] T002 [P] Create the positive fixtures in `tests/appliance/fixtures/valid/` using a deployment, an independent path policy, two inventory revisions and a customer report.
- [X] T003 [P] Create separate negative fixtures in `tests/appliance/fixtures/invalid/` covering a missing observation, an unexpected binding, a stale host record and an unapproved binary.
- [ ] T004 Connect the fixture suites to the shared local and CI commands. Show that incorrect inputs fail for the expected reason. Observe host sockets and effective forwarding from separate client, management and origin peers. Compare a fresh inventory and a customer evidence import after restart.

## 2. Build by story

Phase 3 work can start as soon as its listed dependencies exist. Complete the relevant work orders before closing each story. The story check here covers the functional slice.

### US1 · Install and reconcile a deployment

- [X] T005 [US1] Write failing assertions under `tests/appliance/us1/` for `FR-001-01`, `FR-001-02`, `FR-001-03`. Cover `HOST-02`, `HOST-01`, `NET-02`. Install a disposable Debian appliance and import a customer-host fixture against the same expected release.
- [X] T006 [US1] `deploy/appliance/` — Implement the two installation profiles, independent expected inventory and host evidence boundary. Publish the component projection only after reconciliation.
- [X] T007 [US1] `compose.yaml` — Assemble reviewed service fragments. Set explicit networks, validated bindings and least privileges. Compare the fully rendered output to policy before deployment.
- [ ] T008 [US1] Check SC-001-01. Use dpkg-query, uname, host-side runtime observation, Goss and an independent installation report. Repeat after removal and rollback. Store the redacted run and failure history under the feature evidence reference.

### US2 · Restrict traffic and preserve enforcement through restart

- [X] T009 [US2] Write failing assertions under `tests/appliance/us2/` for `FR-001-04`, `FR-001-05`, `FR-001-06`. Cover `NET-01`, `NET-02`, `RES-03`, `NET-05`, `HOST-03`. Observe an authorised client, ordinary client and management station while restarting a disposable host.
- [X] T010 [US2] `deploy/appliance/network/` — Render the approved matrix for both packet paths. Enforce origin, device, DNS, update, log and management restrictions. Isolate the temporary comparison path from deployment configuration.
- [X] T011 [US2] `deploy/appliance/activation/` — Implement stage, validate, activate, inspect and eligible revert with the expected active revision. Tie readiness to the running policy, effective bindings and health checks.
- [ ] T012 [US2] Check SC-001-02. Pair ss, dig and Goss observations with approved protocol requests and independent firewall records. Recheck after restart with internet egress disabled. Store the redacted run and failure history under the feature evidence reference.

### US3 · Prove and maintain execution policy

- [X] T013 [US3] Write failing assertions under `tests/appliance/us3/` for `FR-001-07`, `FR-001-08`. Cover `HOST-01`, `HOST-03`. Run approved and unapproved inert fixtures on a disposable host, then compare operator workstation reports.
- [X] T014 [US3] `tests/appliance/execution/` — Connect the reviewed execution fixtures to the runtime and 004 collector. Preserve allowed and denied results for each location and record unsupported coverage separately.
- [ ] T015 [US3] Check SC-001-03. Use a controlled policy and disposable packages. Record the actual enforcement decision and central receipt. Revert test-only trust and check the original policy. Store the redacted run and failure history under the feature evidence reference.

### US2 · Accept setup activation requests

Added for decision D1 of the [006/007 amendment](../../design/constitution-amendment-006-007.md). Run in order, after T011. 006 T041 and T042 use the T044 contract; T042 needs the T046 service for its real activation.

- [X] T044 [US2] `schemas/activation-request.schema.json`, `tests/fixtures/` — Agree the request and result contract for FR-001-09 with 006 and 002: draft digest, expected revision, operation ID, how the candidate is named on the volume, result states and safe error codes. Add one accepted and several rejected examples. Unknown fields are rejected.
- [X] T045 [US2] Write failing assertions under `tests/appliance/us2/` for `FR-001-09`. Cover `HOST-04`. Use a stand-in activator that records every call: stale revision, digest mismatch, replayed operation ID with the same and a changed payload, unknown field, oversized file, symbolic link and path traversal, concurrent requests and interruption at each step. Every refusal makes zero activation calls. Confirm the intended failure.
- [X] T046 [US2] `deploy/appliance/activation/` — Implement the host service for FR-001-09. Treat the volume as untrusted input. Revalidate the candidate with the 002 validator and approved signed policies, record intent before any change, activate through the existing staged path and write the result. Reconcile observed state before any retry.
- [X] T047 [US2] `deploy/debian/systemd/`, `deploy/appliance/`, `compose.yaml` — Install the service and its dedicated volume. Only the setup API may write requests; it cannot write results. Add no listener, runtime socket or host mount to any container, and extend the rendered-composition policy check to reject them. Where the service is not installed, the setup API reports that activation is unavailable.
- [X] T048 [US2] On the test VM, check `HOST-04` with the real gateway: one accepted change, each refusal, a restart during activation and a removed service. Observe the active revision, routes and origin receipts independently. Store the redacted run and failure history under the feature evidence reference.

## 3. Control implementation and operator verification

Use the order IDs for cross-feature dependencies. Each order binds a product or integration deliverable, customer work and an independently checkable result. For an external control, implement the evidence intake and verify the site outcome separately. A fixture alone cannot satisfy the site obligation. Store evidence under the protected deployment and run prefix. A filename below is the evidence leaf.

### INV-10 · Build the asset reconciler

FR-001-01 · Platform engineer · Depends on Wave 0 examples.

**Statement references** — `E8-ML2-APP-01`, `E8-ML2-OS-01`

- [X] T016 [US1] INV-10 · `tools/inventory`, `schemas/asset.schema.json` — Collect installed Debian package versions with dpkg-query, the running kernel with uname, runtime image digests from a host-side collector and the Syft SBOM for every release. Join on site, asset ID, component and version. Record exposure, owner, support end date, data source and last observation. Report missing and unexpected assets separately.
- [ ] T017 [US1] INV-10 · Site asset owner — Import the site asset register and host, provider, appliance firmware, endpoint and service inventories. Include the upstream application and test runners. Reconcile new installs and removals, including assets outside the product.
- [ ] T018 [US1] TEST-INV-10 · Use dpkg-query, uname, Syft and runtime inventory. Add a synthetic host and an unexpected package to separate fixtures. Remove one expected runtime image. The report identifies all three differences. A collector outage leaves prior records stale instead of silently deleting them. Save `inventory-diff.json`. On install or change and daily. Maximum discovery interval 14 days.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

### INV-11 · Remove end-of-support software

FR-001-01 · Release engineer · Depends on `INV-10`.

**Statement references** — `E8-ML2-APP-10`, `E8-ML2-APP-11`, `E8-ML2-OS-08`

- [ ] T019 [US1] INV-11 · `policies/support.json`, `ops/retire.md` — Store vendor support evidence and dates for base OS, images, recovery media and priority products. Warn 90 and 30 days before support ends. Reject unsupported releases and prevent fallback to a retired image. Provide a tested replacement or decommissioning procedure.
- [ ] T020 [US1] INV-11 · Site asset owner — Replace expired operating systems. Remove unsupported online services and office suites, browsers, extensions, email clients, PDF software, security products and legacy Flash. Remove their routes, package sources and startup entries.
- [ ] T021 [US1] TEST-INV-11 · Use pytest with a support-date fixture. Expire a fixture on the clock. Verify blocked promotion, a retirement ticket and removal from the live and recovery inventories. Unknown support dates require review. Save `support-status.json`. Daily, on build and before rollback.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

### EXE-10 · Generate the approved execution manifest

FR-001-07 · Platform engineer · Depends on `INV-10`.

**Statement references** — `E8-ML2-EXE-02`, `E8-ML2-EXE-03`, `E8-ML2-EXE-04`, `E8-ML2-EXE-05`

- [ ] T022 [US3] EXE-10 · `build/execution-manifest`, `policies/execution.json` — From approved release inputs produce a signed inventory of executable files, libraries, interpreters, scripts and installers, including product extensions. Map paths, content identities, versions and permitted roles across image layers, host files and mounted volumes. Reject location-only trust in writable folders. Record platform-specific executable types.
- [ ] T023 [US3] EXE-10 · Site platform administrator — Approve the permitted set and update process. Account for administrator tools and recovery components separately. Record file classes the chosen enforcement engine cannot mediate.
- [ ] T024 [US3] TEST-EXE-10 · Use Syft plus a signed file manifest and diff. Add an unknown benign file to a disposable package and replace one approved file without changing its path. The manifest diff flags both. Rebuilding the identical release produces the same list. Save `execution-manifest-diff.json`. Each build, package change and extension installation.

**Failure response** — Keep an independent recovery console. Restore the previous approved policy together with the matching software. Keep uncovered paths open as findings.

### EXE-12 · Deploy workstation and Windows execution controls

FR-001-08 · Endpoint administrator · Depends on `INV-10`.

**Statement references** — `E8-ML2-EXE-01`, `E8-ML2-EXE-03`, `E8-ML2-EXE-04`, `E8-ML2-EXE-05`, `E8-ML2-EXE-06`, `E8-ML2-EXE-08`

- [ ] T025 [US3] EXE-12 · `commissioning/workstation-execution.csv`, `tests/endpoint-import` — Provide an import format for device ID, active policy ID, enforcement state, blocklist revision, file class, path class, decision and central event ID. Require per-device evidence. Do not install Windows components in the appliance.
- [ ] T026 [US3] EXE-12 · Site platform administrator — On managed Windows endpoints deploy an enforced allow policy such as App Control for Business with the current Microsoft recommended application block rules. Cover scripts, executables, libraries, installers, compiled HTML, HTML applications and control panel applets where supported. Include workstations and exposed Windows servers.
- [ ] T027 [US3] TEST-EXE-12 · Use Effective policy export and fixture importer. Import approved and denied inert fixture outcomes across profiles, temporary folders and other locations. Detect an audit-only policy, a missing blocklist or an uncovered file class. Retain endpoint and collector references. Save `endpoint-execution.json`. At enrolment and after endpoint policy or baseline changes.

**Failure response** — Keep an independent recovery console. Restore the previous approved policy together with the matching software. Keep uncovered paths open as findings.

### EXE-11 · Enforce the Debian execution policy

FR-001-07 · Platform engineer · Depends on `EXE-10`.

**Statement references** — `E8-ML2-EXE-02`, `E8-ML2-EXE-03`, `E8-ML2-EXE-04`, `E8-ML2-EXE-05`, `E8-ML2-EXE-08`

- [ ] T028 [US3] EXE-11 · `deploy/debian/fapolicyd/`, `tests/execution` — On a representative VM, evaluate fapolicyd with an explicit file trust source built from approved release artefacts, SHA-256 content integrity checking and deny-by-default execution rules. Stage trust updates with package changes. Verify local policy support before enforcing. Test interpreter inputs, library loads, host, bind mounts, overlay filesystems and writable paths individually. Require a second enforcement point or record a gap for unsupported paths.
- [ ] T029 [US3] EXE-11 · Site platform administrator — Approve a recovery route and a known-good rule set before rollout. For a customer host, obtain equivalent enforcement records from its administrator. A container-only install cannot assert host coverage.
- [ ] T030 [US3] TEST-EXE-11 · Use fapolicyd, file trust manifest and audit records. Run harmless approved and unapproved fixtures in each applicable class, including profile and temporary folders. Approved work succeeds, unapproved operations are denied and both decisions are recorded. Fail coverage for any path tested only in audit mode. Repeat after a real package update on the replica. Save `execution-decisions.json`. Before activation and after policy, image, mount or kernel changes.

**Failure response** — Keep an independent recovery console. Restore the previous approved policy together with the matching software. Keep uncovered paths open as findings.

### EXE-13 · Schedule rule review and independent revalidation

FR-001-08 · Security owner · Depends on `EXE-10`.

**Statement references** — `E8-ML2-EXE-07`

- [ ] T031 [US3] EXE-13 · `ops/review-execution`, `records/execution-review.schema.json` — Track the policy digest, accountable reviewer and last validation date. Issue a reminder 30 days before the annual limit. Re-run the supported execution fixture suite after each policy change and at least annually.
- [ ] T032 [US3] EXE-13 · Site platform administrator — Remove obsolete permissions and document identities, scope and expiry of retained exceptions. Include each applicable host and workstation class.
- [ ] T033 [US3] TEST-EXE-13 · Use Scheduled CI replay and signed review record. Advance a review fixture to the due date and withhold approval. Flag overdue status. A new policy digest invalidates review evidence from the old release. Save `execution-review.json`. On change and at least annually.

**Failure response** — Keep an independent recovery console. Restore the previous approved policy together with the matching software. Keep uncovered paths open as findings.

## 4. Integration, portal and operations

003 coordinates the following work. Supply the records for 001 to the same build. The portal cases are defined in [003](../003-administration/spec.md).

| Order | 003 responsibility | Acceptance |
| --- | --- | --- |
| TASK-PORT-01 | Validate the installation inventory and create one sanitised entry per managed component. Reject duplicate IDs, missing versions, unsafe links and secret-bearing input. | PORT-01, PORT-06 |
| TASK-PORT-02 | Build the responsive MudBlazor menu and Hugo guides. Bundle local assets and apply the same approved colours. | PORT-02, PORT-07 |
| TASK-PORT-03 | Package the unprivileged management NGINX service, private routes and Compose fragment. | PORT-03, PORT-04, PORT-05 |
| TASK-PORT-04 | Regenerate on installation, upgrade, removal, reconfiguration, documentation change and rollback. Check local links, destinations and revisions before switching the portal and routes together. | PORT-01, PORT-06 |
| TASK-PORT-05 | Ship pre-installation instructions and a separate recovery bundle covering portal, certificate, identity and configuration failures. | PORT-02, PORT-05, PORT-07 |
| TASK-PORT-06 | Automate browser, protocol, isolation and release checks. Include generated content, dependencies, routes and the final image in security verification. | PORT-01 through PORT-07 |


- [ ] T034 Complete the 001 contribution to TASK-PORT-01 through TASK-PORT-06. Supply version, purpose, dependencies, native or headless administration, local developer, operations and how-to guides plus the upstream destination in `docs/appliance/`. Check PORT-01 through PORT-07 with 003.
- [ ] T035 Replace stand-ins with versioned producer output. Apply the approved path matrix and compare actual installed identity, restart and execution results. Obtain the customer host and physical device evidence. Capture effective settings and expiry separately for managed and customer-hosted deployments.
- [ ] T036 Review all applicable [matrix rows](../control-matrix.json) with the designated owners. Implement and verify the product duties. Register operator evidence, unsupported paths, treatment, recheck and any time-limited exceptions separately.

## 5. Final candidate and handoff

005 coordinates one decision for the candidate. Each implementing agent must complete the following work on its contribution after the final change, repair findings and provide evidence to 005.

- [ ] T037 SEC-01 · Freeze the candidate from a clean build. Produce `release-manifest.json` and a per-platform SBOM covering images, rules, extensions, portal, generated guides, installer, updater and recovery assets.
- [ ] T038 SEC-02 · Check source, configuration generation, secrets and direct and transitive dependencies. Include packaged browser code and the authorisation, error and redaction paths.
- [ ] T039 SEC-03 · Scan the exact shipped images and rendered deployment. Check host coverage, actual privileges, mounts, listeners, origin restrictions, logging and enforcement on an isolated installation.
- [ ] T040 SEC-04 · Track every confirmed finding to the affected component and owner. Repair the source, dependency, image, rule or configuration. Remove or replace affected functionality where appropriate. Preserve evidence of the original problem.
- [ ] T041 SEC-05 · Add a regression assertion, rebuild from versioned inputs, regenerate the inventory and rescan. Repeat functional, security, update, isolation and recovery checks. Match each correction to evidence on the new candidate.
- [ ] T042 SEC-06 · Require matching local and CI decisions. Prove that stale data, failed or missing checks, changed digests and unresolved findings stop automatic promotion. Promote only the verified candidate and compare deployed digests with approved ones.
- [ ] T043 Complete [the review](checklist.md). Maintain `specs/001-appliance/handoff-001.md` throughout and finalise it after implementation with actual revisions, commands, observations, residual gaps, site actions and rollback steps. Leave unexecuted checks open.
