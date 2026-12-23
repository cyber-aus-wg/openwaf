# 007 · Docker distribution and installation variants

**Status** Accepted, not implemented · CyberAus · MIT for original work

An operator can install the smallest supported Docker stack or add private management and monitoring without rebuilding. Distribution reuses the existing appliance. Kubernetes, cloud dependencies, Docker socket access and a second policy engine are excluded.

[Registration and Essential Eight](../006-007-integration.md) · [Variants and operator flows](variants.md) · [Plan](plan.md) · [Backlog](tasks.md) · [Review](checklist.md)

## User stories

Priority follows delivery order. Each story has an independent test. All are required for the complete feature.

### US1 · P1 · Install a single gateway

An operator with existing infrastructure wants one long-running container and a minimal documented configuration.

**Independent test** — Start an isolated Core site without optional services and prove ordinary and denied transactions independently.

**Given** an isolated installation with the story prerequisites, **when** the tester performs this exercise — Use a clean Docker host, an existing origin, one site declaration and mounted secret references. Repeat after removing an input. **Then** Start only the gateway with expected image and policy. Missing trust, policy or hostname prevents exposure.

### US2 · P2 · Choose the right stack

An operator needs an explicit service inventory, safe defaults and equivalent enforcement in every variant.

**Independent test** — Render the four manifests from the same release and compare actual services, ports and requests with independent expectations.

**Given** an isolated installation with the story prerequisites, **when** the tester performs this exercise — Render and run all four selections under each supported host profile. Try conflicting selections and missing image pins. **Then** Each valid selection starts exactly the approved services. Wrong combinations are rejected before mutation.

### US3 · P3 · Maintain a persistent installation

An administrator needs to renew, migrate, revert or restore without losing trust, configuration or revocations.

**Independent test** — Change variants, interrupt an update and restore on a clean replica. Check actual revisions after each operation.

**Given** an isolated installation with the story prerequisites, **when** the tester performs this exercise — Exercise every directed variant switch including removal of management, return to Standard and interrupted migration. **Then** Preserve current revocations, remove disabled routes and orphan services, retain eligible state and reject incompatible restoration.

### US4 · P4 · Distribute a verified release

An independent operator needs to deploy without cloning the source repository or installing build tools.

**Independent test** — Install a local candidate bundle on a clean host using only its published instructions, then deny a tampered image.

**Given** an isolated installation with the story prerequisites, **when** the tester performs this exercise — Install from a clean signed local bundle, then alter one file, platform identity, scanner result and coverage record independently. **Then** Verify all identities and block each defective release. No source checkout, build tools, production keys or live registry publication required in tests.

## Functional requirements

| ID | Story | Required behaviour | Case | Supporting work |
| --- | --- | --- | --- | --- |
| FR-007-01 | US1 | Ship a Core bundle with exactly one steady-state public gateway. Supply a validated first-run configuration process without host build dependencies. | DCK-01 | [Inherited](../006-007-controls.md) |
| FR-007-02 | US1 | Generate canonical site declarations using the same contract as 006. Support simple environment input or a YAML site list. Reject conflicting writers. | DCK-02 | [Inherited](../006-007-controls.md) |
| FR-007-03 | US1 | Prove direct origin isolation, expected TLS identities, no uninspected forwarding and a bounded protected log path on every restart. | DCK-03 | [Inherited](../006-007-controls.md) |
| FR-007-04 | US2 | Deliver Core, Standard, Monitored and Full as explicit service sets in one project. Standard is the normal download. Separate stack choice from host responsibility. | DCK-04 | [Inherited](../006-007-controls.md) |
| FR-007-05 | US2 | Standard must supply the wizard, private management, identity, catalogue and guides. Create a unique persistent management certificate at first start if absent. | DCK-05 | [Inherited](../006-007-controls.md) |
| FR-007-06 | US2 | Monitored adds customer delivery, metrics and alerts. Require separate authenticated access for optional dashboards or keep them unreachable. | DCK-06 | [Inherited](../006-007-controls.md) |
| FR-007-07 | US2 | Full adds approved management, monitoring, maintenance and recovery coordination. Off-appliance authority stays external. | DCK-07 | [Inherited](../006-007-controls.md) |
| FR-007-08 | US2 | Use identical gateway image, rules, trust and site semantics in every variant. Reject unsupported site behaviours before publishing. | DCK-08 | [Inherited](../006-007-controls.md) |
| FR-007-09 | US3 | Persist aligned configuration, protected certificate material, recovery references and identity data. Reconcile operator changes before migration. | DCK-09 | [Inherited](../006-007-controls.md) |
| FR-007-10 | US3 | Coordinate renewal, policy refresh, package updates and recovery with 005. Keep customer host actions external. | DCK-10 | [Inherited](../006-007-controls.md) |
| FR-007-11 | US4 | Package immutable per-platform artefacts, configuration examples, signatures, offline instructions, notices and a supported combination manifest. | DCK-11 | [Inherited](../006-007-controls.md) |
| FR-007-12 | US4 | Keep host and endpoint assurance, release readiness and application protection distinct. Demonstrate restoration and independent operation for each offered combination. | DCK-12 | [Inherited](../006-007-controls.md) |


