# 006 · Setup wizard and configuration API

**Status** Accepted, not implemented · CyberAus · MIT for original work

An authorised installer can configure an existing HTTPS application and prove exactly which revision is live. Use the private management interface. Public onboarding, replacement identity stores, arbitrary configuration editors and new gateway protocols are excluded.

[Registration and Essential Eight](../006-007-integration.md) · [Wireframes and screen contracts](wireframes.md) · [Service contract](contract.md) · [Plan](plan.md) · [Backlog](tasks.md) · [Review](checklist.md)

## User stories

Priority follows delivery order. Each story has an independent test. All are required for the complete feature.

### US1 · P1 · Define safe configuration data

A site administrator needs the same validation in browser and API. Test the contracts with xUnit before any screens or services.

**Independent test** — Round-trip two sites with different trust settings, then reject a stale revision and secret-bearing input.

**Given** an isolated installation with the story prerequisites, **when** the tester performs this exercise — Round-trip known JSON in both directions. Omit a required field, add an unknown key, duplicate a site, use invalid ports and an unsupported schema. **Then** The valid projection preserves IDs and revisions. Reject invalid inputs consistently on client and server. No secret survives projection.

### US2 · P2 · Use each card independently

An operator must be able to understand and correct each step. Build and test one page at a time with synthetic clients.

**Independent test** — Open each isolated card without its predecessor and exercise success, error, pending and retry.

**Given** an isolated installation with the story prerequisites, **when** the tester performs this exercise — Load a fresh fixture, an existing draft, a claimed appliance and a direct public URL. **Then** Expose only valid actions. No public wizard, account takeover or reset of an active site.

### US3 · P3 · Verify changes through services and API

Only authorised, verifiable operations may affect routing. This stream may start alongside the cards after the contracts pass.

**Independent test** — Call real services behind test HTTP endpoints. Compare ordered effects for acceptance, refusal and rollback.

**Given** an isolated installation with the story prerequisites, **when** the tester performs this exercise — Record invocations for a valid change, validation failure, revision conflict under lock, interruption and post-switch failure. **Then** No state mutation on refusal. Valid activation occurs once. Recover to an eligible version or isolate and audit the outcome.

### US4 · P4 · Complete and resume a site

An operator needs to pause, edit and safely activate a website. Compose navigation only after every individual card passes.

**Independent test** — Resume a draft, edit the origin at Review, reject the old result and finish on a replica using fresh evidence.

**Given** an isolated installation with the story prerequisites, **when** the tester performs this exercise — Interrupt on each step. Change hostname after verification, use Back and Forward, reopen during activation and add another website. **Then** Resume the earliest valid state. No skipped prerequisite, duplicate activation or repeated bootstrap. Preserve unaffected values.

## Functional requirements

| ID | Story | Required behaviour | Case | Supporting work |
| --- | --- | --- | --- | --- |
| FR-006-01 | US1 | Reuse typed site, origin, trust, policy and revision contracts. Version wizard draft and result projections in the root assembly. | WIZ-01 | [Inherited](../006-007-controls.md) |
| FR-006-02 | US1 | Separate saved drafts from active state. Record safe fields, owner, site, version, expected revision, content identity and last valid step. Authorise every read or write. | WIZ-02 | [Inherited](../006-007-controls.md) |
| FR-006-03 | US2 | Welcome offers new or resumable setup. Restrict bootstrap to the approved management path and one installation. | WIZ-03 | [Inherited](../006-007-controls.md) |
| FR-006-04 | US2 | Use Authelia for administrator identity and verified password plus WebAuthn. Confirm trust, recovery and fresh login before management operations. | WIZ-04 | [Inherited](../006-007-controls.md) |
| FR-006-05 | US2 | Collect public hostname, approved HTTPS origin, expected identity, port, trust, supported application and limits. Restrict server-side checks to authorised targets. | WIZ-05 | [Inherited](../006-007-controls.md) |
| FR-006-06 | US2 | Separate management trust from public TLS. Provision via approved ACME, import, stored reference or explicit private trust. Never silently switch public trust modes. | WIZ-06 | [Inherited](../006-007-controls.md) |
| FR-006-07 | US2 | Offer Standard blocking by default. Only expose supported profiles, signed approved limits and scoped expiring exceptions. | WIZ-07 | [Inherited](../006-007-controls.md) |
| FR-006-08 | US2 | Derive Review from the draft. Allow field-specific Edit, Save and Cancel, and show changes without sensitive values. | WIZ-08 | [Inherited](../006-007-controls.md) |
| FR-006-09 | US2 | Show separate validation progress, failure details, retry and explicit activation. Model the outcome outside the seven numbered steps. | WIZ-09 | [Inherited](../006-007-controls.md) |
| FR-006-10 | US3 | Use a server-side orchestration service to authorise, validate the full candidate through 002, preserve recovery state and request controlled activation through 001. | WIZ-10 | [Inherited](../006-007-controls.md) |
| FR-006-11 | US3 | Expose thin private Minimal API handlers over tested services. Enforce current grants, input validation, CSRF controls, idempotency and audit correlation. | WIZ-11 | [Inherited](../006-007-controls.md) |
| FR-006-12 | US4 | Sequence the independently tested views using one authorised draft. Support deep links, browser navigation, refresh, Save and exit, review edits and subsequent websites. | WIZ-12 | [Inherited](../006-007-controls.md) |
| FR-006-13 | US4 | Use a responsive accessible timeline, one active card and offline contextual help. Keep the existing component catalogue and guides independent. | WIZ-13 | [Inherited](../006-007-controls.md) |
| FR-006-14 | US4 | Prove the complete browser to gateway workflow with independently recorded observations and safe diagnostic export. | WIZ-14 | [Inherited](../006-007-controls.md) |


