# 102 · Gateway and site validation

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

## Problem and scope

An application owner needs the intended hostname, origin, TLS identity and enforcing policy to change as one unit without disrupting ordinary transactions. No uninspected fallback. Origin dispatch and business receipt are separate observations. Only the host may publish a validated change.

**Information exchanged** · Site, hostname, origin address, TLS trust reference, signed policy bundle, approved limits, exception, candidate digest.

**Limit** · Use disposable gateway fixtures and an independent origin. The full reference application and changed rule corpus belong to 116.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Bind a site and preserve normal traffic · P1

**OW-102-01** · A configured site preserves authorised writes, response headers, cookies and upstream identity through its declared route.

**Adverse case** · An unknown hostname, conflicting binding, incorrect certificate or ambiguous write outcome must never select a fallback site or cause automatic replay.

**Independent acceptance** · Compare a direct fixture and the gateway against the same isolated application state. Observe write counts and browser state, including a lost response and origin outage.

**Inherited obligations** · FR-002-01, FR-002-02, FR-002-03, FR-002-04.

### US2 · Validate and reject policy changes · P2

**OW-102-02** · A site owner can review a candidate and identify the exact policy, mode, digest and signed bounds to be enforced.

**Adverse case** · A stale base, unsigned limits, invalid bundle, expired exception or inspection failure leaves the previous candidate effective or the route closed.

**Independent acceptance** · Compare allow, rejection and follow-up control receipts on a disposable gateway. Distinguish synthetic marker evidence from shipped policy measurements. Confirm no hidden release or Docker authority.

**Inherited obligations** · FR-002-05, FR-002-06, FR-002-07, FR-002-08.

### US3 · Qualify the runtime image · P2

**OW-102-03** · The installer can identify one supported Alpine gateway with its actual versions, modules, effective restrictions and readiness probe.

**Adverse case** · A missing readiness client, unreadable required directory, invalid certificate or incompatible image cannot pass via a check for a method name or Compose text.

**Independent acceptance** · Record real health transitions, effective identity and permissions, loaded module and rules, listener state and independent request observations before and after restart.

