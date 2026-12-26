# 115 · Installation variants and migration

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [114 · Operator portal, guides and dashboards](../114-portal/spec.md)

## Problem and scope

An operator needs one reproducible bundle for the selected host responsibility and service set without inheriting a different variant’s authority. Only a verified equivalent can replace a required capability. Rendering a variant never changes the inspection contract. No additional public listener is implicit.

**Information exchanged** · Variant, host responsibility, service inventory, migration record, signing reference, persistent state and external evidence.

**Limit** · Use the approved topology. Any later optionality decision requires its own scope and evidence.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Select an explicit service set · P1

**OW-115-01** · An installer can choose Core, Standard, Monitored or Full on either managed Debian or customer-host.

**Adverse case** · An orphan service, stale route, unexpected privilege, missing external equivalent or anonymous dashboard blocks that combination.

**Independent acceptance** · Generate and run each of the eight combinations on linux/amd64. Compare actual service, job, identity, mount, network and volume inventories with independent expectations. Check identical gateway and enforcement semantics.

**Inherited obligations** · FR-007-04, FR-007-05, FR-007-06, FR-007-07, FR-007-08, FR-008-14, FR-009-15.

### US2 · Preserve state and distribute verified bundles · P2

**OW-115-02** · An operator can install offline, upgrade, rotate a certificate and recover using the same aligned state.

**Adverse case** · A changed platform identity, incomplete trust material, interrupted migration or stale permission cannot activate silently.

**Independent acceptance** · Exercise clean install, upgrade, restart and restore. Compare identities before and after rotation, verify rollback eligibility and check transient jobs exit with no residual privileges.

**Inherited obligations** · FR-007-09, FR-007-10, FR-007-11, FR-007-12, FR-009-16.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-007-04 | Deliver Core, Standard, Monitored and Full as explicit service sets in one project. Standard is the normal download. Separate stack choice from host responsibility. | DCK-04 |
| FR-007-05 | Standard must supply the wizard, private management, identity, catalogue and guides. Create a unique persistent management certificate at first start if absent. | DCK-05 |
| FR-007-06 | Monitored adds customer delivery, metrics and alerts. Require separate authenticated access for optional dashboards or keep them unreachable. | DCK-06 |
| FR-007-07 | Full adds approved management, monitoring, maintenance and recovery coordination. Off-appliance authority stays external. | DCK-07 |
| FR-007-08 | Use identical gateway image, rules, trust and site semantics in every variant. Reject unsupported site behaviours before publishing. | DCK-08 |
| FR-008-14 | Run 008 in Core, Standard, Monitored and Full on both host profiles. Keep Core to one steady gateway and use transient maintenance work. Keep the gateway image unchanged for compatible content updates. | RULE-14 |
| FR-009-15 | Render Core, Standard, Monitored and Full against managed-debian and customer-host with separate service and image counts, digest locks and capabilities. | CON-15 |
| FR-007-09 | Persist aligned configuration, protected certificate material, recovery references and identity data. Reconcile operator changes before migration. | DCK-09 |
| FR-007-10 | Coordinate renewal, policy refresh, package updates and recovery with 005. Keep customer host actions external. | DCK-10 |
| FR-007-11 | Package immutable per-platform artefacts, configuration examples, signatures, offline instructions, notices and a supported combination manifest. | DCK-11 |
| FR-007-12 | Keep host and endpoint assurance, release readiness and application protection distinct. Demonstrate restoration and independent operation for each offered combination. | DCK-12 |
| FR-009-16 | Migrate with protected state, local exclusions, trust, revocations and audit continuity intact. Recover only an eligible combination and remeasure effective protection. | CON-16 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| DCK-04 | Render and run all four selections under each supported host profile. Try conflicting selections and missing image pins. | Each valid selection starts exactly the approved services. Wrong combinations are rejected before mutation. |
| DCK-05 | Restart two clean deployments, rotate one certificate, visit the public listener and simulate failed enrolment. | Different installations have distinct keys. Restart preserves identity. Only private trusted setup is reachable before commissioning. |
| DCK-06 | Start without external identity, then with approved integration. Stop collector, metrics, notifications and identity separately. | No unauthenticated dashboard or metrics port. Enforcement and local audit continue. Report loss and reconcile receipts. |
| DCK-07 | Inspect every container, capability, mount, egress, native URL and socket. Stop the GUI and the maintenance service. | No root mount, engine socket, host control or backup deletion authority. Required enforcement continues independently. |
| DCK-08 | Replay a versioned business corpus and expected harmless denial in all variants and compare decisions and independent receipts. | Same intended decisions and no duplicated writes. A healthy response alone is insufficient. Record effective digests. |
| RULE-14 | Inspect effective listeners, mounts, image identities and privileges. Stop the updater and management components independently. | Identical policy decisions across eight combinations, no added public listener or Docker socket. No interruption to eligible protection on update-source outage. |
| CON-15 | Compare exact runtime inventory against independent manifests for clean installs and upgrades. Inject an orphan container, stale route and unexpected published port. | Reject all extra authority. Each supported combination runs with only its approved services. Transient jobs exit and leave no extra access. |
| DCK-09 | Exercise every directed variant switch including removal of management, return to Standard and interrupted migration. | Preserve current revocations, remove disabled routes and orphan services, retain eligible state and reject incompatible restoration. |
| DCK-10 | Inject expired trust, bad signatures, changed digests, unavailable feeds, unsupported builds and interrupted activation. | Retain or recover only an eligible release, else isolate. No silent public self-signed fallback or unapproved restart. |
| DCK-11 | Install from a clean signed local bundle, then alter one file, platform identity, scanner result and coverage record independently. | Verify all identities and block each defective release. No source checkout, build tools, production keys or live registry publication required in tests. |
| DCK-12 | Withhold a customer report, replace a host with a different asset ID and restore a revoked user on a clean host. | Preserve defensible product results. Refuse installation assurance for missing evidence. Revoked privileges never reappear. |
| CON-16 | Interrupt each transition, revoke a prior grant, expire a recovery candidate and rebuild on a clean host. | Resume or restore safely. No restored privilege or policy downgrade. Isolate affected routes if no eligible recovery exists. |

## Success criteria

**SC-115-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-115-02** · Hand over the following reproducible output to the next consumer. Eight independently checked variant/profile inventories and per-platform migration records.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
