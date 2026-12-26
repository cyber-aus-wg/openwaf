# OpenWAF · Integration and acceptance

21 December 2026 · Shared requirements for [AGENTS.md](../AGENTS.md) and all features. This is an acceptance plan. No build, deployment or assessment is represented as passing.

## Application to the compiled features

The cases, thresholds, interface obligations and site responsibilities below remain binding. Historical feature numbers, role assignments and implementation ordering are superseded by the [active schedule](README.md), [control owners](control-owners.csv), [requirement map](requirement-map.csv) and [case schedule](case-map.csv). Use 109 for the installed MVP, 116 for the integrated observations and 117 for the final decision. The two [deferred alternatives](deferred.md) are outside the current release.

## Scope and responsibilities

The public design of 21 December, implementation plan 0.2 and test plan 0.3 establish five owners and 47 original case families. These specifications resolve component choices to NGINX, ModSecurity, CRS, private NGINX, Authelia, Blazor WebAssembly, MudBlazor, Hugo, rsyslog, Prometheus, Grafana OSS and restic. Use the detailed settings in the feature plans. Keep all integration fixtures synthetic.

- **Managed Debian** — 001 supplies Debian 13 host configuration, runtime, maintenance hooks and execution policy. 005 controls approved change and recovery. The customer still owns the network perimeter, business applications, endpoints, collector, approvals, independent backups and incident obligations.
- **Customer host** — the site operates the host, firmware, runtime and perimeter. OpenWAF supplies pinned services, documented requirements, checks and an evidence reader. Reject missing host evidence for claims about that host. Do not grant a container host-control privileges.
- Match every observation to a deployment, profile, actual asset and release. Separate host, guest, physical device, service, test environment and organisation scopes. Expand each class to every affected instance, including optional components. Record each instance’s purpose, owner, version, source, exposure, dependencies, support end, credentials by reference and observation time.

### Capability inventory

| Class | What to enumerate | Coordinator | Site contact |
| --- | --- | --- | --- |
| host | Host OS, booted kernel, installed packages and runtime | 001 | Platform administrator |
| device | Hardware, firmware, physical ports, network controls and hypervisor where applicable | 001 | Site network owner |
| gateway | Public NGINX, ModSecurity, connector, CRS and local rules | 002 | Application owner |
| origin | Protected application, server, authentication and backing services | 002 | Application owner |
| management | Private NGINX, menu, guides, native interfaces and role assignments | 003 | Site access owner |
| identity | Local identity service, factor registration, file, SQLite and recovery material | 003 | Identity owner |
| provider | External or internal business services and customer sign-in paths in scope | 003 | Service owner |
| workstation | Workstations, ordinary and privileged environments and approved jump hosts | 003 | Endpoint administrator |
| monitoring | Local security events, metrics, dashboards, alerts and private delivery | 004 | Security operations lead |
| collector | Customer collector, notification receiver and restricted records | 004 | Collector custodian |
| build | Build services, repository identities, test runners, Chromium, images and dependencies | 005 | Release engineer |
| maintenance | Update channels, host tools, advisory sources, artefacts and scheduled jobs | 005 | Release owner |
| recovery | Backup worker, repository, independent credentials and recovery hosts | 005 | Recovery lead |
| organisation | Operational capability, leadership, suppliers, decisions and incident handling | 004 | Site security lead |


## Directed communications

Use the following as the minimum path register. **Every network row applies separately to IPv4 and IPv6.** Demonstrate effective disablement of any unused family. Local sockets and offline transfers have no IP family. Expand grouped destinations into separate records. Permit established replies for the intended transaction only. Specify the exact source and destination address, interface, protocol, port, trust, owner and observation point at commissioning before permitting a conditional path. Unbound site parameters confer no permission. Review both host input and Docker forwarding independently.