**Inherited obligations** · FR-009-05, FR-009-06.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-002-01 | Own the complete site definition. Reject missing or conflicting mappings, unknown hosts and untrusted forwarded identities. Check headers, errors, DNS and redirects for private origin disclosure. | NET-03, NET-04, WEB-02 |
| FR-002-02 | Validate both TLS legs, approved protocols, hostname, chain, trust, lifetime, renewal and replacement. Keep unverified connections closed. | TLS-01 |
| FR-002-03 | Preserve authorised responses, session separation, redirects, cookies, cache policy, content types, compression and agreed transfer modes. Do not grant additional application permissions. | API-01, API-02, WEB-01, WEB-02, WEB-03 |
| FR-002-04 | Prevent unintended write replay on transport failure. Report ambiguity when delivery is uncertain. Distinguish origin outage from inspection failure. | API-03, RES-02 |
| FR-002-05 | Activate only approved signed policy revisions. Validate the expected current revision and reject invalid signatures, missing rules and stale concurrent edits. | WAF-03, SITE-01 |
| FR-002-06 | Enforce requests before dispatch. Refuse commissioning in detection mode. Retain inspection on reload or refuse the protected route. Log rule, mode, digest and dispatch. | WAF-01, WAF-02, RES-01 |
| FR-002-07 | Apply a scoped exception only for its approved site, route, rule and lifetime. Retest the ordinary case and both sites at expiry. | WAF-04 |
| FR-002-08 | Align proxy and engine limits, reject over-limit bodies and enforce supported parsing. Where enabled, isolate rate limits by intended client and confirm recovery. | WAF-06, WAF-07 |
| FR-009-05 | Use a supported Alpine-based NGINX, ModSecurity-nginx, libModSecurity 3 and approved CRS 4.25.x LTS gateway pinned by digest per platform across all variants. Retain Debian 13 host responsibilities. First release: linux/amd64 only (review.md Q8b). The Alpine release is the newest stable release with at least 12 months of vendor support remaining on the build day, pinned by digest and recorded in the release manifest; a release with under six months remaining fails the check (review.md Q8c). | CON-05 |
| FR-009-06 | Preserve direct NGINX startup, unprivileged execution, read-only root, bounded writable paths, dropped capabilities, no new privileges, approved bindings, TLS and readiness. | CON-06 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| NET-03 | Verify routing for each registered hostname, one unknown test hostname and two isolated applications. | Correct upstream and policy per site. Unknown hosts do not fall through to a protected application. |
| NET-04 | Verify the observed source identity and protocol at each configured proxy hop. | Only authorised upstream proxies supply trusted forwarding information. Audit records refer to the intended client. |
| WEB-02 | Compare redirects, paths, cookies, cache behaviour, compression and content types. | Public URLs remain correct. Private data stays isolated. No internal origin identifiers in responses. |
| TLS-01 | Validate frontend and configured upstream TLS independently. Include incorrect fixture identity, failed validation and certificate replacement. | Valid identities work, invalid identities fail according to policy and certificate change preserves protection. |
| API-01 | Compare all documented Goat operations on the reference and protected paths with fresh fixtures. | Equivalent business responses, content types and side effects. Ignore only explicitly approved variable fields. |
| API-02 | Use anonymous, authorised, wrong-role, expired and revoked synthetic identities. | Only the intended roles succeed. Authentication failures remain distinguishable from WAF denials. No privilege is added by proxying. |
| WEB-01 | Use isolated Playwright Chromium contexts for login, authorised action, refresh, logout and a second user. | Correct rendered state and API result, no cross-user state, no broken assets or unintended sign-in loop. |
| WEB-03 | Exercise agreed uploads, downloads, streaming or WebSockets using benign fixtures. | Content integrity, connection lifetime, protection limits and predictable termination match the feature contract. |
| API-03 | Run a normal write once, then interrupt delivery of its response in a replica. | No unapproved automatic replay or duplicate state change. Ambiguous delivery is reported honestly. |
| RES-02 | Stop and recover Goat independently of OpenWAF. | Controlled unavailable response, bounded retries, no false security-block claim and normal recovery. |
| WAF-03 | Load a missing, invalid or unapproved rules bundle into a candidate. | Candidate is rejected. The active policy digest and the original decisions remain unchanged. |
| SITE-01 | Stage an older editor revision after another change has activated. Verify an approved edit against the current revision as the positive control. | Reject the stale write without altering either the active site or its policy. Report the conflict to the caller. |
| WAF-01 | Execute the eight-step WAF-01 protocol in the protection plan. | Each expected allow, denial, state transition and receipt count agrees. |
| WAF-02 | In the replica, run the same harmless fixture in detection-only mode, then restore enforcement. | Detection logs a match and the operation proceeds. Enforcement stops it. An enforcement-required profile refuses commissioning while detection-only. |
| RES-01 | Stop the WAF or inspection dependency in the replica. | Mandatory routes deny safely or continue using a verified enforcing instance. No uninspected fallback to IIS. Recovery restores the expected decisions. |
| WAF-04 | Apply a narrow synthetic exception for one test application. Compare two routes and two sites. Expire the exception. | Only the approved scope changes. Default enforcement returns at expiry without an unrelated outage. |
| WAF-06 | Compare allowable, over-limit and malformed synthetic documents under the declared body-handling policy. Use only supported formats. | Decisions match the declared size and parsing contract. A mandatory inspection failure cannot silently fall through as inspected. |
| WAF-07 | Use a controlled test quota and two synthetic clients where rate limiting is enabled. | One client reaches the declared limit, the other remains unaffected, and normal access resumes at the specified time. |
| CON-05 | Select an unsupported Alpine release, wrong platform, missing module and incompatible CRS release in turn. | Reject every incompatible combination. Record observed version and module identity for the valid running candidate. |
| CON-06 | Run under the current restrictions. Remove the readiness client, deny a required directory and break a test certificate separately. | Readiness fails truthfully without loosening privileges. No default route or uninspected forwarding during restart or failure. |

## Success criteria

**SC-102-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-102-02** · Hand over the following reproducible output to the next consumer. Reusable C# site validator, known gateway digest, approved fixture and independent decision records.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
