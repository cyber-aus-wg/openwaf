# 104 · Local evidence and protected delivery · Tasks

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect src/CyberAus.OpenWAF.Telemetry/, deploy/monitoring/, tests/monitoring/, schemas/event.schema.json. Match prior results to actual files. In `specs/104-events/handoff-104.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Normalise and correlate events

- [ ] T003 [US1] **Test first** · OW-104-01 · FR-004-01, FR-004-02, FR-009-13. In tests/monitoring/ and tests/administration/CyberAus.OpenWAF.Tests, prove the positive control and this adverse outcome. Malformed, missing, duplicate or late source records remain distinguishable. Raw payloads, secrets and sensitive parameters cannot appear in exports. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] Test the applicable handler contract before wiring IO. Invalid or unauthorised input makes zero protected calls. Verify the claims source, timed spans, outcome counters, structured logs, redaction, cancellation, cache loss and a fresh process with durable state. Test real provider capabilities after isolated contract tests.
- [ ] T005 [US1] **Deliver** · Reuse the compiled Telemetry project. Define explicit adapter and exporter modes with mutually exclusive privileges. Port remaining Python parsing to typed C# readers with bounded processing. Replay existing gateway, access, identity, execution and maintenance samples. Record unsupported schema versions and source freshness.
- [ ] T006 [US1] **Verify** · Start each role in its actual confinement. Demonstrate adapter network absence, exporter raw-volume absence and matching allow-listed records. Missing or conflicting role selection fails startup. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 004-T005–T007, 009-T038–T040.

## US2 · Keep delivery truthful during outages

- [ ] T007 [US2] **Test first** · OW-104-02 · FR-004-03, FR-004-04. In tests/monitoring/ and tests/administration/CyberAus.OpenWAF.Tests, prove the positive control and this adverse outcome. A wrong peer identity, full queue or missing receipt must never be reported as successful delivery. Capture the intended failing observation before changing the affected path.
- [ ] T008 [US2] **Deliver** · Keep rsyslog and authenticated TLS. Use isolated receiver fixtures, bounded durable queues, health and separate loss metrics. Exercise failure, restart, recovery and delivery-order rules while local collection continues. Publish producer installation requirements for the installer.
- [ ] T009 [US2] **Verify** · Reconcile sender and receiver identities, counts, lost events, freshness and queue state on a disposable receiver. Customer endpoint evidence belongs to the later control exercise. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 004-T009–T011.

## Close the feature

- [ ] T012 Encrypt local audit storage at rest (FR-004-03, guidance gap G1a). Keys are held under separate custody from appliance administrators; decryption requires the audit role. Negative control: a plaintext store is rejected.
- [ ] T010 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T011 Complete `specs/104-events/checklist.md` against evidence. Record compiled telemetry roles, service fragment, sanitised event examples and independent delivery receipts in `handoff-104.md`. Update `status.md` with the revision, result, exact next task and any blocker.
