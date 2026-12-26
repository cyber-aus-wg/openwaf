# 002 · Web application protection · Implementation tasks

OpenWAF · 21 December 2026 · Gateway engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

Use the [specification](spec.md) and [plan](plan.md). Paths are proposed targets relative to the repository root. Track tasks by feature and local task number. Only tasks marked `[P]` may proceed together within a phase once their inputs exist. Each story can start against the shared examples. Use real producer output before signing off.

## 1. Interfaces and test data

- [X] T001 Confirm the Wave 0 contract with the supplying teams. Record versions, assumptions and independently reviewed results in `tests/protection/contracts/`. Keep site and policy validation under one owner. Use the packaged module and image. The independent verifier owns expectations and final adjudication.
- [X] T002 [P] Create the positive fixtures in `tests/protection/fixtures/valid/` using a site, rule bundle, permitted and rejected revisions, independent request receipts and a test account.
- [X] T003 [P] Create separate negative fixtures in `tests/protection/fixtures/invalid/` covering a wrong upstream identity, a stale site change, duplicate IDs and incomplete origin receipts.
- [ ] T004 Connect the fixture suites to the shared local and CI commands. Show that incorrect inputs fail for the expected reason. Use separate client, gateway, IIS and Goat records. Verify the same healthy instance before and after the decision. The independent verifier owns RIG-01–04 and adjudicates WAF-01.

## 2. Build by story

Phase 3 work can start as soon as its listed dependencies exist. Complete the relevant work orders before closing each story. The story check here covers the functional slice.

### US1 · Publish a site without changing its behaviour

- [X] T005 [US1] Write failing assertions under `tests/protection/us1/` for `FR-002-01`, `FR-002-02`, `FR-002-03`, `FR-002-04`. Cover `NET-03`, `NET-04`, `WEB-02`, `TLS-01`, `API-01`, `API-02`, `WEB-01`, `WEB-03`, `API-03`, `RES-02`. Exercise two fixture hosts with distinct origins and certificates through a running gateway.
- [X] T006 [US1] `deploy/gateway/sites/` — Define and validate the site contract and trusted hops. Render explicit matching, header, upstream, body and retry policies. Include a cleanly rejected unknown host.
- [X] T007 [US1] `deploy/gateway/tls/` — Render per-site trust and expected server name. Check correct public and upstream identity, controlled failed replacement and continuity after rotation.
- [X] T008 [US1] `tests/protection/application/` — Implement the application API and browser parity suite with synthetic roles. Verify actual writes and isolate sessions between users.
- [ ] T009 [US1] Check SC-002-01. Use curl, OpenSSL, an API client, independent origin receipts and Playwright Chromium where a protected UI exists. Store the redacted run and failure history under the feature evidence reference.

### US2 · Enforce and change a policy safely

- [X] T010 [US2] Write failing assertions under `tests/protection/us2/` for `FR-002-05`, `FR-002-06`, `FR-002-07`, `FR-002-08`. Cover `WAF-03`, `SITE-01`, `WAF-01`, `WAF-02`, `RES-01`, `WAF-04`, `WAF-06`, `WAF-07`. Exercise normal, marked and authorised exception cases in a disposable replica, including expiry and an invalid candidate.
- [X] T011 [US2] `policies/gateway/` — Separate CRS and local signed rules. Create an inert test-only marker with an agreed ID and response. Keep it outside production rules and metrics.
- [X] T012 [US2] `deploy/gateway/validation/` — Implement signature, scope, expiry, syntax, fixture and revision checks. Supply the same validation result to installation and updates.
- [X] T013 [US2] `deploy/gateway/` — Supply a digest-bound Compose fragment, readiness, reduced privileges and policy logging. Test loss of inspection and recovery with no bypass.
- [X] T014 [US2] Check SC-002-02. Run validated and faulty candidates separately. Save effective configuration, rule identity and dispatch status. Reinstall the approved policy and remove all test exceptions. Store the redacted run and failure history under the feature evidence reference.

### US3 · Obtain an independent verdict

- [ ] T015 [US3] Write failing assertions under `tests/protection/us3/` for `FR-002-09`, `FR-002-10`, `FR-002-11`, `FR-002-12`. Cover `RIG-01`, `RIG-02`, `WAF-01`, `RIG-03`, `RIG-04`, `WAF-05`, `API-04`, `PERF-01`, `PERF-02`. The independent verifier first consumes labelled receipts including missing and late records, then uses the live two-path rig.
- [ ] T016 [US3] `tests/verification/` — Assign an independent verifier to implement the receipt contract, invalid-run fixtures and verdict precedence. Keep evidence access separate from the gateway.
- [ ] T017 [US3] `tests/protection/trex/` — Integrate the agreed Trex and Goat operations. Schedule the isolated Windows session, verify clock and state, remove comparison access and export sanitised proof before teardown.
- [X] T018 [US3] `tests/protection/regression/` — Run the legitimate corpus, supported go-ftw set and k6 comparison and soak. Record unsupported cases and critical workflows separately.
- [ ] T019 [US3] Check SC-002-03. Use synthetic receipts first. Repeat the eight steps in the verification plan and collect IIS and Goat records independently. Keep the Windows run pending until actually executed. Store the redacted run and failure history under the feature evidence reference.

