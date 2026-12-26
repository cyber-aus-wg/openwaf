# 114 · Operator portal, guides and dashboards · Tasks

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [113 · Rule lifecycle and transport parity](../113-rules/spec.md)

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect src/CyberAus.OpenWAF.Web/, portal/, deploy/management/, deploy/monitoring/, specs/006-wizard/wireframes.md. Match prior results to actual files. In `specs/114-portal/handoff-114.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Present the actual inventory and recovery guides

- [ ] T003 [US1] **Test first** · OW-114-01 · FR-003-04, FR-003-05, FR-003-06, FR-003-07, FR-003-08. In tests/administration/CyberAus.OpenWAF.BrowserTests/, tests/006-wizard/browser/ and tests/monitoring/, prove the positive control and this adverse outcome. An unsafe destination, missing guide, removed grant or broken content build cannot publish an untrusted menu or keep an unauthorised route alive. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] Test each affected ViewModel method in xUnit, then run isolated controls with a deterministic client at 390 and 1280 px. Only compose pages after those checks pass. Use Playwright for .NET and Chromium against the published client for the connected journey.
- [ ] T005 [US1] **Deliver** · Preserve the read-only catalogue and Hugo guides, inventory-derived entries, existing theme and four walkthroughs. Cover TASK-PORT-01 through TASK-PORT-06. Validate content using a compiled build command. Keep recovery notes outside the appliance. Test ViewModel methods before the components and the rendered pages.
- [ ] T006 [US1] **Verify** · Verify PORT-01 through PORT-07 with the correct role and an independent operator. Check offline access, revoked links, no secrets in generated output and recovery with the gateway or WASM stopped. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 001-T034, 002-T023, 003-T010–T013, 003-T015–T017, 003-T049, 004-T033, 005-T049.

## US2 · Complete setup and rule management

- [ ] T007 [US2] **Test first** · OW-114-02 · FR-006-13, FR-006-14, FR-008-13. In tests/administration/CyberAus.OpenWAF.BrowserTests/, tests/006-wizard/browser/ and tests/monitoring/, prove the positive control and this adverse outcome. A lost activation response, expired session, invalid form, disconnected update source or narrow display cannot expose an unauthorised action or reissue a command. Capture the intended failing observation before changing the affected path.
- [ ] T008 [US2] Test each affected ViewModel method in xUnit, then run isolated controls with a deterministic client at 390 and 1280 px. Only compose pages after those checks pass. Use Playwright for .NET and Chromium against the published client for the connected journey.
- [ ] T009 [US2] **Deliver** · Reuse 107 cards and 113 private operations. Bind the timeline, settings, manual import, eligibility explanations, review, retry and eligible recovery through tested ViewModels. Exercise each component before the page. Retain accessible help and keyboard navigation.
- [ ] T010 [US2] **Verify** · Use Playwright Chromium at 320, 390, 599, 600, 959, 960, 1279, 1280 and 1920 CSS px, both themes, long labels and 200% zoom. Observe connected outcomes, focus, history, pending state and redacted exports. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 006-T049–T052, 008-T034–T037.

## US3 · Expose only approved monitoring views

- [ ] T011 [US3] **Test first** · OW-114-03 · FR-004-05. In tests/administration/CyberAus.OpenWAF.BrowserTests/, tests/006-wizard/browser/ and tests/monitoring/, prove the positive control and this adverse outcome. Missing metrics, role mismatch and delivery failure cannot appear healthy or expose a public dashboard. Capture the intended failing observation before changing the affected path.
- [ ] T012 [US3] **Deliver** · Keep the approved private metrics and Grafana deployment. Bind roles, alerts, existing audit evidence and operator runbooks. Reconcile the pending management and Grafana alternatives against the retained topology. Leave proposed replacement work on hold.
- [ ] T013 [US3] **Verify** · Stop each observation dependency on an isolated stack, check private access and alerts, observe ongoing protection and prove equivalent independent evidence where external services apply. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 004-T013–T016.

## Close the feature

- [ ] T016 Display the inventory generation time with installed versions (FR-003-04, guidance gap G3).
- [ ] T017 Assert the labelled upstream reference in PORT-02 (guidance gap G4): follow the upstream reference for the installed version and identify it as external.
- [ ] T014 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T015 Complete `specs/114-portal/checklist.md` against evidence. Record published accessible portal, offline guides, role observations and complete browser journeys in `handoff-114.md`. Update `status.md` with the revision, result, exact next task and any blocker.