| Path | Owner | Source → destination | Interface and transport | Identity and trust | Purpose and data | Expected | Enforcement | Independent observation |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| PATH-01 | 002 | Public client → service IP | Public TCP 443 → 8443 | Client, server TLS and application identity | Protected web request | Allow listed site only | Gateway and host forwarding | External client, decision and origin |
| PATH-02 | 001 | Public client → redirect | Public TCP 80 | Unauthenticated client | Redirect only | Closed unless explicitly approved | Host and NGINX | External HTTP client and origin |
| PATH-03 | 002 | Gateway → origin | Origin TCP site HTTPS port | Gateway source, verified origin TLS and expected name | Allowed request | Allow only mapped service | Gateway and origin ACL | IIS or independent origin record |
| PATH-04 | 001 | Ordinary client → origin | All origin addresses and service ports | Unapproved source | Direct request | Deny | Site or origin firewall | Client, firewall and healthy origin |
| PATH-05 | 001 | Internet or user LAN → management and support services | All addresses and ports | Unapproved source | Console, logs, metrics or controls | Deny | Host input, forwarding and site ACL | External peer plus service audit |
| PATH-06 | 003 | Admin workstation → private management | Management TCP 443 or approved tunnel to loopback | Named admin, TLS, password, verified WebAuthn, current group and grant | Portal, guides, private navigation | Allow scoped admin | Private NGINX and destination | Admin browser and access log |
| PATH-07 | 003 | Private browser → sign-in | Private TLS TCP 443 | Enrolled user or approved enrolment path | Authentication and recovery | Allow required sign-in routes only | Private NGINX and Authelia | Browser and identity audit |
| PATH-08 | 003 | Management NGINX → Authelia | Private bridge TCP auth endpoint | Trusted proxy, rebuilt request metadata | Authorisation check | Allow proxy only | Service ACL and authorisation endpoint | Proxy result and independent IdP record |
| PATH-09 | 003 | Approved management route → Grafana or native UI | Private TCP configured UI port | Approved user, scoped application session and role | Dashboard or native interface | Allow current role only | Private route and application | Direct and proxied browser plus app log |
| PATH-10 | 003 | Grafana → private issuer | Private HTTPS registered issuer port | Approved OIDC client, PKCE, TLS, exact redirect, required MFA | Sign-in and token exchange | Allow registered flow only | Issuer, browser callback and Grafana | Issuer and destination logs |
| PATH-11 | 003 | Authelia → site relay | Private TCP enrolled SMTP port | Service, authenticated relay with TLS | Enrolment only | Allow named relay | Egress ACL and SMTP relay | Test inbox and relay |
| PATH-12 | 004 | Approved producers → local log intake | Protected local socket or declared private listener | Per-service writer identity and ACL | Restricted audit | Allow approved senders | Local permissions and source filter | Local counts and collector |
| PATH-13 | 004 | rsyslog → customer collector | Egress TCP enrolled TLS port | Authenticated service, TLS peer name and trust | Approved security events | Allow customer peer | Egress and peer verification | Independent collector receipt |
| PATH-14 | 004 | Prometheus → declared targets | Private bridge TCP scrape ports | Scraper identity, restricted peer list | Approved metrics | Allow explicit targets | Target and network policy | Target logs and fresh samples |
| PATH-15 | 004 | Grafana → Prometheus | Private bridge TCP query port | Approved data source and access policy | Read metrics | Allow query only | Metrics ACL, admin operations disabled | Query result and denied admin action |
| PATH-16 | 004 | Grafana → notification destination | Approved egress and enrolled transport | Alert service and authenticated site route | Redacted alert | Allow approved recipient only | Destination allow-list | Independent recipient or test sink |
| PATH-17 | 001 | Enrolled host or service → site resolver | Approved DNS UDP and TCP site port | Source ACL and trusted resolver | Required names | Allow named resolver | Egress and resolver policy | Resolver records and actual reply |
| PATH-18 | 001 | Host and Authelia → approved clock | Time interface and site protocol | Site time trust and peer policy | Clock synchronisation | Allow approved source only | Time source and egress ACL | Clock offset and peer state |
| PATH-19 | 005 | Maintenance service → approved repositories | Update interface, registered transport and port | Updater, approved trust, signed content and immutable references | APT, advisories, policies, images | Allow approved sources only | Host egress and verifier | Mirror, candidate and running digests |
| PATH-20 | 005 | Independent worker → export service or protected transfer | Recovery interface or offline handoff | Scoped custodian and protected transfer | Consistent export | Allow approved export only | Export and identity ACL | Worker manifest and gateway audit |
| PATH-21 | 005 | Backup worker → repository | Recovery interface, configured repository transport | Scoped repository identity, protected credentials | Encrypted snapshots | Allow scoped worker | Repository ACL | Independent repository audit |
| PATH-22 | 005 | Production identity → backup control and retention | Any path | Production admin or gateway | Delete or prune | Deny | Repository and separate custody | Independent repository denial |
| PATH-23 | 001 | Application services → host control, other zones or unapproved internet | All other interfaces, ports and sockets | Container identity | Host operations, tracking, community data, other traffic | Deny | Mount policy, isolation and egress | Runtime inspection and controlled sink |
| PATH-24 | 002 | Trex → same origin | Private comparison TLS service only | Isolated authorised runner and synthetic user | Reference operation | Comparison only, deny in deployment | Temporary fixture ACL | Client and origin ledger |
| PATH-25 | 002 | Verifier or fixture controller → test system | Private test control transport | Separate read or reset role | Receipts or reset | Isolated test only | Test access policy | Evidence store and reset ledger |
| PATH-26 | 001 | Authorised administration → origin management | Dedicated approved management service | Separate administrator with verified MFA | Origin operations | Only where approved | Site administration ACL | Origin and jump-host logs |
| PATH-27 | 001 | All other peers → any undeclared service | All other paths | Any unmatched principal | Unapproved data | Deny | Host, forwarding, service and site controls | Independent peer and enforcement record |
| PATH-28 | 003 | Private browser → Grafana callback | Private HTTPS TCP 443 | Authorised session, exact callback and state | Authorisation response | Only registered callback | Private route and OIDC client | Browser and destination records |
| PATH-29 | 001 | Approved jump host → host administration | Dedicated management interface and declared protocol | Privileged administrator, verified MFA and current grant | Host operations | Only approved path | Site ACL and host authentication | Jump-host and host records |
| PATH-30 | 004 | Independent observer → permitted health and evidence endpoints | Enrolled read-only channels | Scoped observer, verified destination and restricted credentials | Last known observations | Read approved health and evidence only | Endpoint and collector ACL | Monitor heartbeat and site receipt |


