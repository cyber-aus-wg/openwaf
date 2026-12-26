# 116 · Independent integration and control evidence · Tasks

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [115 · Installation variants and migration](../115-distribution/spec.md)

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect tests/verification/, tests/protection/, tests/006-wizard/live/, tests/consolidation/, specs/acceptance.md and specs/control-matrix.json. Match prior results to actual files. In `specs/116-integration/handoff-116.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Verify application equivalence with independent evidence

- [ ] T003 [US1] **Test first** · OW-116-01 · FR-002-09, FR-002-11, FR-002-12, FR-009-07. In tests/CyberAus.OpenWAF.IntegrationTests and existing independent rigs, prove the positive control and this adverse outcome. An all-success response sequence with missing counters or an unmeasured digest cannot pass. A dead origin is not an enforcement success. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] **Deliver** · Replace the old equivalence verdict with compiled tests over known good, bad and incomplete observations. Use one controlled IIS reference, the approved independent observer, legitimate corpus, pinned go-ftw suite and matched k6 workload. Observe actual loaded digests through eligible and rejected rule changes and restart. Keep the reference and test tools outside the appliance.
- [ ] T005 [US1] **Verify** · Record operation-specific outcomes, false positives, p50/p95/p99, throughput, errors, CPU, memory and six-hour soak. Compare against the frozen baseline in the adverse direction for each metric. No measure may be more than 10 per cent worse and memory growth must be under 5 per cent during the six-hour soak. Require a genuine 1, 0, 1 control proof. List unsupported cases. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 002-T009, 002-T014–T019, 002-T021, 002-T024, 009-T019–T021.

## US2 · Join all operating paths

- [ ] T006 [US2] **Test first** · OW-116-02. In tests/CyberAus.OpenWAF.IntegrationTests and existing independent rigs, prove the positive control and this adverse outcome. A skipped suite, stale revision, administrative outage, contradictory inventory or lost audit source prevents a complete operational verdict. Capture the intended failing observation before changing the affected path.
- [ ] T007 [US2] **Deliver** · For every 116 row in specs/case-map.csv, name the platform, profile, observer, fixture, exact build and controlling requirement. Run each assigned scenario with live producers and consumers on its intended boundary. Include the live wizard, restore, reconcile and variant suites. Prove CLI, private HTTP and UI parity, supported failure behaviour, reboot, independent custody and direct-origin isolation. Publish actual steps for the supported profiles. Capture operator results separately.
- [ ] T008 [US2] **Verify** · Reconcile every applicable case against the same candidate and recorded environment. Require real commissioned observations for site claims. Retain failed and inconclusive results with owners and next checks. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 001-T008, 001-T012, 001-T015, 001-T035, 003-T009, 003-T014, 003-T018, 003-T050, 004-T008, 004-T012, 004-T017, 004-T034, 005-T008, 005-T012, 005-T017, 005-T021, 005-T050, 006-T053–T054, 007-T009, 007-T020, 007-T025, 007-T030–T031, 008-T011, 008-T022, 008-T029, 008-T042, 008-T045–T046, 009-T014, 009-T033, 009-T043, 009-T051–T052, 009-T054.

## US3 · Reconcile controls without overclaiming

- [ ] T009 [US3] **Test first** · OW-116-03 · FR-009-17. In tests/CyberAus.OpenWAF.IntegrationTests and existing independent rigs, prove the positive control and this adverse outcome. A missing asset, expired record, stale feed or unrelated application patch cannot become a pass. Capture the intended failing observation before changing the affected path.
- [ ] T010 [US3] **Deliver** · Consume all 30 work orders and the inherited control crosswalks. Reconcile the 107 baseline statements for each profile and asset. Bind actual identity, collection time, operator, trigger and exception to the result. Prove equivalent local and CI decisions. Supply evidence to 117 without waiting for its release decision.
- [ ] T011 [US3] **Verify** · Mutate each evidence category independently. Preserve ownership, original deadlines and failures. Leave unsupported and unverified site claims visible. No deployment-wide maturity claim is inferred from the build. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 001-T036, 002-T025, 003-T051, 004-T035, 005-T052, 006-T055, 007-T032, 008-T047–T048, 009-T049–T050, 009-T053.

## Close the feature

- [ ] T012 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T013 Complete `specs/116-integration/checklist.md` against evidence. Record cross-profile comparison, performance results, evidence completeness matrix and open site obligations in `handoff-116.md`. Update `status.md` with the revision, result, exact next task and any blocker.
