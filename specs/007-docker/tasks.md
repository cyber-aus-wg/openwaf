# 007 · Docker distribution and installation variants · Tasks

[Registration and Essential Eight](../006-007-integration.md) · [Variants and operator flows](variants.md)

Run in order. [P] permits separate card work after common contracts pass, with a single owner for shared files. Record red and green results separately. Do not mark unrun checks complete.

## Preparation

- [ ] T001 Read [registration](../006-007-integration.md), verify approval, dependencies, feature pointer and clean baseline. Initialise the feature handoff and update status.md.
- [ ] T002 Freeze independent positive and negative examples, expected observations and sanitised evidence paths in tests/007-docker/. Confirm no public release includes test hosts or design references.

## US1 · Install a single gateway

- [X] T003 [US1] FR-007-01 · DCK-01 · RED — write isolated Docker integration tests. Use a clean Docker host, an existing origin, one site declaration and mounted secret references. Repeat after removing an input. Assert the following. Start only the gateway with expected image and policy. Missing trust, policy or hostname prevents exposure. Confirm the intended failure.
- [X] T004 [US1] FR-007-01 · DCK-01 · GREEN — Ship a Core bundle with exactly one steady-state public gateway. Supply a validated first-run configuration process without host build dependencies. Run the targeted tests, refactor and repeat all earlier checks.
- [X] T005 [US1] FR-007-02 · DCK-02 · RED — write renderer and Compose model tests. Compare equivalent input from each source, then duplicate a hostname, mix sources and supply an unsupported option. Assert the following. Equivalent effective settings and clear field errors. No silent merge, fallback or overwrite of existing operator changes. Confirm the intended failure.
- [X] T006 [US1] FR-007-02 · DCK-02 · GREEN — Generate canonical site declarations using the same contract as 006. Support simple environment input or a YAML site list. Reject conflicting writers. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T007 [US1] FR-007-03 · DCK-03 · RED — write isolated Docker integration tests. Use two independent peers and a healthy origin. Test allowed and denied paths, both address families and the restart window. Assert the following. No forbidden origin access or transient bypass. Log gaps are reported. Missing site evidence blocks site acceptance. Confirm the intended failure.
- [ ] T008 [US1] FR-007-03 · DCK-03 · GREEN — Prove direct origin isolation, expected TLS identities, no uninspected forwarding and a bounded protected log path on every restart. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T009 [US1] Run independently and record the results. Start an isolated Core site without optional services and prove ordinary and denied transactions independently.

## US2 · Choose the right stack

- [ ] T010 [US2] FR-007-04 · DCK-04 · RED — write renderer and Compose model tests. Render and run all four selections under each supported host profile. Try conflicting selections and missing image pins. Assert the following. Each valid selection starts exactly the approved services. Wrong combinations are rejected before mutation. Confirm the intended failure.
- [ ] T011 [US2] FR-007-04 · DCK-04 · GREEN — Deliver Core, Standard, Monitored and Full as explicit service sets in one project. Standard is the normal download. Separate stack choice from host responsibility. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T012 [US2] FR-007-05 · DCK-05 · RED — write isolated Docker integration tests. Restart two clean deployments, rotate one certificate, visit the public listener and simulate failed enrolment. Assert the following. Different installations have distinct keys. Restart preserves identity. Only private trusted setup is reachable before commissioning. Confirm the intended failure.
- [ ] T013 [US2] FR-007-05 · DCK-05 · GREEN — Standard must supply the wizard, private management, identity, catalogue and guides. Create a unique persistent management certificate at first start if absent. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T014 [US2] FR-007-06 · DCK-06 · RED — write isolated Docker integration tests. Start without external identity, then with approved integration. Stop collector, metrics, notifications and identity separately. Assert the following. No unauthenticated dashboard or metrics port. Enforcement and local audit continue. Report loss and reconcile receipts. Confirm the intended failure.
- [ ] T015 [US2] FR-007-06 · DCK-06 · GREEN — Monitored adds customer delivery, metrics and alerts. Require separate authenticated access for optional dashboards or keep them unreachable. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T016 [US2] FR-007-07 · DCK-07 · RED — write isolated Docker integration tests. Inspect every container, capability, mount, egress, native URL and socket. Stop the GUI and the maintenance service. Assert the following. No root mount, engine socket, host control or backup deletion authority. Required enforcement continues independently. Confirm the intended failure.
- [ ] T017 [US2] FR-007-07 · DCK-07 · GREEN — Full adds approved management, monitoring, maintenance and recovery coordination. Off-appliance authority stays external. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T018 [US2] FR-007-08 · DCK-08 · RED — write renderer and Compose model tests. Replay a versioned business corpus and expected harmless denial in all variants and compare decisions and independent receipts. Assert the following. Same intended decisions and no duplicated writes. A healthy response alone is insufficient. Record effective digests. Confirm the intended failure.
- [ ] T019 [US2] FR-007-08 · DCK-08 · GREEN — Use identical gateway image, rules, trust and site semantics in every variant. Reject unsupported site behaviours before publishing. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T020 [US2] Run independently and record the results. Render the four manifests from the same release and compare actual services, ports and requests with independent expectations.

