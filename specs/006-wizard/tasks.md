# 006 · Setup wizard and configuration API · Tasks

[Registration and Essential Eight](../006-007-integration.md) · [Wireframes and screen contracts](wireframes.md) · [Service contract](contract.md)

Run in order. [P] permits separate card work after common contracts pass, with a single owner for shared files. Record red and green results separately. Do not mark unrun checks complete.

## Preparation

- [ ] T001 Read [registration](../006-007-integration.md), verify approval, dependencies, feature pointer and clean baseline. Initialise the feature handoff and update status.md.
- [X] T002 Freeze independent positive and negative examples, expected observations and sanitised evidence paths in tests/006-wizard/. Confirm no public release includes test hosts or design references.

## US1 · Define safe configuration data

- [X] T003 [US1] FR-006-01 · WIZ-01 · RED — write xUnit tests. Round-trip known JSON in both directions. Omit a required field, add an unknown key, duplicate a site, use invalid ports and an unsupported schema. Assert the following. The valid projection preserves IDs and revisions. Reject invalid inputs consistently on client and server. No secret survives projection. Confirm the intended failure.
- [X] T004 [US1] FR-006-01 · WIZ-01 · GREEN — Reuse typed site, origin, trust, policy and revision contracts. Version wizard draft and result projections in the root assembly. Run the targeted tests, refactor and repeat all earlier checks.
- [X] T005 [US1] FR-006-02 · WIZ-02 · RED — write xUnit tests. Simulate two editors, stale writes, a late save response, wrong owner and a restart during save. Assert the following. Preserve the newest authorised draft. Report conflicts, deny another owner and never mutate active settings through autosave. Confirm the intended failure.
- [X] T006 [US1] FR-006-02 · WIZ-02 · GREEN — Separate saved drafts from active state. Record safe fields, owner, site, version, expected revision, content identity and last valid step. Authorise every read or write. Run the targeted tests, refactor and repeat all earlier checks.
- [X] T007 [US1] Run independently and record the results. Round-trip two sites with different trust settings, then reject a stale revision and secret-bearing input.

## US2 · Use each card independently

