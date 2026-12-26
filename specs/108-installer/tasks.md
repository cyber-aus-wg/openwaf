# 108 · Compiled installer and appliance assembly · Tasks

**MVP · 25 December 2026 · Planned**

**Requires** · [104 · Local evidence and protected delivery](../104-events/spec.md), [105 · Backup and restore engine](../105-recovery/spec.md), [107 · Setup API and operator sequence](../107-setup/spec.md)

[Specification](spec.md) · [Plan](plan.md) · [Checklist](checklist.md)

The checkboxes below are the active queue. Source IDs identify retired work. They carry behavioural scope and historical evidence, never a second queue. When a working path already exists, demonstrate the expectation and a failing counterexample before deciding whether a port or repair is necessary. Save command, revision, fixture, expected result, actual result and evidence for each check.

## Preparation

- [ ] T001 Confirm predecessor evidence in `status.md` and inspect compose.yaml, deploy/appliance/compose.bindings.yaml, deploy/setup/compose.yaml, deploy/debian/install_appliance.py, deploy/docker/openwaf_docker.py, tools/build-images.sh. Match prior results to actual files. In `specs/108-installer/handoff-108.md` record what can be retained, what must be ported and the first unmet observation.
- [ ] T002 Inventory the applicable models, messages, providers and operating boundaries. Define the independent expected results before editing implementation. Resolve the approved profile and missing inputs using the [reliability rules](../../design/dotnet-guidance.md).

## US1 · Publish once and admit only runtime inputs

- [ ] T003 [US1] **Test first** · OW-108-01 · FR-009-02, FR-009-03, FR-009-04. In tests/appliance/composition/, tests/appliance/us2/, tests/007-docker/ and tests/consolidation/publish/, prove the positive control and this adverse outcome. A missing Dockerfile fixture is a harness error. Reject missing publishes, mismatched platform or commit, unlisted inputs and disallowed content in earlier layers. Capture the intended failing observation before changing the affected path.
- [ ] T004 [US1] **Deliver** · Repair the isolated build fixture first. Use the .NET publish outputs for each role. Generate WASM and guides outside the runtime build. Bind input digests and provenance to the manifest. Inspect the actual submitted context and all inherited and deleted OCI layers, nested archives, runtime mounts and startup commands. Reject SDKs, mutable application scripts, source, test keys and unexpected payloads.
- [ ] T005 [US1] Keep a per-role executable inventory with source, signed release binding, location, file owner, mount and digest. Trace every systemd ExecStart, container entrypoint and scheduled process to an approved published output. Remove obsolete runtime scripts only after parity tests and a tested rollback.
- [ ] T006 [US1] **Verify** · Assemble on an isolated builder with the approved export only, no checkout or build network. Compare binary digests after extraction from the image. Record third-party entrypoints separately and confirm no runtime source mounts. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 009-T007–T013.

## US2 · Render and install a declared profile

- [ ] T007 [US2] **Test first** · OW-108-02 · FR-001-02, FR-007-01, FR-007-02, FR-007-03. In tests/appliance/composition/, tests/appliance/us2/, tests/007-docker/ and tests/consolidation/publish/, prove the positive control and this adverse outcome. Unsupported profile, missing image, missing secret reference or additional authority fails preflight before host changes. Capture the intended failing observation before changing the affected path.
- [ ] T008 [US2] **Deliver** · Port the installer and renderer to CyberAus.OpenWAF.Installer with host-only adapters. Validate public and management addresses, permissions, Docker capabilities and approved health paths. Core renders one running gateway with verified external equivalents. Separately assemble the private Debian demonstration with identity, setup image and dedicated mailbox, grant watcher, protected producers, backup and the policy and refresh timers. Ensure all scheduled commands resolve to compiled outputs.
- [ ] T009 [US2] **Verify** · Install through the published executable on disposable Debian 13. Verify actual Compose state, unit destinations, reboot health, minimum mounts, UID permissions, approved origin access and a repeat install without key loss. Where the activation service is absent the API returns unavailable. Re-run the earlier checks after refactoring and compare actual outputs with the recorded expectations.

Source records · 001-T007, 001-T047, 007-T003–T008.

## Close the feature

- [ ] T010 Run the relevant compiled unit and provider tests, affected existing suites and repository checks. Compare the published output where applicable. Record any later integrated observations by destination ID, with no current pass claim for them.
- [ ] T011 Complete `specs/108-installer/checklist.md` against evidence. Record published installer, tested runtime-only export, deterministic service manifests and fresh installation transcript in `handoff-108.md`. Update `status.md` with the revision, result, exact next task and any blocker.
