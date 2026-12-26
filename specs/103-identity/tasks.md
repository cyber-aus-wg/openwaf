# 103 · Private sign-in and grants · Tasks

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect deploy/identity/, deploy/management/, grants.py, tests/administration/. Match prior results to actual files. In `specs/103-identity/handoff-103.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Enrol and authenticate privately

- [ ] T003 [US1] **Test first** · OW-103-01 · FR-003-01, FR-003-02. In tests/administration/CyberAus.OpenWAF.Tests and tests/administration/CyberAus.OpenWAF.BrowserTests, prove the positive control and this adverse outcome. Refuse public access, password-only access, repeated bootstrap, missing user verification and identity outages. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] Test the applicable handler contract before wiring IO. Invalid or unauthorised input makes zero protected calls. Verify the claims source, timed spans, outcome counters, structured logs, redaction, cancellation, cache loss and a fresh process with durable state. Test real provider capabilities after isolated contract tests.
- [ ] T005 [US1] **Deliver** · Retain private NGINX, Authelia and verified WebAuthn. Use configured claim mappings in C# and verify private hostname, cookie scope and independent destination checks. Keep the native identity database under its owner. Bind against synthetic private endpoints and the existing content fixture.
- [ ] T006 [US1] **Verify** · Use disposable identities and fresh Chromium contexts. Confirm authorised access, failed direct navigation, expiry and a closed protected route when the provider stops. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 003-T005–T007.

## US2 · End a grant deterministically

- [ ] T007 [US2] **Test first** · OW-103-02 · FR-003-03. In tests/administration/CyberAus.OpenWAF.Tests and tests/administration/CyberAus.OpenWAF.BrowserTests, prove the positive control and this adverse outcome. A suspended watcher, unapproved target, stale session, revoked role or restored older grant cannot confer protected access. Capture the intended failing observation before changing the affected path.
- [ ] T008 [US2] **Deliver** · Port grant transitions and watcher decisions behind the identity interface. Preserve separation of actor and approver, immediate revocation, shorter expiries, inactivity at 45 days and revalidation within 12 months. Record use at the authoritative destination without adding write access to the setup container.
- [ ] T009 [US2] **Verify** · Check the same grant before and after revocation at the destination and after reopening its store. Export synthetic identity and access events for the local delivery contract. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 003-T008.

## Close the feature

- [ ] T010 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T011 Complete `specs/103-identity/checklist.md` against evidence. Record identity configuration, revocation watcher contract and private listener fragment in `handoff-103.md`. Update `status.md` with the revision, result, exact next task and any blocker.