- [ ] T008 [P] [US2] FR-006-03 · WIZ-03 · RED xUnit — WelcomeViewModelTests for no draft, valid resume, expired enrolment and safe start over. Assert errors, available actions and safe state.
- [ ] T009 [US2] FR-006-03 · WIZ-03 · GREEN — implement ViewModels/Setup/WelcomeViewModel.cs against the contracts. Run its xUnit suite and refactor.
- [ ] T010 [US2] FR-006-03 · WIZ-03 · RED Chromium — mount WelcomeStep alone with a deterministic client. Assert the wireframe states, keyboard order, accessible errors and mobile layout for no draft, valid resume, expired enrolment and safe start over.
- [ ] T011 [US2] FR-006-03 · WIZ-03 · GREEN — implement Components/Setup/WelcomeStep.razor and scoped styling. Run the isolated desktop and phone tests with xUnit. Keep navigation disconnected.
- [ ] T012 [P] [US2] FR-006-04 · WIZ-04 · RED xUnit — AdministratorViewModelTests for trust unconfirmed, expired proof, recovery and verified fresh sign-in. Assert errors, available actions and safe state.
- [ ] T013 [US2] FR-006-04 · WIZ-04 · GREEN — implement ViewModels/Setup/AdministratorViewModel.cs against the contracts. Run its xUnit suite and refactor.
- [ ] T014 [US2] FR-006-04 · WIZ-04 · RED Chromium — mount AdministratorStep alone with a deterministic client. Assert the wireframe states, keyboard order, accessible errors and mobile layout for trust unconfirmed, expired proof, recovery and verified fresh sign-in.
- [ ] T015 [US2] FR-006-04 · WIZ-04 · GREEN — implement Components/Setup/AdministratorStep.razor and scoped styling. Run the isolated desktop and phone tests with xUnit. Keep navigation disconnected.
- [ ] T016 [P] [US2] FR-006-05 · WIZ-05 · RED xUnit — WebsiteViewModelTests for hostname normalisation, IP with expected name, custom port and failed retest. Assert errors, available actions and safe state.
- [ ] T017 [US2] FR-006-05 · WIZ-05 · GREEN — implement ViewModels/Setup/WebsiteViewModel.cs against the contracts. Run its xUnit suite and refactor.
- [ ] T018 [US2] FR-006-05 · WIZ-05 · RED Chromium — mount WebsiteStep alone with a deterministic client. Assert the wireframe states, keyboard order, accessible errors and mobile layout for hostname normalisation, IP with expected name, custom port and failed retest.
- [ ] T019 [US2] FR-006-05 · WIZ-05 · GREEN — implement Components/Setup/WebsiteStep.razor and scoped styling. Run the isolated desktop and phone tests with xUnit. Keep navigation disconnected.
- [ ] T020 [P] [US2] FR-006-06 · WIZ-06 · RED xUnit — CertificateViewModelTests for method changes, missing challenge route, mismatched certificate, expiry and retry. Assert errors, available actions and safe state.
- [ ] T021 [US2] FR-006-06 · WIZ-06 · GREEN — implement ViewModels/Setup/CertificateViewModel.cs against the contracts. Run its xUnit suite and refactor.
- [ ] T022 [US2] FR-006-06 · WIZ-06 · RED Chromium — mount CertificateStep alone with a deterministic client. Assert the wireframe states, keyboard order, accessible errors and mobile layout for method changes, missing challenge route, mismatched certificate, expiry and retry.
- [ ] T023 [US2] FR-006-06 · WIZ-06 · GREEN — implement Components/Setup/CertificateStep.razor and scoped styling. Run the isolated desktop and phone tests with xUnit. Keep navigation disconnected.
- [ ] T024 [P] [US2] FR-006-07 · WIZ-07 · RED xUnit — ProtectionViewModelTests for defaults, advanced bounds, unsupported profiles and expired exception. Assert errors, available actions and safe state.
- [ ] T025 [US2] FR-006-07 · WIZ-07 · GREEN — implement ViewModels/Setup/ProtectionViewModel.cs against the contracts. Run its xUnit suite and refactor.
- [ ] T026 [US2] FR-006-07 · WIZ-07 · RED Chromium — mount ProtectionStep alone with a deterministic client. Assert the wireframe states, keyboard order, accessible errors and mobile layout for defaults, advanced bounds, unsupported profiles and expired exception.
- [ ] T027 [US2] FR-006-07 · WIZ-07 · GREEN — implement Components/Setup/ProtectionStep.razor and scoped styling. Run the isolated desktop and phone tests with xUnit. Keep navigation disconnected.
- [ ] T028 [P] [US2] FR-006-08 · WIZ-08 · RED xUnit — ReviewViewModelTests for masked diff, targeted edit, cancel, optimistic conflict and stale checks. Assert errors, available actions and safe state.
- [ ] T029 [US2] FR-006-08 · WIZ-08 · GREEN — implement ViewModels/Setup/ReviewViewModel.cs against the contracts. Run its xUnit suite and refactor.
- [ ] T030 [US2] FR-006-08 · WIZ-08 · RED Chromium — mount ReviewStep alone with a deterministic client. Assert the wireframe states, keyboard order, accessible errors and mobile layout for masked diff, targeted edit, cancel, optimistic conflict and stale checks.
- [ ] T031 [US2] FR-006-08 · WIZ-08 · GREEN — implement Components/Setup/ReviewStep.razor and scoped styling. Run the isolated desktop and phone tests with xUnit. Keep navigation disconnected.
- [ ] T032 [P] [US2] FR-006-09 · WIZ-09 · RED xUnit — VerificationViewModelTests for pending, failed check, retry, double click, lost response and rollback. Assert errors, available actions and safe state.
- [ ] T033 [US2] FR-006-09 · WIZ-09 · GREEN — implement ViewModels/Setup/VerificationViewModel.cs against the contracts. Run its xUnit suite and refactor.
- [ ] T034 [US2] FR-006-09 · WIZ-09 · RED Chromium — mount VerificationStep alone with a deterministic client. Assert the wireframe states, keyboard order, accessible errors and mobile layout for pending, failed check, retry, double click, lost response and rollback.
- [ ] T035 [US2] FR-006-09 · WIZ-09 · GREEN — implement Components/Setup/VerificationStep.razor and scoped styling. Run the isolated desktop and phone tests with xUnit. Keep navigation disconnected.
- [ ] T036 [P] [US2] FR-006-09 · WIZ-09 · RED xUnit — CompletionViewModelTests for confirmed live revision, pending external proof, safe links and redacted export. Assert errors, available actions and safe state.
- [ ] T037 [US2] FR-006-09 · WIZ-09 · GREEN — implement ViewModels/Setup/CompletionViewModel.cs against the contracts. Run its xUnit suite and refactor.
- [ ] T038 [US2] FR-006-09 · WIZ-09 · RED Chromium — mount CompletionView alone with a deterministic client. Assert the wireframe states, keyboard order, accessible errors and mobile layout for confirmed live revision, pending external proof, safe links and redacted export.
- [ ] T039 [US2] FR-006-09 · WIZ-09 · GREEN — implement Components/Setup/CompletionView.razor and scoped styling. Run the isolated desktop and phone tests with xUnit. Keep navigation disconnected.
- [ ] T040 [US2] Run independently and record the results. confirmed live revision, pending external proof, safe links and redacted export

## US3 · Verify changes through services and API