No route through the public service may reach a test control, administrative host or metrics endpoint. Keep origin management separate from origin application access. For flow denial demonstrate a live source, functioning route and healthy target, then reconcile a specific refusal with enforcement evidence and a succeeding control. Record permitted and attempted egress. A timeout or silent UDP service alone proves no policy decision.

## Shared contract tests

- 001 publishes desired deployment and observed inventory separately. Reject unrecognised revisions, duplicate IDs and changed digests. 003 reads only the allow-listed projection. 005 compares observations to its manifest.
- 002 binds one site, one policy and one expected active revision. 001 isolates routes until enforcement is verified. 005 uses the same validator. Reject stale writes and verify the effective digest after reload and rollback.
- 003 checks the actor, approver, scope and current expiry. Prove direct permissions and active-session termination. The menu cannot issue grants. 005 restores current restrictions even if the snapshot predates revocation.
- 004 carries event, request and run identity, clock source and revision. Preserve the observed action, dispatch, independent receipt and state change as separate fields. Reject incompatible versions and surface missing, late, dropped and contradictory records.
- 005 binds platform, commit, locks, images, configuration, policy, portal and restore compatibility. Ensure a single approved combination is running after any change. Record differences even when all processes report healthy.

### Synthetic fixture set

Use one fixture deployment `fixture-a`, one optional component present and absent, one synthetic administrator and ordinary user, an expired grant, active revision A and candidate B. Add an invalid site, mismatched trust, stale edit, duplicate component and corrupted record. For a marked request, the required evidence includes the expected rule, no dispatch, zero origin records, zero handler invocations and no state change within a complete observation window. Follow [002](002-protection/plan.md) for the eight-step comparison. Keep the Windows host temporary and isolated.

