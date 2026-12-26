# 101 · Shared operations and durable drafts · Tasks

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect src/CyberAus.OpenWAF/Setup/, src/CyberAus.OpenWAF.Services/, SetupActivation.cs, FileActivationHost.cs. Match prior results to actual files. In `specs/101-services/handoff-101.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Save and resume a scoped draft

- [ ] T003 [US1] **Test first** · OW-101-01 · FR-006-02. In tests/administration/CyberAus.OpenWAF.Tests/Setup, prove the positive control and this adverse outcome. A different owner, stale version, unsupported setting or interrupted replace leaves the active site and previous draft intact. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] Test the applicable handler contract before wiring IO. Invalid or unauthorised input makes zero protected calls. Verify the claims source, timed spans, outcome counters, structured logs, redaction, cancellation, cache loss and a fresh process with durable state. Test real provider capabilities after isolated contract tests.
- [ ] T005 [US1] **Deliver** · Keep draft projections portable. Move service decisions from Setup to Services and file IO to the infrastructure boundary without changing stored field names. Exercise create, find, list as supported, conditional save, discard, explicit rebase and reopen against the same repository contract and real protected temporary storage. Reject rate, burst and exception settings with NOT_OFFERED on save and projection. Mask references in change summaries. Rebase increments the version and invalidates earlier validation.
- [ ] T006 [US1] Run the same supported repository tests on a real temporary store. Compare reopen, conditional write, interrupted replace, deletion and previous-version reads. Verify migrations against a copy, including rollback, if the persisted format changes.
- [ ] T007 [US1] **Verify** · Start a new process after each write and check owner, revision, saved fields and file permissions. Competing writes have one winner. Save alone never rebases. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 006-T005–T007.

## US2 · Dispatch exactly once

- [ ] T008 [US2] **Test first** · OW-101-02 · FR-006-10, FR-009-09. In tests/administration/CyberAus.OpenWAF.Tests/Setup, prove the positive control and this adverse outcome. Reject expired authority, mismatched revision or digest, absent recovery or unavailable audit before publication. A repeated key with changed content conflicts. Capture the intended failing observation before changing the affected path.
- [ ] T009 [US2] **Deliver** · Test the existing activation state machine with a controlled clock and recording ports. Check grants, lock, re-read, compare, deduplicate, validate, journal, submit, observe, audit and unlock in order. Reuse one service for API and CLI. Separate business decisions from physical restoration. Preserve Pending or Indeterminate until host facts are coherent. Inject cancellation after each durable write.
- [ ] T010 [US2] **Verify** · Reopen the journal, replay identical and conflicting requests and verify exactly one submission, no protected calls on refusal, terminal-state stability and a correlated redacted audit record. Use contract doubles here and the real channel at 106–109. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 006-T041–T042, 009-T024–T026.

## Close the feature

- [ ] T011 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T012 Complete `specs/101-services/checklist.md` against evidence. Record draft provider contract, operation call traces and restart evidence in `handoff-101.md`. Update `status.md` with the revision, result, exact next task and any blocker.
