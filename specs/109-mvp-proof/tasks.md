# 109 · Installed appliance proof · Tasks

**MVP · 25 December 2026 · Planned**

**Requires** · [108 · Compiled installer and appliance assembly](../108-installer/spec.md)

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect tests/appliance/host/, tests/verification/, tests/006-wizard/live/, tests/maintenance/us2/, docs/test-vm.md. Match prior results to actual files. In `specs/109-mvp-proof/handoff-109.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Prove the installed transaction path

- [ ] T003 [US1] **Test first** · OW-109-01 · FR-002-10. In tests/CyberAus.OpenWAF.IntegrationTests and the disposable Debian rig, prove the positive control and this adverse outcome. The adjudicator rejects a missing observer, duplicate receipt, wrong revision, 200/200/200 false positive or a dead positive control. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] **Deliver** · Build the xUnit verdict fixtures before the installed run. Use the published 108 installer on a fresh VM. Confirm private sign-in and current grant, resume a draft, compare request, rule, dispatch, origin state and protected local event for each transaction. Exercise refused activation, interruption, previous revision restoration and absent service.
- [ ] T005 [US1] **Verify** · Require independent receipt deltas 1, 0, 1 with the intended state changes, a named enforcing rule and zero middle dispatch. Repeat after restart and verify local access revocation. Record the actual installed identities and command transcript. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 001-T048, 006-T045.

## US2 · Recover on a second host

- [ ] T006 [US2] **Test first** · OW-109-02. In tests/CyberAus.OpenWAF.IntegrationTests and the disposable Debian rig, prove the positive control and this adverse outcome. Reject damaged members, a revoked grant and a release that no longer meets eligibility. Do not use a manual repair to claim installer success. Capture the intended failing observation before changing the affected path.
- [ ] T007 [US2] **Deliver** · Take a labelled backup through the installed job. With separate custody, restore to a reset VM. Recheck the actual version, current authorisations, origin restrictions, delivery and timer state. Keep automation disabled until recovery is proven. Classify the run as MVP evidence only.
- [ ] T008 [US2] **Verify** · Repeat the full three-transaction proof after restoration and reconnect the private sign-in. Record recovery duration, age of restored state, remaining gaps and exact evidence references. No pilot, platform-wide or maturity verdict follows from this result. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

New integration work under the approved decomposition.

## Close the feature

- [ ] T009 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T010 Complete `specs/109-mvp-proof/checklist.md` against evidence. Record reproducible MVP evidence tied to one installed candidate and a second clean host in `handoff-109.md`. Update `status.md` with the revision, result, exact next task and any blocker.
