# 107 · Setup API and operator sequence · Tasks

**MVP · 25 December 2026 · Planned**

**Requires** · [103 · Private sign-in and grants](../103-identity/spec.md), [106 · Host isolation and activation](../106-host/spec.md)

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect src/CyberAus.OpenWAF.Api/SetupApi.cs, src/CyberAus.OpenWAF.Web/ViewModels/Setup/, Components/Setup/, specs/006-wizard/contract.md and wireframes.md. Match prior results to actual files. In `specs/107-setup/handoff-107.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Connect the private operations

- [ ] T003 [US1] **Test first** · OW-107-01 · FR-006-11. In tests/006-wizard/api/, tests/006-wizard/browser/, tests/006-wizard/live/, prove the positive control and this adverse outcome. An expired grant, cross-site edit, forged identity, cross-origin write or repeated operation with changed content cannot mutate state. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] Test the applicable handler contract before wiring IO. Invalid or unauthorised input makes zero protected calls. Verify the claims source, timed spans, outcome counters, structured logs, redaction, cancellation, cache loss and a fresh process with durable state. Test real provider capabilities after isolated contract tests.
- [ ] T005 [US1] **Deliver** · Reference Services from Api and retain the supported routes. Test and connect the missing POST draft connection, certificate and validate operations. Enforce the approved address and port at connection time, including a hostname after resolution. Refuse redirects outside the approved destination and bound all waits and certificate imports. Verify TLS and certificate references without returning key bytes. Enforce If-Match and CSRF, return 412 for version conflict and 409 for changed idempotency content. Return 202 with the operation location on submission. Preserve stable field issues, safe unavailable errors and audit correlation.
- [ ] T006 [US1] **Verify** · Run in-process HTTP assertions for call order and real private stack tests for current sessions, rejection and recovery. Confirm 400, 401, 403, 422 and 503 outcomes at their respective boundaries. Verify the actor is derived at the destination. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 006-T043–T044.

## US2 · Reuse the wizard cards

- [ ] T007 [US2] **Test first** · OW-107-02 · FR-006-03, FR-006-04, FR-006-05, FR-006-06, FR-006-07, FR-006-08, FR-006-09. In tests/006-wizard/api/, tests/006-wizard/browser/, tests/006-wizard/live/, prove the positive control and this adverse outcome. Unavailable signed limits, failed origin identity, changed certificate method or an expired validation must block advancement without clearing unrelated fields. Capture the intended failing observation before changing the affected path.
- [ ] T008 [US2] Test each affected ViewModel method in xUnit, then run isolated controls with a deterministic client at 390 and 1280 px. Only compose pages after those checks pass. Use Playwright for .NET and Chromium against the published client for the connected journey.
- [ ] T009 [US2] **Deliver** · Characterise every existing ViewModel method in xUnit before modifying its component. Retain the supported settings and separate private and public trust. Recheck signed defaults and bounds. Keep rate, burst and exception fields unavailable under site 1.0.0. Explain ORIGIN_NOT_APPROVED on Website, Review and Verification. Only the operator can update the network matrix outside the wizard. Test review masking, cancellation, retry and observed completion. Mount each Razor view independently with the existing deterministic client.
- [ ] T010 [US2] **Verify** · Run isolated Chromium at 390 and 1280 CSS pixels. Confirm actual field updates and disabled actions, no secrets in browser persistence and no activation on a validation-only action. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 006-T008–T040.

Before closing this group, record eight separate xUnit and isolated browser results. Reproduce each adverse condition before correcting its view. Verify keyboard order, accessible errors, no visible secrets and no side effects from navigation.

| Card | Required-states | Historical-tests |
| --- | --- | --- |
| Welcome | no draft, valid resume, expired enrolment and safe start over | 006-T008–T011 |
| Administrator | trust unconfirmed, expired proof, recovery and verified fresh sign-in | 006-T012–T015 |
| Website | hostname normalisation, IP with expected name, custom port and failed retest | 006-T016–T019 |
| Certificate | method changes, missing challenge route, mismatched certificate, expiry and retry | 006-T020–T023 |
| Protection | defaults, advanced bounds, unsupported profiles and expired exception | 006-T024–T027 |
| Review | masked diff, targeted edit, cancel, optimistic conflict and stale checks | 006-T028–T031 |
| Verification | pending, failed check, retry, double click, lost response and rollback | 006-T032–T035 |
| Completion | confirmed live revision, pending external proof, safe links and redacted export | 006-T036–T039 |

## US3 · Complete the private sequence

- [ ] T011 [US3] **Test first** · OW-107-03 · FR-006-12. In tests/006-wizard/api/, tests/006-wizard/browser/, tests/006-wizard/live/, prove the positive control and this adverse outcome. A lost response, stale tab, back navigation or repeated bootstrap cannot republish the same candidate. Capture the intended failing observation before changing the affected path.
- [ ] T012 [US3] Test each affected ViewModel method in xUnit, then run isolated controls with a deterministic client at 390 and 1280 px. Only compose pages after those checks pass. Use Playwright for .NET and Chromium against the published client for the connected journey.
- [ ] T013 [US3] **Deliver** · Test SetupViewModel guards before wiring the responsive sequence page. Reuse the tested cards and typed API client. Support deep links, back and forward, save and exit, edits and subsequent websites. Invalidate only dependent checks. Preserve pending state until operation and served revision agree.
- [ ] T014 [US3] **Verify** · Run the published WASM and API on a disposable stack through Website and the rest of the sequence. Confirm one submit, subsequent polling and the independent final observation. Leave full responsive and guide acceptance to 114. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 006-T046–T048.

## Close the feature

- [ ] T015 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T016 Complete `specs/107-setup/checklist.md` against evidence. Record private API contract, eight isolated card results and evidence from one connected sequence in `handoff-107.md`. Update `status.md` with the revision, result, exact next task and any blocker.