## Test contract

Each case inherits the owning feature’s role, requirements table, fixtures, observer, environment and success criterion. Override the owner of RIG-01 through RIG-04 and verdict adjudication with an independent reviewer. Work-order tests inherit their individual owner, trigger, tool and evidence file. Use the current test plan priority where specified. Additional named checks verify their linked requirements and do not change the original family count.


| Tool or environment | Required use |
| --- | --- |
| xUnit and pytest | Test .NET logic and infrastructure orchestration with controlled time, valid and invalid inputs, interrupted operations and known defective examples. |
| Goss, systemctl, journalctl, ss and dig | Compare service state, timers, permissions, bound sockets and DNS with approved expectations from the relevant network zone. |
| curl and OpenSSL | Exercise HTTP behaviour and verify TLS identity, chain and failure handling on each applicable connection. |
| Playwright Chromium | Use an isolated runner, synthetic identities and fresh browser contexts. Check application operations and the responsive offline portal. |
| go-ftw | Run the pinned CRS regression set compatible with the selected release on a disposable replica. Record unsupported cases. |
| k6 | Compare matched workloads under agreed concurrency, duration and resource limits on a replica. |
| Syft, Trivy and NuGet audit | Generate a software bill of materials (SBOM) per platform, check shipped artefacts and rendered configuration, and audit direct and transitive .NET dependencies with `NuGetAuditMode=all`. |
| Windows Server 2025 and IIS | Temporary reference environment for the authenticated Goat API. Enable independent request records. Both test paths must reach the same application instance and state. |



| Trigger | Required execution |
| --- | --- |
| Every change | Unit-test configuration validation, hostname selection, policy precedence, exception expiry, redaction, correlation, verdict logic and regression cases. Include deliberately defective examples. |
| Every candidate | Run component and integration tests on a disposable deployment. Verify application transactions, browser behaviour, TLS, network paths, service identities, restarts and recovery. Store observations separately from the candidate. |
| Scheduled Windows session | Verify time synchronisation, fixture identity and reset behaviour. Run comparison and deployment checks. Export sanitised evidence before teardown. A required session that has not run leaves the candidate pending. |
| Commissioning and change | Verify actual network restrictions, active policy, TLS, collector delivery and expected workflows. Repeat after configuration or material infrastructure changes and at least every six months where ISM-1037 applies. |
| Operation | Use safe read-only checks, policy freshness, collector health and independent observer status. Reserve state changes, deliberate faults, load and restoration exercises for the replica. |


1. Record case, linked requirements and controls, owner, runner and tool versions, assessment domain where applicable, input revision, expected decision, prohibited effect, independent observation points and a positive fixture. Pin the exact platform, profile, test, application and policy versions.
2. Before execution agree bounded transaction and total case timeouts, clock tolerance, maximum forwarding and delivery delays, retry policy, evidence validity period, permitted load and cleanup. Use the site or test profile’s approved limits. An absent required limit leaves the result pending. Do not select a threshold after measurement.
3. Test intended policy, rendered configuration, actual state and an independently observed effect. Include boundary, property, negative, idempotency and migration cases as appropriate. Use controlled clocks. For HTTP require the intended application result, correct identity and relevant audit outcome. For browsers use a fresh context and synthetic principal. Verify session, assets, login, logout and intended business result.
4. Compare data before and after the action. Check the positive control before and after negative observations. Wait through the agreed forwarding and delivery window. Require complete receipts to infer absence. Preserve affirmative contradictions as failures even if another source is missing. A deliberately broken fixture tests the verifier only.
5. Reset fixture state without deleting prior records. Remove grants, temporary paths, test rules and credentials. Restore limits and services, recheck baseline and preserve the first failure before retry. Export JUnit XML plus a sanitised JSON record per result. Keep raw logs and real site values in restricted storage.
6. Invalidate evidence at the earliest of its agreed maximum age, next mandatory review, changed input or scope, superseding advisory, unexpected drift, failed restore, revoked trust or evidence loss. Publish an independent heartbeat for the runner and last complete observation. Escalate a missing runner separately from appliance availability.

