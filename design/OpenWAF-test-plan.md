# CyberAus OpenWAF test plan

**Draft 0.3 · 21 December 2026 · Proposed tests, no live results**

The first demonstration should answer three questions. Can an authorised user still do their work? Can OpenWAF prevent a designated transaction from reaching a healthy origin? Can the team tell which component made the decision?

## 1. Test arrangement

Use the proposed Windows Server 2025 / IIS host and authenticated Goat web API as the reference origin. The protected and reference paths must reach the same build and backing state. Treat the Windows VM as a temporary test dependency. OpenWAF must still be deployable entirely on premises with an open-source runtime.

| Participant | Responsibility | Independent record |
| --- | --- | --- |
| Trex | Run a versioned case against the selected path. Send one request per intended transaction. | Case and request IDs, route, timings, response and any network error |
| OpenWAF | Apply the active policy and record the final action. | Ingress ID, site, policy digest, engine mode, rule ID, action and upstream dispatch result |
| IIS | Observe requests at the first point on the protected origin, including requests rejected before Goat. | Origin access record with correlation ID, status and time |
| Goat | Authenticate and authorise the operation. Hold the test state and record changes. | Instance ID, build, run ID, initial and final state, monotonic revision and handler invocation count |
| Independent verifier | Read protected records, check completeness and reconcile the result. | Verdict, supporting record IDs, missing observations and discrepancies |

Treat these as interface requirements. Confirm the actual API and logging fields before running. Use an isolated, disposable test deployment and a synthetic identity. Give the verifier separate read access. Keep reset and fixture administration on the test control path. If Goat is a single global state machine, serialise all state-changing runs. A reset must preserve earlier evidence.

### Modes

- **Comparison.** Only the isolated test harness can access the reference path. Use it for functional baselines and harmless state changes. The origin stays private. Do not expose a second public endpoint.
- **Deployment.** Remove the comparison exception. Verify that the normal client cannot contact the origin directly, including over each configured address family. Only the WAF and authorised management services may reach their respective origin services. Require a separate recorded result for this mode.
- **Production.** Retain read-only synthetic checks, approved test identities and operational telemetry. Keep deliberate failures, Goat mutations, changes to enforcement, load and restoration in the replica.

## 2. First executable scenario — Does the goat survive?

Use an existing harmless authenticated Goat operation that changes a test record from Alive to Eaten. If absent, add a test-only operation with those semantics. Give the test role permission to execute it. Configure a dedicated, narrowly scoped WAF test rule that denies only the marked synthetic transaction, with a fixed test rule ID and an agreed response such as 403. An otherwise identical unmarked transaction must be permitted. Disable caching and automatic retries for this operation.

Use a common run ID and a unique request ID per step. Replay the same business operation and intended authorisation across the two paths. Keep request IDs and fresh authentication material distinct. Use fresh scoped idempotency keys where required so a previous success cannot suppress a new operation.

| Step | Action | Required observation |
| --- | --- | --- |
| 1 | Start the verifier and read the instance through each path. | Same instance, release and state store. Confirm the active enforcement mode and policy digest. Verify that IIS and Goat record both positive controls. |
| 2 | Reset and confirm Alive. Submit the marked transaction on the private reference path. | Success, exactly one IIS request, one Goat invocation and one change to Eaten. No OpenWAF decision for this request. |
| 3 | Reset. Submit the unmarked equivalent through OpenWAF. | Successful allow, one origin request, one invocation and one change to Eaten. |
| 4 | Reset. Record Alive and the new revision. Start a fresh observation window. | Reset is acknowledged and the independent reader agrees. No concurrent changes. |
| 5 | Submit the marked transaction through OpenWAF. | Expected client denial and matching enforcing rule. No upstream dispatch. No IIS receipt or Goat invocation for that request. State and revision unchanged. |
| 6 | Immediately repeat the unmarked operation through OpenWAF. | An allowed transaction reaches the same origin exactly once and changes the state to Eaten. This brackets the denial with live controls. |
| 7 | Wait for evidence completion, reconcile, then reset. | All sources accounted for, no late delivery of the denied transaction and a final clean state. Keep the signed or access-protected record. |
| 8 | Switch to deployment mode and remove the private exception. | The protected workflow still works. The regular client cannot reach the origin. Record the effective restriction and independent denial evidence. |

