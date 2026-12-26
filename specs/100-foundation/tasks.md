# 100 · Compiled foundation · Tasks

**MVP · 25 December 2026 · Planned**

**Requires** · None

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect CyberAus.OpenWAF.slnx, src/Directory.Build.props, src/CyberAus.OpenWAF, schemas/, tests/fixtures/, tests/contracts/. Match prior results to actual files. In `specs/100-foundation/handoff-100.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Retire the old execution queues

- [ ] T003 [US1] **Test first** · OW-100-01. In tests/administration/CyberAus.OpenWAF.Tests, prove the positive control and this adverse outcome. A missing task, duplicated owner, backwards project reference, missing feature document or stale completion must fail independently. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] **Deliver** · Start in the existing xUnit project. Load specs/features.json, the migration CSVs and the solution. Verify all 18 folders, 458 source keys, 107 product requirements, 121 cases and the 30 work orders. Test graph reachability, release order and a project cycle. Keep the existing repository gates in place while porting planning checks to C#. Compare every archived line and historical checkbox with the source revision. Reconcile local progress, record the superseded queues in NOTES.md and CHANGELOG.md and reject stale feature pointers. Keep existing links valid until all fixture and control consumers have migrated.
- [ ] T005 [US1] **Verify** · Run the checks on a clean extraction and a disposable copy per mutation. A source tick never closes the new task. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 006-T001, 007-T001, 008-T001, 009-T001–T002.

## US2 · Freeze the public contracts

- [ ] T006 [US2] **Test first** · OW-100-02 · FR-006-01, FR-009-08, FR-008-01. In tests/administration/CyberAus.OpenWAF.Tests, prove the positive control and this adverse outcome. Reject an unsupported version, invalid nested field, undeclared member, missing required field and ambiguous site identity with an attributable diagnostic. Capture the intended failing observation before changing the affected path.
- [ ] T007 [US2] Write xUnit cases per serialisable type and meaningful annotation, including nested validation, name and identity derivation, missing, null, unknown, range and round-trip cases. Check published WASM references and the direction of every ProjectReference.
- [ ] T008 [US2] Compare existing target frameworks with the portable contract boundary. Compile and test a netstandard2.1-compatible surface before changing targets. Keep the net10.0 path until all consumers build. Preserve the existing solution, lock files and SHA-256 checkout settings.
- [ ] T009 [US2] **Deliver** · Reconcile the schema catalogue and three activation documents with real serializers. Put portable records, enums and validation in CyberAus.OpenWAF. Freeze JSON field names, absent versus null semantics and independent positive and negative examples. Apply portable Data Annotations and execute them recursively. Preserve opaque string IDs and stable digests. Follow the accepted setup contract for site 1.0.0. Distinguish activeRevision null (unavailable), "none" (no site) and a revision without the matching activeSite (unavailable). Keep certificate choices and application profile out of site. Check every message, event and handler input with System.Text.Json round trips.
- [ ] T010 [US2] **Verify** · Compare parsed documents and error locations in the portable reader and current importers. Publish expected outcomes independently. Defer real host joins to 109 and full CLI/API parity to 113. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 001-T001–T003, 001-T044, 002-T001–T003, 003-T001–T003, 004-T001–T003, 005-T001–T003, 006-T002–T004, 007-T002, 008-T003, 008-T005–T006, 009-T022–T023.

## US3 · Prove the service and storage boundaries

- [ ] T011 [US3] **Test first** · OW-100-03. In tests/administration/CyberAus.OpenWAF.Tests, prove the positive control and this adverse outcome. A rejected replacement, cancellation or write failure preserves the prior valid value. An unsupported operation never reports success. Capture the intended failing observation before changing the affected path.
- [ ] T012 [US3] Define service and provider contract tests for every actually persisted model. Check declared capabilities, invalid input, atomic replacement, missing data and pre-cancelled calls against an independent fixture. Use NSubstitute only for the collaborator tests.
- [ ] T013 [US3] **Deliver** · Declare the consumer interfaces for time, identity, grants, state, host operations, recovery and evidence. Define supported lookup, save, concurrency and delete capabilities. Test a small settings store through its contract and a real disposable file provider. Keep production draft ownership and operation persistence with 101. Prove services resolve via registration extensions and validate typed Options at startup.
- [ ] T014 [US3] **Verify** · Repeat contract tests against the file provider after closing the process. Confirm unsupported capabilities return an explicit result and no secret material appears in the saved document. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

New integration work under the approved decomposition.

## US4 · Publish a working CLI and reproducible baseline

- [ ] T015 [US4] **Test first** · OW-100-04. In tests/administration/CyberAus.OpenWAF.Tests, prove the positive control and this adverse outcome. Reject malformed arguments, bad configuration and missing registrations without partial execution. A failed packaged-image check blocks gateway integration. Capture the intended failing observation before changing the affected path.
- [ ] T016 [US4] Write process tests for help, version, usage failures, stdout/stderr separation, startup validation, cancellation, DI scope validation and correct exit status. Include an unregistered provider and an unavailable command.
- [ ] T017 [US4] **Deliver** · Keep the CLI executable name openwaf. Wire Generic Host, DI, structured logging, cancellation, tracing, metrics, CommandLineParser and Spectre.Console. Preserve machine output on stdout and errors on stderr. Restore locked inputs, build once, test and publish the same configuration. Reproduce the pinned gateway image startup, TLS, policy failure and listener checks using its existing isolated fixture. Verify no server implementation reaches WASM.
- [ ] T018 [US4] **Verify** · Run the published CLI in a separate process and inspect exit codes and redaction. Record solution and package versions, published digests and the packaged gateway evidence. No later application assembly is required to implement a future operation. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 001-T004, 002-T004, 003-T004, 004-T004, 005-T004, 009-T004.

## Close the feature

- [ ] T019 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T020 Complete `specs/100-foundation/checklist.md` against evidence. Record versioned example corpus, dependency report, CLI startup transcript, digest inventory and packaged-image observations in `handoff-100.md`. Update `status.md` with the revision, result, exact next task and any blocker.
