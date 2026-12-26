# 102 · Gateway and site validation · Tasks

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect deploy/gateway/, policies/gateway/, deploy/gateway/validation/activate.py, tests/protection/, tools/consolidation/hardening.py. Match prior results to actual files. In `specs/102-gateway/handoff-102.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Bind a site and preserve normal traffic

- [ ] T003 [US1] **Test first** · OW-102-01 · FR-002-01, FR-002-02, FR-002-03, FR-002-04. In tests/protection/ and tests/consolidation/hardening/, prove the positive control and this adverse outcome. An unknown hostname, conflicting binding, incorrect certificate or ambiguous write outcome must never select a fallback site or cause automatic replay. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] **Deliver** · Keep the NGINX and CRS definitions. Port site parsing, canonicalisation, TLS checks and deterministic rendering to the root models and a bounded service adapter. Reuse the existing site fixtures, compare generated configuration semantically and validate both TLS legs with a controlled origin. Cover tenant separation and trusted forwarding fields.
- [ ] T005 [US1] **Verify** · Compare a direct fixture and the gateway against the same isolated application state. Observe write counts and browser state, including a lost response and origin outage. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 002-T005–T008, 002-T020.

## US2 · Validate and reject policy changes

- [ ] T006 [US2] **Test first** · OW-102-02 · FR-002-05, FR-002-06, FR-002-07, FR-002-08. In tests/protection/ and tests/consolidation/hardening/, prove the positive control and this adverse outcome. A stale base, unsigned limits, invalid bundle, expired exception or inspection failure leaves the previous candidate effective or the route closed. Capture the intended failing observation before changing the affected path.
- [ ] T007 [US2] **Deliver** · Keep signed upstream staging separate from local edits. Port the decision logic to C# and delegate syntax checks to the installed components. Validate limits against signed defaults and maximums, refuse unsupported settings and retain local exclusions. Return a typed validation outcome to the host port. Keep detection-only operation on the replica.
- [ ] T008 [US2] **Verify** · Compare allow, rejection and follow-up control receipts on a disposable gateway. Distinguish synthetic marker evidence from shipped policy measurements. Confirm no hidden release or Docker authority. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 002-T010–T013, 002-T022.

## US3 · Qualify the runtime image

- [ ] T009 [US3] **Test first** · OW-102-03 · FR-009-05, FR-009-06. In tests/protection/ and tests/consolidation/hardening/, prove the positive control and this adverse outcome. A missing readiness client, unreadable required directory, invalid certificate or incompatible image cannot pass via a check for a method name or Compose text. Capture the intended failing observation before changing the affected path.
- [ ] T010 [US3] **Deliver** · Select a digest-bound supported linux/amd64 image under the recorded support window. Reuse direct unprivileged NGINX startup, read-only mounts, dropped capabilities, bounded writable paths and the existing probe. Replace the structural-only checks with executable xUnit integration cases. Restore each isolated fault before the next case.
- [ ] T011 [US3] **Verify** · Record real health transitions, effective identity and permissions, loaded module and rules, listener state and independent request observations before and after restart. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 009-T015–T018.

## Close the feature

- [ ] T012 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T013 Complete `specs/102-gateway/checklist.md` against evidence. Record reusable C# site validator, known gateway digest, approved fixture and independent decision records in `handoff-102.md`. Update `status.md` with the revision, result, exact next task and any blocker.