**What this proves.** The enforcement and observation path worked for one known decision. Report this separately from the effectiveness of the shipped rule set. Never report coverage of a named vulnerability from a synthetic rule, a response code or an unchanged display.

### Verdict rules

1. A prohibited origin receipt, unexpected state change or unintended allow is a failure. Preserve affirmative failure evidence even when another observer is missing.
2. A 401, backend 403, proxy error, unrelated rule denial, connection timeout or stale read cannot satisfy the intended WAF decision. Record a failed expectation when attributable, otherwise mark it inconclusive.
3. Only infer absence from complete records. Require a successful origin observation before and after the decision. Wait for the declared maximum forwarding and log delivery delay, confirm collection through the end of the window and check for dropped records. Where a source provides no completeness guarantee, add a test-only receipt counter or synchronised capture. Missing completeness means inconclusive.
4. A broken fixture, identity, reset or runner is a test error. A missing mandatory case, inconclusive result or test error blocks acceptance. Save the original attempt before any retry.
5. Record the state immediately after step 5. The intended state after step 6 is Eaten. A single final screenshot cannot represent both assertions.

## 3. Product-specific test catalogue

P0 cases form the first pilot gate. P1 cases complete the release assessment for supported features. Conditional cases require an inventory-backed reason when excluded. Every row defines one test family. Parameterise by site, route, policy, supported protocol, address family and deployment profile where applicable.

### A. Prove the rig and policy decisions

| ID | Priority | Exercise | Pass condition |
| --- | --- | --- | --- |
| RIG-01 | P0 | Compare identity, baseline response and known state changes over both paths. | The same origin handles both. Reset clears only the named test state and preserves history. |
| RIG-02 | P0 | Point one fixture at a different replica, repeat a request ID and simulate a failed reset in separate runs. | The verifier rejects each invalid comparison. |
| RIG-03 | P0 | Withhold an origin record, delay a receipt and introduce a collection gap. | No false pass. Late affirmative evidence reopens the run and preserves the original decision. |
| RIG-04 | P0 | Supply a synthetic backend denial with the expected HTTP status and a separate case with an unavailable backend. | The verifier attributes the response to the correct component or declares the evidence incomplete. Neither counts as a WAF block. |
| WAF-01 | P0 | Execute the eight-step scenario above. | Each expected allow, denial, state transition and receipt count agrees. |
| WAF-02 | P0 | In the replica, run the same harmless fixture in detection-only mode, then restore enforcement. | Detection logs a match and the operation proceeds. Enforcement stops it. An enforcement-required profile refuses commissioning while detection-only. |
| WAF-03 | P0 | Load a missing, invalid or unapproved rules bundle into a candidate. | Candidate is rejected. The active policy digest and the original decisions remain unchanged. |
| WAF-04 | P0 | Apply a narrow synthetic exception for one test application. Compare two routes and two sites. Expire the exception. | Only the approved scope changes. Default enforcement returns at expiry without an unrelated outage. |
| WAF-05 | P1 | Run a pinned, reviewed, version-matched regression set for the selected WAF engine and shipped policies on a disposable replica. For compatible CRS implementations use go-ftw. | Record case, expected and actual action, matched policy and origin receipt per supported case. List unsupported cases and gaps explicitly. |
| WAF-06 | P1 | Compare allowable, over-limit and malformed synthetic documents under the declared body-handling policy. Use only supported formats. | Decisions match the declared size and parsing contract. A mandatory inspection failure cannot silently fall through as inspected. |
| WAF-07 | P1 | Use a controlled test quota and two synthetic clients where rate limiting is enabled. | One client reaches the declared limit, the other remains unaffected, and normal access resumes at the specified time. |

