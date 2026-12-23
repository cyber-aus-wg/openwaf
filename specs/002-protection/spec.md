# 002 · Web application protection · Specification

OpenWAF · 21 December 2026 · Gateway engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

## Outcome and scope

An application owner can publish a site, keep legitimate transactions working and prove which requests reached a healthy origin.

Own the public NGINX configuration, ModSecurity-nginx connector, libModSecurity 3, OWASP CRS 4.25.x LTS and CyberAus inbound policy. Own the comparison contract and provide the independent verifier with the observations it needs. 001 owns network publication. 005 owns promotion.

The source is the 21 December 2026 OpenWAF design, sections “Feature Decomposition”, “Functional requirements” (002), “Runtime requirements” and “Test requirements”. [Local principles](constitution-part.md) apply. Story priorities order development within this feature. They do not waive any release gate.

## User stories

### US1 · Publish a site without changing its behaviour · P1

Reachability, TLS identity and ordinary application semantics are prerequisites for a useful WAF.

**Independent test** — Exercise two fixture hosts with distinct origins and certificates through a running gateway.


| Given | When | Then |
| --- | --- | --- |
| Two registered hostnames | the client addresses each and then an unregistered hostname | only each registered site reaches its own origin under its own policy |
| A valid public certificate but an incorrect upstream identity | a request is made | the gateway rejects the connection before the application receives a request |


**SC-002-01** — Preserve the agreed outcome of every critical legitimate workflow. Require exactly one intended change for each successful write and zero cross-site dispatches. The result requires every applicable expected observation for `NET-03`, `NET-04`, `WEB-02`, `TLS-01`, `API-01`, `API-02`, `WEB-01`, `WEB-03`, `API-03`, `RES-02`.

### US2 · Enforce and change a policy safely · P2

Site-specific exceptions and updates must preserve inspection.

**Independent test** — Exercise normal, marked and authorised exception cases in a disposable replica, including expiry and an invalid candidate.


| Given | When | Then |
| --- | --- | --- |
| An expiring exception limited to one route and rule | the clock crosses expiry | only the approved scope changes and normal enforcement returns without affecting a second site |
| A missing engine, stale candidate or invalid bundle | the deployment attempts activation | the verified combination remains active or the protected route stays isolated |


**SC-002-02** — Obtain the expected rule ID and zero origin receipts for each mandatory denial. Keep the prior site digest on every rejected change. The result requires every applicable expected observation for `WAF-03`, `SITE-01`, `WAF-01`, `WAF-02`, `RES-01`, `WAF-04`, `WAF-06`, `WAF-07`.

### US3 · Obtain an independent verdict · P3

A misleading HTTP response could otherwise be reported as successful protection.

**Independent test** — The independent verifier first consumes labelled receipts including missing and late records, then uses the live two-path rig.


| Given | When | Then |
| --- | --- | --- |
| An unmarked successful control on either side of the marked denial | the verifier reconciles a complete observation window | the expected rule and no dispatch, receipt or mutation are all required |
| A synthetic backend 403 or a lost observer | the verifier assesses the result | neither case counts as a WAF block and affirmative failure evidence takes priority |


**SC-002-03** — Correctly classify every defective verifier fixture, complete all eight steps and meet the pre-agreed workload and accuracy budgets. The result requires every applicable expected observation for `RIG-01`, `RIG-02`, `WAF-01`, `RIG-03`, `RIG-04`, `WAF-05`, `API-04`, `PERF-01`, `PERF-02`.

## Functional requirements

Each row is mandatory in its applicable profile. The work items have independent operator and verification tasks in [the backlog](tasks.md).

