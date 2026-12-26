# 113 · Rule lifecycle and transport parity · Tasks

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [111 · Access, audit and recovery assurance](../111-assurance/spec.md), [112 · Maintenance and release eligibility](../112-maintenance/spec.md)

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect tools/maintenance/rule_updates/, deploy/gateway/upstream/, src/CyberAus.OpenWAF.Services/, src/CyberAus.OpenWAF.Cli/, src/CyberAus.OpenWAF.Api/. Match prior results to actual files. In `specs/113-rules/handoff-113.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Select and stage authenticated content

- [ ] T003 [US1] **Test first** · OW-113-01 · FR-008-02, FR-008-04, FR-008-05, FR-008-06, FR-008-07, FR-008-08. In tests/maintenance/rule_updates/, tests/administration/CyberAus.OpenWAF.Tests/ and tests/consolidation/schedule/, prove the positive control and this adverse outcome. A missing signer decision, unsupported channel, conflicting local file, stale approval or unverified byte sequence cannot reach activation. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] Test the applicable handler contract before wiring IO. Invalid or unauthorised input makes zero protected calls. Verify the claims source, timed spans, outcome counters, structured logs, redaction, cancellation, cache loss and a fresh process with durable state. Test real provider capabilities after isolated contract tests.
- [ ] T005 [US1] **Deliver** · Port discovery and controlled staging to C# with HttpClientFactory, bounded work and cancellation. Use the official release catalogue and established signature verifier with the approved full fingerprint. Current remains manual. Preserve the six-hour refresh and 15-minute policy check. Bound the official archive to four times the current archive and the request to 120 seconds. Back off up to six hours. Observe the approved LTS end date of 2027-07-01. Apply approved limits, local exclusions, version compatibility and a second signed release decision. Run pinned regression fixtures before eligibility.
- [ ] T006 [US1] **Verify** · Compare online and offline candidate identities, immutable inputs and pending approval outcomes. Confirm failure leaves served files, local rules and active policy unchanged. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 008-T002, 008-T004, 008-T007–T008, 008-T012–T021.

## US2 · Activate, observe and recover

- [ ] T007 [US2] **Test first** · OW-113-02 · FR-008-09, FR-008-10, FR-008-11, FR-008-15, FR-008-16. In tests/maintenance/rule_updates/, tests/administration/CyberAus.OpenWAF.Tests/ and tests/consolidation/schedule/, prove the positive control and this adverse outcome. A collision with scheduled work, failed post-switch observation or interrupted service cannot silently report success. Capture the intended failing observation before changing the affected path.
- [ ] T008 [US2] **Deliver** · Call the 112 coordinator under the shared lock. Recheck freshness and grants, observe the active digest, verify the same gateway image, restore an eligible combination or isolate. Retain three prior verified revisions by default and protect referenced recovery assets. Report failures through the existing delivery path. Keep underlying patch obligations open.
- [ ] T009 [US2] **Verify** · Restart at each boundary and reconcile once. Verify loaded rule identity, preservation of image digest, prior eligibility, receipt counts and the audit timeline. Exercise rejection and safe cleanup. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 008-T023–T028, 008-T040–T041, 008-T043–T044.

## US3 · Share CLI and API operations

- [ ] T010 [US3] **Test first** · OW-113-03 · FR-008-12, FR-009-10. In tests/maintenance/rule_updates/, tests/administration/CyberAus.OpenWAF.Tests/ and tests/consolidation/schedule/, prove the positive control and this adverse outcome. Expired grants, unsupported variant or changed idempotency content must be refused before privileged work. Host-only commands remain host-only. Capture the intended failing observation before changing the affected path.
- [ ] T011 [US3] **Deliver** · Test the compiled CLI first. Bind configure, validate, rule checks and updates, certificate renewal, backup, restore, diagnostics and status to the supported operation set. Test the permitted HTTP subset via the private host. Map both transports to typed outcomes, cancellation and current principal scope. Preserve 107 draft semantics.
- [ ] T012 [US3] **Verify** · Compare real process and HTTP results, exact destination invocations, identity, error category, audit correlation, revision and retry outcome. Host-only backup and restore remain outside the HTTP surface. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 008-T030–T033, 009-T027–T030.

## Close the feature

- [ ] T013 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T014 Complete `specs/113-rules/checklist.md` against evidence. Record compiled rule workflow, CLI and private HTTP parity report, digest and recovery observations in `handoff-113.md`. Update `status.md` with the revision, result, exact next task and any blocker.