### B. Preserve application behaviour

| ID | Priority | Exercise | Pass condition |
| --- | --- | --- | --- |
| API-01 | P0 | Compare all documented Goat operations on the reference and protected paths with fresh fixtures. | Equivalent business responses, content types and side effects. Ignore only explicitly approved variable fields. |
| API-02 | P0 | Use anonymous, authorised, wrong-role, expired and revoked synthetic identities. | Only the intended roles succeed. Authentication failures remain distinguishable from WAF denials. No privilege is added by proxying. |
| API-03 | P0 | Run a normal write once, then interrupt delivery of its response in a replica. | No unapproved automatic replay or duplicate state change. Ambiguous delivery is reported honestly. |
| API-04 | P0 | Replay a maintained set of legitimate inputs including punctuation, Unicode, long descriptions and valid JSON. | Every critical transaction completes. Every unexpected denial is tied to a reproducible fixture and rule. |
| WEB-01 | P0 if UI | Use isolated Playwright Chromium contexts for login, authorised action, refresh, logout and a second user. | Correct rendered state and API result, no cross-user state, no broken assets or unintended sign-in loop. |
| WEB-02 | P1 | Compare redirects, paths, cookies, cache behaviour, compression and content types. | Public URLs remain correct. Private data stays isolated. No internal origin identifiers in responses. |
| WEB-03 | P1 if supported | Exercise agreed uploads, downloads, streaming or WebSockets using benign fixtures. | Content integrity, connection lifetime, protection limits and predictable termination match the feature contract. |

### C. Enforce the network boundary

| ID | Priority | Exercise | Pass condition |
| --- | --- | --- | --- |
| NET-01 | P0 | Run step 8 from the normal client and a separate authorised management location. Confirm the network policy decision. | Only declared paths work. A dead origin never counts as a successful restriction. |
| NET-02 | P0 | Compare listeners, published container ports and approved paths before and after restart. | The public zone exposes only the declared frontend. Administration, metrics, fixture controls and runtime sockets remain restricted. |
| NET-03 | P0 | Verify routing for each registered hostname, one unknown test hostname and two isolated applications. | Correct upstream and policy per site. Unknown hosts do not fall through to a protected application. |
| NET-04 | P0 | Verify the observed source identity and protocol at each configured proxy hop. | Only authorised upstream proxies supply trusted forwarding information. Audit records refer to the intended client. |
| TLS-01 | P0 | Validate frontend and configured upstream TLS independently. Include incorrect fixture identity, failed validation and certificate replacement. | Valid identities work, invalid identities fail according to policy and certificate change preserves protection. |
| NET-05 | P1 | On a clean deployment disable outbound internet connectivity and voluntary sharing. | Approved local service, management and logging remain functional. No mandatory cloud registration. Stale update intelligence is reported. |

### D. Operate and recover

| ID | Priority | Exercise | Pass condition |
| --- | --- | --- | --- |
| RES-01 | P0 | Stop the WAF or inspection dependency in the replica. | Mandatory routes deny safely or continue using a verified enforcing instance. No uninspected fallback to IIS. Recovery restores the expected decisions. |
| RES-02 | P0 | Stop and recover Goat independently of OpenWAF. | Controlled unavailable response, bounded retries, no false security-block claim and normal recovery. |
| RES-03 | P0 | Restart host and containers during ordinary traffic. | No public management exposure or startup interval with unprotected routing. Readiness follows active policy verification. |
| UPD-01 | P0 | Replace a policy with a signed candidate that blocks a required harmless workflow. | Functional regression stops promotion or restores an approved combination. Recheck both allow and deny after recovery. |
| UPD-02 | P1 | Interrupt an image or policy update. Exercise an incompatible release and a prohibited rollback candidate. | One coherent approved version survives or protected routes remain isolated. Events show actual active versions. |
| LOG-01 | P0 | Correlate an allow, denial, authentication failure, backend failure and configuration change across local and customer records. | Source, decision, actor, policy, time, target and outcome agree. Synthetic secrets stay out of ordinary logs and exported reports. |
| LOG-02 | P1 | Interrupt the customer collector with community sharing off. Exercise a bounded queue on a replica. | Enforcement continues, delivery failure is visible, recovered records reconcile, and no community events leave the system. |
| OPS-01 | P1 | Have an independent operator install from the published instructions and restore on a clean instance. | No private build inputs required. Recovered policy, site bindings and access restrictions pass the same checks. |
| PERF-01 | P1 | Measure the same seeded workload directly and through OpenWAF using comparable paths and controlled concurrency. | Report p50, p95, p99, throughput, errors, CPU and memory for both runs. Meet the agreed service budget and disclose differences in path or TLS cost. |
| PERF-02 | P1 | Run a bounded soak test on a replica. Include a normal policy reload and a short dependency interruption. | No sustained resource growth beyond budget, unbounded backlog, state leakage or loss of enforcement. |