## Edge cases and acceptance

Each feature check is a mandatory supplemental test. Preserve the existing baseline.

| Case | Gate | Exercise | Expected observation | Requirement |
| --- | --- | --- | --- | --- |
| DCK-01 | Feature check | Use a clean Docker host, an existing origin, one site declaration and mounted secret references. Repeat after removing an input. | Start only the gateway with expected image and policy. Missing trust, policy or hostname prevents exposure. | FR-007-01 |
| DCK-02 | Feature check | Compare equivalent input from each source, then duplicate a hostname, mix sources and supply an unsupported option. | Equivalent effective settings and clear field errors. No silent merge, fallback or overwrite of existing operator changes. | FR-007-02 |
| DCK-03 | Feature check | Use two independent peers and a healthy origin. Test allowed and denied paths, both address families and the restart window. | No forbidden origin access or transient bypass. Log gaps are reported. Missing site evidence blocks site acceptance. | FR-007-03 |
| DCK-04 | Feature check | Render and run all four selections under each supported host profile. Try conflicting selections and missing image pins. | Each valid selection starts exactly the approved services. Wrong combinations are rejected before mutation. | FR-007-04 |
| DCK-05 | Feature check | Restart two clean deployments, rotate one certificate, visit the public listener and simulate failed enrolment. | Different installations have distinct keys. Restart preserves identity. Only private trusted setup is reachable before commissioning. | FR-007-05 |
| DCK-06 | Feature check | Start without external identity, then with approved integration. Stop collector, metrics, notifications and identity separately. | No unauthenticated dashboard or metrics port. Enforcement and local audit continue. Report loss and reconcile receipts. | FR-007-06 |
| DCK-07 | Feature check | Inspect every container, capability, mount, egress, native URL and socket. Stop the GUI and the maintenance service. | No root mount, engine socket, host control or backup deletion authority. Required enforcement continues independently. | FR-007-07 |
| DCK-08 | Feature check | Replay a versioned business corpus and expected harmless denial in all variants and compare decisions and independent receipts. | Same intended decisions and no duplicated writes. A healthy response alone is insufficient. Record effective digests. | FR-007-08 |
| DCK-09 | Feature check | Exercise every directed variant switch including removal of management, return to Standard and interrupted migration. | Preserve current revocations, remove disabled routes and orphan services, retain eligible state and reject incompatible restoration. | FR-007-09 |
| DCK-10 | Feature check | Inject expired trust, bad signatures, changed digests, unavailable feeds, unsupported builds and interrupted activation. | Retain or recover only an eligible release, else isolate. No silent public self-signed fallback or unapproved restart. | FR-007-10 |
| DCK-11 | Feature check | Install from a clean signed local bundle, then alter one file, platform identity, scanner result and coverage record independently. | Verify all identities and block each defective release. No source checkout, build tools, production keys or live registry publication required in tests. | FR-007-11 |
| DCK-12 | Feature check | Withhold a customer report, replace a host with a different asset ID and restore a revoked user on a clean host. | Preserve defensible product results. Refuse installation assurance for missing evidence. Revoked privileges never reappear. | FR-007-12 |


## Success criteria

- SC-007-01 — All eight variant and host combinations have a clean-install result and an independent restore result. No unexpected published sockets.
- SC-007-02 — All 12 directed variant changes per host profile either complete with preserved state or refuse safely before mutation with a tested alternative.
- SC-007-03 — Every released artefact matches its approved digest. An invalid manifest or incomplete mandatory evidence stops promotion.

## Entities and assumptions

A bundle identifies a variant, platform and release. A deployment adds host responsibility, network bindings, site declarations and volume references. A restore set binds persistent state to its compatible release. See the service matrix for ownership. Site-specific inputs must come from the operator. No sample value is a production default.