### Decision rules

Require current passing evidence for every applicable P0 family before the pilot and P0 plus applicable P1 families before supported release. Fail any forbidden origin delivery in a mandatory denial case, unexpected critical workflow rejection or public management exposure. Require the invalid-result fixtures to be classified correctly. An expected failure of a deliberately defective fixture is a pass for the verifier test only.

Record agreed test load, durations, performance limits, evidence freshness, delivery timeout and tolerated non-critical false-positive rate before measurement. Missing budgets leave the relevant assessment open. Use the first controlled run to establish a baseline if no data exists. Do not silently choose a passing threshold after seeing results.

Report legitimate requests incorrectly blocked divided by legitimate requests evaluated, and expected denials incorrectly forwarded divided by expected denials evaluated. Report inconclusive, excluded, unexecuted and unsupported cases separately, with reasons. Show sample sizes and cases by policy family. If no eligible cases ran, record no result. A synthetic verification rule never contributes to shipped-policy effectiveness metrics.

Record `Passed`, `Failed`, `Error`, `Inconclusive`, `Skipped`, `Expired` or `NotApplicable`. Only a current pass satisfies a mandatory case. A justified exclusion is limited to the asset and capability with evidence of absence. A missing Windows session, failed observer, unresolved applicability or incomplete result cannot authorise promotion. Report availability, verified enforcement, configuration, exposure, recovery and evidence age separately.

## Implementation and commissioning gates

| Decision | Accountable role | Acceptance |
| --- | --- | --- |
| Build and pilot | Release engineer and independent reviewer | Clean reproducible builds for each supported profile and platform. Verify provenance, licences, applicable product and shared engineering controls, all applicable P0 results, documentation and SEC-01 through SEC-06. Link every repair to a rebuilt regression and rescan. |
| Supported release | Release owner | Add all applicable P1 results and complete clean installation by an independent operator. Verify the actual platform and artefact identities. Preserve site actions separately. |
| Installation | Site administrator and security owner | Verify the real network, inventory, access, application, backup custody, logs and site-dependent obligations. Prove recovery before unattended changes. Keep each absent site observation as an outstanding assurance gap. |
| Ongoing operation | Assigned service and security owners | Reconcile daily and after change. Verify the required assessment, update and recovery cadence. Reopen stale, changed, failed or overdue work. Record availability decisions separately from assurance. |
| Assessed scope | Independent assessor and accountable organisation | Review actual assets, period, scope, people and evidence for every strategy and applicable domain. Report gaps, approved exceptions and limits. No automatic organisational rating. |

### Operator checklist

- [ ] **001** — Apply the approved path matrix and compare actual installed identity, restart and execution results. Obtain the customer host and physical device evidence.
- [ ] **002** — Verify the customer hostname and origin identity, limits, route and client trust, normal workflow and independent decision evidence. Run fault and comparison cases only on the replica.
- [ ] **003** — Verify enrolment, denied and expired access, private routes and guide revisions with an independent operator. Obtain customer endpoint policy records.
- [ ] **004** — Obtain protected collector receipts, check retention and separation, and verify that the nominated response owner receives a test alert.
- [ ] **005** — Reconcile installed identities and prove an independent clean restore against the approved recovery targets before enabling automation.

- [ ] Confirm duties, contacts and cover for absences. Confirm the approved privileged workstation, jump route and separate emergency procedure. Revoke temporary credentials after commissioning and verify refusal.
- [ ] Check actual origin restrictions after removing comparison access. Repeat through restart. Confirm the independent monitor receives events, freshness failures and test alerts.
- [ ] Verify exact release digests, effective kernel and services, patch deadlines and a restored site. Retain recovery instructions outside the appliance and check they remain readable without the portal.
- [ ] Review outstanding evidence, expiry, treatment and any exception with the risk owner. Assign the next review, record operator acceptance and keep the assessment decision separate.

### Open inputs and exceptions


