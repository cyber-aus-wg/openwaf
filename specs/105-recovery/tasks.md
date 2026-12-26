# 105 · Backup and restore engine · Tasks

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect tools/recovery/, tools/maintenance/, tests/maintenance/us2/, existing restic job and recovery set schema. Match prior results to actual files. In `specs/105-recovery/handoff-105.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Capture a consistent state

- [ ] T003 [US1] **Test first** · OW-105-01 · FR-005-03, FR-005-04. In tests/maintenance/us2/ and the proposed tests/CyberAus.OpenWAF.IntegrationTests, prove the positive control and this adverse outcome. A concurrent labelled change, interrupted export or omitted member cannot create a falsely complete set. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] Test the applicable handler contract before wiring IO. Invalid or unauthorised input makes zero protected calls. Verify the claims source, timed spans, outcome counters, structured logs, redaction, cancellation, cache loss and a fresh process with durable state. Test real provider capabilities after isolated contract tests.
- [ ] T005 [US1] **Deliver** · Reuse restic and the established recovery format. Port the coordinator into Services with a scoped file and process provider. Freeze the manifest, take a consistent identity database snapshot and reconcile policy, configuration and references. Test contract behaviours first and then real disposable restic storage under independent credentials.
- [ ] T006 [US1] **Verify** · Restore the marked record to the expected side of the cut. Confirm exact members, captured revision and a diagnostic naming any missing member. Keep earlier sets readable. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 005-T009–T010.

## US2 · Recover without granting stale access

- [ ] T007 [US2] **Test first** · OW-105-02 · FR-005-05. In tests/maintenance/us2/ and the proposed tests/CyberAus.OpenWAF.IntegrationTests, prove the positive control and this adverse outcome. Refuse an incompatible version, damaged set, unavailable trust or older authorisation overriding a live revocation. Capture the intended failing observation before changing the affected path.
- [ ] T008 [US2] **Deliver** · Implement the compiled restore command, staging, integrity checks, revocation merge and reversible handoff to the activation port. Document independent custody, key recovery, restore sequence, timestamps and rollback. Use isolated storage here, leaving installed clean-host proof to 109.
- [ ] T009 [US2] **Verify** · Interrupt each boundary, reopen the same set and verify no partial publication. Capture measured times without asserting a site recovery objective that has not been supplied. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 005-T011.

## Close the feature

- [ ] T010 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T011 Complete `specs/105-recovery/checklist.md` against evidence. Record compiled export and restore operations, isolated repository receipts and recovery instructions in `handoff-105.md`. Update `status.md` with the revision, result, exact next task and any blocker.
