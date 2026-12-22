# 002 · Web application protection · Implementation plan

OpenWAF · 21 December 2026 · Gateway engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

## First result

Use a healthy local fixture. Show allow, denial and allow. Reject an invalid candidate, then confirm the previous digest and decisions. Repeat with the real packaged service.

## Design and interfaces

Verify the NGINX image, connector, library and rules as a combination under Compose. Render each site into an isolated candidate. Validate syntax, trust, intended decisions, legitimate traffic and active revision before switching. Share the validator with 005. Record versions even when only one component changes.

**Proposed repository targets** — `deploy/gateway/` for the service fragment and renderer, `policies/gateway/` for reviewed rules and exceptions, `tests/protection/` for contracts and regressions, `tests/verification/` for the independently maintained verdict checks.

**Inputs** — 001 provides addresses and readiness controls. 004 defines event fields. 005 supplies the signed candidate and observed active revision. Use a local healthy origin and synthetic receipts until independent IIS observations exist.

**Outputs** — Return validation results, effective policy digest and readiness to 001 and 005. Emit decisions to 004. Supply the supported-site contract and change examples to 003.

**State and migration** — Persist approved site and policy revisions, digest, expiry and previous eligible set. Use certificate references. Keep raw matched data on restricted storage. Public evidence contains only sanitised references.

## Selected components

| Component | Settings and responsibility |
| --- | --- |
| NGINX OSS, ModSecurity-nginx and libModSecurity 3 | Use the upstream combined build to keep the dynamic module and NGINX binary aligned. Bind public HTTPS only to the service address. Run unprivileged. Reject unknown hosts and never proxy to an origin without the intended policy. |
| OWASP Core Rule Set 4.25.x LTS and versioned CyberAus policy | Use the matching LTS rule bundle, local signed policy revisions and site-scoped exceptions. Separate upstream rule updates from local policy changes. Re-run the compatibility and legitimate traffic suites for both. |


## Configuration lifecycle

Use the versioned declaration and approved manifest as inputs. Keep site secrets behind protected references. Validate types, ranges, relationships and schema versions before staging. Reject conflicting or unsupported settings. Store observed state separately. A site change must preserve mandatory controls and pass the same validation as installation.

| Group | Input, default and restriction | Activation, migration and recovery |
| --- | --- | --- |
| Site and origin | One approved mapping, identity, certificate reference, trusted hops and policy revision per site. No catch-all origin. | Render and validate together. Reload after checking the expected revision. Verify the active digest. |
| Limits and exceptions | Require owner-approved body, rate and time budgets. Declare exemptions by rule, site, route, reason, approver and expiry. | Revalidate on change and expiry. Restore normal policy at expiry even if the editor is unavailable. |
| Engine and certificates | Require aligned module, library and rules. Reject an incompatible build or expired trust. | Replace binaries as an eligible image. Validate certificate rotation and failed renewal without weakening identity checks. |


## Implementation sequence

| Story | Requirement range | Build in this order | Verification |
| --- | --- | --- | --- |
| US1 | FR-002-01 to FR-002-04 | Define and validate the site contract and trusted hops. Render explicit matching, header, upstream, body and retry policies. Include a cleanly rejected unknown host. Render per-site trust and expected server name. Check correct public and upstream identity, controlled failed replacement and continuity after rotation. Implement the application API and browser parity suite with synthetic roles. Verify actual writes and isolate sessions between users. | SC-002-01 |
| US2 | FR-002-05 to FR-002-08 | Separate CRS and local signed rules. Create an inert test-only marker with an agreed ID and response. Keep it outside production rules and metrics. Implement signature, scope, expiry, syntax, fixture and revision checks. Supply the same validation result to installation and updates. Supply a digest-bound Compose fragment, readiness, reduced privileges and policy logging. Test loss of inspection and recovery with no bypass. | SC-002-02 |
| US3 | FR-002-09 to FR-002-12 | Assign an independent verifier to implement the receipt contract, invalid-run fixtures and verdict precedence. Keep evidence access separate from the gateway. Integrate the agreed Trex and Goat operations. Schedule the isolated Windows session, verify clock and state, remove comparison access and export sanitised proof before teardown. Run the legitimate corpus, supported go-ftw set and k6 comparison and soak. Record unsupported cases and critical workflows separately. | SC-002-03 |


