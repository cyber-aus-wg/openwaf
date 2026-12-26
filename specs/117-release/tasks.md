# 117 · Final candidate and promotion · Tasks

**Release · 25 December 2026 · Planned**

**Requires** · [116 · Independent integration and control evidence](../116-integration/spec.md)

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect tests/release/, tools/release/, specs/acceptance.md, release manifest and per-platform evidence from 116. Match prior results to actual files. In `specs/117-release/handoff-117.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Freeze and inspect the candidate

- [ ] T003 [US1] **Test first** · OW-117-01. In tests/release/ and the compiled verification tests, prove the positive control and this adverse outcome. A changed digest, stale data, missing scanner, source-bearing layer or incomplete platform coverage prevents approval. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] **Deliver** · Run SEC-01, SEC-02 and SEC-03 once per exact candidate over the union of all owner scopes. Freeze source, lock files and build provenance. Reconcile licences, direct and transitive dependencies, SBOMs, shipped assets, effective restrictions and real host responsibilities. Keep Grafana distribution review explicit.
- [ ] T005 [US1] **Verify** · Match the observed candidate to the tested outputs. Verify no shipped OpenWAF Python or shell logic, runtime build tools, mutable code mounts or hidden build stages. Retain declared third-party component identities. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 001-T037–T039, 002-T026–T028, 003-T052–T054, 004-T036–T038, 005-T053–T055, 006-T056–T058, 007-T033–T035, 008-T049–T051, 009-T055–T057.

## US2 · Repair and repeat the decision

- [ ] T006 [US2] **Test first** · OW-117-02 · FR-005-10, FR-005-11. In tests/release/ and the compiled verification tests, prove the positive control and this adverse outcome. A fixable finding at any severity, changed artifact, skipped case or self-approved exception blocks the relevant promotion. Capture the intended failing observation before changing the affected path.
- [ ] T007 [US2] **Deliver** · Exercise the release decision with bad fixtures first. Run SEC-04 through SEC-06 and the full GATE-01 through GATE-06 fixture set from specs/acceptance.md. Match every 117 row in specs/case-map.csv to actual independent evidence after the final change. Assign and repair each confirmed finding at source with a regression, regenerate a new candidate after any correction and rerun all six checks and affected operational cases. Keep original failures, independent approvals and expiring dispositions. Repeat on every supported profile.
- [ ] T008 [US2] **Verify** · Compare local and CI decisions. Verify all applicable P0 gates for pilot and P0 plus P1 for supported release. Never rebuild or retag after acceptance. Match installed digests and decision evidence exactly. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 001-T040–T042, 002-T029–T031, 003-T055–T057, 004-T039–T041, 005-T051, 005-T056–T058, 006-T059–T061, 007-T036–T038, 008-T052–T055, 009-T058–T061.

## US3 · Close the release record

- [ ] T009 [US3] **Test first** · OW-117-03. In tests/release/ and the compiled verification tests, prove the positive control and this adverse outcome. A missing handoff, unresolved mandatory case, obsolete guide or unsigned decision leaves the affected release open. Capture the intended failing observation before changing the affected path.
- [ ] T010 [US3] **Deliver** · Reconcile all active checklists, control links, candidate identifiers, notices, change log, operating guides and commissioning records. Give each deferred alternative a separate disposition. Verify the real release authority and recorded distribution obligations before publication.
- [ ] T011 [US3] **Verify** · Record the scoped decision and remaining site obligations. Exercise rollback instructions against the eligible prior release. Keep the archive immutable. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 001-T043, 002-T032, 003-T058, 004-T042, 005-T059, 006-T062, 007-T039, 008-T056, 009-T062.

## Close the feature

- [ ] T014 Reconcile expected case counts and required IDs independently of runner exit status (SEC-06, guidance gap G2). A zero exit code with missing cases stops promotion.
- [ ] T012 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T013 Complete `specs/117-release/checklist.md` against evidence. Record final manifest, signed release decision, reproduction instructions and unresolved obligation register in `handoff-117.md`. Update `status.md` with the revision, result, exact next task and any blocker.