## Edge cases and acceptance

Each feature check is a mandatory supplemental test. Preserve the existing baseline.

| Case | Gate | Exercise | Expected observation | Requirement |
| --- | --- | --- | --- | --- |
| WIZ-01 | Feature check | Round-trip known JSON in both directions. Omit a required field, add an unknown key, duplicate a site, use invalid ports and an unsupported schema. | The valid projection preserves IDs and revisions. Reject invalid inputs consistently on client and server. No secret survives projection. | FR-006-01 |
| WIZ-02 | Feature check | Simulate two editors, stale writes, a late save response, wrong owner and a restart during save. | Preserve the newest authorised draft. Report conflicts, deny another owner and never mutate active settings through autosave. | FR-006-02 |
| WIZ-03 | Feature check | Load a fresh fixture, an existing draft, a claimed appliance and a direct public URL. | Expose only valid actions. No public wizard, account takeover or reset of an active site. | FR-006-03 |
| WIZ-04 | Feature check | Test a single-use token, replay, expiry, disabled factor, revoked role and identity outage. Inspect browser storage and logs. | Access requires current grant and correct MFA. No weaker fallback, token replay or persisted secret. | FR-006-04 |
| WIZ-05 | Feature check | Use a healthy controlled peer, mismatch, denied destination, disallowed redirect and delayed reply after edit. | Only approved destinations are contacted. No arbitrary URL fetch. A green result belongs to the current inputs only. | FR-006-05 |
| WIZ-06 | Feature check | Use offline ACME doubles, wrong key, wrong hostname, incomplete chain, pending DNS and failed renewal. | Reject invalid pairs. Resume pending challenges. Preserve eligible certificates or close the route. Never expose the key. | FR-006-06 |
| WIZ-07 | Feature check | Select unavailable options, tamper with the request, expire an exception and remove approval before save. | No weakening, policy signing authority or unapproved override reaches the client. Explain affected settings. | FR-006-07 |
| WIZ-08 | Feature check | Edit then cancel an origin change. Repeat and save. Inspect the summary for a secret canary. | Cancel restores exactly the prior draft. Save updates the summary and invalidates affected checks. No secret is displayed. | FR-006-08 |
| WIZ-09 | Feature check | Inject failed, incomplete and current passes plus an applied revision still waiting for traffic. | Block activation on incomplete evidence. Distinguish applied from independently verified. No eighth numbered step. | FR-006-09 |
| WIZ-10 | Feature check | Record invocations for a valid change, validation failure, revision conflict under lock, interruption and post-switch failure. | No state mutation on refusal. Valid activation occurs once. Recover to an eligible version or isolate and audit the outcome. | FR-006-10 |
| WIZ-11 | Feature check | Exercise real HTTP with normal and expired grants, direct calls, missing anti-forgery evidence, repeated submit and lost response. | Deny before side effects, recover by operation ID, return field errors without internals and match one effective activation to one audit trail. | FR-006-11 |
| WIZ-12 | Feature check | Interrupt on each step. Change hostname after verification, use Back and Forward, reopen during activation and add another website. | Resume the earliest valid state. No skipped prerequisite, duplicate activation or repeated bootstrap. Preserve unaffected values. | FR-006-12 |
| WIZ-13 | Feature check | Check mobile drawer, keyboard focus, zoom, long labels, both themes, stopped API, blocked WebAssembly and lost identity. | No horizontal document overflow or orphan focus. Local guide and separate recovery routes work within their trust boundaries. Protection continues. | FR-006-13 |
| WIZ-14 | Feature check | Run allowed, marked synthetic denial and allowed again, inspect a collector outage and restore the prior configuration. | Each allowed write arrives once. Denial matches the expected rule with no dispatch, receipt or state change. Missing proof remains inconclusive. | FR-006-14 |


## Success criteria

- SC-006-01 — All eight views pass independently in both themes before the first sequence task starts.
- SC-006-02 — Every denied, invalid or stale submission produces zero activation calls. Retrying the same operation yields one effective activation.
- SC-006-03 — Complete initial setup, restart/resume, review/edit and rollback in Chromium. All specified widths fit without page-level sideways scrolling.

## Entities and assumptions

Installation → administrator proof → site draft → checked candidate → activation operation → observed revision. A draft belongs to a single authorised scope. Each edit invalidates dependent results. See the service contract for state transitions. Site-specific inputs must come from the operator. No sample value is a production default.