## 3. Control implementation and operator verification

002 supplies boundary filtering and transaction evidence. The 30 Essential Eight work orders have one coordinator each in 001, 003, 004 and 005. Cross-reference results instead of duplicating work orders.

- [ ] T020 [US1] Implement the scoped origin restriction and disclosure checks for ISM-1862, transport and application decisions for ISM-1192 and permitted flow tests for ISM-0631 with 001. Include the customer origin and both address families in `tests/protection/boundary/`.
- [ ] T021 [US3] Have the independent verifier run RIG-01 through RIG-04 and WAF-01 against synthetic records and the scheduled Windows session. Preserve the complete evidence under separate custody. Verify removal of the comparison exception and rerun isolation checks.
- [ ] T022 [US2] Supply policy change observations to 004, rule and package identity to 001 and 005, and operator procedures to 003. Test candidate rejection without modifying the current policy.

## 4. Integration, portal and operations

003 coordinates the following work. Supply the records for 002 to the same build. The portal cases are defined in [003](../003-administration/spec.md).

| Order | 003 responsibility | Acceptance |
| --- | --- | --- |
| TASK-PORT-01 | Validate the installation inventory and create one sanitised entry per managed component. Reject duplicate IDs, missing versions, unsafe links and secret-bearing input. | PORT-01, PORT-06 |
| TASK-PORT-02 | Build the responsive MudBlazor menu and Hugo guides. Bundle local assets and apply the same approved colours. | PORT-02, PORT-07 |
| TASK-PORT-03 | Package the unprivileged management NGINX service, private routes and Compose fragment. | PORT-03, PORT-04, PORT-05 |
| TASK-PORT-04 | Regenerate on installation, upgrade, removal, reconfiguration, documentation change and rollback. Check local links, destinations and revisions before switching the portal and routes together. | PORT-01, PORT-06 |
| TASK-PORT-05 | Ship pre-installation instructions and a separate recovery bundle covering portal, certificate, identity and configuration failures. | PORT-02, PORT-05, PORT-07 |
| TASK-PORT-06 | Automate browser, protocol, isolation and release checks. Include generated content, dependencies, routes and the final image in security verification. | PORT-01 through PORT-07 |


- [ ] T023 Complete the 002 contribution to TASK-PORT-01 through TASK-PORT-06. Supply version, purpose, dependencies, native or headless administration, local developer, operations and how-to guides plus the upstream destination in `docs/protection/`. Check PORT-01 through PORT-07 with 003.
- [ ] T024 Replace stand-ins with versioned producer output. Verify the customer hostname and origin identity, limits, route and client trust, normal workflow and independent decision evidence. Run fault and comparison cases only on the replica. Capture effective settings and expiry separately for managed and customer-hosted deployments.
- [ ] T025 Review all applicable [matrix rows](../control-matrix.json) with the designated owners. Implement and verify the product duties. Register operator evidence, unsupported paths, treatment, recheck and any time-limited exceptions separately.

## 5. Final candidate and handoff

005 coordinates one decision for the candidate. Each implementing agent must complete the following work on its contribution after the final change, repair findings and provide evidence to 005.

- [ ] T026 SEC-01 · Freeze the candidate from a clean build. Produce `release-manifest.json` and a per-platform SBOM covering images, rules, extensions, portal, generated guides, installer, updater and recovery assets.
- [ ] T027 SEC-02 · Check source, configuration generation, secrets and direct and transitive dependencies. Include packaged browser code and the authorisation, error and redaction paths.
- [ ] T028 SEC-03 · Scan the exact shipped images and rendered deployment. Check host coverage, actual privileges, mounts, listeners, origin restrictions, logging and enforcement on an isolated installation.
- [ ] T029 SEC-04 · Track every confirmed finding to the affected component and owner. Repair the source, dependency, image, rule or configuration. Remove or replace affected functionality where appropriate. Preserve evidence of the original problem.
- [ ] T030 SEC-05 · Add a regression assertion, rebuild from versioned inputs, regenerate the inventory and rescan. Repeat functional, security, update, isolation and recovery checks. Match each correction to evidence on the new candidate.
- [ ] T031 SEC-06 · Require matching local and CI decisions. Prove that stale data, failed or missing checks, changed digests and unresolved findings stop automatic promotion. Promote only the verified candidate and compare deployed digests with approved ones.
- [ ] T032 Complete [the review](checklist.md). Maintain `specs/002-protection/handoff-002.md` throughout and finalise it after implementation with actual revisions, commands, observations, residual gaps, site actions and rollback steps. Leave unexecuted checks open.