| Coordinator | Decision owner, required input and consequence | How to close |
| --- | --- | --- |
| 001 | The site network administrator supplies addresses, address families, interfaces, resolver, time service, jump path and approved egress. The platform owner identifies supported platforms and execution-policy coverage. Block affected bindings or claims until proved. | Apply the approved path matrix and compare actual installed identity, restart and execution results. Obtain the customer host and physical device evidence. |
| 002 | The application owner sets real names, expected certificate identity, trusted hops, body and rate limits, timeouts, supported transfers and critical workflows. Agree load, resource budgets, tolerated non-critical denials and observation delay before measuring. Missing budgets leave the related result pending. | Verify the customer hostname and origin identity, limits, route and client trust, normal workflow and independent decision evidence. Run fault and comparison cases only on the replica. |
| 003 | The identity administrator supplies the management hostname, jump path, trusted time, SMTP relay, role mapping, issuer, allowed redirects and recovery authority. Verify how each native application ends a session on revocation. The artwork owner supplies the final square PNG. | Verify enrolment, denied and expired access, private routes and guide revisions with an independent operator. Obtain customer endpoint policy records. |
| 004 | The site security lead must supply collector identity, trust, destination, queue and retention limits, clock tolerance, permitted fields, expected source cadence, severity thresholds, severity owners and notification targets before acceptance. Missing parameters leave delivery and response unverified. | Obtain protected collector receipts, check retention and separation, and verify that the nominated response owner receives a test alert. |
| 005 | The release owner must verify signing authorities, expiry and revocation sources, exact supported builds and platforms before promotion. The customer approves maintenance and reboot windows, backup schedule, custody, retention, recovery time and data-age objectives before any unattended changes. | Reconcile installed identities and prove an independent clean restore against the approved recovery targets before enabling automation. |


For each unresolved input record the affected requirement, decision owner, site, asset, deadline, consequence and next evidence request. Separate an architecture gap, a conflicting requirement, missing observations and an observed failure. Record approved exceptions with scope, approver, rationale, compensating control, evidence, expiry and invalidation triggers. Always preserve the original failed result. An agent cannot approve its own exception. Escalate unresolved findings to the independent release authority and block automatic promotion.

## Control relationships

Use [control-matrix.json](control-matrix.json) as a versioned public planning index. It contains a normalised assignment table, separate work-order definitions, 107 local Essential Eight statement IDs, 58 Enterprise IT actions including 37 Boundary services actions, and 19 selected ISM controls. Read the official publications below when interpreting an obligation. Project identifiers and proposed assignments are local to this design.

1. For each profile and discovered asset, start from its class in `assignments`. Resolve each local ID in `statements` and follow each `work` ID to `workOrders`. The work order gives the exact engineering and operator actions, requirement, test, acceptance, evidence and failure action. The feature’s functional table and story supply the component and success criterion. Confirm all other statement IDs against the asset before excluding them. Add assets and mappings when discovery finds additional capability.
2. Require one applicability record per source ID, edition, profile, actual asset, domain and deployment. Resolve to product, shared, external, evidenced exclusion or unresolved. Product duties need direct passing evidence. Shared duties need separate product and site evidence. External duties need a named owner, criterion, current site evidence and review date. Missing capability that ought to exist is a gap. Never infer absence merely because the appliance cannot inspect the customer asset.
3. Expand `enterpriseIT` by each listed domain and relevant asset. Inspect all 212 action and domain pairs. Evaluate Governance and culture and Visibility and response across the organisation. Follow the source scoping guide for critical processes, identity, privileged environments, boundary services, user devices and business systems. Treat technical cases as supporting evidence. Each individual review still requires its own objective, observation and rationale.
4. Review each `selectedISM` entry by applicability and revision. Verify gateway configuration on every change and no less often than six-monthly for ISM-1037. For relevant devices compare firmware and running configuration monthly, after patching and on anomalies for ISM-2161. Schedule and prove actual monthly device restarts for ISM-1801 with subsequent protection evidence. Container restart evidence alone is insufficient.
5. Report all eight strategies independently, including gaps, owners, due dates, evidence currency, exceptions and rechecks. Never average strategy outcomes. Use separate domain ratings of not assessed, not effective, partially effective and fully effective only after appropriate review. Record observation period, uncertainty, evidence quality and assessor rationale. Review sources monthly and on changes or advisories. Version additions, revisions and retirements without reusing IDs.