### E. Management portal and offline documentation

Use a disposable Compose installation, a management client, an ordinary external client and synthetic roles. Include one UI service, one headless component and one optional extension.

| ID | Priority | Exercise | Pass condition |
| --- | --- | --- | --- |
| PORT-01 | P0 | Install, upgrade, remove and roll back the extension. Compare the cards and versions with independent installation records. | Every managed app appears exactly once. No removed component retains an active route. Headless entries open the local management procedure. |
| PORT-02 | P0 | Use Playwright Chromium without internet access. Follow Get started, Configuration, Implementation, Recovery and all three local guides per component. | Local links, assets and navigation work. External references are clearly identified and checked separately online. |
| PORT-03 | P0 | Exercise the approved management path, ordinary client path and management hostname on the public listener. Check both configured address families before and after restart. | Public and ordinary paths cannot serve the portal or admin interfaces. Only the authorised management path succeeds. |
| PORT-04 | P0 | Follow each native UI link with permitted and unprivileged identities, then access the destination directly. | Destination enforces permissions independently. Redirects and cookies remain scoped. No secrets or unapproved links appear in the site or logs. |
| PORT-05 | P0 | Stop management NGINX and repeat the protected allow and denial pair. Restart it and stop the WAF in the replica. | Application protection stays effective during a portal outage. Recovery documentation remains readable through management access during a WAF outage. |
| PORT-06 | P0 | Submit malformed inventory, a disallowed destination, a missing local guide and a synthetic secret in separate builds. | Each candidate fails validation. Prior documentation stays available and visibly versioned. Removed routes stay revoked. Include portal artefacts in SEC-01 through SEC-06. |
| PORT-07 | P1 | Have an independent operator use only the installer notes and portal to onboard a fixture site, verify enforcement, make a change and roll it back. | Operator completes each step and records the outcomes without private engineering notes. Log gaps as documentation defects. |

## 4. Automated execution and release decisions

- **Every change.** Unit-test route selection, policy precedence, exception expiry, configuration validation, redaction, correlation and verdict logic. Include negative fixtures for every failure classification. Use xUnit for .NET code.
- **Every candidate.** Run component and integration tests in a disposable environment. Use an API client for Goat transactions, Playwright Chromium for UI behaviour, Goss and system socket inspection for local state, and curl and OpenSSL for protocol and identity checks. Capture evidence separately from the candidate.
- **Scheduled Windows VM session.** Prepare fixtures, confirm clock synchronisation, run the comparison sequence, switch to deployment mode and verify isolation. Export sanitised evidence before teardown. If a required Windows session has not run, mark the candidate pending.
- **Commissioning and change.** Check the actual network, approved sites, effective policy, TLS, logs and synthetic workflows. Repeat after configuration changes and at least every six months when ISM-1037 applies. Repeat following material infrastructure changes.
- **Production monitoring.** Verify a safe read, policy freshness, required collector health and the independent observer heartbeat. A successful health URL says nothing about the last enforcement check. Keep the two timestamps visible.

