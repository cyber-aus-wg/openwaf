# 107 · Setup API and operator sequence

**MVP · 25 December 2026 · Planned**

**Requires** · [103 · Private sign-in and grants](../103-identity/spec.md), [106 · Host isolation and activation](../106-host/spec.md)

## Problem and scope

An administrator must be able to move past Website, resume an interrupted edit and know whether the reviewed configuration took effect. A draft is never active state. Rebase is explicit. All configuration operations require current destination authority. Every browser check is advisory.

**Information exchanged** · Scoped draft, capability, ETag, certificate handle, validation result, immutable candidate, operation ID, masked summary.

**Limit** · Existing wire layouts remain authoritative. Connected browser acceptance uses approved values. Unavailable methods stay unavailable.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Connect the private operations · P1

**OW-107-01** · An administrator can create, conditionally update, rebase, validate and submit the same scoped draft from the private listener.

**Adverse case** · An expired grant, cross-site edit, forged identity, cross-origin write or repeated operation with changed content cannot mutate state.

**Independent acceptance** · Run in-process HTTP assertions for call order and real private stack tests for current sessions, rejection and recovery. Confirm 400, 401, 403, 422 and 503 outcomes at their respective boundaries. Verify the actor is derived at the destination.

**Inherited obligations** · FR-006-11.

### US2 · Reuse the wizard cards · P2

**OW-107-02** · An administrator can complete Welcome, Administrator, Website, Certificate, Protection, Review and Verification, then read Completion outside the seven steps.

**Adverse case** · Unavailable signed limits, failed origin identity, changed certificate method or an expired validation must block advancement without clearing unrelated fields.

**Independent acceptance** · Run isolated Chromium at 390 and 1280 CSS pixels. Confirm actual field updates and disabled actions, no secrets in browser persistence and no activation on a validation-only action.

**Inherited obligations** · FR-006-03, FR-006-04, FR-006-05, FR-006-06, FR-006-07, FR-006-08, FR-006-09.

### US3 · Complete the private sequence · P2

**OW-107-03** · An operator can resume the earliest valid step, edit from Review and recover an outstanding operation after reload.

**Adverse case** · A lost response, stale tab, back navigation or repeated bootstrap cannot republish the same candidate.

**Independent acceptance** · Run the published WASM and API on a disposable stack through Website and the rest of the sequence. Confirm one submit, subsequent polling and the independent final observation. Leave full responsive and guide acceptance to 114.

**Inherited obligations** · FR-006-12.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-006-11 | Expose thin private Minimal API handlers over tested services. Enforce current grants, input validation, CSRF controls, idempotency and audit correlation. | WIZ-11 |
| FR-006-03 | Welcome offers new or resumable setup. Restrict bootstrap to the approved management path and one installation. | WIZ-03 |
| FR-006-04 | Use Authelia for administrator identity and verified password plus WebAuthn. Confirm trust, recovery and fresh login before management operations. | WIZ-04 |
| FR-006-05 | Collect public hostname, approved HTTPS origin, expected identity, port, trust, supported application and limits. Restrict server-side checks to authorised targets. | WIZ-05 |
| FR-006-06 | Separate management trust from public TLS. Provision via approved ACME, import, stored reference or explicit private trust. Never silently switch public trust modes. | WIZ-06 |
| FR-006-07 | Offer Standard blocking by default. Only expose supported profiles, signed approved limits and scoped expiring exceptions. | WIZ-07 |
| FR-006-08 | Derive Review from the draft. Allow field-specific Edit, Save and Cancel, and show changes without sensitive values. | WIZ-08 |
| FR-006-09 | Show separate validation progress, failure details, retry and explicit activation. Model the outcome outside the seven numbered steps. | WIZ-09 |
| FR-006-12 | Sequence the independently tested views using one authorised draft. Support deep links, browser navigation, refresh, Save and exit, review edits and subsequent websites. | WIZ-12 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| WIZ-11 | Exercise real HTTP with normal and expired grants, direct calls, missing anti-forgery evidence, repeated submit and lost response. | Deny before side effects, recover by operation ID, return field errors without internals and match one effective activation to one audit trail. |
| WIZ-03 | Load a fresh fixture, an existing draft, a claimed appliance and a direct public URL. | Expose only valid actions. No public wizard, account takeover or reset of an active site. |
| WIZ-04 | Test a single-use token, replay, expiry, disabled factor, revoked role and identity outage. Inspect browser storage and logs. | Access requires current grant and correct MFA. No weaker fallback, token replay or persisted secret. |
| WIZ-05 | Use a healthy controlled peer, mismatch, denied destination, disallowed redirect and delayed reply after edit. | Only approved destinations are contacted. No arbitrary URL fetch. A green result belongs to the current inputs only. |
| WIZ-06 | Use offline ACME doubles, wrong key, wrong hostname, incomplete chain, pending DNS and failed renewal. | Reject invalid pairs. Resume pending challenges. Preserve eligible certificates or close the route. Never expose the key. |
| WIZ-07 | Select unavailable options, tamper with the request, expire an exception and remove approval before save. | No weakening, policy signing authority or unapproved override reaches the client. Explain affected settings. |
| WIZ-08 | Edit then cancel an origin change. Repeat and save. Inspect the summary for a secret canary. | Cancel restores exactly the prior draft. Save updates the summary and invalidates affected checks. No secret is displayed. |
| WIZ-09 | Inject failed, incomplete and current passes plus an applied revision still waiting for traffic. | Block activation on incomplete evidence. Distinguish applied from independently verified. No eighth numbered step. |
| WIZ-12 | Interrupt on each step. Change hostname after verification, use Back and Forward, reopen during activation and add another website. | Resume the earliest valid state. No skipped prerequisite, duplicate activation or repeated bootstrap. Preserve unaffected values. |

## Success criteria

**SC-107-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-107-02** · Hand over the following reproducible output to the next consumer. Private API contract, eight isolated card results and evidence from one connected sequence.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