## Gateway settings

Start from `ghcr.io/coreruleset/modsecurity-crs:4.25-nginx-lts` for discovery. Resolve and verify the specific platform manifest before deployment. A moving tag alone cannot identify an approved build. Explicitly enable upstream certificate verification because the image defaults to it being off. Check the NGINX, connector, library and rule versions separately, even when the CRS version has not changed.

| Setting | Initial configuration | Verification |
| --- | --- | --- |
| Public listener | Publish the service IP on TCP 443 to the unprivileged container's TLS listener on 8443. Leave HTTP unpublished unless a deliberate redirect is required. | Only listed public sites respond. No public route reaches administration. |
| Upstream TLS | Set `PROXY_SSL_VERIFY=on`, `PROXY_SSL_SERVER_NAME=on` and `PROXY_SSL_CA_CERT_FILE` to the approved trust bundle. Set `proxy_ssl_name` explicitly to the expected origin DNS identity when using an address or upstream alias. | A trusted matching certificate succeeds. A wrong identity or untrusted chain prevents the HTTP transaction. Inspect the rendered NGINX configuration for every site. |
| Inspection | Set `MODSEC_RULE_ENGINE=On`, `MODSEC_REQ_BODY_ACCESS=On` and `MODSEC_REQ_BODY_LIMIT_ACTION=Reject`. Set size limits per application and align NGINX and engine limits. | Normal bodies pass, oversized bodies follow the declared rejection policy, and mandatory inspection never degrades to partial inspection. |
| Inbound policy | Start with `BLOCKING_PARANOIA=1`, `DETECTION_PARANOIA=1` and `ANOMALY_INBOUND=5`. Use `MODSEC_RESP_BODY_ACCESS=Off` for the initial inbound profile. | Record this as request protection. No response-body protection claim. Review legitimate traffic before increasing sensitivity. Use expiring exceptions scoped to the affected rule and route. |
| Evidence | Generate the request ID at the gateway. Bind ModSecurity transaction ID and the upstream request ID to that value. Record dispatch, site, revision, rule and outcome. Restrict raw audit data and allow-list fields before export. | Reconcile each transaction with the independent origin record. Check for secrets in matched data, URLs and audit messages as well as headers and bodies. |

The example site uses `www.example.com.au`, upstream `https://192.168.1.50:443`, profile `aspnet-framework`, blocking mode, policy `cyberaus-standard`, local certificates and local logging. Supply the actual origin certificate identity at commissioning. The example IP alone does not establish that identity.

## Independent verification

Use the proposed Windows Server 2025 / IIS host and authenticated Goat web API as the reference origin. The protected and reference paths must reach the same build and backing state. Treat the Windows VM as a temporary test dependency. OpenWAF must still be deployable entirely on premises with an open-source runtime.

| Participant | Responsibility | Independent record |
| --- | --- | --- |
| Trex | Run a versioned case against the selected path. Send one request per intended transaction. | Case and request IDs, route, timings, response and any network error |
| OpenWAF | Apply the active policy and record the final action. | Ingress ID, site, policy digest, engine mode, rule ID, action and upstream dispatch result |
| IIS | Observe requests at the first point on the protected origin, including requests rejected before Goat. | Origin access record with correlation ID, status and time |
| Goat | Authenticate and authorise the operation. Hold the test state and record changes. | Instance ID, build, run ID, initial and final state, monotonic revision and handler invocation count |
| Independent verifier | Read protected records, check completeness and reconcile the result. | Verdict, supporting record IDs, missing observations and discrepancies |

Treat these as interface requirements. Confirm the actual API and logging fields before running. Use an isolated, disposable test deployment and a synthetic identity. Give the verifier separate read access. Keep reset and fixture administration on the test control path. If Goat is a single global state machine, serialise all state-changing runs. A reset must preserve earlier evidence.

#### Modes

- **Comparison.** Only the isolated test harness can access the reference path. Use it for functional baselines and harmless state changes. The origin stays private. Do not expose a second public endpoint.
- **Deployment.** Remove the comparison exception. Verify that the normal client cannot contact the origin directly, including over each configured address family. Only the WAF and authorised management services may reach their respective origin services. Require a separate recorded result for this mode.
- **Production.** Retain read-only synthetic checks, approved test identities and operational telemetry. Keep deliberate failures, Goat mutations, changes to enforcement, load and restoration in the replica.