### Mandatory final implementation work — release security

Assign SEC-01 through SEC-06 to the implementing agent for every release candidate. Generate actual implementation tasks, tests and CI jobs. Run them after the last code, policy, packaging or configuration change and before promotion. Keep this release check separate from periodic vulnerability management. Reuse inventory, advisory and activation evidence where it covers the same build. A report alone does not complete the work.

1. **SEC-01 · Freeze the candidate.** Produce `release-manifest.json` from a clean build. Include commit, lockfile hashes, build configuration, deployment profile, platform, final OCI and layer identities, runtime and extension versions, rendered configuration and rule digests. Generate an SBOM per platform with Syft. Include every shipped binary, browser bundle, installer and update or recovery package. Account for any unmanaged native components separately.
2. **SEC-02 · Inspect source and dependencies.** Run maintained open-source static security checks for each implementation language, secret detection with redacted output and direct and transitive dependency auditing. For .NET, enable security analysers and NuGet audit with `NuGetAuditMode=all` during restore. Check client-side dependencies separately where present. Review authorisation, untrusted input handling, privileged operations, error paths and log redaction against the project design. Record uncovered areas and review outcomes.
3. **SEC-03 · Inspect what will ship.** Scan each final image by immutable platform digest using Trivy with current advisory data. Include known vulnerabilities with no published fix. Check packaged files, deployment manifests, Dockerfiles and rendered configuration using the appropriate vulnerability, secrets and misconfiguration checks. Compare the SBOM with supported scanner coverage. Check actual listener bindings, privileges, mounts, policy enforcement and logging on a clean isolated installation. Inspect the Debian host when shipped. Obtain separate site evidence for customer-managed hosts. Reject missing components, scanner errors, stale feeds, unreviewed coverage gaps and unexpected empty reports.
4. **SEC-04 · Identify and repair.** Create one tracked finding per affected component and issue. Include advisory or rule ID, affected version or file, exposure, severity, affected variants, evidence, fix availability, responsible role and disposition. Check distribution backports against vendor records. Prioritise urgent exposure first and address every confirmed finding regardless of severity. Change the responsible source, package pin, base image, build recipe, rule or default configuration. Remove unused affected dependencies. For exposed credentials remove the source and coordinate revocation and rotation with the owner. Do not print secret values. A proposed fix, suppression or patched running container cannot close the task.
5. **SEC-05 · Rebuild and prove closure.** Add a safe regression assertion per defect or shared root cause. Demonstrate failure on a controlled defective fixture and success on the corrected build. Rebuild from versioned inputs, regenerate the inventory, repeat all candidate checks and rerun functional, security, upgrade and rollback tests. Reconcile original and new findings, including changed component IDs and transitive dependencies. Keep the original report, fix reference, test ID, new digest and confirming evidence. Repeat until the release criteria are met.
6. **SEC-06 · Enforce promotion.** Implement a repository-local verification command and a required CI job with identical decisions. Require complete current coverage, no untriaged or unresolved confirmed vulnerabilities, and all mandatory tests passing on the exact candidate. Never rebuild or swap a tag after approval. Compare the deployed digest with the approved digest. Preserve restricted raw evidence and publish only sanitised results. Reopen the issue on recurrence.

**If a fix is unavailable.** Try a supported replacement, removal or disabling the affected functionality, then recheck the outcome. If residual risk remains, keep the finding open and block automatic promotion. Record the exposure, interim treatment, owner and next review. Only an explicitly authorised release decision outside the automatic gate can accept residual risk. An implementing agent cannot approve its own exception. Distinguish evidenced false positives from accepted risks. Re-evaluate either when scope, version or evidence changes.

**Required output.** Produce a sanitised `security-findings.json`, `scan-coverage.json`, per-platform SBOM, test results and `release-decision.json` bound to the same candidate. Include tool versions, rules and advisory timestamps, expected and assessed targets, excluded scope with rationale, counts by disposition and references to before and after evidence. Keep private raw reports outside public artefacts.

