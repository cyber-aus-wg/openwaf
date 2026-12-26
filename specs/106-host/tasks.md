# 106 · Host isolation and activation · Tasks

**MVP · 25 December 2026 · Planned**

**Requires** · [101 · Shared operations and durable drafts](../101-services/spec.md), [102 · Gateway and site validation](../102-gateway/spec.md)

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect deploy/appliance/activation/, request_service.py, appliance_activator.py, deploy/debian/systemd/, proposed src/CyberAus.OpenWAF.Host/. Match prior results to actual files. In `specs/106-host/handoff-106.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Admit only a verified route

- [ ] T003 [US1] **Test first** · OW-106-01 · FR-001-04, FR-001-05, FR-001-06. In tests/appliance/us1/, tests/appliance/us2/ and tests/CyberAus.OpenWAF.IntegrationTests, prove the positive control and this adverse outcome. A missing identity, unexpected listener, wrong family or gateway readiness failure leaves the route closed. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] Test the applicable handler contract before wiring IO. Invalid or unauthorised input makes zero protected calls. Verify the claims source, timed spans, outcome counters, structured logs, redaction, cancellation, cache loss and a fresh process with durable state. Test real provider capabilities after isolated contract tests.
- [ ] T005 [US1] **Deliver** · Use a .NET Worker Service under systemd and host-only Infrastructure adapters. Port the current host admission decisions and retain Debian network configuration. Evaluate host input and forwarded paths separately with the agreed network matrix, enforce named interfaces and surface drift. Let 108 integrate the service fragment.
- [ ] T006 [US1] **Verify** · Use independent peers on an isolated Debian host. Verify positive and negative controls on both families or prove disablement. Observe no premature admission across restart. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 001-T005–T006, 001-T009–T011.

## US2 · Publish one coherent activation outcome

- [ ] T007 [US2] **Test first** · OW-106-02 · FR-001-09. In tests/appliance/us1/, tests/appliance/us2/ and tests/CyberAus.OpenWAF.IntegrationTests, prove the positive control and this adverse outcome. Replay, interruption, conflicting payload and stale observations must not cause duplicate switching or false isolation. Capture the intended failing observation before changing the affected path.
- [ ] T008 [US2] **Deliver** · Port the host mailbox, exclusive lock, validation and reconciliation through the existing request, result and status formats. Bind observations to the operation and expected revision. Persist intent first. Write the candidate before atomically renaming the request. Restrict request creation to API identity 8060, with results read-only to the API. Refresh status on boot and after admission changes. Treat a missing or malformed signed limit as unavailable and verify the signed bounds again at the host. Validate the real candidate with 102. Preserve the previous release and inventory, restore only a currently eligible revision and actually verify recovery or isolation.
- [ ] T009 [US2] **Verify** · Pause between result and status publication. Poll with the 101 service, restart either participant and confirm final convergence, zero duplicate effects and truthful RESTORED or isolated reporting. No fall-through from a missing observation. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 001-T045–T046.

## US3 · Register safe scheduled commands

- [ ] T010 [US3] **Test first** · OW-106-03 · FR-009-11, FR-008-03. In tests/appliance/us1/, tests/appliance/us2/ and tests/CyberAus.OpenWAF.IntegrationTests, prove the positive control and this adverse outcome. A manual operation overlapping a timer or a host restart must never produce two effective changes. Capture the intended failing observation before changing the affected path.
- [ ] T011 [US3] **Deliver** · Replace interpreter entry points with published CLI commands for the 15-minute policy check and six-hour catalogue refresh. Reuse the existing systemd units, approved source configuration and durable operation state. Supply real read-only availability and local refresh checks now. Keep selection and unattended changes disabled until the later eligibility gates. Provide installation metadata to 108.
- [ ] T012 [US3] **Verify** · Exercise the actual commands with a controlled feed, failure, restart and simulated clock. Missing input yields an unavailable result. Verify no duplicate scheduler, hidden privileged container or dependency on the future automatic updater. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 005-T007, 008-T009–T010, 009-T031–T032.

## Close the feature

- [ ] T015 Apply and verify host mandatory access control confinement (FR-001-05, guidance gap G1b). Prove effective per-service confinement on the Debian host before enforcement; an unconfined service fails.
- [ ] T013 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T014 Complete `specs/106-host/checklist.md` against evidence. Record compiled host worker, activation mailbox contract, coherent status and unit definitions in `handoff-106.md`. Update `status.md` with the revision, result, exact next task and any blocker.