| Requirement | Story | Required behaviour | Cases | Control work |
| --- | --- | --- | --- | --- |
| FR-002-01 | US1 | Own the complete site definition. Reject missing or conflicting mappings, unknown hosts and untrusted forwarded identities. Check headers, errors, DNS and redirects for private origin disclosure. | NET-03, NET-04, WEB-02 | — |
| FR-002-02 | US1 | Validate both TLS legs, approved protocols, hostname, chain, trust, lifetime, renewal and replacement. Keep unverified connections closed. | TLS-01 | — |
| FR-002-03 | US1 | Preserve authorised responses, session separation, redirects, cookies, cache policy, content types, compression and agreed transfer modes. Do not grant additional application permissions. | API-01, API-02, WEB-01, WEB-02, WEB-03 | — |
| FR-002-04 | US1 | Prevent unintended write replay on transport failure. Report ambiguity when delivery is uncertain. Distinguish origin outage from inspection failure. | API-03, RES-02 | — |
| FR-002-05 | US2 | Activate only approved signed policy revisions. Validate the expected current revision and reject invalid signatures, missing rules and stale concurrent edits. | WAF-03, SITE-01 | — |
| FR-002-06 | US2 | Enforce requests before dispatch. Refuse commissioning in detection mode. Retain inspection on reload or refuse the protected route. Log rule, mode, digest and dispatch. | WAF-01, WAF-02, RES-01 | — |
| FR-002-07 | US2 | Apply a scoped exception only for its approved site, route, rule and lifetime. Retest the ordinary case and both sites at expiry. | WAF-04 | — |
| FR-002-08 | US2 | Align proxy and engine limits, reject over-limit bodies and enforce supported parsing. Where enabled, isolate rate limits by intended client and confirm recovery. | WAF-06, WAF-07 | — |
| FR-002-09 | US3 | Bind the comparison to one IIS instance, build and state store. Reconcile run, request, reset and invocation identity and reject mismatches. | RIG-01, RIG-02, WAF-01 | — |
| FR-002-10 | US3 | Distinguish actual denial, backend error, incomplete evidence and fixture error. Preserve original decisions, deadlines and late corrections. | RIG-03, RIG-04 | — |
| FR-002-11 | US3 | Test legitimate traffic independently of the marker. Run version-matched go-ftw cases and report coverage, sample sizes and incorrect decisions by policy family. | WAF-05, API-04 | — |
| FR-002-12 | US3 | Compare direct and protected workloads and bounded soak behaviour against agreed budgets. Report latency percentiles, throughput, errors, CPU, memory, queue and recovery outcomes. | PERF-01, PERF-02 | — |


## Information exchanged

| Concept | Required fields | Responsibility |
| --- | --- | --- |
| Site and origin | Public hostname, certificate reference, upstream address and identity, trusted proxies, limits, timeouts and policy reference | 002 resolves the hostname to the intended origin and active policy together. |
| Policy and exception | Rule bundle and digest, revision, mode, rule identifier, exception scope and expiry | 002 validates a change against its site. 005 uses the same validation before activation. |
| Decision and audit event | Event and correlation identifiers, time, client or actor, site or target, active revision, action and outcome. Include rule, mode, policy digest and dispatch result for inspection decisions. | 004 correlates events from the gateway, administrator and updater with customer collector receipts. |
| Verification result | Run, case and request IDs, observer, expected and actual decisions, receipts, state revisions, completeness, verdict and evidence references | The independent verifier joins observations for the same request and preserves contradictory or missing evidence. |


## Edge cases and acceptance

Include a wrong upstream identity, a stale site change, duplicate IDs and incomplete origin receipts. Verify a positive control before interpreting a negative response. Use separate client, gateway, IIS and Goat records. Verify the same healthy instance before and after the decision. The independent verifier owns RIG-01–04 and adjudicates WAF-01. Follow the [test contract](../acceptance.md) for timing, evidence, cleanup and failure classification. Feature checks supplement the original P0 and P1 families. Record them against the associated requirement.