**Test the gate.** Use synthetic scanner reports for a known issue, a finding without a fix, a stale feed, an omitted platform, a failed scanner, a changed digest and a suppressed finding. Each case must independently stop automatic promotion. A fully covered corrected fixture passes. Removing the original finding by shrinking coverage must fail.

Tool references — [Trivy image scanning](https://trivy.dev/docs/latest/target/container_image/) and [NuGet auditing](https://learn.microsoft.com/en-us/nuget/concepts/auditing-packages).


### OpenWAF release checks

| ID | Priority | Exercise | Pass condition |
| --- | --- | --- | --- |
| SEC-01 | P0 | Compare shipped management NGINX, generated site, proxy, WAF engine, rules, plugins, management app, updater and recovery components to the manifest. | Every shipped variant has a matching digest and inventory. Goat and Trex stay separate unless distributed. |
| SEC-02 | P0 | Check application source, configuration generator, update logic, dependencies and packaged browser code. | All required checks completed and findings reconciled. |
| SEC-03 | P0 | Scan release images and rendered deployment. Inspect actual service privileges, origin restrictions and management isolation on a disposable install. | Independent coverage record matches the release and no mandatory check is missing. |
| SEC-04 | P0 | Trace each confirmed finding through its source correction, including base images and third-party components. | Each correction persists through a clean build. Any remaining exposure blocks automatic release. |
| SEC-05 | P0 | Rescan and repeat the Goat allow/deny pair, false-positive corpus, origin isolation, startup and recovery tests. | All corrected findings have closure evidence. No mandatory regression or new unresolved issue remains. |
| SEC-06 | P0 | Exercise the negative gate fixtures and promote only the verified candidate. | Every defective fixture stops promotion. The passing deployment matches the approved image, configuration and rules. |


### Pilot and release criteria

Require current passing evidence for every applicable P0 family before the pilot and P0 plus applicable P1 families before supported release. Fail any forbidden origin delivery in a mandatory denial case, unexpected critical workflow rejection or public management exposure. Require the invalid-result fixtures to be classified correctly. An expected failure of a deliberately defective fixture is a pass for the verifier test only.

Record agreed test load, durations, performance limits, evidence freshness, delivery timeout and tolerated non-critical false-positive rate before measurement. Missing budgets leave the relevant assessment open. Use the first controlled run to establish a baseline if no data exists. Do not silently choose a passing threshold after seeing results.

Report legitimate requests incorrectly blocked divided by legitimate requests evaluated, and expected denials incorrectly forwarded divided by expected denials evaluated. Report inconclusive, excluded, unexecuted and unsupported cases separately, with reasons. Show sample sizes and cases by policy family. If no eligible cases ran, record no result. A synthetic verification rule never contributes to shipped-policy effectiveness metrics.

### Minimum evidence record

Store run ID, case ID, observer, request ID, mode, fixture revision, build and policy digests, origin identity, time range, expected and actual actions, expected and actual receipt counts, state revision before and after, completeness, verdict, reason and redacted evidence references. Keep the local records under operator control. A reviewer independent of the WAF implementation should reproduce the first scenario from the evidence.

### Relationship to the shared appliance tests

Reuse the CyberAus appliance suite for package maintenance, service identities, privileged access, host execution policy, backup, restoration and incident response. Link product tests to shared work where applicable. In particular use APP-10 and VUL-13 for release activation, LOG-10 through LOG-12 for audit delivery and BAK-12 for recovery. Keep OpenWAF case IDs separate from shared task IDs in the result schema.

## References

- [ASD ISM guidance for gateways](https://www.cyber.gov.au/ism/2026-12/guidelines-for-gateways) — selected controls ISM-1037 and ISM-1862.
- [OWASP Core Rule Set testing](https://coreruleset.org/docs/development/testing/) — engine-specific regression when applicable.
- [Playwright browser contexts](https://playwright.dev/docs/browser-contexts) — test isolation.