## US3 · Maintain a persistent installation

- [ ] T021 [US3] FR-007-09 · DCK-09 · RED — write isolated Docker integration tests. Exercise every directed variant switch including removal of management, return to Standard and interrupted migration. Assert the following. Preserve current revocations, remove disabled routes and orphan services, retain eligible state and reject incompatible restoration. Confirm the intended failure.
- [ ] T022 [US3] FR-007-09 · DCK-09 · GREEN — Persist aligned configuration, protected certificate material, recovery references and identity data. Reconcile operator changes before migration. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T023 [US3] FR-007-10 · DCK-10 · RED — write isolated Docker integration tests. Inject expired trust, bad signatures, changed digests, unavailable feeds, unsupported builds and interrupted activation. Assert the following. Retain or recover only an eligible release, else isolate. No silent public self-signed fallback or unapproved restart. Confirm the intended failure.
- [ ] T024 [US3] FR-007-10 · DCK-10 · GREEN — Coordinate renewal, policy refresh, package updates and recovery with 005. Keep customer host actions external. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T025 [US3] Run independently and record the results. Change variants, interrupt an update and restore on a clean replica. Check actual revisions after each operation.

## US4 · Distribute a verified release

- [ ] T026 [US4] FR-007-11 · DCK-11 · RED — write isolated Docker integration tests. Install from a clean signed local bundle, then alter one file, platform identity, scanner result and coverage record independently. Assert the following. Verify all identities and block each defective release. No source checkout, build tools, production keys or live registry publication required in tests. Confirm the intended failure.
- [ ] T027 [US4] FR-007-11 · DCK-11 · GREEN — Package immutable per-platform artefacts, configuration examples, signatures, offline instructions, notices and a supported combination manifest. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T028 [US4] FR-007-12 · DCK-12 · RED — write isolated Docker integration tests. Withhold a customer report, replace a host with a different asset ID and restore a revoked user on a clean host. Assert the following. Preserve defensible product results. Refuse installation assurance for missing evidence. Revoked privileges never reappear. Confirm the intended failure.
- [ ] T029 [US4] FR-007-12 · DCK-12 · GREEN — Keep host and endpoint assurance, release readiness and application protection distinct. Demonstrate restoration and independent operation for each offered combination. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T030 [US4] Run independently and record the results. Install a local candidate bundle on a clean host using only its published instructions, then deny a tampered image.

## Integration, operational acceptance and release

- [ ] T031 Regress TASK-PORT-01 through TASK-PORT-06 and PORT-01 through PORT-07 from 003. Update offline getting started, configuration, implementation, developer, operations, help and recovery pages. Verify authorised links and no management exposure.
- [ ] T032 Execute the [control crosswalk](../006-007-controls.md) including inherited work. Mutate evidence, verify fail-closed decisions and record profile, asset, owner and outstanding site work.
- [ ] T033 SEC-01 · Freeze the candidate from a clean build. Produce `release-manifest.json` and a per-platform SBOM covering images, rules, extensions, portal, generated guides, installer, updater and recovery assets.
- [ ] T034 SEC-02 · Check source, configuration generation, secrets and direct and transitive dependencies. Include packaged browser code and the authorisation, error and redaction paths.
- [ ] T035 SEC-03 · Scan the exact shipped images and rendered deployment. Check host coverage, actual privileges, mounts, listeners, origin restrictions, logging and enforcement on an isolated installation.
- [ ] T036 SEC-04 · Track every confirmed finding to the affected component and owner. Repair the source, dependency, image, rule or configuration. Remove or replace affected functionality where appropriate. Preserve evidence of the original problem.
- [ ] T037 SEC-05 · Add a regression assertion, rebuild from versioned inputs, regenerate the inventory and rescan. Repeat functional, security, update, isolation and recovery checks. Match each correction to evidence on the new candidate.
- [ ] T038 SEC-06 · Require matching local and CI decisions. Prove that stale data, failed or missing checks, changed digests and unresolved findings stop automatic promotion. Promote only the verified candidate and compare deployed digests with approved ones.
- [ ] T039 Complete [review](checklist.md). Update status.md, handoff-007.md, change log and required implementation notes with actual commands, evidence, decisions, open work and next safe action.
