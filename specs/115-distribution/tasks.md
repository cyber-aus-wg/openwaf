# 115 · Installation variants and migration · Tasks

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [114 · Operator portal, guides and dashboards](../114-portal/spec.md)

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect deploy/docker/, deploy/appliance/, tests/007-docker/, specs/007-docker/variants.md, existing installer and release manifest. Match prior results to actual files. In `specs/115-distribution/handoff-115.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Select an explicit service set

- [ ] T003 [US1] **Test first** · OW-115-01 · FR-007-04, FR-007-05, FR-007-06, FR-007-07, FR-007-08, FR-008-14, FR-009-15. In tests/007-docker/, tests/consolidation/variants/ and tests/consolidation/recovery/, prove the positive control and this adverse outcome. An orphan service, stale route, unexpected privilege, missing external equivalent or anonymous dashboard blocks that combination. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] **Deliver** · Extend the compiled renderer against the single approved composition. Core runs one gateway. Standard adds private management, identity, setup and guides. Monitored provides delivery and monitoring. Full combines them with approved coordination. Preserve private NGINX and mandatory Grafana coverage under the recorded decision. Reconcile conflicting assertions against that decision with a negative control.
- [ ] T005 [US1] **Verify** · Generate and run each of the eight combinations on linux/amd64. Compare actual service, job, identity, mount, network and volume inventories with independent expectations. Check identical gateway and enforcement semantics. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 007-T010–T019, 008-T038–T039, 009-T044–T046.

## US2 · Preserve state and distribute verified bundles

- [ ] T006 [US2] **Test first** · OW-115-02 · FR-007-09, FR-007-10, FR-007-11, FR-007-12, FR-009-16. In tests/007-docker/, tests/consolidation/variants/ and tests/consolidation/recovery/, prove the positive control and this adverse outcome. A changed platform identity, incomplete trust material, interrupted migration or stale permission cannot activate silently. Capture the intended failing observation before changing the affected path.
- [ ] T007 [US2] **Deliver** · Use 108 installer and 112 selection. Produce signed offline manifests and guides. Preserve unique persistent management keys, active policy, revocation state, local exclusions, protected history and pending operations. Validate the release before switching. Keep customer-managed changes with the site administrator.
- [ ] T008 [US2] **Verify** · Exercise clean install, upgrade, restart and restore. Compare identities before and after rotation, verify rollback eligibility and check transient jobs exit with no residual privileges. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 007-T021–T024, 007-T026–T029, 009-T047–T048.

## Close the feature

- [ ] T009 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T010 Complete `specs/115-distribution/checklist.md` against evidence. Record eight independently checked variant/profile inventories and per-platform migration records in `handoff-115.md`. Update `status.md` with the revision, result, exact next task and any blocker.