| Case | Gate | Exercise | Required result | Requirements |
| --- | --- | --- | --- | --- |
| RIG-01 | P0 | Compare identity, baseline response and known state changes over both paths. | The same origin handles both. Reset clears only the named test state and preserves history. | FR-002-09 |
| RIG-02 | P0 | Point one fixture at a different replica, repeat a request ID and simulate a failed reset in separate runs. | The verifier rejects each invalid comparison. | FR-002-09 |
| RIG-03 | P0 | Withhold an origin record, delay a receipt and introduce a collection gap. | No false pass. Late affirmative evidence reopens the run and preserves the original decision. | FR-002-10 |
| RIG-04 | P0 | Supply a synthetic backend denial with the expected HTTP status and a separate case with an unavailable backend. | The verifier attributes the response to the correct component or declares the evidence incomplete. Neither counts as a WAF block. | FR-002-10 |
| WAF-01 | P0 | Execute the eight-step WAF-01 protocol in the protection plan. | Each expected allow, denial, state transition and receipt count agrees. | FR-002-06, FR-002-09 |
| WAF-02 | P0 | In the replica, run the same harmless fixture in detection-only mode, then restore enforcement. | Detection logs a match and the operation proceeds. Enforcement stops it. An enforcement-required profile refuses commissioning while detection-only. | FR-002-06 |
| WAF-03 | P0 | Load a missing, invalid or unapproved rules bundle into a candidate. | Candidate is rejected. The active policy digest and the original decisions remain unchanged. | FR-002-05 |
| WAF-04 | P0 | Apply a narrow synthetic exception for one test application. Compare two routes and two sites. Expire the exception. | Only the approved scope changes. Default enforcement returns at expiry without an unrelated outage. | FR-002-07 |
| WAF-05 | P1 | Run a pinned, reviewed, version-matched regression set for the selected WAF engine and shipped policies on a disposable replica. For compatible CRS implementations use go-ftw. | Record case, expected and actual action, matched policy and origin receipt per supported case. List unsupported cases and gaps explicitly. | FR-002-11 |
| WAF-06 | P1 | Compare allowable, over-limit and malformed synthetic documents under the declared body-handling policy. Use only supported formats. | Decisions match the declared size and parsing contract. A mandatory inspection failure cannot silently fall through as inspected. | FR-002-08 |
| WAF-07 | P1 | Use a controlled test quota and two synthetic clients where rate limiting is enabled. | One client reaches the declared limit, the other remains unaffected, and normal access resumes at the specified time. | FR-002-08 |
| API-01 | P0 | Compare all documented Goat operations on the reference and protected paths with fresh fixtures. | Equivalent business responses, content types and side effects. Ignore only explicitly approved variable fields. | FR-002-03 |
| API-02 | P0 | Use anonymous, authorised, wrong-role, expired and revoked synthetic identities. | Only the intended roles succeed. Authentication failures remain distinguishable from WAF denials. No privilege is added by proxying. | FR-002-03 |
| API-03 | P0 | Run a normal write once, then interrupt delivery of its response in a replica. | No unapproved automatic replay or duplicate state change. Ambiguous delivery is reported honestly. | FR-002-04 |
| API-04 | P0 | Replay a maintained set of legitimate inputs including punctuation, Unicode, long descriptions and valid JSON. | Every critical transaction completes. Every unexpected denial is tied to a reproducible fixture and rule. | FR-002-11 |
| WEB-01 | P0 if UI | Use isolated Playwright Chromium contexts for login, authorised action, refresh, logout and a second user. | Correct rendered state and API result, no cross-user state, no broken assets or unintended sign-in loop. | FR-002-03 |
| WEB-02 | P1 | Compare redirects, paths, cookies, cache behaviour, compression and content types. | Public URLs remain correct. Private data stays isolated. No internal origin identifiers in responses. | FR-002-01, FR-002-03 |
| WEB-03 | P1 if supported | Exercise agreed uploads, downloads, streaming or WebSockets using benign fixtures. | Content integrity, connection lifetime, protection limits and predictable termination match the feature contract. | FR-002-03 |
| NET-03 | P0 | Verify routing for each registered hostname, one unknown test hostname and two isolated applications. | Correct upstream and policy per site. Unknown hosts do not fall through to a protected application. | FR-002-01 |
| NET-04 | P0 | Verify the observed source identity and protocol at each configured proxy hop. | Only authorised upstream proxies supply trusted forwarding information. Audit records refer to the intended client. | FR-002-01 |
| TLS-01 | P0 | Validate frontend and configured upstream TLS independently. Include incorrect fixture identity, failed validation and certificate replacement. | Valid identities work, invalid identities fail according to policy and certificate change preserves protection. | FR-002-02 |
| RES-01 | P0 | Stop the WAF or inspection dependency in the replica. | Mandatory routes deny safely or continue using a verified enforcing instance. No uninspected fallback to IIS. Recovery restores the expected decisions. | FR-002-06 |
| RES-02 | P0 | Stop and recover Goat independently of OpenWAF. | Controlled unavailable response, bounded retries, no false security-block claim and normal recovery. | FR-002-04 |
| PERF-01 | P1 | Measure the same seeded workload directly and through OpenWAF using comparable paths and controlled concurrency. | Report p50, p95, p99, throughput, errors, CPU and memory for both runs. Meet the agreed service budget and disclose differences in path or TLS cost. | FR-002-12 |
| PERF-02 | P1 | Run a bounded soak test on a replica. Include a normal policy reload and a short dependency interruption. | No sustained resource growth beyond budget, unbounded backlog, state leakage or loss of enforcement. | FR-002-12 |
| SITE-01 | Feature check | Stage an older editor revision after another change has activated. Verify an approved edit against the current revision as the positive control. | Reject the stale write without altering either the active site or its policy. Report the conflict to the caller. | FR-002-05 |


Use the [eight-step protocol](plan.md) for WAF-01. A synthetic test rule only establishes that the enforcement path works. Report shipped-rule results separately.

## Assumptions and dependencies

001 provides addresses and readiness controls. 004 defines event fields. 005 supplies the signed candidate and observed active revision. Use a local healthy origin and synthetic receipts until independent IIS observations exist.

The application owner sets real names, expected certificate identity, trusted hops, body and rate limits, timeouts, supported transfers and critical workflows. Agree load, resource budgets, tolerated non-critical denials and observation delay before measuring. Missing budgets leave the related result pending.

The first independent result is a controlled development milestone. Product and site acceptance require the integrated observations in the [plan](plan.md), [backlog](tasks.md) and [review checklist](checklist.md).

**Registered features** — 006 validates its candidates here (FR-006-07, FR-006-10; WIZ-07, WIZ-10). 007 uses the same site contract and gateway in every variant (FR-007-02, FR-007-08; DCK-02, DCK-08). These [006](../006-wizard/spec.md) and [007](../007-docker/spec.md) features are governed by the [006/007 amendment](../../design/constitution-amendment-006-007.md).