- [ ] T041 [US3] FR-006-10 · WIZ-10 · RED — write xUnit tests. Record invocations for a valid change, validation failure, revision conflict under lock, interruption and post-switch failure. Assert the following. No state mutation on refusal. Valid activation occurs once. Recover to an eligible version or isolate and audit the outcome. Confirm the intended failure. Use the request contract from 001 T044.
- [ ] T042 [US3] FR-006-10 · WIZ-10 · GREEN — Use a server-side orchestration service to authorise, validate the full candidate through 002, preserve recovery state and request controlled activation through 001. Run the targeted tests, refactor and repeat all earlier checks. Real activation goes through the 001 host service (001 T046).
- [ ] T043 [US3] FR-006-11 · WIZ-11 · RED — write Minimal API integration tests. Exercise real HTTP with normal and expired grants, direct calls, missing anti-forgery evidence, repeated submit and lost response. Assert the following. Deny before side effects, recover by operation ID, return field errors without internals and match one effective activation to one audit trail. Confirm the intended failure.
- [ ] T044 [US3] FR-006-11 · WIZ-11 · GREEN — Expose thin private Minimal API handlers over tested services. Enforce current grants, input validation, CSRF controls, idempotency and audit correlation. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T045 [US3] Run independently and record the results. Call real services behind test HTTP endpoints. Compare ordered effects for acceptance, refusal and rollback.

## US4 · Complete and resume a site

- [ ] T046 [US4] Require green individual results for all eight cards. Write failing xUnit tests for SetupViewModel guards, revision invalidation, edit-return, history, reload, sign-out and interrupted apply. Implement only after observing red.
- [ ] T047 [US4] FR-006-12 · WIZ-12 · RED — write Playwright Chromium tests. Interrupt on each step. Change hostname after verification, use Back and Forward, reopen during activation and add another website. Assert the following. Resume the earliest valid state. No skipped prerequisite, duplicate activation or repeated bootstrap. Preserve unaffected values. Confirm the intended failure.
- [ ] T048 [US4] FR-006-12 · WIZ-12 · GREEN — Sequence the independently tested views using one authorised draft. Support deep links, browser navigation, refresh, Save and exit, review edits and subsequent websites. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T049 [US4] FR-006-13 · WIZ-13 · RED — write Playwright Chromium tests. Check mobile drawer, keyboard focus, zoom, long labels, both themes, stopped API, blocked WebAssembly and lost identity. Assert the following. No horizontal document overflow or orphan focus. Local guide and separate recovery routes work within their trust boundaries. Protection continues. Confirm the intended failure.
- [ ] T050 [US4] FR-006-13 · WIZ-13 · GREEN — Use a responsive accessible timeline, one active card and offline contextual help. Keep the existing component catalogue and guides independent. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T051 [US4] FR-006-14 · WIZ-14 · RED — write Playwright Chromium tests. Run allowed, marked synthetic denial and allowed again, inspect a collector outage and restore the prior configuration. Assert the following. Each allowed write arrives once. Denial matches the expected rule with no dispatch, receipt or state change. Missing proof remains inconclusive. Confirm the intended failure.
- [ ] T052 [US4] FR-006-14 · WIZ-14 · GREEN — Prove the complete browser to gateway workflow with independently recorded observations and safe diagnostic export. Run the targeted tests, refactor and repeat all earlier checks.
- [ ] T053 [US4] Run independently and record the results. Resume a draft, edit the origin at Review, reject the old result and finish on a replica using fresh evidence.

## Integration, operational acceptance and release

- [ ] T054 Regress TASK-PORT-01 through TASK-PORT-06 and PORT-01 through PORT-07 from 003. Update offline getting started, configuration, implementation, developer, operations, help and recovery pages. Verify authorised links and no management exposure.
- [ ] T055 Execute the [control crosswalk](../006-007-controls.md) including inherited work. Mutate evidence, verify fail-closed decisions and record profile, asset, owner and outstanding site work.
- [ ] T056 SEC-01 · Freeze the candidate from a clean build. Produce `release-manifest.json` and a per-platform SBOM covering images, rules, extensions, portal, generated guides, installer, updater and recovery assets.
- [ ] T057 SEC-02 · Check source, configuration generation, secrets and direct and transitive dependencies. Include packaged browser code and the authorisation, error and redaction paths.
- [ ] T058 SEC-03 · Scan the exact shipped images and rendered deployment. Check host coverage, actual privileges, mounts, listeners, origin restrictions, logging and enforcement on an isolated installation.
- [ ] T059 SEC-04 · Track every confirmed finding to the affected component and owner. Repair the source, dependency, image, rule or configuration. Remove or replace affected functionality where appropriate. Preserve evidence of the original problem.
- [ ] T060 SEC-05 · Add a regression assertion, rebuild from versioned inputs, regenerate the inventory and rescan. Repeat functional, security, update, isolation and recovery checks. Match each correction to evidence on the new candidate.
- [ ] T061 SEC-06 · Require matching local and CI decisions. Prove that stale data, failed or missing checks, changed digests and unresolved findings stop automatic promotion. Promote only the verified candidate and compare deployed digests with approved ones.
- [ ] T062 Complete [review](checklist.md). Update status.md, handoff-006.md, change log and required implementation notes with actual commands, evidence, decisions, open work and next safe action.