### WAF-01 — Does the goat survive?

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

#### Verdict rules

1. A prohibited origin receipt, unexpected state change or unintended allow is a failure. Preserve affirmative failure evidence even when another observer is missing.
2. A 401, backend 403, proxy error, unrelated rule denial, connection timeout or stale read cannot satisfy the intended WAF decision. Record a failed expectation when attributable, otherwise mark it inconclusive.
3. Only infer absence from complete records. Require a successful origin observation before and after the decision. Wait for the declared maximum forwarding and log delivery delay, confirm collection through the end of the window and check for dropped records. Where a source provides no completeness guarantee, add a test-only receipt counter or synchronised capture. Missing completeness means inconclusive.
4. A broken fixture, identity, reset or runner is a test error. A missing mandatory case, inconclusive result or test error blocks acceptance. Save the original attempt before any retry.
5. Record the state immediately after step 5. The intended state after step 6 is Eaten. A single final screenshot cannot represent both assertions.

### Shipped policy and performance

Use a go-ftw suite pinned to the selected CRS release on the replica. Keep unsupported cases visible. Compare the same legitimate workload, authentication, backing state and timings with k6 through both paths. Distinguish a synthetic enforcement check from shipped-rule effectiveness.

Agree load, durations, delivery delays, evidence freshness, resource ceilings, recovery objectives and tolerated non-critical false positives before assessment. Compare direct and protected latency at p50, p95 and p99, throughput, errors, CPU and memory. Report incorrect denials against legitimate requests and incorrectly forwarded requests against expected denials. Give sample sizes, unsupported cases and gaps. Exclude the synthetic rule from shipped-policy effectiveness results.

Require current passing evidence for every applicable P0 family before the pilot and P0 plus applicable P1 families before supported release. Fail any forbidden origin delivery in a mandatory denial case, unexpected critical workflow rejection or public management exposure. Require the invalid-result fixtures to be classified correctly. An expected failure of a deliberately defective fixture is a pass for the verifier test only.

Record agreed test load, durations, performance limits, evidence freshness, delivery timeout and tolerated non-critical false-positive rate before measurement. Missing budgets leave the relevant assessment open. Use the first controlled run to establish a baseline if no data exists. Do not silently choose a passing threshold after seeing results.

Report legitimate requests incorrectly blocked divided by legitimate requests evaluated, and expected denials incorrectly forwarded divided by expected denials evaluated. Report inconclusive, excluded, unexecuted and unsupported cases separately, with reasons. Show sample sizes and cases by policy family. If no eligible cases ran, record no result. A synthetic verification rule never contributes to shipped-policy effectiveness metrics.

## Integration and verification

Use pytest, curl, OpenSSL, dig, Playwright Chromium, go-ftw, k6 and independent IIS and Goat records. Exercise both installation profiles with a site, rule bundle, permitted and rejected revisions, independent request receipts and a test account. Include a wrong upstream identity, a stale site change, duplicate IDs and incomplete origin receipts. Use separate client, gateway, IIS and Goat records. Verify the same healthy instance before and after the decision. The independent verifier owns RIG-01–04 and adjudicates WAF-01.

Verify the customer hostname and origin identity, limits, route and client trust, normal workflow and independent decision evidence. Run fault and comparison cases only on the replica.

Record time, platform, actual revisions and result references against [each case](spec.md). Re-run affected checks after every correction. Apply the [shared evidence rules](../acceptance.md) and the [control assignments](../control-matrix.json).

## Constitution review

Keep site and policy validation under one owner. Use the packaged module and image. The independent verifier owns expectations and final adjudication. The design is consistent with the supplied project conventions and [feature principles](constitution-part.md). Recheck against the checkout before implementation and after integration. A planned test provides no evidence of execution.

## Commissioning inputs

**NEEDS CLARIFICATION** — The application owner sets real names, expected certificate identity, trusted hops, body and rate limits, timeouts, supported transfers and critical workflows. Agree load, resource budgets, tolerated non-critical denials and observation delay before measuring. Missing budgets leave the related result pending.

Use synthetic values in isolated fixtures. Record actual decisions under site custody. Never copy a fixture address or trust relationship into an installation.