### Required tests of the decision logic

005 owns local and CI gate parity under `tests/release/` with asset examples from 001. Begin with a known complete synthetic fixture. Apply each mutation independently and preserve the blocked decision and reason. Return to the positive fixture between tests.

| ID | Independent mutation | Required decision |
| --- | --- | --- |
| GATE-01 | Remove one expected statement and duplicate another. Also test an invented ID and a broken task link. | Reject exact-set and uniqueness failures even when row counts match. |
| GATE-02 | Remove a shared site record while keeping engineering results. | Preserve the product result and block deployment assurance. |
| GATE-03 | Substitute a different build, configuration, rule digest, test version or assessment scope. | Reject stale or mismatched evidence for that obligation. |
| GATE-04 | Expire a review or substitute a skipped, inconclusive or missing result for a mandatory failure. | Reopen the obligation and retain the original result. |
| GATE-05 | Establish Office absence on the gateway, retain a workstation with Office, then add Office to the gateway fixture. | Limit the exclusion to the original asset and invalidate it when installed. |
| GATE-06 | Supply an empty or failed scan, stale feed, omitted platform, unreviewed package, suppressed finding, no-fix finding or changed digest. | Stop automatic promotion in local and CI runs. Require equivalent positive outcomes on the corrected complete build. |

## Evidence record

Implement the register under restricted storage keyed by deployment, run, case, asset, profile, control, domain and requirement. Store multiple links to one observation where appropriate. Reject duplicate or unknown references. Each record needs the expected and actual result, completeness, verdict, origin and observer, evidence hashes or references, owner, reviewer, tool version, start, end, expiry, reason and next action. Bind commit, immutable artefact, configuration, policy and test revisions. Capture effective and installed states separately. For transactions add request and event IDs, path, fixture, mode, dispatch, rule, receipt counts, invocation count and state revisions. For remediation retain release, discovery, due, install, activation and verification times with the underlying finding.

The following synthetic fragment illustrates a failed activation. Real evidence requires all applicable fields above.

```json
{
  "deployment": "fixture-a",
  "profile": "managed-debian",
  "asset": "fixture-host",
  "run": "fixture-007",
  "requirement": "FR-005-08",
  "control": "E8-ML2-OS-05",
  "case": "TEST-VUL-13",
  "owner": "Platform administrator",
  "releasedUtc": "2026-03-01T09:00:00Z",
  "dueUtc": "2026-03-03T09:00:00Z",
  "installedUtc": "2026-03-02T06:20:00Z",
  "effectiveUtc": null,
  "observedUtc": "2026-03-03T09:01:00Z",
  "expected": "Approved kernel is running",
  "observed": "Previous kernel remains active",
  "outcome": "Failed",
  "nextAction": "Escalate overdue activation and verify the approved restart"
}
```

## Public reference editions

- [Essential Eight maturity model](https://www.cyber.gov.au/publication/essential-eight-maturity-model), November 2023, Appendix B, ML2 and [assessment process](https://www.cyber.gov.au/publication/essential-eight-assessment-process-guide).
- [Essentials for Enterprise IT](https://www.cyber.gov.au/essentials/publication/essentials-for-enterprise-it), v2026.10.15, [catalogue](https://www.cyber.gov.au/e4eit/oscal), [scoping](https://www.cyber.gov.au/essentials/publication/asset-scoping-guide-for-enterprise-it) and [assessment evidence](https://www.cyber.gov.au/essentials/publication/assessment-evidence-guide-for-enterprise-it).
- December 2026 ISM, selected [networking](https://www.cyber.gov.au/ism/2026-12/guidelines-for-networking) and [gateway](https://www.cyber.gov.au/ism/2026-12/guidelines-for-gateways) controls.
