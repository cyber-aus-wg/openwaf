# CyberAus OpenWAF · Specification review copy

21 December 2026 · Five features · Managed Debian and customer-hosted containers

This reading copy collects the 27 Markdown files. The individual files remain the implementation inputs. The [machine-readable control matrix](../specs/control-matrix.json) is a separate companion. Each section displays the intended repository path. All checkboxes describe future implementation or review work.

## Reading order

[AGENTS.md](#doc-agents-md) · [Shared acceptance](#doc-specs-acceptance-md)

| Feature | Principles | Requirements | Plan | Implementation | Review |
| --- | --- | --- | --- | --- | --- |
| 001 · Appliance installation and isolation | [constitution-part](#doc-specs-001-appliance-constitution-part-md) | [spec](#doc-specs-001-appliance-spec-md) | [plan](#doc-specs-001-appliance-plan-md) | [tasks](#doc-specs-001-appliance-tasks-md) | [checklist](#doc-specs-001-appliance-checklist-md) |
| 002 · Web application protection | [constitution-part](#doc-specs-002-protection-constitution-part-md) | [spec](#doc-specs-002-protection-spec-md) | [plan](#doc-specs-002-protection-plan-md) | [tasks](#doc-specs-002-protection-tasks-md) | [checklist](#doc-specs-002-protection-checklist-md) |
| 003 · Secure administration and documentation | [constitution-part](#doc-specs-003-administration-constitution-part-md) | [spec](#doc-specs-003-administration-spec-md) | [plan](#doc-specs-003-administration-plan-md) | [tasks](#doc-specs-003-administration-tasks-md) | [checklist](#doc-specs-003-administration-checklist-md) |
| 004 · Monitoring and incident response | [constitution-part](#doc-specs-004-monitoring-constitution-part-md) | [spec](#doc-specs-004-monitoring-spec-md) | [plan](#doc-specs-004-monitoring-plan-md) | [tasks](#doc-specs-004-monitoring-tasks-md) | [checklist](#doc-specs-004-monitoring-checklist-md) |
| 005 · Updates, backup and recovery | [constitution-part](#doc-specs-005-maintenance-constitution-part-md) | [spec](#doc-specs-005-maintenance-spec-md) | [plan](#doc-specs-005-maintenance-plan-md) | [tasks](#doc-specs-005-maintenance-tasks-md) | [checklist](#doc-specs-005-maintenance-checklist-md) |


---

<a id="doc-agents-md"></a>

`AGENTS.md`

## CyberAus OpenWAF · Agent instructions

OpenWAF protects configured web applications at the edge of a local network. Deliver an on-premises, open-source appliance that an independent operator can install, verify, maintain and recover. Preserve legitimate application behaviour. The first proof is an ordinary authorised write reaching a healthy origin exactly once, followed by a specifically denied test write reaching it zero times and another successful control write.

### Working agreement

- Read the current public design in `design/`, [shared acceptance rules](#doc-specs-acceptance-md), [control assignments](../specs/control-matrix.json) and your numbered feature folder. Read `constitution-part.md`, `spec.md`, `plan.md`, `tasks.md` and `checklist.md` together. Report a material conflict with the affected requirement and proposed resolution before changing behaviour.
- Work in a separate branch or worktree per contributor. Keep changes within the assigned feature. Agree contract and fixture changes with consumers. Add an independently expected negative result before repairing a defect. Preserve original failing evidence.
- Use `src/` for application code, `deploy/` for deployment, `docs/` for maintained guides, `tests/` for verification and `artwork/logo.png` for the square logo. Treat paths in plans as implementation targets. Confirm actual checkout structure first. Record real build and test commands in the README.
- Maintain root `LICENSE` with MIT text and correct copyright for CyberAus material and use SPDX `MIT` in project metadata. Preserve upstream notices, attribution and distribution obligations for every shipped dependency, layer and extension. Verify the Grafana OSS AGPLv3 distribution separately. Keep Windows Server 2025, IIS and the temporary authenticated Goat test application outside the distributed appliance.
- Ignore `.private/` before staging. Check tracked files, generated content, history, build context, images and release archives for accidental disclosure. Use synthetic examples and secret references. Keep actual credentials, raw records and site details outside public work. A clean checkout must build and test without private inputs.
- Keep 006 provider access and 007 community reporting deferred. Local privileged-access expiry and delivery to the customer’s protected collector are required now. No mandatory cloud registration. The WAF covers traffic that traverses it. The application owner retains authorisation and patch responsibilities.

### Feature ownership

| Owner | Feature and entry point | First demonstrable result |
| --- | --- | --- |
| 001 | [Appliance installation and isolation](#doc-specs-001-appliance-spec-md) | Install a stand-in gateway and private management service. Compare observed ports and routes to the approved matrix, restart and reconcile again. |
| 002 | [Web application protection](#doc-specs-002-protection-spec-md) | Use a healthy local fixture. Show allow, denial and allow. Reject an invalid candidate, then confirm the previous digest and decisions. Repeat with the real packaged service. |
| 003 | [Secure administration and documentation](#doc-specs-003-administration-spec-md) | Render an inventory with one native console and one headless component. Check a permitted visit and a denied direct visit. Disconnect internet access and use the recovery guide without WebAssembly. |
| 004 | [Monitoring and incident response](#doc-specs-004-monitoring-spec-md) | Reconcile a permitted request, a denial and an origin error from fixtures. Disconnect and recover a test collector without enabling community sharing. |
| 005 | [Updates, backup and recovery](#doc-specs-005-maintenance-spec-md) | Reject a signed release that breaks a normal transaction. Interrupt activation, recover a coherent eligible release and restore a saved site on a clean replica. |


001 alone integrates `compose.yaml`. Other teams supply service fragments. 002 owns the complete site and policy candidate. 003 owns management routes, navigation and documentation assembly. 004 owns event compatibility and protected delivery. 005 owns selection, promotion and recovery. Trex, Goat and independent adjudication are verification responsibilities coordinated with 002.

### Implementation order

#### Wave 0 · Establish the contracts

1. Check the MIT licence, exclusions, public design, README, five specification folders and actual square PNG. Verify the proposed theme with the PNG before accepting final colours.
2. Under `tests/fixtures/` agree versioned deployment, inventory with one optional item present and absent, site and accepted/rejected revision, administrator and ordinary accounts, expired grant, decision and change event, and two distinct manifests. Include expected observations, path permissions, a read-only active-revision check and incompatibility fixtures. Producers and consumers must pass the same examples.
3. Establish one documented local and CI entry point per suite, with equal exit status and evidence semantics. Test xUnit and pytest failure propagation. Partition fast contract checks from disposable integration, scheduled Windows, commissioning and operational work.
4. Run the packaged OWASP CRS NGINX image with its connector, libModSecurity 3 and CRS 4.25.x LTS under Compose. Resolve the manifest for each platform. Check component versions, licences, both TLS legs, rendered configuration, allow and deny with receipts, origin isolation, invalid configuration and unchanged active policy. The earlier extracted-component trial supplies no packaged deployment sign-off. Review an incompatible combination before substituting a product.

#### Wave 1 · Work independently

Start each first result in the table once the common examples exist. Keep gateway integration gated on the packaged check. The independent verifier can build RIG-01 through RIG-04 against synthetic records before Windows is available. With two contributors, pair 001 with 005 and 002 with 004. Introduce 003 into the assembly after the first request demonstration. With more contributors start 003 in parallel.

#### Wave 2 · Integrate in order

| Order | Decision | Evidence |
| --- | --- | --- |
| 1 | Does protection work? | In a disposable setup, an allowed write reaches the healthy origin once. A marked denial matches the enforcing rule, produces no dispatch or origin receipt, and leaves state unchanged. Another allowed write succeeds. A gap in the records makes the result inconclusive. |
| 2 | Can the team reproduce it? | Run the full Goat comparison against the same instance, remove the reference exception, prove isolation and repeat after restart. Exercise legitimate traffic and shipped rules separately from the synthetic test. |
| 3 | Can someone else operate it? | An independent operator commissions a site using the offline guides, verifies the decision, makes and reverses a change. Check restricted access, failed sign-in, collector outage and service independence. |
| 4 | Can it maintain and recover itself? | Prove backup and clean-host restore before enabling unattended changes. Test a valid update, a signed regression, interruption and rollback. Verify active versions, access revocations, portal revision and protection after each. |
| 5 | Is the exact candidate ready? | Run SEC-01 through SEC-06. Scan, fix, rebuild, rescan and repeat relevant tests. Require current evidence for applicable P0 cases before pilot and applicable P0 and P1 before supported release. Promote verified digests. |


The full Goat run and independent commissioning can overlap. Prove recovery before enabling unattended changes. The demonstration does not grant pilot or release approval.

#### Wave 3 · Verify and release

Run applicable work orders and the six security checks on the assembled candidate. Fix, rebuild, rescan and retest. Verify a clean installation by digest. On managed Debian, test effective patch activation and reboot behaviour. For a customer host, verify the independent evidence handoff. Record product, installation and assessed-scope decisions separately.

### Implementation rules

- Use one Docker Compose project with separate public, management and supporting services. Restrict listeners to approved addresses. Application services get no host root, runtime socket, restart authority or unneeded privileges. Keep a required inspection route closed until effective enforcement is verified. Never route directly to the origin during failure.
- Configure selected components before introducing application code. Keep the private portal read-only. Use standalone Blazor WebAssembly and MudBlazor 9.16.0 in `src/CyberAus.OpenWAF.Web/`. Serve Hugo-generated static guides independently at `/docs/` on private NGINX. Authelia owns identity state. Do not add a portal database or custom backend for the menu.
- Put shared models and portable validation directly in `CyberAus.OpenWAF`, the root assembly and namespace. Client and any necessary host reference that assembly. Keep host-specific dependencies, secrets and privileged work out of shared code and the client. Only create `CyberAus.OpenWAF.Api` when server-side HTTP behaviour is required. Use ASP.NET Core Minimal APIs and enforce server-side validation, role and current grant. Use `CyberAus.OpenWAF.Tests` for xUnit.
- Use PascalCase nouns or noun phrases for classes and verb phrases for methods. Prefer `AccessGrant`, `HasExpired` and `CheckForUpdatesAsync`. Retain the Async suffix for task-returning asynchronous methods. Verify namespace, assembly, reference direction, cross-boundary serialisation, actual HTTP contracts and denied access. Keep code organised by feature.
- Separate desired, rendered, effective and independently observed behaviour. Review at least one independent expectation per security boundary. Pin test tools. Only run state changes, interruption, fault, load and restore cases on isolated replicas. Use safe read-only checks for installed service monitoring. Track stale runners through an independent observer.

### Portal and guides

Every team supplies component identity, version, purpose, dependencies, administration method, local developer, operations and how-to guides and a labelled upstream reference. 003 integrates the following work. Verify all destinations under their own access rules. Deliver bootstrap instructions and a recovery copy separately.

| Order | 003 responsibility | Acceptance |
| --- | --- | --- |
| TASK-PORT-01 | Validate the installation inventory and create one sanitised entry per managed component. Reject duplicate IDs, missing versions, unsafe links and secret-bearing input. | PORT-01, PORT-06 |
| TASK-PORT-02 | Build the responsive MudBlazor menu and Hugo guides. Bundle local assets and apply the same approved colours. | PORT-02, PORT-07 |
| TASK-PORT-03 | Package the unprivileged management NGINX service, private routes and Compose fragment. | PORT-03, PORT-04, PORT-05 |
| TASK-PORT-04 | Regenerate on installation, upgrade, removal, reconfiguration, documentation change and rollback. Check local links, destinations and revisions before switching the portal and routes together. | PORT-01, PORT-06 |
| TASK-PORT-05 | Ship pre-installation instructions and a separate recovery bundle covering portal, certificate, identity and configuration failures. | PORT-02, PORT-05, PORT-07 |
| TASK-PORT-06 | Automate browser, protocol, isolation and release checks. Include generated content, dependencies, routes and the final image in security verification. | PORT-01 through PORT-07 |



| Case | Gate | Exercise | Required result |
| --- | --- | --- | --- |
| PORT-01 | P0 | Install, upgrade, remove and roll back a synthetic optional extension. Compare the cards and versions with independent installation records. | Every managed app appears exactly once. No removed component retains an active route. Headless entries open the local management procedure. |
| PORT-02 | P0 | Use Playwright Chromium without internet access. Follow Get started, Configuration, Implementation, Recovery and all three local guides per component. | Local links, assets and navigation work. External references are clearly identified and checked separately online. |
| PORT-03 | P0 | Exercise the approved management path, ordinary client path and management hostname on the public listener. Check both configured address families before and after restart. | Public and ordinary paths cannot serve the portal or admin interfaces. Only the authorised management path succeeds. |
| PORT-04 | P0 | Follow each native UI link with permitted and unprivileged identities, then access the destination directly. | Destination enforces permissions independently. Redirects and cookies remain scoped. No secrets or unapproved links appear in the site or logs. |
| PORT-05 | P0 | Stop management NGINX and repeat the protected allow and denial pair. Restart it and stop the WAF in the replica. | Application protection stays effective during a portal outage. Recovery documentation remains readable through management access during a WAF outage. |
| PORT-06 | P0 | Submit malformed inventory, a disallowed destination, a missing local guide and a synthetic secret in separate builds. | Each candidate fails validation. Prior documentation stays available and visibly versioned. Removed routes stay revoked. Include portal artefacts in SEC-01 through SEC-06. |
| PORT-07 | P1 | Have an independent operator use only the installer notes and portal to onboard a fixture site, verify enforcement, make a change and roll it back. | Operator completes each step and records the outcomes without private engineering notes. Log gaps as documentation defects. |


### Control evidence

Use Essential Eight ML2 as the engineering target for both profiles. Implement the 30 work orders in dependency order. Check the 107 local statement references by scope against the public matrix. Review the Enterprise IT domains and selected ISM controls separately. The product cannot establish the whole organisation’s maturity. Keep missing site evidence, disproven claims, expired approvals and incomplete observations visible.

### Release security

| Gate | Action after the last change |
| --- | --- |
| SEC-01 | Freeze the candidate from a clean build. Produce `release-manifest.json` and a per-platform SBOM covering images, rules, extensions, portal, generated guides, installer, updater and recovery assets. |
| SEC-02 | Check source, configuration generation, secrets and direct and transitive dependencies. Include packaged browser code and the authorisation, error and redaction paths. |
| SEC-03 | Scan the exact shipped images and rendered deployment. Check host coverage, actual privileges, mounts, listeners, origin restrictions, logging and enforcement on an isolated installation. |
| SEC-04 | Track every confirmed finding to the affected component and owner. Repair the source, dependency, image, rule or configuration. Remove or replace affected functionality where appropriate. Preserve evidence of the original problem. |
| SEC-05 | Add a regression assertion, rebuild from versioned inputs, regenerate the inventory and rescan. Repeat functional, security, update, isolation and recovery checks. Match each correction to evidence on the new candidate. |
| SEC-06 | Require matching local and CI decisions. Prove that stale data, failed or missing checks, changed digests and unresolved findings stop automatic promotion. Promote only the verified candidate and compare deployed digests with approved ones. |


The implementing agent repairs findings and supplies before-and-after evidence. Only an independent authority can accept a scoped exception. Retain restricted raw evidence. Supply sanitised `release-manifest.json`, per-platform SBOMs, `security-findings.json`, `scan-coverage.json`, test results and `release-decision.json` for the identical candidate.

### Definition of done

- Each requirement maps to an implementation, controls where applicable, a reproducible test and current evidence. Local and CI evaluations agree. A mandatory omission, stale result, inconclusive verdict or test error leaves the decision blocked.
- Complete TASK-PORT-01 through TASK-PORT-06 and account for PORT-01 through PORT-07. Incomplete documentation blocks release. Require applicable P0 results for pilot and applicable P0 plus P1 results for supported release. The six security checks apply to every candidate.
- Complete SEC-01 through SEC-06 after the final change. Preserve coverage and failure history. Match installed identities to approved digests. Record site work and approval separately.
- Update the feature checklist against evidence. After implementation write `handoff.md` in that feature folder with exact changes, commands, test results, omissions, evidence references, migration and rollback, active revisions, remaining risks and next owner. Never report a planned, skipped or unexecuted test as passing.

---

<a id="doc-specs-acceptance-md"></a>

`specs/acceptance.md`

## OpenWAF · Integration and acceptance

21 December 2026 · Shared requirements for [AGENTS.md](#doc-agents-md) and all five features. This is an acceptance plan. No build, deployment or assessment is represented as passing.

### Scope and responsibilities

The public design of 21 December, implementation plan 0.2 and test plan 0.3 establish five owners and 47 original case families. These specifications resolve component choices to NGINX, ModSecurity, CRS, private NGINX, Authelia, Blazor WebAssembly, MudBlazor, Hugo, rsyslog, Prometheus, Grafana OSS and restic. Use the detailed settings in the feature plans. Keep all integration fixtures synthetic.

- **Managed Debian** — 001 supplies Debian 13 host configuration, runtime, maintenance hooks and execution policy. 005 controls approved change and recovery. The customer still owns the network perimeter, business applications, endpoints, collector, approvals, independent backups and incident obligations.
- **Customer host** — the site operates the host, firmware, runtime and perimeter. OpenWAF supplies pinned services, documented requirements, checks and an evidence reader. Reject missing host evidence for claims about that host. Do not grant a container host-control privileges.
- Match every observation to a deployment, profile, actual asset and release. Separate host, guest, physical device, service, test environment and organisation scopes. Expand each class to every affected instance, including optional components. Record each instance’s purpose, owner, version, source, exposure, dependencies, support end, credentials by reference and observation time.

#### Capability inventory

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


### Directed communications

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

### Shared contract tests

- 001 publishes desired deployment and observed inventory separately. Reject unrecognised revisions, duplicate IDs and changed digests. 003 reads only the allow-listed projection. 005 compares observations to its manifest.
- 002 binds one site, one policy and one expected active revision. 001 isolates routes until enforcement is verified. 005 uses the same validator. Reject stale writes and verify the effective digest after reload and rollback.
- 003 checks the actor, approver, scope and current expiry. Prove direct permissions and active-session termination. The menu cannot issue grants. 005 restores current restrictions even if the snapshot predates revocation.
- 004 carries event, request and run identity, clock source and revision. Preserve the observed action, dispatch, independent receipt and state change as separate fields. Reject incompatible versions and surface missing, late, dropped and contradictory records.
- 005 binds platform, commit, locks, images, configuration, policy, portal and restore compatibility. Ensure a single approved combination is running after any change. Record differences even when all processes report healthy.

#### Synthetic fixture set

Use one fixture deployment `fixture-a`, one optional component present and absent, one synthetic administrator and ordinary user, an expired grant, active revision A and candidate B. Add an invalid site, mismatched trust, stale edit, duplicate component and corrupted record. For a marked request, the required evidence includes the expected rule, no dispatch, zero origin records, zero handler invocations and no state change within a complete observation window. Follow [002](#doc-specs-002-protection-plan-md) for the eight-step comparison. Keep the Windows host temporary and isolated.

### Test contract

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

#### Decision rules

Require current passing evidence for every applicable P0 family before the pilot and P0 plus applicable P1 families before supported release. Fail any forbidden origin delivery in a mandatory denial case, unexpected critical workflow rejection or public management exposure. Require the invalid-result fixtures to be classified correctly. An expected failure of a deliberately defective fixture is a pass for the verifier test only.

Record agreed test load, durations, performance limits, evidence freshness, delivery timeout and tolerated non-critical false-positive rate before measurement. Missing budgets leave the relevant assessment open. Use the first controlled run to establish a baseline if no data exists. Do not silently choose a passing threshold after seeing results.

Report legitimate requests incorrectly blocked divided by legitimate requests evaluated, and expected denials incorrectly forwarded divided by expected denials evaluated. Report inconclusive, excluded, unexecuted and unsupported cases separately, with reasons. Show sample sizes and cases by policy family. If no eligible cases ran, record no result. A synthetic verification rule never contributes to shipped-policy effectiveness metrics.

Record `Passed`, `Failed`, `Error`, `Inconclusive`, `Skipped`, `Expired` or `NotApplicable`. Only a current pass satisfies a mandatory case. A justified exclusion is limited to the asset and capability with evidence of absence. A missing Windows session, failed observer, unresolved applicability or incomplete result cannot authorise promotion. Report availability, verified enforcement, configuration, exposure, recovery and evidence age separately.

### Implementation and commissioning gates

| Decision | Accountable role | Acceptance |
| --- | --- | --- |
| Build and pilot | Release engineer and independent reviewer | Clean reproducible builds for each supported profile and platform. Verify provenance, licences, applicable product and shared engineering controls, all applicable P0 results, documentation and SEC-01 through SEC-06. Link every repair to a rebuilt regression and rescan. |
| Supported release | Release owner | Add all applicable P1 results and complete clean installation by an independent operator. Verify the actual platform and artefact identities. Preserve site actions separately. |
| Installation | Site administrator and security owner | Verify the real network, inventory, access, application, backup custody, logs and site-dependent obligations. Prove recovery before unattended changes. Keep each absent site observation as an outstanding assurance gap. |
| Ongoing operation | Assigned service and security owners | Reconcile daily and after change. Verify the required assessment, update and recovery cadence. Reopen stale, changed, failed or overdue work. Record availability decisions separately from assurance. |
| Assessed scope | Independent assessor and accountable organisation | Review actual assets, period, scope, people and evidence for every strategy and applicable domain. Report gaps, approved exceptions and limits. No automatic organisational rating. |

#### Operator checklist

- [ ] **001** — Apply the approved path matrix and compare actual installed identity, restart and execution results. Obtain the customer host and physical device evidence.
- [ ] **002** — Verify the customer hostname and origin identity, limits, route and client trust, normal workflow and independent decision evidence. Run fault and comparison cases only on the replica.
- [ ] **003** — Verify enrolment, denied and expired access, private routes and guide revisions with an independent operator. Obtain customer endpoint policy records.
- [ ] **004** — Obtain protected collector receipts, check retention and separation, and verify that the nominated response owner receives a test alert.
- [ ] **005** — Reconcile installed identities and prove an independent clean restore against the approved recovery targets before enabling automation.

- [ ] Confirm duties, contacts and cover for absences. Confirm the approved privileged workstation, jump route and separate emergency procedure. Revoke temporary credentials after commissioning and verify refusal.
- [ ] Check actual origin restrictions after removing comparison access. Repeat through restart. Confirm the independent monitor receives events, freshness failures and test alerts.
- [ ] Verify exact release digests, effective kernel and services, patch deadlines and a restored site. Retain recovery instructions outside the appliance and check they remain readable without the portal.
- [ ] Review outstanding evidence, expiry, treatment and any exception with the risk owner. Assign the next review, record operator acceptance and keep the assessment decision separate.

#### Open inputs and exceptions


| Coordinator | Decision owner, required input and consequence | How to close |
| --- | --- | --- |
| 001 | The site network administrator supplies addresses, address families, interfaces, resolver, time service, jump path and approved egress. The platform owner identifies supported platforms and execution-policy coverage. Block affected bindings or claims until proved. | Apply the approved path matrix and compare actual installed identity, restart and execution results. Obtain the customer host and physical device evidence. |
| 002 | The application owner sets real names, expected certificate identity, trusted hops, body and rate limits, timeouts, supported transfers and critical workflows. Agree load, resource budgets, tolerated non-critical denials and observation delay before measuring. Missing budgets leave the related result pending. | Verify the customer hostname and origin identity, limits, route and client trust, normal workflow and independent decision evidence. Run fault and comparison cases only on the replica. |
| 003 | The identity administrator supplies the management hostname, jump path, trusted time, SMTP relay, role mapping, issuer, allowed redirects and recovery authority. Verify how each native application ends a session on revocation. The artwork owner supplies the final square PNG. | Verify enrolment, denied and expired access, private routes and guide revisions with an independent operator. Obtain customer endpoint policy records. |
| 004 | The site security lead must supply collector identity, trust, destination, queue and retention limits, clock tolerance, permitted fields, expected source cadence, severity thresholds, severity owners and notification targets before acceptance. Missing parameters leave delivery and response unverified. | Obtain protected collector receipts, check retention and separation, and verify that the nominated response owner receives a test alert. |
| 005 | The release owner must verify signing authorities, expiry and revocation sources, exact supported builds and platforms before promotion. The customer approves maintenance and reboot windows, backup schedule, custody, retention, recovery time and data-age objectives before any unattended changes. | Reconcile installed identities and prove an independent clean restore against the approved recovery targets before enabling automation. |


For each unresolved input record the affected requirement, decision owner, site, asset, deadline, consequence and next evidence request. Separate an architecture gap, a conflicting requirement, missing observations and an observed failure. Record approved exceptions with scope, approver, rationale, compensating control, evidence, expiry and invalidation triggers. Always preserve the original failed result. An agent cannot approve its own exception. Escalate unresolved findings to the independent release authority and block automatic promotion.

### Control relationships

Use [control-matrix.json](../specs/control-matrix.json) as a versioned public planning index. It contains a normalised assignment table, separate work-order definitions, 107 local Essential Eight statement IDs, 58 Enterprise IT actions including 37 Boundary services actions, and 19 selected ISM controls. Read the official publications below when interpreting an obligation. Project identifiers and proposed assignments are local to this design.

1. For each profile and discovered asset, start from its class in `assignments`. Resolve each local ID in `statements` and follow each `work` ID to `workOrders`. The work order gives the exact engineering and operator actions, requirement, test, acceptance, evidence and failure action. The feature’s functional table and story supply the component and success criterion. Confirm all other statement IDs against the asset before excluding them. Add assets and mappings when discovery finds additional capability.
2. Require one applicability record per source ID, edition, profile, actual asset, domain and deployment. Resolve to product, shared, external, evidenced exclusion or unresolved. Product duties need direct passing evidence. Shared duties need separate product and site evidence. External duties need a named owner, criterion, current site evidence and review date. Missing capability that ought to exist is a gap. Never infer absence merely because the appliance cannot inspect the customer asset.
3. Expand `enterpriseIT` by each listed domain and relevant asset. Inspect all 212 action and domain pairs. Evaluate Governance and culture and Visibility and response across the organisation. Follow the source scoping guide for critical processes, identity, privileged environments, boundary services, user devices and business systems. Treat technical cases as supporting evidence. Each individual review still requires its own objective, observation and rationale.
4. Review each `selectedISM` entry by applicability and revision. Verify gateway configuration on every change and no less often than six-monthly for ISM-1037. For relevant devices compare firmware and running configuration monthly, after patching and on anomalies for ISM-2161. Schedule and prove actual monthly device restarts for ISM-1801 with subsequent protection evidence. Container restart evidence alone is insufficient.
5. Report all eight strategies independently, including gaps, owners, due dates, evidence currency, exceptions and rechecks. Never average strategy outcomes. Use separate domain ratings of not assessed, not effective, partially effective and fully effective only after appropriate review. Record observation period, uncertainty, evidence quality and assessor rationale. Review sources monthly and on changes or advisories. Version additions, revisions and retirements without reusing IDs.

#### Required tests of the decision logic

005 owns local and CI gate parity under `tests/release/` with asset examples from 001. Begin with a known complete synthetic fixture. Apply each mutation independently and preserve the blocked decision and reason. Return to the positive fixture between tests.

| ID | Independent mutation | Required decision |
| --- | --- | --- |
| GATE-01 | Remove one expected statement and duplicate another. Also test an invented ID and a broken task link. | Reject exact-set and uniqueness failures even when row counts match. |
| GATE-02 | Remove a shared site record while keeping engineering results. | Preserve the product result and block deployment assurance. |
| GATE-03 | Substitute a different build, configuration, rule digest, test version or assessment scope. | Reject stale or mismatched evidence for that obligation. |
| GATE-04 | Expire a review or substitute a skipped, inconclusive or missing result for a mandatory failure. | Reopen the obligation and retain the original result. |
| GATE-05 | Establish Office absence on the gateway, retain a workstation with Office, then add Office to the gateway fixture. | Limit the exclusion to the original asset and invalidate it when installed. |
| GATE-06 | Supply an empty or failed scan, stale feed, omitted platform, unreviewed package, suppressed finding, no-fix finding or changed digest. | Stop automatic promotion in local and CI runs. Require equivalent positive outcomes on the corrected complete build. |

### Evidence record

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

### Public reference editions

- [Essential Eight maturity model](https://www.cyber.gov.au/publication/essential-eight-maturity-model), November 2023, Appendix B, ML2 and [assessment process](https://www.cyber.gov.au/publication/essential-eight-assessment-process-guide).
- [Essentials for Enterprise IT](https://www.cyber.gov.au/essentials/publication/essentials-for-enterprise-it), v2026.10.15, [catalogue](https://www.cyber.gov.au/e4eit/oscal), [scoping](https://www.cyber.gov.au/essentials/publication/asset-scoping-guide-for-enterprise-it) and [assessment evidence](https://www.cyber.gov.au/essentials/publication/assessment-evidence-guide-for-enterprise-it).
- December 2026 ISM, selected [networking](https://www.cyber.gov.au/ism/2026-12/guidelines-for-networking) and [gateway](https://www.cyber.gov.au/ism/2026-12/guidelines-for-gateways) controls.

---

<a id="doc-specs-001-appliance-constitution-part-md"></a>

`specs/001-appliance/constitution-part.md`

## 001 · Appliance installation and isolation · Constitution addendum

OpenWAF · 21 December 2026 · Platform engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

These principles apply within `specs/001-appliance/` and its implementation. Apply them together with the repository rules. Record a conflict before changing a boundary.

### 001.1 · Permitted paths

Only approved paths exist. Test host input and forwarded container traffic separately on each configured IP family.

### 001.2 · Host custody

No process inside a public or management container may administer the host, mount its runtime socket or choose a release.

### 001.3 · Observed readiness

A declared image is an expectation. Readiness requires observed identity, network restrictions and a verified enforcing policy.

### 001.4 · Execution evidence

A missing observation is a gap. Runtime execution decisions require actual allow and deny evidence.

### Ownership

Assign one maintainer to root composition. 005 may request a new revision through the host interface. Only 001 may change the root bindings.

Changes to any of these principles require a recorded design decision, corresponding requirement and negative test, and review by the affected interface owner. Recheck the [plan](#doc-specs-001-appliance-plan-md) and [acceptance criteria](#doc-specs-001-appliance-spec-md) before integration.

---

<a id="doc-specs-001-appliance-spec-md"></a>

`specs/001-appliance/spec.md`

## 001 · Appliance installation and isolation · Specification

OpenWAF · 21 December 2026 · Platform engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

### Outcome and scope

An installer can prove which services are running and which clients can reach them, including immediately after boot.

Own the single root Compose project, managed Debian 13 host, bindings, isolation, reconciliation and host operations. Supply a host requirements profile and an evidence reader for customer-managed installations. The host administrator retains privileged changes there. 002 owns site semantics and 005 selects releases.

The source is the 21 December 2026 OpenWAF design, sections “Feature Decomposition”, “Functional requirements” (001), “Runtime requirements” and “Test requirements”. [Local principles](#doc-specs-001-appliance-constitution-part-md) apply. Story priorities order development within this feature. They do not waive any release gate.

### User stories

#### US1 · Install and reconcile a deployment · P1

The operator needs an accurate list of assets before scheduling policy, identity or maintenance work.

**Independent test** — Install a disposable Debian appliance and import a customer-host fixture against the same expected release.


| Given | When | Then |
| --- | --- | --- |
| One expected component and an optional component | the component is added, removed or rolled back | the observed inventory and versions follow the real change and missing or extra entries remain explicit |
| A valid image report but no host report | the customer variant is evaluated | the image result remains scoped to the image and the host check remains open |


**SC-001-01** — Account for every expected, unexpected, missing and unsupported component in both profiles. Refuse all mismatched host reports. The result requires every applicable expected observation for `HOST-02`, `HOST-01`, `NET-02`.

#### US2 · Restrict traffic and preserve enforcement through restart · P2

A healthy private origin must only receive approved traffic.

**Independent test** — Observe an authorised client, ordinary client and management station while restarting a disposable host.


| Given | When | Then |
| --- | --- | --- |
| A reachable healthy origin | a normal client uses the direct path after the comparison exception is removed | the network denies it while normal gateway traffic still succeeds |
| A starting service without an active policy | the host or containers restart | no protected route opens early and no management interface becomes public |


**SC-001-02** — Observe zero unauthorised listener, origin or management exposures before, during and after restart. The result requires every applicable expected observation for `NET-01`, `NET-02`, `RES-03`, `NET-05`, `HOST-03`.

#### US3 · Prove and maintain execution policy · P3

Inventory alone cannot demonstrate what runs.

**Independent test** — Run approved and unapproved inert fixtures on a disposable host, then compare operator workstation reports.


| Given | When | Then |
| --- | --- | --- |
| A previously trusted file replaced at its original path | execution is evaluated | the integrity change is detected and the unapproved fixture is refused |
| An annual review has lapsed | the old evidence is presented again | the review is overdue and the existing decision remains in history |


**SC-001-03** — Prove each approved and refused execution outcome with a matching record for every applicable location. Record every unverified path as a gap. The result requires every applicable expected observation for `HOST-01`, `HOST-03`.

### Functional requirements

Each row is mandatory in its applicable profile. The work items have independent operator and verification tasks in [the backlog](#doc-specs-001-appliance-tasks-md).

| Requirement | Story | Required behaviour | Cases | Control work |
| --- | --- | --- | --- | --- |
| FR-001-01 | US1 | Enumerate package and runtime identities, owner, source, observation time, exposure and support status on install, change and daily. Track missing and unexpected assets independently. | HOST-02 | INV-10, INV-11 |
| FR-001-02 | US1 | Assemble one project from digest-bound fragments. Remove defaults, restrict identities, mounts, capabilities, writable paths and resources. Isolate privileged host work. | HOST-01, NET-02 | — |
| FR-001-03 | US1 | On a customer host, import effective state and surface missing, mismatched, expired or unsupported evidence. Retire unsupported deployments and prevent their reinstatement. | HOST-02 | — |
| FR-001-04 | US2 | Bind service TCP 443 to the approved public IP and internal TLS 8443. Permit TCP 80 only for explicit redirect. Bind management 443 separately or to loopback behind the approved tunnel. | NET-01, NET-02, RES-03 | — |
| FR-001-05 | US2 | Use Docker’s iptables backend and Debian iptables-nft and ip6tables-nft. Apply host input and DOCKER-USER forwarding restrictions. Verify actual paths, trusted sources and family disablement where applicable. | NET-01, NET-02 | — |
| FR-001-06 | US2 | Reconcile effective configuration with the approved revision after restart and change. Admit traffic only after 002 readiness. Keep local management, protection and logging available without external connectivity. Report stale advisories. | RES-03, NET-05, HOST-03 | — |
| FR-001-07 | US3 | Generate a signed execution manifest. Stage explicit file trust and SHA-256 integrity with package changes. Verify fapolicyd and auditd on each applicable host, interpreter and filesystem before enforcing. | HOST-01 | EXE-10, EXE-11 |
| FR-001-08 | US3 | Import external workstation and Windows execution evidence separately. Verify allow and deny observations at the collector, after changes and at least annually. | HOST-03 | EXE-12, EXE-13 |


### Information exchanged

| Concept | Required fields | Responsibility |
| --- | --- | --- |
| Deployment | Profile, addresses, allowed and prohibited paths, services, readiness and active release | 001 compares the declared deployment with observed host and container state. |
| Inventory and installed component | Observation time, component ID, name, purpose, version, digest where applicable, source, support status and management metadata | 001 reconciles actual components with the release. 003 projects managed entries into the portal. |
| Release manifest | Commit, dependency locks, platform, software and image identities, configuration, policy and portal revisions | 005 identifies the candidate. 001 reports what is running. Verification compares the two. |


### Edge cases and acceptance

Include a missing observation, an unexpected binding, a stale host record and an unapproved binary. Verify a positive control before interpreting a negative response. Observe host sockets and effective forwarding from separate client, management and origin peers. Compare a fresh inventory and a customer evidence import after restart. Follow the [test contract](#doc-specs-acceptance-md) for timing, evidence, cleanup and failure classification. Feature checks supplement the original P0 and P1 families. Record them against the associated requirement.

| Case | Gate | Exercise | Required result | Requirements |
| --- | --- | --- | --- | --- |
| NET-01 | P0 | Run step 8 from the normal client and a separate authorised management location. Confirm the network policy decision. | Only declared paths work. A dead origin never counts as a successful restriction. | FR-001-04, FR-001-05 |
| NET-02 | P0 | Compare listeners, published container ports and approved paths before and after restart. | The public zone exposes only the declared frontend. Administration, metrics, fixture controls and runtime sockets remain restricted. | FR-001-02, FR-001-04, FR-001-05 |
| NET-05 | P1 | On a clean deployment disable outbound internet connectivity and voluntary sharing. | Approved local service, management and logging remain functional. No mandatory cloud registration. Stale update intelligence is reported. | FR-001-06 |
| RES-03 | P0 | Restart host and containers during ordinary traffic. | No public management exposure or startup interval with unprotected routing. Readiness follows active policy verification. | FR-001-04, FR-001-06 |
| HOST-01 | Feature check | Substitute an unexpected mount, default credential or runtime-socket exposure in an isolated candidate. | Reject each candidate. The clean deployment runs with distinct restricted identities and the declared writable paths. | FR-001-02, FR-001-07 |
| HOST-02 | Feature check | Import a valid customer-host report, then omit the boot observation and change its asset ID in independent copies. | Accept the first fixture only. Do not infer host state from the image or perform a host change. | FR-001-01, FR-001-03 |
| HOST-03 | Feature check | Compare the running baseline after an approved change, then simulate drift and a missed assessment using a controlled clock. | Schedule the change check, block unexplained drift and report stale evidence to the independent observer. | FR-001-06, FR-001-08 |


### Control acceptance links

Use the work-order test as well as each functional case. For external obligations, the product contribution is the site evidence check. The assessor verifies the actual site result.

| Requirement | Work order | Acceptance case | Evidence |
| --- | --- | --- | --- |
| FR-001-01 | INV-10 | TEST-INV-10 | inventory-diff.json |
| FR-001-01 | INV-11 | TEST-INV-11 | support-status.json |
| FR-001-07 | EXE-10 | TEST-EXE-10 | execution-manifest-diff.json |
| FR-001-08 | EXE-12 | TEST-EXE-12 | endpoint-execution.json |
| FR-001-07 | EXE-11 | TEST-EXE-11 | execution-decisions.json |
| FR-001-08 | EXE-13 | TEST-EXE-13 | execution-review.json |


### Assumptions and dependencies

005 supplies expected platform identity and release revision. 002 supplies policy readiness and public routes. 003 supplies the private binding. 004 supplies the event contract. Use stand-ins until each consumer is ready.

The site network administrator supplies addresses, address families, interfaces, resolver, time service, jump path and approved egress. The platform owner identifies supported platforms and execution-policy coverage. Block affected bindings or claims until proved.

The first independent result is a controlled development milestone. Product and site acceptance require the integrated observations in the [plan](#doc-specs-001-appliance-plan-md), [backlog](#doc-specs-001-appliance-tasks-md) and [review checklist](#doc-specs-001-appliance-checklist-md).

---

<a id="doc-specs-001-appliance-plan-md"></a>

`specs/001-appliance/plan.md`

## 001 · Appliance installation and isolation · Implementation plan

OpenWAF · 21 December 2026 · Platform engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

### First result

Install a stand-in gateway and private management service. Compare observed ports and routes to the approved matrix, restart and reconcile again.

### Design and interfaces

Compose the other teams’ service fragments. Apply Debian input rules and Docker forwarding controls at their actual enforcement points. Reconcile after boot, install, change, update and rollback. Provide a single host operation for the revision requested by 005. Keep traffic isolated while checking it.

**Proposed repository targets** — `compose.yaml` and `deploy/appliance/` for assembly, `deploy/debian/` for supplied host policy, `tools/inventory/` and `schemas/asset.schema.json` for observed state, `tests/appliance/` for network and restart tests.

**Inputs** — 005 supplies expected platform identity and release revision. 002 supplies policy readiness and public routes. 003 supplies the private binding. 004 supplies the event contract. Use stand-ins until each consumer is ready.

**Outputs** — Provide installed component snapshots to 003, asset IDs to the other owners, network and execution observations to 004, and staged, active or reverted state to 005.

**State and migration** — Observe packages, kernel, image digests, support dates and approved configuration. Store inventory snapshots against release and observation time. Keep site addresses, credential references and raw network evidence private.

### Selected components

| Component | Settings and responsibility |
| --- | --- |
| Debian 13, APT, unattended-upgrades and systemd | Use the managed host schedule above, signed origins, coordinated persistent timers, bounded lock retries and controlled reboots. Keep host maintenance outside application containers. |
| Docker Engine and the Docker Compose plugin | Use a single project, explicitly bound addresses and separate bridge networks for public and management services. Drop unnecessary privileges. Give application services no runtime socket. Assemble from pinned images. |
| Debian iptables-nft and ip6tables-nft with Docker's iptables backend | Use the nftables kernel facilities through the iptables compatibility tools. Filter host listeners on the input path and forwarded container traffic in the Docker-managed forwarding path using DOCKER-USER. Keep Docker's own filtering enabled. Verify actual packet paths, including published ports, both address families and restart. |
| fapolicyd and auditd | Use a file trust list generated from approved artefacts and SHA-256 integrity checks. Observe first on a replica, then enforce default-deny execution after host, interpreter, bind-mount and overlay tests. Collect execution and denial events with auditd. Record any uncovered path as a gap. |


### Configuration lifecycle

Use the versioned declaration and approved manifest as inputs. Keep site secrets behind protected references. Validate types, ranges, relationships and schema versions before staging. Reject conflicting or unsupported settings. Store observed state separately. A site change must preserve mandatory controls and pass the same validation as installation.

| Group | Input, default and restriction | Activation, migration and recovery |
| --- | --- | --- |
| Profile and release | Explicit managed Debian or container-only profile. Supply approved release and host evidence. | Validate before host work. A profile change needs a fresh inventory and commissioning. |
| Bindings and networks | Default deny. Require explicit service and private addresses, origin permissions, trusted peers and address families. | Recreate affected services while isolated. Reconcile after Docker and host restart. |
| Execution and storage | Only approved identities, mounts, file trust and resource ceilings. No permissive production fallback. | Refresh trust with packages, validate on replica and compare after activation. Revert together. |


### Implementation sequence

| Story | Requirement range | Build in this order | Verification |
| --- | --- | --- | --- |
| US1 | FR-001-01 to FR-001-03 | Implement the two installation profiles, independent expected inventory and host evidence boundary. Publish the component projection only after reconciliation. Assemble reviewed service fragments. Set explicit networks, validated bindings and least privileges. Compare the fully rendered output to policy before deployment. | SC-001-01 |
| US2 | FR-001-04 to FR-001-06 | Render the approved matrix for both packet paths. Enforce origin, device, DNS, update, log and management restrictions. Isolate the temporary comparison path from deployment configuration. Implement stage, validate, activate, inspect and eligible revert with the expected active revision. Tie readiness to the running policy, effective bindings and health checks. | SC-001-02 |
| US3 | FR-001-07 to FR-001-08 | Connect the reviewed execution fixtures to the runtime and 004 collector. Preserve allowed and denied results for each location and record unsupported coverage separately. | SC-001-03 |


### Platform admission

On the managed profile, 001 owns the host operation and network rules. Let 005 select and authorise the release. On a customer host, inspect exported host, device and upstream firewall evidence. Never grant host privileges to the stack to fill a gap. Inspect effective mandatory access controls, read-only mounts, temporary writes and resource limits by service, plus the actual IPv4 and IPv6 input and forwarding paths. Confirm a disallowed flow at a healthy target with an independent peer.

Move from isolated to staged, then verified, then admitted. Record the expected predecessor, release, resolved configuration, actual listeners, service identity, policy digest and observed allow and denial. Repeat after recreation, reboot and rollback. If admission fails, keep affected routes closed and give 005 the failed observations. Verify direct management and origin denial during transitions as well as afterwards.

Use the directed paths in the shared acceptance document as the minimum test matrix. Include negative tests for drift, an address family accidentally restored, unexpected host management exposure, absent device evidence and a service accidentally published on all addresses.

### Integration and verification

Use pytest, Goss, Docker Compose, systemctl, journalctl, ss, dig, curl, OpenSSL, fapolicyd and auditd. Exercise both installation profiles with a deployment, an independent path policy, two inventory revisions and a customer report. Include a missing observation, an unexpected binding, a stale host record and an unapproved binary. Observe host sockets and effective forwarding from separate client, management and origin peers. Compare a fresh inventory and a customer evidence import after restart.

Apply the approved path matrix and compare actual installed identity, restart and execution results. Obtain the customer host and physical device evidence.

Record time, platform, actual revisions and result references against [each case](#doc-specs-001-appliance-spec-md). Re-run affected checks after every correction. Apply the [shared evidence rules](#doc-specs-acceptance-md) and the [control assignments](../specs/control-matrix.json).

### Constitution review

Assign one maintainer to root composition. 005 may request a new revision through the host interface. Only 001 may change the root bindings. The design is consistent with the supplied project conventions and [feature principles](#doc-specs-001-appliance-constitution-part-md). Recheck against the checkout before implementation and after integration. A planned test provides no evidence of execution.

### Commissioning inputs

**NEEDS CLARIFICATION** — The site network administrator supplies addresses, address families, interfaces, resolver, time service, jump path and approved egress. The platform owner identifies supported platforms and execution-policy coverage. Block affected bindings or claims until proved.

Use synthetic values in isolated fixtures. Record actual decisions under site custody. Never copy a fixture address or trust relationship into an installation.

---

<a id="doc-specs-001-appliance-tasks-md"></a>

`specs/001-appliance/tasks.md`

## 001 · Appliance installation and isolation · Implementation tasks

OpenWAF · 21 December 2026 · Platform engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

Use the [specification](#doc-specs-001-appliance-spec-md) and [plan](#doc-specs-001-appliance-plan-md). Paths are proposed targets relative to the repository root. Track tasks by feature and local task number. Only tasks marked `[P]` may proceed together within a phase once their inputs exist. Each story can start against the shared examples. Use real producer output before signing off.

### 1. Interfaces and test data

- [ ] T001 Confirm the Wave 0 contract with the supplying teams. Record versions, assumptions and independently reviewed results in `tests/appliance/contracts/`. Assign one maintainer to root composition. 005 may request a new revision through the host interface. Only 001 may change the root bindings.
- [ ] T002 [P] Create the positive fixtures in `tests/appliance/fixtures/valid/` using a deployment, an independent path policy, two inventory revisions and a customer report.
- [ ] T003 [P] Create separate negative fixtures in `tests/appliance/fixtures/invalid/` covering a missing observation, an unexpected binding, a stale host record and an unapproved binary.
- [ ] T004 Connect the fixture suites to the shared local and CI commands. Show that incorrect inputs fail for the expected reason. Observe host sockets and effective forwarding from separate client, management and origin peers. Compare a fresh inventory and a customer evidence import after restart.

### 2. Build by story

Phase 3 work can start as soon as its listed dependencies exist. Complete the relevant work orders before closing each story. The story check here covers the functional slice.

#### US1 · Install and reconcile a deployment

- [ ] T005 [US1] Write failing assertions under `tests/appliance/us1/` for `FR-001-01`, `FR-001-02`, `FR-001-03`. Cover `HOST-02`, `HOST-01`, `NET-02`. Install a disposable Debian appliance and import a customer-host fixture against the same expected release.
- [ ] T006 [US1] `deploy/appliance/` — Implement the two installation profiles, independent expected inventory and host evidence boundary. Publish the component projection only after reconciliation.
- [ ] T007 [US1] `compose.yaml` — Assemble reviewed service fragments. Set explicit networks, validated bindings and least privileges. Compare the fully rendered output to policy before deployment.
- [ ] T008 [US1] Check SC-001-01. Use dpkg-query, uname, host-side runtime observation, Goss and an independent installation report. Repeat after removal and rollback. Store the redacted run and failure history under the feature evidence reference.

#### US2 · Restrict traffic and preserve enforcement through restart

- [ ] T009 [US2] Write failing assertions under `tests/appliance/us2/` for `FR-001-04`, `FR-001-05`, `FR-001-06`. Cover `NET-01`, `NET-02`, `RES-03`, `NET-05`, `HOST-03`. Observe an authorised client, ordinary client and management station while restarting a disposable host.
- [ ] T010 [US2] `deploy/appliance/network/` — Render the approved matrix for both packet paths. Enforce origin, device, DNS, update, log and management restrictions. Isolate the temporary comparison path from deployment configuration.
- [ ] T011 [US2] `deploy/appliance/activation/` — Implement stage, validate, activate, inspect and eligible revert with the expected active revision. Tie readiness to the running policy, effective bindings and health checks.
- [ ] T012 [US2] Check SC-001-02. Pair ss, dig and Goss observations with approved protocol requests and independent firewall records. Recheck after restart with internet egress disabled. Store the redacted run and failure history under the feature evidence reference.

#### US3 · Prove and maintain execution policy

- [ ] T013 [US3] Write failing assertions under `tests/appliance/us3/` for `FR-001-07`, `FR-001-08`. Cover `HOST-01`, `HOST-03`. Run approved and unapproved inert fixtures on a disposable host, then compare operator workstation reports.
- [ ] T014 [US3] `tests/appliance/execution/` — Connect the reviewed execution fixtures to the runtime and 004 collector. Preserve allowed and denied results for each location and record unsupported coverage separately.
- [ ] T015 [US3] Check SC-001-03. Use a controlled policy and disposable packages. Record the actual enforcement decision and central receipt. Revert test-only trust and check the original policy. Store the redacted run and failure history under the feature evidence reference.

### 3. Control implementation and operator verification

Use the order IDs for cross-feature dependencies. Each order binds a product or integration deliverable, customer work and an independently checkable result. For an external control, implement the evidence intake and verify the site outcome separately. A fixture alone cannot satisfy the site obligation. Store evidence under the protected deployment and run prefix. A filename below is the evidence leaf.

#### INV-10 · Build the asset reconciler

FR-001-01 · Platform engineer · Depends on Wave 0 examples.

**Statement references** — `E8-ML2-APP-01`, `E8-ML2-OS-01`

- [ ] T016 [US1] INV-10 · `tools/inventory`, `schemas/asset.schema.json` — Collect installed Debian package versions with dpkg-query, the running kernel with uname, runtime image digests from a host-side collector and the Syft SBOM for every release. Join on site, asset ID, component and version. Record exposure, owner, support end date, data source and last observation. Report missing and unexpected assets separately.
- [ ] T017 [US1] INV-10 · Site asset owner — Import the site asset register and host, provider, appliance firmware, endpoint and service inventories. Include the upstream application and test runners. Reconcile new installs and removals, including assets outside the product.
- [ ] T018 [US1] TEST-INV-10 · Use dpkg-query, uname, Syft and runtime inventory. Add a synthetic host and an unexpected package to separate fixtures. Remove one expected runtime image. The report identifies all three differences. A collector outage leaves prior records stale instead of silently deleting them. Save `inventory-diff.json`. On install or change and daily. Maximum discovery interval 14 days.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

#### INV-11 · Remove end-of-support software

FR-001-01 · Release engineer · Depends on `INV-10`.

**Statement references** — `E8-ML2-APP-10`, `E8-ML2-APP-11`, `E8-ML2-OS-08`

- [ ] T019 [US1] INV-11 · `policies/support.json`, `ops/retire.md` — Store vendor support evidence and dates for base OS, images, recovery media and priority products. Warn 90 and 30 days before support ends. Reject unsupported releases and prevent fallback to a retired image. Provide a tested replacement or decommissioning procedure.
- [ ] T020 [US1] INV-11 · Site asset owner — Replace expired operating systems. Remove unsupported online services and office suites, browsers, extensions, email clients, PDF software, security products and legacy Flash. Remove their routes, package sources and startup entries.
- [ ] T021 [US1] TEST-INV-11 · Use pytest with a support-date fixture. Expire a fixture on the clock. Verify blocked promotion, a retirement ticket and removal from the live and recovery inventories. Unknown support dates require review. Save `support-status.json`. Daily, on build and before rollback.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

#### EXE-10 · Generate the approved execution manifest

FR-001-07 · Platform engineer · Depends on `INV-10`.

**Statement references** — `E8-ML2-EXE-02`, `E8-ML2-EXE-03`, `E8-ML2-EXE-04`, `E8-ML2-EXE-05`

- [ ] T022 [US3] EXE-10 · `build/execution-manifest`, `policies/execution.json` — From approved release inputs produce a signed inventory of executable files, libraries, interpreters, scripts and installers, including product extensions. Map paths, content identities, versions and permitted roles across image layers, host files and mounted volumes. Reject location-only trust in writable folders. Record platform-specific executable types.
- [ ] T023 [US3] EXE-10 · Site platform administrator — Approve the permitted set and update process. Account for administrator tools and recovery components separately. Record file classes the chosen enforcement engine cannot mediate.
- [ ] T024 [US3] TEST-EXE-10 · Use Syft plus a signed file manifest and diff. Add an unknown benign file to a disposable package and replace one approved file without changing its path. The manifest diff flags both. Rebuilding the identical release produces the same list. Save `execution-manifest-diff.json`. Each build, package change and extension installation.

**Failure response** — Keep an independent recovery console. Restore the previous approved policy together with the matching software. Keep uncovered paths open as findings.

#### EXE-12 · Deploy workstation and Windows execution controls

FR-001-08 · Endpoint administrator · Depends on `INV-10`.

**Statement references** — `E8-ML2-EXE-01`, `E8-ML2-EXE-03`, `E8-ML2-EXE-04`, `E8-ML2-EXE-05`, `E8-ML2-EXE-06`, `E8-ML2-EXE-08`

- [ ] T025 [US3] EXE-12 · `commissioning/workstation-execution.csv`, `tests/endpoint-import` — Provide an import format for device ID, active policy ID, enforcement state, blocklist revision, file class, path class, decision and central event ID. Require per-device evidence. Do not install Windows components in the appliance.
- [ ] T026 [US3] EXE-12 · Site platform administrator — On managed Windows endpoints deploy an enforced allow policy such as App Control for Business with the current Microsoft recommended application block rules. Cover scripts, executables, libraries, installers, compiled HTML, HTML applications and control panel applets where supported. Include workstations and exposed Windows servers.
- [ ] T027 [US3] TEST-EXE-12 · Use Effective policy export and fixture importer. Import approved and denied inert fixture outcomes across profiles, temporary folders and other locations. Detect an audit-only policy, a missing blocklist or an uncovered file class. Retain endpoint and collector references. Save `endpoint-execution.json`. At enrolment and after endpoint policy or baseline changes.

**Failure response** — Keep an independent recovery console. Restore the previous approved policy together with the matching software. Keep uncovered paths open as findings.

#### EXE-11 · Enforce the Debian execution policy

FR-001-07 · Platform engineer · Depends on `EXE-10`.

**Statement references** — `E8-ML2-EXE-02`, `E8-ML2-EXE-03`, `E8-ML2-EXE-04`, `E8-ML2-EXE-05`, `E8-ML2-EXE-08`

- [ ] T028 [US3] EXE-11 · `deploy/debian/fapolicyd/`, `tests/execution` — On a representative VM, evaluate fapolicyd with an explicit file trust source built from approved release artefacts, SHA-256 content integrity checking and deny-by-default execution rules. Stage trust updates with package changes. Verify local policy support before enforcing. Test interpreter inputs, library loads, host, bind mounts, overlay filesystems and writable paths individually. Require a second enforcement point or record a gap for unsupported paths.
- [ ] T029 [US3] EXE-11 · Site platform administrator — Approve a recovery route and a known-good rule set before rollout. For a customer host, obtain equivalent enforcement records from its administrator. A container-only install cannot assert host coverage.
- [ ] T030 [US3] TEST-EXE-11 · Use fapolicyd, file trust manifest and audit records. Run harmless approved and unapproved fixtures in each applicable class, including profile and temporary folders. Approved work succeeds, unapproved operations are denied and both decisions are recorded. Fail coverage for any path tested only in audit mode. Repeat after a real package update on the replica. Save `execution-decisions.json`. Before activation and after policy, image, mount or kernel changes.

**Failure response** — Keep an independent recovery console. Restore the previous approved policy together with the matching software. Keep uncovered paths open as findings.

#### EXE-13 · Schedule rule review and independent revalidation

FR-001-08 · Security owner · Depends on `EXE-10`.

**Statement references** — `E8-ML2-EXE-07`

- [ ] T031 [US3] EXE-13 · `ops/review-execution`, `records/execution-review.schema.json` — Track the policy digest, accountable reviewer and last validation date. Issue a reminder 30 days before the annual limit. Re-run the supported execution fixture suite after each policy change and at least annually.
- [ ] T032 [US3] EXE-13 · Site platform administrator — Remove obsolete permissions and document identities, scope and expiry of retained exceptions. Include each applicable host and workstation class.
- [ ] T033 [US3] TEST-EXE-13 · Use Scheduled CI replay and signed review record. Advance a review fixture to the due date and withhold approval. Flag overdue status. A new policy digest invalidates review evidence from the old release. Save `execution-review.json`. On change and at least annually.

**Failure response** — Keep an independent recovery console. Restore the previous approved policy together with the matching software. Keep uncovered paths open as findings.

### 4. Integration, portal and operations

003 coordinates the following work. Supply the records for 001 to the same build. The portal cases are defined in [003](#doc-specs-003-administration-spec-md).

| Order | 003 responsibility | Acceptance |
| --- | --- | --- |
| TASK-PORT-01 | Validate the installation inventory and create one sanitised entry per managed component. Reject duplicate IDs, missing versions, unsafe links and secret-bearing input. | PORT-01, PORT-06 |
| TASK-PORT-02 | Build the responsive MudBlazor menu and Hugo guides. Bundle local assets and apply the same approved colours. | PORT-02, PORT-07 |
| TASK-PORT-03 | Package the unprivileged management NGINX service, private routes and Compose fragment. | PORT-03, PORT-04, PORT-05 |
| TASK-PORT-04 | Regenerate on installation, upgrade, removal, reconfiguration, documentation change and rollback. Check local links, destinations and revisions before switching the portal and routes together. | PORT-01, PORT-06 |
| TASK-PORT-05 | Ship pre-installation instructions and a separate recovery bundle covering portal, certificate, identity and configuration failures. | PORT-02, PORT-05, PORT-07 |
| TASK-PORT-06 | Automate browser, protocol, isolation and release checks. Include generated content, dependencies, routes and the final image in security verification. | PORT-01 through PORT-07 |


- [ ] T034 Complete the 001 contribution to TASK-PORT-01 through TASK-PORT-06. Supply version, purpose, dependencies, native or headless administration, local developer, operations and how-to guides plus the upstream destination in `docs/appliance/`. Check PORT-01 through PORT-07 with 003.
- [ ] T035 Replace stand-ins with versioned producer output. Apply the approved path matrix and compare actual installed identity, restart and execution results. Obtain the customer host and physical device evidence. Capture effective settings and expiry separately for managed and customer-hosted deployments.
- [ ] T036 Review all applicable [matrix rows](../specs/control-matrix.json) with the designated owners. Implement and verify the product duties. Register operator evidence, unsupported paths, treatment, recheck and any time-limited exceptions separately.

### 5. Final candidate and handoff

005 coordinates one decision for the candidate. Each implementing agent must complete the following work on its contribution after the final change, repair findings and provide evidence to 005.

- [ ] T037 SEC-01 · Freeze the candidate from a clean build. Produce `release-manifest.json` and a per-platform SBOM covering images, rules, extensions, portal, generated guides, installer, updater and recovery assets.
- [ ] T038 SEC-02 · Check source, configuration generation, secrets and direct and transitive dependencies. Include packaged browser code and the authorisation, error and redaction paths.
- [ ] T039 SEC-03 · Scan the exact shipped images and rendered deployment. Check host coverage, actual privileges, mounts, listeners, origin restrictions, logging and enforcement on an isolated installation.
- [ ] T040 SEC-04 · Track every confirmed finding to the affected component and owner. Repair the source, dependency, image, rule or configuration. Remove or replace affected functionality where appropriate. Preserve evidence of the original problem.
- [ ] T041 SEC-05 · Add a regression assertion, rebuild from versioned inputs, regenerate the inventory and rescan. Repeat functional, security, update, isolation and recovery checks. Match each correction to evidence on the new candidate.
- [ ] T042 SEC-06 · Require matching local and CI decisions. Prove that stale data, failed or missing checks, changed digests and unresolved findings stop automatic promotion. Promote only the verified candidate and compare deployed digests with approved ones.
- [ ] T043 Complete [the review](#doc-specs-001-appliance-checklist-md). After implementation write `specs/001-appliance/handoff.md` with actual revisions, commands, observations, residual gaps, site actions and rollback steps. Leave unexecuted checks open.

---

<a id="doc-specs-001-appliance-checklist-md"></a>

`specs/001-appliance/checklist.md`

## 001 · Appliance installation and isolation · Review checklist

OpenWAF · 21 December 2026 · Platform engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

Review [requirements](#doc-specs-001-appliance-spec-md), [implementation plan](#doc-specs-001-appliance-plan-md) and [tasks](#doc-specs-001-appliance-tasks-md) against the actual candidate. Record the reviewer, revision, result and evidence reference for each item. An unchecked item is pending.


### Design and contracts

- [ ] CHK001 The scope matches design feature 001 and its implementation wave. Every in-scope behaviour is stated and deferred extensions remain outside this release.
- [ ] CHK002 The [local principles](#doc-specs-001-appliance-constitution-part-md) and repository rules hold. Assign one maintainer to root composition. 005 may request a new revision through the host interface. Only 001 may change the root bindings.
- [ ] CHK003 Proposed paths have been checked against the actual checkout, ownership and build. No unresolved template content or conflicting defaults remain.
- [ ] CHK004 Naming uses domain nouns and verb phrases. Where .NET is used, the namespace, assembly names, reference direction, serialisation and actual server access checks agree.
- [ ] CHK005 Profile duties are separate. All commissioning values have an owner, verification step and consequence if absent.
- [ ] CHK006 Changes cover configuration validation, observed activation, interruption, expiry, reversal and invalid input where applicable.

### Stories and operational evidence

- [ ] CHK007 US1 · Install and reconcile a deployment has working evidence for SC-001-01, FR-001-01 through FR-001-03 and `HOST-02`, `HOST-01`, `NET-02`.
- [ ] CHK008 US2 · Restrict traffic and preserve enforcement through restart has working evidence for SC-001-02, FR-001-04 through FR-001-06 and `NET-01`, `NET-02`, `RES-03`, `NET-05`, `HOST-03`.
- [ ] CHK009 US3 · Prove and maintain execution policy has working evidence for SC-001-03, FR-001-07 through FR-001-08 and `HOST-01`, `HOST-03`.
- [ ] CHK010 The matrix covers approved, denied and comparison-only paths on each family.
- [ ] CHK011 Restart traces show no uninspected interval or transient public management binding.
- [ ] CHK012 Execution evidence covers profiles, mounts and overlay paths. Unsupported cases stay visible.

### Coverage and handoff

- [ ] CHK013 Each work order has completed dependencies, engineering evidence, site responsibility and a verified or explicitly outstanding operator result. Check `INV-10`, `INV-11`, `EXE-10`, `EXE-12`, `EXE-11`, `EXE-13`.
- [ ] CHK014 Every applicable control, asset, variant and domain maps to a requirement, current test, evidence, reviewer and next review. No missing evidence has been interpreted as an exclusion.
- [ ] CHK015 All six portal orders are traceable. PORT-01 through PORT-07 have the required observations for this milestone. The shipped local and recovery instructions match the running revision.
- [ ] CHK016 SEC-01 through SEC-06 were run on the final candidate. Each correction has an original record, regression, rebuilt identity and rescan. No automatic approval relies on a waiver.
- [ ] CHK017 Release, commissioning and assessment decisions are recorded independently. The implementation handoff includes reproducible checks, outstanding operator work, measured outcomes and rollback.

---

<a id="doc-specs-002-protection-constitution-part-md"></a>

`specs/002-protection/constitution-part.md`

## 002 · Web application protection · Constitution addendum

OpenWAF · 21 December 2026 · Gateway engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

These principles apply within `specs/002-protection/` and its implementation. Apply them together with the repository rules. Record a conflict before changing a boundary.

### 002.1 · Site integrity

Bind hostname, origin identity and policy as one reviewed change. No unknown host may inherit another site.

### 002.2 · Enforcement

An enforcing route has no uninspected fallback. Detection-only runs belong in the replica.

### 002.3 · Transaction integrity

A decision, a dispatch and an origin receipt are three separate facts. A refusal requires attributable, complete evidence.

### 002.4 · Independent proof

The synthetic marker exercises the enforcement path. Measure the shipped rules separately.

### Ownership

Keep site and policy validation under one owner. Use the packaged module and image. The independent verifier owns expectations and final adjudication.

Changes to any of these principles require a recorded design decision, corresponding requirement and negative test, and review by the affected interface owner. Recheck the [plan](#doc-specs-002-protection-plan-md) and [acceptance criteria](#doc-specs-002-protection-spec-md) before integration.

---

<a id="doc-specs-002-protection-spec-md"></a>

`specs/002-protection/spec.md`

## 002 · Web application protection · Specification

OpenWAF · 21 December 2026 · Gateway engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

### Outcome and scope

An application owner can publish a site, keep legitimate transactions working and prove which requests reached a healthy origin.

Own the public NGINX configuration, ModSecurity-nginx connector, libModSecurity 3, OWASP CRS 4.25.x LTS and CyberAus inbound policy. Own the comparison contract and provide the independent verifier with the observations it needs. 001 owns network publication. 005 owns promotion.

The source is the 21 December 2026 OpenWAF design, sections “Feature Decomposition”, “Functional requirements” (002), “Runtime requirements” and “Test requirements”. [Local principles](#doc-specs-002-protection-constitution-part-md) apply. Story priorities order development within this feature. They do not waive any release gate.

### User stories

#### US1 · Publish a site without changing its behaviour · P1

Reachability, TLS identity and ordinary application semantics are prerequisites for a useful WAF.

**Independent test** — Exercise two fixture hosts with distinct origins and certificates through a running gateway.


| Given | When | Then |
| --- | --- | --- |
| Two registered hostnames | the client addresses each and then an unregistered hostname | only each registered site reaches its own origin under its own policy |
| A valid public certificate but an incorrect upstream identity | a request is made | the gateway rejects the connection before the application receives a request |


**SC-002-01** — Preserve the agreed outcome of every critical legitimate workflow. Require exactly one intended change for each successful write and zero cross-site dispatches. The result requires every applicable expected observation for `NET-03`, `NET-04`, `WEB-02`, `TLS-01`, `API-01`, `API-02`, `WEB-01`, `WEB-03`, `API-03`, `RES-02`.

#### US2 · Enforce and change a policy safely · P2

Site-specific exceptions and updates must preserve inspection.

**Independent test** — Exercise normal, marked and authorised exception cases in a disposable replica, including expiry and an invalid candidate.


| Given | When | Then |
| --- | --- | --- |
| An expiring exception limited to one route and rule | the clock crosses expiry | only the approved scope changes and normal enforcement returns without affecting a second site |
| A missing engine, stale candidate or invalid bundle | the deployment attempts activation | the verified combination remains active or the protected route stays isolated |


**SC-002-02** — Obtain the expected rule ID and zero origin receipts for each mandatory denial. Keep the prior site digest on every rejected change. The result requires every applicable expected observation for `WAF-03`, `SITE-01`, `WAF-01`, `WAF-02`, `RES-01`, `WAF-04`, `WAF-06`, `WAF-07`.

#### US3 · Obtain an independent verdict · P3

A misleading HTTP response could otherwise be reported as successful protection.

**Independent test** — The independent verifier first consumes labelled receipts including missing and late records, then uses the live two-path rig.


| Given | When | Then |
| --- | --- | --- |
| An unmarked successful control on either side of the marked denial | the verifier reconciles a complete observation window | the expected rule and no dispatch, receipt or mutation are all required |
| A synthetic backend 403 or a lost observer | the verifier assesses the result | neither case counts as a WAF block and affirmative failure evidence takes priority |


**SC-002-03** — Correctly classify every defective verifier fixture, complete all eight steps and meet the pre-agreed workload and accuracy budgets. The result requires every applicable expected observation for `RIG-01`, `RIG-02`, `WAF-01`, `RIG-03`, `RIG-04`, `WAF-05`, `API-04`, `PERF-01`, `PERF-02`.

### Functional requirements

Each row is mandatory in its applicable profile. The work items have independent operator and verification tasks in [the backlog](#doc-specs-002-protection-tasks-md).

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


### Information exchanged

| Concept | Required fields | Responsibility |
| --- | --- | --- |
| Site and origin | Public hostname, certificate reference, upstream address and identity, trusted proxies, limits, timeouts and policy reference | 002 resolves the hostname to the intended origin and active policy together. |
| Policy and exception | Rule bundle and digest, revision, mode, rule identifier, exception scope and expiry | 002 validates a change against its site. 005 uses the same validation before activation. |
| Decision and audit event | Event and correlation identifiers, time, client or actor, site or target, active revision, action and outcome. Include rule, mode, policy digest and dispatch result for inspection decisions. | 004 correlates events from the gateway, administrator and updater with customer collector receipts. |
| Verification result | Run, case and request IDs, observer, expected and actual decisions, receipts, state revisions, completeness, verdict and evidence references | The independent verifier joins observations for the same request and preserves contradictory or missing evidence. |


### Edge cases and acceptance

Include a wrong upstream identity, a stale site change, duplicate IDs and incomplete origin receipts. Verify a positive control before interpreting a negative response. Use separate client, gateway, IIS and Goat records. Verify the same healthy instance before and after the decision. The independent verifier owns RIG-01–04 and adjudicates WAF-01. Follow the [test contract](#doc-specs-acceptance-md) for timing, evidence, cleanup and failure classification. Feature checks supplement the original P0 and P1 families. Record them against the associated requirement.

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


Use the [eight-step protocol](#doc-specs-002-protection-plan-md) for WAF-01. A synthetic test rule only establishes that the enforcement path works. Report shipped-rule results separately.

### Assumptions and dependencies

001 provides addresses and readiness controls. 004 defines event fields. 005 supplies the signed candidate and observed active revision. Use a local healthy origin and synthetic receipts until independent IIS observations exist.

The application owner sets real names, expected certificate identity, trusted hops, body and rate limits, timeouts, supported transfers and critical workflows. Agree load, resource budgets, tolerated non-critical denials and observation delay before measuring. Missing budgets leave the related result pending.

The first independent result is a controlled development milestone. Product and site acceptance require the integrated observations in the [plan](#doc-specs-002-protection-plan-md), [backlog](#doc-specs-002-protection-tasks-md) and [review checklist](#doc-specs-002-protection-checklist-md).

---

<a id="doc-specs-002-protection-plan-md"></a>

`specs/002-protection/plan.md`

## 002 · Web application protection · Implementation plan

OpenWAF · 21 December 2026 · Gateway engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

### First result

Use a healthy local fixture. Show allow, denial and allow. Reject an invalid candidate, then confirm the previous digest and decisions. Repeat with the real packaged service.

### Design and interfaces

Verify the NGINX image, connector, library and rules as a combination under Compose. Render each site into an isolated candidate. Validate syntax, trust, intended decisions, legitimate traffic and active revision before switching. Share the validator with 005. Record versions even when only one component changes.

**Proposed repository targets** — `deploy/gateway/` for the service fragment and renderer, `policies/gateway/` for reviewed rules and exceptions, `tests/protection/` for contracts and regressions, `tests/verification/` for the independently maintained verdict checks.

**Inputs** — 001 provides addresses and readiness controls. 004 defines event fields. 005 supplies the signed candidate and observed active revision. Use a local healthy origin and synthetic receipts until independent IIS observations exist.

**Outputs** — Return validation results, effective policy digest and readiness to 001 and 005. Emit decisions to 004. Supply the supported-site contract and change examples to 003.

**State and migration** — Persist approved site and policy revisions, digest, expiry and previous eligible set. Use certificate references. Keep raw matched data on restricted storage. Public evidence contains only sanitised references.

### Selected components

| Component | Settings and responsibility |
| --- | --- |
| NGINX OSS, ModSecurity-nginx and libModSecurity 3 | Use the upstream combined build to keep the dynamic module and NGINX binary aligned. Bind public HTTPS only to the service address. Run unprivileged. Reject unknown hosts and never proxy to an origin without the intended policy. |
| OWASP Core Rule Set 4.25.x LTS and versioned CyberAus policy | Use the matching LTS rule bundle, local signed policy revisions and site-scoped exceptions. Separate upstream rule updates from local policy changes. Re-run the compatibility and legitimate traffic suites for both. |


### Configuration lifecycle

Use the versioned declaration and approved manifest as inputs. Keep site secrets behind protected references. Validate types, ranges, relationships and schema versions before staging. Reject conflicting or unsupported settings. Store observed state separately. A site change must preserve mandatory controls and pass the same validation as installation.

| Group | Input, default and restriction | Activation, migration and recovery |
| --- | --- | --- |
| Site and origin | One approved mapping, identity, certificate reference, trusted hops and policy revision per site. No catch-all origin. | Render and validate together. Reload after checking the expected revision. Verify the active digest. |
| Limits and exceptions | Require owner-approved body, rate and time budgets. Declare exemptions by rule, site, route, reason, approver and expiry. | Revalidate on change and expiry. Restore normal policy at expiry even if the editor is unavailable. |
| Engine and certificates | Require aligned module, library and rules. Reject an incompatible build or expired trust. | Replace binaries as an eligible image. Validate certificate rotation and failed renewal without weakening identity checks. |


### Implementation sequence

| Story | Requirement range | Build in this order | Verification |
| --- | --- | --- | --- |
| US1 | FR-002-01 to FR-002-04 | Define and validate the site contract and trusted hops. Render explicit matching, header, upstream, body and retry policies. Include a cleanly rejected unknown host. Render per-site trust and expected server name. Check correct public and upstream identity, controlled failed replacement and continuity after rotation. Implement the application API and browser parity suite with synthetic roles. Verify actual writes and isolate sessions between users. | SC-002-01 |
| US2 | FR-002-05 to FR-002-08 | Separate CRS and local signed rules. Create an inert test-only marker with an agreed ID and response. Keep it outside production rules and metrics. Implement signature, scope, expiry, syntax, fixture and revision checks. Supply the same validation result to installation and updates. Supply a digest-bound Compose fragment, readiness, reduced privileges and policy logging. Test loss of inspection and recovery with no bypass. | SC-002-02 |
| US3 | FR-002-09 to FR-002-12 | Assign an independent verifier to implement the receipt contract, invalid-run fixtures and verdict precedence. Keep evidence access separate from the gateway. Integrate the agreed Trex and Goat operations. Schedule the isolated Windows session, verify clock and state, remove comparison access and export sanitised proof before teardown. Run the legitimate corpus, supported go-ftw set and k6 comparison and soak. Record unsupported cases and critical workflows separately. | SC-002-03 |


### Gateway settings

Start from `ghcr.io/coreruleset/modsecurity-crs:4.25-nginx-lts` for discovery. Resolve and verify the specific platform manifest before deployment. A moving tag alone cannot identify an approved build. Explicitly enable upstream certificate verification because the image defaults to it being off. Check the NGINX, connector, library and rule versions separately, even when the CRS version has not changed.

| Setting | Initial configuration | Verification |
| --- | --- | --- |
| Public listener | Publish the service IP on TCP 443 to the unprivileged container's TLS listener on 8443. Leave HTTP unpublished unless a deliberate redirect is required. | Only listed public sites respond. No public route reaches administration. |
| Upstream TLS | Set `PROXY_SSL_VERIFY=on`, `PROXY_SSL_SERVER_NAME=on` and `PROXY_SSL_CA_CERT_FILE` to the approved trust bundle. Set `proxy_ssl_name` explicitly to the expected origin DNS identity when using an address or upstream alias. | A trusted matching certificate succeeds. A wrong identity or untrusted chain prevents the HTTP transaction. Inspect the rendered NGINX configuration for every site. |
| Inspection | Set `MODSEC_RULE_ENGINE=On`, `MODSEC_REQ_BODY_ACCESS=On` and `MODSEC_REQ_BODY_LIMIT_ACTION=Reject`. Set size limits per application and align NGINX and engine limits. | Normal bodies pass, oversized bodies follow the declared rejection policy, and mandatory inspection never degrades to partial inspection. |
| Inbound policy | Start with `BLOCKING_PARANOIA=1`, `DETECTION_PARANOIA=1` and `ANOMALY_INBOUND=5`. Use `MODSEC_RESP_BODY_ACCESS=Off` for the initial inbound profile. | Record this as request protection. No response-body protection claim. Review legitimate traffic before increasing sensitivity. Use expiring exceptions scoped to the affected rule and route. |
| Evidence | Generate the request ID at the gateway. Bind ModSecurity transaction ID and the upstream request ID to that value. Record dispatch, site, revision, rule and outcome. Restrict raw audit data and allow-list fields before export. | Reconcile each transaction with the independent origin record. Check for secrets in matched data, URLs and audit messages as well as headers and bodies. |

The example site uses `www.example.com.au`, upstream `https://192.168.1.50:443`, profile `aspnet-framework`, blocking mode, policy `cyberaus-standard`, local certificates and local logging. Supply the actual origin certificate identity at commissioning. The example IP alone does not establish that identity.

### Independent verification

Use the proposed Windows Server 2025 / IIS host and authenticated Goat web API as the reference origin. The protected and reference paths must reach the same build and backing state. Treat the Windows VM as a temporary test dependency. OpenWAF must still be deployable entirely on premises with an open-source runtime.

| Participant | Responsibility | Independent record |
| --- | --- | --- |
| Trex | Run a versioned case against the selected path. Send one request per intended transaction. | Case and request IDs, route, timings, response and any network error |
| OpenWAF | Apply the active policy and record the final action. | Ingress ID, site, policy digest, engine mode, rule ID, action and upstream dispatch result |
| IIS | Observe requests at the first point on the protected origin, including requests rejected before Goat. | Origin access record with correlation ID, status and time |
| Goat | Authenticate and authorise the operation. Hold the test state and record changes. | Instance ID, build, run ID, initial and final state, monotonic revision and handler invocation count |
| Independent verifier | Read protected records, check completeness and reconcile the result. | Verdict, supporting record IDs, missing observations and discrepancies |

Treat these as interface requirements. Confirm the actual API and logging fields before running. Use an isolated, disposable test deployment and a synthetic identity. Give the verifier separate read access. Keep reset and fixture administration on the test control path. If Goat is a single global state machine, serialise all state-changing runs. A reset must preserve earlier evidence.

##### Modes

- **Comparison.** Only the isolated test harness can access the reference path. Use it for functional baselines and harmless state changes. The origin stays private. Do not expose a second public endpoint.
- **Deployment.** Remove the comparison exception. Verify that the normal client cannot contact the origin directly, including over each configured address family. Only the WAF and authorised management services may reach their respective origin services. Require a separate recorded result for this mode.
- **Production.** Retain read-only synthetic checks, approved test identities and operational telemetry. Keep deliberate failures, Goat mutations, changes to enforcement, load and restoration in the replica.

#### WAF-01 — Does the goat survive?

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

##### Verdict rules

1. A prohibited origin receipt, unexpected state change or unintended allow is a failure. Preserve affirmative failure evidence even when another observer is missing.
2. A 401, backend 403, proxy error, unrelated rule denial, connection timeout or stale read cannot satisfy the intended WAF decision. Record a failed expectation when attributable, otherwise mark it inconclusive.
3. Only infer absence from complete records. Require a successful origin observation before and after the decision. Wait for the declared maximum forwarding and log delivery delay, confirm collection through the end of the window and check for dropped records. Where a source provides no completeness guarantee, add a test-only receipt counter or synchronised capture. Missing completeness means inconclusive.
4. A broken fixture, identity, reset or runner is a test error. A missing mandatory case, inconclusive result or test error blocks acceptance. Save the original attempt before any retry.
5. Record the state immediately after step 5. The intended state after step 6 is Eaten. A single final screenshot cannot represent both assertions.

#### Shipped policy and performance

Use a go-ftw suite pinned to the selected CRS release on the replica. Keep unsupported cases visible. Compare the same legitimate workload, authentication, backing state and timings with k6 through both paths. Distinguish a synthetic enforcement check from shipped-rule effectiveness.

Agree load, durations, delivery delays, evidence freshness, resource ceilings, recovery objectives and tolerated non-critical false positives before assessment. Compare direct and protected latency at p50, p95 and p99, throughput, errors, CPU and memory. Report incorrect denials against legitimate requests and incorrectly forwarded requests against expected denials. Give sample sizes, unsupported cases and gaps. Exclude the synthetic rule from shipped-policy effectiveness results.

Require current passing evidence for every applicable P0 family before the pilot and P0 plus applicable P1 families before supported release. Fail any forbidden origin delivery in a mandatory denial case, unexpected critical workflow rejection or public management exposure. Require the invalid-result fixtures to be classified correctly. An expected failure of a deliberately defective fixture is a pass for the verifier test only.

Record agreed test load, durations, performance limits, evidence freshness, delivery timeout and tolerated non-critical false-positive rate before measurement. Missing budgets leave the relevant assessment open. Use the first controlled run to establish a baseline if no data exists. Do not silently choose a passing threshold after seeing results.

Report legitimate requests incorrectly blocked divided by legitimate requests evaluated, and expected denials incorrectly forwarded divided by expected denials evaluated. Report inconclusive, excluded, unexecuted and unsupported cases separately, with reasons. Show sample sizes and cases by policy family. If no eligible cases ran, record no result. A synthetic verification rule never contributes to shipped-policy effectiveness metrics.

### Integration and verification

Use pytest, curl, OpenSSL, dig, Playwright Chromium, go-ftw, k6 and independent IIS and Goat records. Exercise both installation profiles with a site, rule bundle, permitted and rejected revisions, independent request receipts and a test account. Include a wrong upstream identity, a stale site change, duplicate IDs and incomplete origin receipts. Use separate client, gateway, IIS and Goat records. Verify the same healthy instance before and after the decision. The independent verifier owns RIG-01–04 and adjudicates WAF-01.

Verify the customer hostname and origin identity, limits, route and client trust, normal workflow and independent decision evidence. Run fault and comparison cases only on the replica.

Record time, platform, actual revisions and result references against [each case](#doc-specs-002-protection-spec-md). Re-run affected checks after every correction. Apply the [shared evidence rules](#doc-specs-acceptance-md) and the [control assignments](../specs/control-matrix.json).

### Constitution review

Keep site and policy validation under one owner. Use the packaged module and image. The independent verifier owns expectations and final adjudication. The design is consistent with the supplied project conventions and [feature principles](#doc-specs-002-protection-constitution-part-md). Recheck against the checkout before implementation and after integration. A planned test provides no evidence of execution.

### Commissioning inputs

**NEEDS CLARIFICATION** — The application owner sets real names, expected certificate identity, trusted hops, body and rate limits, timeouts, supported transfers and critical workflows. Agree load, resource budgets, tolerated non-critical denials and observation delay before measuring. Missing budgets leave the related result pending.

Use synthetic values in isolated fixtures. Record actual decisions under site custody. Never copy a fixture address or trust relationship into an installation.

---

<a id="doc-specs-002-protection-tasks-md"></a>

`specs/002-protection/tasks.md`

## 002 · Web application protection · Implementation tasks

OpenWAF · 21 December 2026 · Gateway engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

Use the [specification](#doc-specs-002-protection-spec-md) and [plan](#doc-specs-002-protection-plan-md). Paths are proposed targets relative to the repository root. Track tasks by feature and local task number. Only tasks marked `[P]` may proceed together within a phase once their inputs exist. Each story can start against the shared examples. Use real producer output before signing off.

### 1. Interfaces and test data

- [ ] T001 Confirm the Wave 0 contract with the supplying teams. Record versions, assumptions and independently reviewed results in `tests/protection/contracts/`. Keep site and policy validation under one owner. Use the packaged module and image. The independent verifier owns expectations and final adjudication.
- [ ] T002 [P] Create the positive fixtures in `tests/protection/fixtures/valid/` using a site, rule bundle, permitted and rejected revisions, independent request receipts and a test account.
- [ ] T003 [P] Create separate negative fixtures in `tests/protection/fixtures/invalid/` covering a wrong upstream identity, a stale site change, duplicate IDs and incomplete origin receipts.
- [ ] T004 Connect the fixture suites to the shared local and CI commands. Show that incorrect inputs fail for the expected reason. Use separate client, gateway, IIS and Goat records. Verify the same healthy instance before and after the decision. The independent verifier owns RIG-01–04 and adjudicates WAF-01.

### 2. Build by story

Phase 3 work can start as soon as its listed dependencies exist. Complete the relevant work orders before closing each story. The story check here covers the functional slice.

#### US1 · Publish a site without changing its behaviour

- [ ] T005 [US1] Write failing assertions under `tests/protection/us1/` for `FR-002-01`, `FR-002-02`, `FR-002-03`, `FR-002-04`. Cover `NET-03`, `NET-04`, `WEB-02`, `TLS-01`, `API-01`, `API-02`, `WEB-01`, `WEB-03`, `API-03`, `RES-02`. Exercise two fixture hosts with distinct origins and certificates through a running gateway.
- [ ] T006 [US1] `deploy/gateway/sites/` — Define and validate the site contract and trusted hops. Render explicit matching, header, upstream, body and retry policies. Include a cleanly rejected unknown host.
- [ ] T007 [US1] `deploy/gateway/tls/` — Render per-site trust and expected server name. Check correct public and upstream identity, controlled failed replacement and continuity after rotation.
- [ ] T008 [US1] `tests/protection/application/` — Implement the application API and browser parity suite with synthetic roles. Verify actual writes and isolate sessions between users.
- [ ] T009 [US1] Check SC-002-01. Use curl, OpenSSL, an API client, independent origin receipts and Playwright Chromium where a protected UI exists. Store the redacted run and failure history under the feature evidence reference.

#### US2 · Enforce and change a policy safely

- [ ] T010 [US2] Write failing assertions under `tests/protection/us2/` for `FR-002-05`, `FR-002-06`, `FR-002-07`, `FR-002-08`. Cover `WAF-03`, `SITE-01`, `WAF-01`, `WAF-02`, `RES-01`, `WAF-04`, `WAF-06`, `WAF-07`. Exercise normal, marked and authorised exception cases in a disposable replica, including expiry and an invalid candidate.
- [ ] T011 [US2] `policies/gateway/` — Separate CRS and local signed rules. Create an inert test-only marker with an agreed ID and response. Keep it outside production rules and metrics.
- [ ] T012 [US2] `deploy/gateway/validation/` — Implement signature, scope, expiry, syntax, fixture and revision checks. Supply the same validation result to installation and updates.
- [ ] T013 [US2] `deploy/gateway/` — Supply a digest-bound Compose fragment, readiness, reduced privileges and policy logging. Test loss of inspection and recovery with no bypass.
- [ ] T014 [US2] Check SC-002-02. Run validated and faulty candidates separately. Save effective configuration, rule identity and dispatch status. Reinstall the approved policy and remove all test exceptions. Store the redacted run and failure history under the feature evidence reference.

#### US3 · Obtain an independent verdict

- [ ] T015 [US3] Write failing assertions under `tests/protection/us3/` for `FR-002-09`, `FR-002-10`, `FR-002-11`, `FR-002-12`. Cover `RIG-01`, `RIG-02`, `WAF-01`, `RIG-03`, `RIG-04`, `WAF-05`, `API-04`, `PERF-01`, `PERF-02`. The independent verifier first consumes labelled receipts including missing and late records, then uses the live two-path rig.
- [ ] T016 [US3] `tests/verification/` — Assign an independent verifier to implement the receipt contract, invalid-run fixtures and verdict precedence. Keep evidence access separate from the gateway.
- [ ] T017 [US3] `tests/protection/trex/` — Integrate the agreed Trex and Goat operations. Schedule the isolated Windows session, verify clock and state, remove comparison access and export sanitised proof before teardown.
- [ ] T018 [US3] `tests/protection/regression/` — Run the legitimate corpus, supported go-ftw set and k6 comparison and soak. Record unsupported cases and critical workflows separately.
- [ ] T019 [US3] Check SC-002-03. Use synthetic receipts first. Repeat the eight steps in the verification plan and collect IIS and Goat records independently. Keep the Windows run pending until actually executed. Store the redacted run and failure history under the feature evidence reference.

### 3. Control implementation and operator verification

002 supplies boundary filtering and transaction evidence. The 30 Essential Eight work orders have one coordinator each in 001, 003, 004 and 005. Cross-reference results instead of duplicating work orders.

- [ ] T020 [US1] Implement the scoped origin restriction and disclosure checks for ISM-1862, transport and application decisions for ISM-1192 and permitted flow tests for ISM-0631 with 001. Include the customer origin and both address families in `tests/protection/boundary/`.
- [ ] T021 [US3] Have the independent verifier run RIG-01 through RIG-04 and WAF-01 against synthetic records and the scheduled Windows session. Preserve the complete evidence under separate custody. Verify removal of the comparison exception and rerun isolation checks.
- [ ] T022 [US2] Supply policy change observations to 004, rule and package identity to 001 and 005, and operator procedures to 003. Test candidate rejection without modifying the current policy.

### 4. Integration, portal and operations

003 coordinates the following work. Supply the records for 002 to the same build. The portal cases are defined in [003](#doc-specs-003-administration-spec-md).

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
- [ ] T025 Review all applicable [matrix rows](../specs/control-matrix.json) with the designated owners. Implement and verify the product duties. Register operator evidence, unsupported paths, treatment, recheck and any time-limited exceptions separately.

### 5. Final candidate and handoff

005 coordinates one decision for the candidate. Each implementing agent must complete the following work on its contribution after the final change, repair findings and provide evidence to 005.

- [ ] T026 SEC-01 · Freeze the candidate from a clean build. Produce `release-manifest.json` and a per-platform SBOM covering images, rules, extensions, portal, generated guides, installer, updater and recovery assets.
- [ ] T027 SEC-02 · Check source, configuration generation, secrets and direct and transitive dependencies. Include packaged browser code and the authorisation, error and redaction paths.
- [ ] T028 SEC-03 · Scan the exact shipped images and rendered deployment. Check host coverage, actual privileges, mounts, listeners, origin restrictions, logging and enforcement on an isolated installation.
- [ ] T029 SEC-04 · Track every confirmed finding to the affected component and owner. Repair the source, dependency, image, rule or configuration. Remove or replace affected functionality where appropriate. Preserve evidence of the original problem.
- [ ] T030 SEC-05 · Add a regression assertion, rebuild from versioned inputs, regenerate the inventory and rescan. Repeat functional, security, update, isolation and recovery checks. Match each correction to evidence on the new candidate.
- [ ] T031 SEC-06 · Require matching local and CI decisions. Prove that stale data, failed or missing checks, changed digests and unresolved findings stop automatic promotion. Promote only the verified candidate and compare deployed digests with approved ones.
- [ ] T032 Complete [the review](#doc-specs-002-protection-checklist-md). After implementation write `specs/002-protection/handoff.md` with actual revisions, commands, observations, residual gaps, site actions and rollback steps. Leave unexecuted checks open.

---

<a id="doc-specs-002-protection-checklist-md"></a>

`specs/002-protection/checklist.md`

## 002 · Web application protection · Review checklist

OpenWAF · 21 December 2026 · Gateway engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

Review [requirements](#doc-specs-002-protection-spec-md), [implementation plan](#doc-specs-002-protection-plan-md) and [tasks](#doc-specs-002-protection-tasks-md) against the actual candidate. Record the reviewer, revision, result and evidence reference for each item. An unchecked item is pending.


### Design and contracts

- [ ] CHK001 The scope matches design feature 002 and its implementation wave. Every in-scope behaviour is stated and deferred extensions remain outside this release.
- [ ] CHK002 The [local principles](#doc-specs-002-protection-constitution-part-md) and repository rules hold. Keep site and policy validation under one owner. Use the packaged module and image. The independent verifier owns expectations and final adjudication.
- [ ] CHK003 Proposed paths have been checked against the actual checkout, ownership and build. No unresolved template content or conflicting defaults remain.
- [ ] CHK004 Naming uses domain nouns and verb phrases. Where .NET is used, the namespace, assembly names, reference direction, serialisation and actual server access checks agree.
- [ ] CHK005 Profile duties are separate. All commissioning values have an owner, verification step and consequence if absent.
- [ ] CHK006 Changes cover configuration validation, observed activation, interruption, expiry, reversal and invalid input where applicable.

### Stories and operational evidence

- [ ] CHK007 US1 · Publish a site without changing its behaviour has working evidence for SC-002-01, FR-002-01 through FR-002-04 and `NET-03`, `NET-04`, `WEB-02`, `TLS-01`, `API-01`, `API-02`, `WEB-01`, `WEB-03`, `API-03`, `RES-02`.
- [ ] CHK008 US2 · Enforce and change a policy safely has working evidence for SC-002-02, FR-002-05 through FR-002-08 and `WAF-03`, `SITE-01`, `WAF-01`, `WAF-02`, `RES-01`, `WAF-04`, `WAF-06`, `WAF-07`.
- [ ] CHK009 US3 · Obtain an independent verdict has working evidence for SC-002-03, FR-002-09 through FR-002-12 and `RIG-01`, `RIG-02`, `WAF-01`, `RIG-03`, `RIG-04`, `WAF-05`, `API-04`, `PERF-01`, `PERF-02`.
- [ ] CHK010 Both authorised writes have exactly one origin receipt and one mutation each. The marked denial has neither.
- [ ] CHK011 Two sites, an unknown hostname and an expired exception retain their separate policies.
- [ ] CHK012 Synthetic case results, legitimate traffic and shipped-rule performance are reported independently.

### Coverage and handoff

- [ ] CHK013 The independent verifier tested defective fixtures and reported current shipped-policy behaviour separately from the inert demonstration rule.
- [ ] CHK014 Every applicable control, asset, variant and domain maps to a requirement, current test, evidence, reviewer and next review. No missing evidence has been interpreted as an exclusion.
- [ ] CHK015 All six portal orders are traceable. PORT-01 through PORT-07 have the required observations for this milestone. The shipped local and recovery instructions match the running revision.
- [ ] CHK016 SEC-01 through SEC-06 were run on the final candidate. Each correction has an original record, regression, rebuilt identity and rescan. No automatic approval relies on a waiver.
- [ ] CHK017 Release, commissioning and assessment decisions are recorded independently. The implementation handoff includes reproducible checks, outstanding operator work, measured outcomes and rollback.

---

<a id="doc-specs-003-administration-constitution-part-md"></a>

`specs/003-administration/constitution-part.md`

## 003 · Secure administration and documentation · Constitution addendum

OpenWAF · 21 December 2026 · Management and identity engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

These principles apply within `specs/003-administration/` and its implementation. Apply them together with the repository rules. Record a conflict before changing a boundary.

### 003.1 · Destination authorisation

A visible link conveys no authority. Check every permitted destination and each privileged action at the enforcement point.

### 003.2 · Revocation

Current revocations override older releases and restored menus. Failure of the identity service closes protected pages.

### 003.3 · Content integrity

The menu and documentation derive from verified inventory. Never expose secrets, raw configuration or a privileged discovery interface.

### 003.4 · Independent recovery

Guide access survives WebAssembly failure. Independent recovery remains possible when the entire appliance is offline.

### Ownership

Use the read-only WebAssembly client with the root shared assembly and local guides. Private NGINX, Authelia and each native interface enforce access. No custom API is required.

Changes to any of these principles require a recorded design decision, corresponding requirement and negative test, and review by the affected interface owner. Recheck the [plan](#doc-specs-003-administration-plan-md) and [acceptance criteria](#doc-specs-003-administration-spec-md) before integration.

---

<a id="doc-specs-003-administration-spec-md"></a>

`specs/003-administration/spec.md`

## 003 · Secure administration and documentation · Specification

OpenWAF · 21 December 2026 · Management and identity engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

### Outcome and scope

An authorised operator can commission a protected site, find each installed component and recover it with only the supplied material.

Own the isolated management endpoint, sign-in, role and lease enforcement, installation menu, offline manuals and recovery copy. No provider sessions in this release. Keep site endpoint controls distinct from gateway behaviour.

The source is the 21 December 2026 OpenWAF design, sections “Feature Decomposition”, “Functional requirements” (003), “Runtime requirements” and “Test requirements”. [Local principles](#doc-specs-003-administration-constitution-part-md) apply. Story priorities order development within this feature. They do not waive any release gate.

### User stories

#### US1 · Sign in and lose access when permission ends · P1

Every management endpoint needs a verifiable boundary before it is exposed.

**Independent test** — Use ordinary, approved, expired and revoked fixture identities on private and ordinary paths.


| Given | When | Then |
| --- | --- | --- |
| A valid administrator with a verified second factor | the administrator follows a native link | the destination checks the approved role and records the real actor |
| An active privileged session | approval expires or is revoked | access terminates and a restart or direct URL does not restore the grant |


**SC-003-01** — Allow only currently approved administrators. Deny each invalid factor, destination, expired grant and revoked session including direct access. The result requires every applicable expected observation for `PORT-03`, `PORT-04`, `IDENTITY-01`.

#### US2 · Discover installed software and its procedures · P2

The operator needs the approved route and version-matched instructions even with no internet access.

**Independent test** — Use a fixture release with a changed version, a removed application and a malformed new entry.


| Given | When | Then |
| --- | --- | --- |
| Installed software with and without a web interface | the portal is generated | the menu lists each managed application once with its correct administration method and guides |
| A component has been removed | generation of the replacement fails | the previous guide is visibly versioned, the operator is alerted and the removed route remains revoked |


**SC-003-02** — Match every managed component exactly once. Require working local guides and no page overflow at all specified viewport widths. The result requires every applicable expected observation for `PORT-01`, `PORT-06`, `PORT-02`, `UI-01`.

#### US3 · Commission and recover using published material · P3

Loss of the portal must leave a usable recovery procedure.

**Independent test** — An independent operator starts with the installer notes and an offline workstation.


| Given | When | Then |
| --- | --- | --- |
| WebAssembly does not load | the operator opens the local guide directly | the private guide is readable under normal access control |
| The host is unavailable | the operator opens the separate recovery copy | the documented recovery route remains usable without opening management publicly |


**SC-003-03** — An independent operator completes commissioning, change, undo and recovery from published material. No missing endpoint evidence counts as a pass. The result requires every applicable expected observation for `PORT-02`, `PORT-05`, `PORT-07`, `ENDPOINT-01`.

### Functional requirements

Each row is mandatory in its applicable profile. The work items have independent operator and verification tasks in [the backlog](#doc-specs-003-administration-tasks-md).

| Requirement | Story | Required behaviour | Cases | Control work |
| --- | --- | --- | --- | --- |
| FR-003-01 | US1 | Restrict the separate management service to the approved private address or approved loopback tunnel. Preserve private sign-in while protecting all other pages. Reject unapproved destinations. | PORT-03, PORT-04 | IAM-10, ADM-11 |
| FR-003-02 | US1 | Require Authelia password plus verified WebAuthn and the approved group. Reject alternative factors and fail closed on unavailable identity. Verify sensitive customer access separately at its application. | IDENTITY-01, PORT-04 | IAM-11, IAM-12 |
| FR-003-03 | US1 | Validate initial approval, active role, target, expiry and revocation. Separate administrator identities and rotate protected service and recovery credentials. | IDENTITY-01 | ADM-10, ADM-12 |
| FR-003-04 | US2 | Validate the sanitised inventory, declared fields, unique IDs, local paths, allowed HTTPS destinations, versions and links. Escape labels. Never derive authority from the inventory. | PORT-01, PORT-06 | — |
| FR-003-05 | US2 | Provide a responsive branded menu with the four walkthroughs and installed component cards. Make essential assets available offline. | PORT-02, UI-01 | — |
| FR-003-06 | US2 | Rebuild and validate on install, upgrade, configuration, component or guide change and rollback. Keep old verified content on failure and revoke removed access immediately. | PORT-01, PORT-06 | — |
| FR-003-07 | US3 | Ship bootstrap and recovery notes outside the appliance. Cover first access, enrolment, certificate or identity outage, rollback, recovery and checks after restore. | PORT-02, PORT-05 | — |
| FR-003-08 | US3 | Prove independent onboarding, configuration and reversal. Cover updated guides, native destinations and all shipped assets in release checks. | PORT-07, PORT-05 | — |
| FR-003-09 | US3 | Request per-asset application hardening evidence. Keep Office, PDF and browser policies separate from Chromium workflow tests. | ENDPOINT-01 | END-10, MAC-10, USR-10, USR-11 |


### Information exchanged

| Concept | Required fields | Responsibility |
| --- | --- | --- |
| Inventory and installed component | Observation time, component ID, name, purpose, version, digest where applicable, source, support status and management metadata | 001 reconciles actual components with the release. 003 projects managed entries into the portal. |
| Access grant | Actor, approver, target and scope, approval, last use, revalidation, expiry and revocation | 003 checks the grant on privileged actions and records changes through 004. |
| Portal entry | Component ID, name, version, purpose, management method and destination, three local guide paths and upstream documentation link | 003 produces one entry per installed managed component from sanitised inventory. |


### Edge cases and acceptance

Include a duplicate component, unsafe link, expired session, stale menu and missing guide. Verify a positive control before interpreting a negative response. Observe private browser and direct requests, the external denied path, destination authorisation, rendered assets and a separate recovery copy. Confirm no public origin or control access. Follow the [test contract](#doc-specs-acceptance-md) for timing, evidence, cleanup and failure classification. Feature checks supplement the original P0 and P1 families. Record them against the associated requirement.

| Case | Gate | Exercise | Required result | Requirements |
| --- | --- | --- | --- | --- |
| PORT-01 | P0 | Install, upgrade, remove and roll back a synthetic optional extension. Compare the cards and versions with independent installation records. | Every managed app appears exactly once. No removed component retains an active route. Headless entries open the local management procedure. | FR-003-04, FR-003-06 |
| PORT-02 | P0 | Use Playwright Chromium without internet access. Follow Get started, Configuration, Implementation, Recovery and all three local guides per component. | Local links, assets and navigation work. External references are clearly identified and checked separately online. | FR-003-05, FR-003-07 |
| PORT-03 | P0 | Exercise the approved management path, ordinary client path and management hostname on the public listener. Check both configured address families before and after restart. | Public and ordinary paths cannot serve the portal or admin interfaces. Only the authorised management path succeeds. | FR-003-01 |
| PORT-04 | P0 | Follow each native UI link with permitted and unprivileged identities, then access the destination directly. | Destination enforces permissions independently. Redirects and cookies remain scoped. No secrets or unapproved links appear in the site or logs. | FR-003-01, FR-003-02 |
| PORT-05 | P0 | Stop management NGINX and repeat the protected allow and denial pair. Restart it and stop the WAF in the replica. | Application protection stays effective during a portal outage. Recovery documentation remains readable through management access during a WAF outage. | FR-003-07, FR-003-08 |
| PORT-06 | P0 | Submit malformed inventory, a disallowed destination, a missing local guide and a synthetic secret in separate builds. | Each candidate fails validation. Prior documentation stays available and visibly versioned. Removed routes stay revoked. Include portal artefacts in SEC-01 through SEC-06. | FR-003-04, FR-003-06 |
| PORT-07 | P1 | Have an independent operator use only the installer notes and portal to onboard a fixture site, verify enforcement, make a change and roll it back. | Operator completes each step and records the outcomes without private engineering notes. Log gaps as documentation defects. | FR-003-08 |
| IDENTITY-01 | Feature check | Exercise a permitted WebAuthn login, deny a disabled factor and wrong role, revoke a running grant and stop Authelia in the replica. | No forbidden session survives. No client receives a protected page during an identity outage. Sign-in remains reachable on the private path after recovery. | FR-003-02, FR-003-03 |
| UI-01 | Feature check | Run the width, colour, focus, zoom and failure matrix in the administration plan with long names and an offline browser. | Content remains operable, keyboard focus stays visible and guides load directly when the WebAssembly entry fails. | FR-003-05 |
| ENDPOINT-01 | Feature check | Import a managed workstation, an Office-free appliance and a workstation with missing browser policy. Repeat after adding an application to the appliance fixture. | Require current endpoint evidence for each applicable capability. Record the missing browser policy as a gap and invalidate the affected absence claim after installation. | FR-003-09 |


### Control acceptance links

Use the work-order test as well as each functional case. For external obligations, the product contribution is the site evidence check. The assessor verifies the actual site result.

| Requirement | Work order | Acceptance case | Evidence |
| --- | --- | --- | --- |
| FR-003-01 | IAM-10 | TEST-IAM-10 | authentication-coverage.json |
| FR-003-09 | END-10 | TEST-END-10 | software-applicability.json |
| FR-003-02 | IAM-11 | TEST-IAM-11 | sign-in-results.json |
| FR-003-02 | IAM-12 | TEST-IAM-12 | customer-mfa.json |
| FR-003-03 | ADM-10 | TEST-ADM-10 | grant-transitions.json |
| FR-003-01 | ADM-11 | TEST-ADM-11 | management-paths.json |
| FR-003-03 | ADM-12 | TEST-ADM-12 | credential-rotation.json |
| FR-003-09 | MAC-10 | TEST-MAC-10 | office-macro-policy.json |
| FR-003-09 | USR-10 | TEST-USR-10 | browser-policy.json |
| FR-003-09 | USR-11 | TEST-USR-11 | document-policy.json |


### Portal work orders

| Order | 003 responsibility | Acceptance |
| --- | --- | --- |
| TASK-PORT-01 | Validate the installation inventory and create one sanitised entry per managed component. Reject duplicate IDs, missing versions, unsafe links and secret-bearing input. | PORT-01, PORT-06 |
| TASK-PORT-02 | Build the responsive MudBlazor menu and Hugo guides. Bundle local assets and apply the same approved colours. | PORT-02, PORT-07 |
| TASK-PORT-03 | Package the unprivileged management NGINX service, private routes and Compose fragment. | PORT-03, PORT-04, PORT-05 |
| TASK-PORT-04 | Regenerate on installation, upgrade, removal, reconfiguration, documentation change and rollback. Check local links, destinations and revisions before switching the portal and routes together. | PORT-01, PORT-06 |
| TASK-PORT-05 | Ship pre-installation instructions and a separate recovery bundle covering portal, certificate, identity and configuration failures. | PORT-02, PORT-05, PORT-07 |
| TASK-PORT-06 | Automate browser, protocol, isolation and release checks. Include generated content, dependencies, routes and the final image in security verification. | PORT-01 through PORT-07 |


### Assumptions and dependencies

001 supplies observed inventory, network bindings and host state. Component owners provide Markdown and approved management metadata. 004 provides Grafana and collector integration. 005 stages and restores the matching portal with current revocations.

The identity administrator supplies the management hostname, jump path, trusted time, SMTP relay, role mapping, issuer, allowed redirects and recovery authority. Verify how each native application ends a session on revocation. The artwork owner supplies the final square PNG.

The first independent result is a controlled development milestone. Product and site acceptance require the integrated observations in the [plan](#doc-specs-003-administration-plan-md), [backlog](#doc-specs-003-administration-tasks-md) and [review checklist](#doc-specs-003-administration-checklist-md).

---

<a id="doc-specs-003-administration-plan-md"></a>

`specs/003-administration/plan.md`

## 003 · Secure administration and documentation · Implementation plan

OpenWAF · 21 December 2026 · Management and identity engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

### First result

Render an inventory with one native console and one headless component. Check a permitted visit and a denied direct visit. Disconnect internet access and use the recovery guide without WebAssembly.

### Design and interfaces

Use a private NGINX image without the gateway modules or origin routes. Combine Authelia with a static Blazor WebAssembly application at `/` and Hugo guides at `/docs/`. Route documentation before the WebAssembly fallback. Keep the builder outside runtime. Stage a matched route and content revision and publish atomically.

**Proposed repository targets** — `src/CyberAus.OpenWAF/` contains portable inventory types and validation. `src/CyberAus.OpenWAF.Web/` owns UI, `portal/` owns inventory projection and guides, `deploy/management/` and `deploy/identity/` own routing and access. `tests/administration/` holds browser and route integration tests.

**Inputs** — 001 supplies observed inventory, network bindings and host state. Component owners provide Markdown and approved management metadata. 004 provides Grafana and collector integration. 005 stages and restores the matching portal with current revocations.

**Outputs** — Supply the private service fragment to 001, account and decision records to 004, validated portal and recovery set to 005, and identity and access tests to the site operator.

**State and migration** — Keep password hashes in the restricted user file and persistent identity data in SQLite with separate key custody. Use in-memory sessions and require fresh sign-in on restart. Store no client secrets, raw inventory or credentials in the browser bundle.

### Selected components

| Component | Settings and responsibility |
| --- | --- |
| Separate unprivileged NGINX OSS | Include the HTTP auth request module. Serve the portal at `/` and the static guides at `/docs/` with independent route handling. Authorise both through Authelia. Restrict routing to approved private hosts. Use an independent management image without the public WAF modules, rules or origin routes. |
| Authelia, local user file and SQLite | One local identity instance for this appliance. Keep password hashes in a protected file, persistent identity data in SQLite and encryption keys in protected storage. Use in-memory sessions. After restart require a fresh login. Include identity state and key recovery in 005. |
| Blazor WebAssembly, MudBlazor 9.16.0 and Hugo | Retain the read-only responsive menu, local branding and independent offline guides. Pin the Hugo builder. Publish version-matched assets and keep the builder outside the running appliance. |


### Configuration lifecycle

Use the versioned declaration and approved manifest as inputs. Keep site secrets behind protected references. Validate types, ranges, relationships and schema versions before staging. Reject conflicting or unsupported settings. Store observed state separately. A site change must preserve mandatory controls and pass the same validation as installation.

| Group | Input, default and restriction | Activation, migration and recovery |
| --- | --- | --- |
| Management, identity and roles | Default deny. Private host, TLS, time, relay, user hashes, WebAuthn relying party, exact redirects and approved group required. | Check configuration before restart. Discard sessions on identity restart. Terminate revoked grants independently of session lifetime. |
| Menu, theme and guides | Use a validated sanitised snapshot and matching local assets. Reject missing, duplicate, secret-bearing or unsafe entries. | Stage, check and publish one revision. Retain the last verified content on build failure, signal staleness and remove disallowed routes immediately. |
| Access changes | Only current approval for the actor, resource, action and period. No new privileged web service for the menu. | Check each action and terminate affected active access. Restore only current authorisations. |


### Implementation sequence

| Story | Requirement range | Build in this order | Verification |
| --- | --- | --- | --- |
| US1 | FR-003-01 to FR-003-03 | Configure Authelia, controlled recovery, sign-in, session and storage policy. Validate virtual authenticator and role cases in an isolated browser. TASK-PORT-03. Build the separate TLS service and authorised private routes. Verify sign-in loops, redirects, destination roles, origin isolation and port exposure with 001. Verify independently that loss of 003 does not disable 002. Test session termination at every actual enforcement point including the native Grafana destination. | SC-003-01 |
| US2 | FR-003-04 to FR-003-06 | TASK-PORT-01. Define strict inventory projection and fixtures. Compare against actual installation results. Reject synthetic secrets even in search and build output. TASK-PORT-02. Implement the menu, root portable types, MudBlazor theme, component pages and Hugo build. Validate the final artwork and external link labelling. TASK-PORT-04. Stage the versioned output and routes for 005. Test atomic publication, rollback and revocation despite failed generation. | SC-003-02 |
| US3 | FR-003-07 to FR-003-09 | TASK-PORT-05. Package pre-installation and recovery material separately and validate on a clean offline workstation. TASK-PORT-06. Automate PORT-01 through PORT-07 and the UI matrix, run the independent walkthrough and pass the built assets to 005 for release checks. | SC-003-03 |


### Identity and authorisation

- Use the NGINX `auth_request` integration with Authelia's internal `/api/authz/auth-request` endpoint. Rebuild trusted request metadata at the management proxy. Deny by default and require the approved administrator group with `two_factor`. Protect the portal, guides and native interfaces. Keep the sign-in endpoints reachable on the private path without creating an authentication loop.
- Require password plus WebAuthn with `selection_criteria.user_verification=required`. Disable TOTP, password-only access, passkey-only login, persistent login and self-service password reset for this profile. Do not configure a weaker second-factor fallback. Use the site's trusted time service and TLS-protected SMTP relay for enrolment. Exercise controlled recovery and re-enrolment.
- Scope the identity session to the dedicated private sign-in and portal hostname. Use separate application sessions for native consoles. Use Authelia's OIDC integration with the authorisation code flow, PKCE, exact redirects, required MFA and explicit role mapping for Grafana. Deny anonymous access, unapproved role mappings and alternate password sign-in. Check the current grant at each privileged enforcement point. A login session alone cannot enforce a lease or terminate an active connection.

The management proxy authenticates the user. Each destination must still enforce the current grant and end revoked access. A positive session test alone cannot prove this. Check abandonment, role removal and an already connected session across expiry. If the configured destination cannot implement that check, withhold the affected privilege and register the gap.

### Portal and documentation

Serve the read-only Blazor WebAssembly menu and the Hugo documentation from the same private management service. Build them separately so that an operator can open a guide directly even when the interactive menu fails. Accept web administration links only for approved HTTPS management destinations and local paths for local guides. Reject embedded credentials, tokens, query strings and unapproved schemes.

| Work order | Deliverable |
| --- | --- |
| TASK-PORT-01 | Validate the installation inventory and create one sanitised entry per managed component. Reject duplicate IDs, missing versions, unsafe links and secret-bearing input. |
| TASK-PORT-02 | Build the responsive MudBlazor menu and Hugo guides. Bundle local assets and apply the same approved colours. |
| TASK-PORT-03 | Package the unprivileged management NGINX service, private routes and Compose fragment. |
| TASK-PORT-04 | Regenerate on installation, upgrade, removal, reconfiguration, documentation change and rollback. Check local links, destinations and revisions before switching the portal and routes together. |
| TASK-PORT-05 | Ship pre-installation instructions and a separate recovery bundle covering portal, certificate, identity and configuration failures. |
| TASK-PORT-06 | Automate browser, protocol, isolation and release checks. Include generated content, dependencies, routes and the final image in security verification. |

Use `MudLayout`, `MudAppBar`, `MudDrawer`, `MudGrid` and `MudCard`. Show one column below 600 CSS pixels, two from 600 and three from 1280 where space permits. Use a temporary drawer below 960 and a persistent drawer on larger screens. Wrap long labels, constrain reading width and pair status colours with text and icons.

#### Required operator content

Build with one UI service, one headless component and one optional synthetic extension. Keep authoritative procedures in `docs/`. Assemble Hugo content from the maintained guides and sanitised inventory. Use local assets, reject links escaping the approved destination and check external upstream links separately when connected.

| Destination | Minimum operator result |
| --- | --- |
| Getting started | Use the installer notes to locate the private service, establish certificate trust, enrol, publish the first site and verify a permitted request and a denial independently. |
| Configuration | Identify each setting’s source, owner, default, constraint, precedence, secret reference, reload or restart and persistence. Change a certificate, apply a scoped expiring exception and undo both changes. Include identity, logging, networking, backup and update settings. |
| Implementation | Supply a topology diagram and explain dependencies, trust, request and administration paths, updates and logs. Trace one allow and one rejection to their records. |
| Installed applications | One card per independently managed service, rule bundle or extension. Include dependencies, version, purpose, administration and four documentation destinations. Keep transitive libraries in the SBOM. |
| Recovery | Explain symptoms, log locations, support contacts, certificate and identity failures, failed reloads, emergency access, restore and post-recovery tests. Ship an independent copy. |

For each managed component link to a verified native console or label the actual command-line, file or API procedure. Include developer integration, schema, build and test instructions, operations covering health, permissions, update and recovery, a worked how-to with verification and undo, and a labelled external version-specific reference or maintained first-party documentation. Record prerequisites, role, steps, expected outcomes, likely failures and reversal for each procedure. Use original or redistributable material only.

#### Front end and verification

Serve a standalone Blazor WebAssembly portal at `/` and Hugo-built guides at `/docs/` from the same private management NGINX service. Serve the guide paths independently of the WebAssembly fallback. Keep the recovery copy outside the appliance. No new backend is needed for a read-only catalogue.

- **Branding.** Treat `artwork/logo.png` as the repository input. Check the format and square dimensions. On a changed logo, generate a reviewable palette proposal during development. Exclude transparent pixels and exterior white space from brand selection. Cluster the remaining colours, select the dominant navy and warm highlights, then derive surface, text and state variants. Keep the approved theme in source. Never require image analysis during browser startup.
- **Web project.** Place `OpenWafTheme.cs` in `src/CyberAus.OpenWAF.Web/`. Pin MudBlazor 9.16.0 for the initial build. Register MudBlazor services, initialise one theme with `OpenWafTheme.CreateTheme()` and bind it to MudThemeProvider. Offer system, light and dark settings. Bundle local assets. Use the same approved colours for the Hugo stylesheet. Keep portable inventory types in `CyberAus.OpenWAF`.
- **Navigation.** Use MudLayout, MudAppBar, MudDrawer, MudGrid and MudCard. Show getting started, configuration, implementation, recovery and installed applications. Include version, inventory generation time, native administration or local procedure, developer, operations, how-to and upstream documentation links. Each destination enforces its own permissions.
- **Responsive behaviour.** Use one column below 600 CSS pixels, two from 600 and three from 1280 when space permits. Use a temporary drawer below 960 and a persistent drawer on larger screens. Cap reading width. Allow long names to wrap. Show status in text with an icon as well as colour.
- **Tests.** Extend PORT-01 through PORT-07. Exercise Playwright Chromium at 320, 390, 599, 600, 959, 960, 1279, 1280 and 1920 CSS pixels. Check both themes, keyboard focus, 200% zoom, no page overflow, long labels, offline navigation and direct guide access when WebAssembly fails. Verify the effective computed colours on rendered components. Recheck all property names when upgrading MudBlazor.

#### MudBlazor palette contract

The 67 properties below cover both modes. Check all generated palette and ripple variables, including `--mud-ripple-color` from the primary text colour. Verify that both ripple opacities also render as intended in dark mode. These values are development inputs. Verify them against `artwork/logo.png` and the pinned library. Commit the approved light and dark theme and compare computed CSS on the menu and guides. Log any unavailable property as a compatibility issue.

| C# property | Light | Dark | CSS output or effect |
| --- | --- | --- | --- |
| Black | #040912 | #040912 | `--mud-palette-black` |
| White | #FFFFFF | #FFFFFF | `--mud-palette-white` |
| Primary | #0E2947 | #F8D365 | `--mud-palette-primary`, `--mud-palette-primary-rgb`, `--mud-palette-primary-hover` |
| PrimaryContrastText | #FFFFFF | #03142B | `--mud-palette-primary-text` |
| Secondary | #8D510B | #98C9FF | `--mud-palette-secondary`, `--mud-palette-secondary-rgb`, `--mud-palette-secondary-hover` |
| SecondaryContrastText | #FFFFFF | #03142B | `--mud-palette-secondary-text` |
| Tertiary | #445C75 | #F5D18E | `--mud-palette-tertiary`, `--mud-palette-tertiary-rgb`, `--mud-palette-tertiary-hover` |
| TertiaryContrastText | #FFFFFF | #03142B | `--mud-palette-tertiary-text` |
| Info | #095B94 | #76D5FA | `--mud-palette-info`, `--mud-palette-info-rgb`, `--mud-palette-info-hover` |
| InfoContrastText | #FFFFFF | #03142B | `--mud-palette-info-text` |
| Success | #126549 | #72DEAD | `--mud-palette-success`, `--mud-palette-success-rgb`, `--mud-palette-success-hover` |
| SuccessContrastText | #FFFFFF | #03142B | `--mud-palette-success-text` |
| Warning | #974000 | #FFAD78 | `--mud-palette-warning`, `--mud-palette-warning-rgb`, `--mud-palette-warning-hover` |
| WarningContrastText | #FFFFFF | #03142B | `--mud-palette-warning-text` |
| Error | #A42239 | #FF97A8 | `--mud-palette-error`, `--mud-palette-error-rgb`, `--mud-palette-error-hover` |
| ErrorContrastText | #FFFFFF | #03142B | `--mud-palette-error-text` |
| Dark | #03142B | #040912 | `--mud-palette-dark`, `--mud-palette-dark-rgb`, `--mud-palette-dark-hover` |
| DarkContrastText | #FFFFFF | #FFFFFF | `--mud-palette-dark-text` |
| TextPrimary | #03142B | #FFF8E8 | `--mud-palette-text-primary`, `--mud-palette-text-primary-rgb` |
| TextSecondary | #445870 | #C2CDDA | `--mud-palette-text-secondary`, `--mud-palette-text-secondary-rgb` |
| TextDisabled | #687789 | #94A7BA | `--mud-palette-text-disabled`, `--mud-palette-text-disabled-rgb` |
| ActionDefault | #1E3147 | #F0E6D0 | `--mud-palette-action-default`, `--mud-palette-action-default-hover` |
| ActionDisabled | #687789 | #94A7BA | `--mud-palette-action-disabled` |
| ActionDisabledBackground | #E8EDF2 | #233952 | `--mud-palette-action-disabled-background` |
| Background | #FAF8F3 | #03142B | `--mud-palette-background` |
| BackgroundGray | #F0EDE6 | #040F20 | `--mud-palette-background-gray` |
| Surface | #FFFFFF | #0F2338 | `--mud-palette-surface`, `--mud-palette-surface-rgb` |
| DrawerBackground | #FFFFFF | #0B1C31 | `--mud-palette-drawer-background` |
| DrawerText | #03142B | #FFF8E8 | `--mud-palette-drawer-text` |
| DrawerIcon | #0E2947 | #F8D365 | `--mud-palette-drawer-icon` |
| AppbarBackground | #03142B | #040912 | `--mud-palette-appbar-background` |
| AppbarText | #FFF8E8 | #F0E6D0 | `--mud-palette-appbar-text` |
| LinesDefault | #CCD5DF | #344961 | `--mud-palette-lines-default` |
| LinesInputs | #728094 | #8095AB | `--mud-palette-lines-inputs` |
| TableLines | #D6DEE5 | #344961 | `--mud-palette-table-lines` |
| TableStriped | #F6F8FA | #142C43 | `--mud-palette-table-striped` |
| TableHover | #F4EBD8 | #233952 | `--mud-palette-table-hover` |
| Divider | #CCD5DF | #344961 | `--mud-palette-divider`, `--mud-palette-divider-rgb` |
| DividerLight | #E8EDF2 | #1E3147 | `--mud-palette-divider-light` |
| Skeleton | #D9E0E8 | #2F455E | `--mud-palette-skeleton` |
| PrimaryDarken | #03142B | #DD9B27 | `--mud-palette-primary-darken` |
| PrimaryLighten | #1A426A | #FFE8A5 | `--mud-palette-primary-lighten` |
| SecondaryDarken | #663806 | #70ADE8 | `--mud-palette-secondary-darken` |
| SecondaryLighten | #995E18 | #C3DFFF | `--mud-palette-secondary-lighten` |
| TertiaryDarken | #29445C | #DBA95B | `--mud-palette-tertiary-darken` |
| TertiaryLighten | #4A6781 | #F4E1A5 | `--mud-palette-tertiary-lighten` |
| InfoDarken | #06406B | #41BAE5 | `--mud-palette-info-darken` |
| InfoLighten | #15699D | #A5E4FF | `--mud-palette-info-lighten` |
| SuccessDarken | #064734 | #42BA89 | `--mud-palette-success-darken` |
| SuccessLighten | #187459 | #A2F0CB | `--mud-palette-success-lighten` |
| WarningDarken | #702C00 | #F18C51 | `--mud-palette-warning-darken` |
| WarningLighten | #A84D07 | #FFCBA7 | `--mud-palette-warning-lighten` |
| ErrorDarken | #801A2C | #FA748A | `--mud-palette-error-darken` |
| ErrorLighten | #BA334A | #FFB9C4 | `--mud-palette-error-lighten` |
| DarkDarken | #040912 | #02060C | `--mud-palette-dark-darken` |
| DarkLighten | #1E3147 | #1E3147 | `--mud-palette-dark-lighten` |
| BorderOpacity | 1.0 | 1.0 | `--mud-palette-border-opacity` |
| HoverOpacity | 0.07 | 0.1 | Alpha for the nine hover variables |
| RippleOpacity | 0.12 | 0.12 | `--mud-ripple-opacity` |
| RippleOpacitySecondary | 0.22 | 0.22 | `--mud-ripple-opacity-secondary` |
| GrayDefault | #748599 | #748599 | `--mud-palette-gray-default` |
| GrayLight | #B7C3D0 | #B7C3D0 | `--mud-palette-gray-light` |
| GrayLighter | #E8EDF2 | #E8EDF2 | `--mud-palette-gray-lighter` |
| GrayDark | #445870 | #445870 | `--mud-palette-gray-dark` |
| GrayDarker | #1E3147 | #1E3147 | `--mud-palette-gray-darker` |
| OverlayDark | rgba(3,20,43,0.68) | rgba(3,20,43,0.68) | `--mud-palette-overlay-dark` |
| OverlayLight | rgba(250,248,243,0.78) | rgba(250,248,243,0.78) | `--mud-palette-overlay-light` |

### Integration and verification

Use xUnit, Playwright Chromium, Hugo, NGINX configuration checks, curl and OpenSSL. Exercise both installation profiles with a safe inventory projection, valid and expired grants, role changes and an offline guide set. Include a duplicate component, unsafe link, expired session, stale menu and missing guide. Observe private browser and direct requests, the external denied path, destination authorisation, rendered assets and a separate recovery copy. Confirm no public origin or control access.

Verify enrolment, denied and expired access, private routes and guide revisions with an independent operator. Obtain customer endpoint policy records.

Record time, platform, actual revisions and result references against [each case](#doc-specs-003-administration-spec-md). Re-run affected checks after every correction. Apply the [shared evidence rules](#doc-specs-acceptance-md) and the [control assignments](../specs/control-matrix.json).

### Constitution review

Use the read-only WebAssembly client with the root shared assembly and local guides. Private NGINX, Authelia and each native interface enforce access. No custom API is required. The design is consistent with the supplied project conventions and [feature principles](#doc-specs-003-administration-constitution-part-md). Recheck against the checkout before implementation and after integration. A planned test provides no evidence of execution.

### Commissioning inputs

**NEEDS CLARIFICATION** — The identity administrator supplies the management hostname, jump path, trusted time, SMTP relay, role mapping, issuer, allowed redirects and recovery authority. Verify how each native application ends a session on revocation. The artwork owner supplies the final square PNG.

Use synthetic values in isolated fixtures. Record actual decisions under site custody. Never copy a fixture address or trust relationship into an installation.

---

<a id="doc-specs-003-administration-tasks-md"></a>

`specs/003-administration/tasks.md`

## 003 · Secure administration and documentation · Implementation tasks

OpenWAF · 21 December 2026 · Management and identity engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

Use the [specification](#doc-specs-003-administration-spec-md) and [plan](#doc-specs-003-administration-plan-md). Paths are proposed targets relative to the repository root. Track tasks by feature and local task number. Only tasks marked `[P]` may proceed together within a phase once their inputs exist. Each story can start against the shared examples. Use real producer output before signing off.

### 1. Interfaces and test data

- [ ] T001 Confirm the Wave 0 contract with the supplying teams. Record versions, assumptions and independently reviewed results in `tests/administration/contracts/`. Use the read-only WebAssembly client with the root shared assembly and local guides. Private NGINX, Authelia and each native interface enforce access. No custom API is required.
- [ ] T002 [P] Create the positive fixtures in `tests/administration/fixtures/valid/` using a safe inventory projection, valid and expired grants, role changes and an offline guide set.
- [ ] T003 [P] Create separate negative fixtures in `tests/administration/fixtures/invalid/` covering a duplicate component, unsafe link, expired session, stale menu and missing guide.
- [ ] T004 Connect the fixture suites to the shared local and CI commands. Show that incorrect inputs fail for the expected reason. Observe private browser and direct requests, the external denied path, destination authorisation, rendered assets and a separate recovery copy. Confirm no public origin or control access.

### 2. Build by story

Phase 3 work can start as soon as its listed dependencies exist. Complete the relevant work orders before closing each story. The story check here covers the functional slice.

#### US1 · Sign in and lose access when permission ends

- [ ] T005 [US1] Write failing assertions under `tests/administration/us1/` for `FR-003-01`, `FR-003-02`, `FR-003-03`. Cover `PORT-03`, `PORT-04`, `IDENTITY-01`. Use ordinary, approved, expired and revoked fixture identities on private and ordinary paths.
- [ ] T006 [US1] `deploy/identity/` — Configure Authelia, controlled recovery, sign-in, session and storage policy. Validate virtual authenticator and role cases in an isolated browser.
- [ ] T007 [US1] `deploy/management/` — TASK-PORT-03. Build the separate TLS service and authorised private routes. Verify sign-in loops, redirects, destination roles, origin isolation and port exposure with 001.
- [ ] T008 [US1] `tests/administration/access/` — Verify independently that loss of 003 does not disable 002. Test session termination at every actual enforcement point including the native Grafana destination.
- [ ] T009 [US1] Check SC-003-01. Use Playwright Chromium, curl, TLS checks, server access decisions, current role records and independently received authentication events. Store the redacted run and failure history under the feature evidence reference.

#### US2 · Discover installed software and its procedures

- [ ] T010 [US2] Write failing assertions under `tests/administration/us2/` for `FR-003-04`, `FR-003-05`, `FR-003-06`. Cover `PORT-01`, `PORT-06`, `PORT-02`, `UI-01`. Use a fixture release with a changed version, a removed application and a malformed new entry.
- [ ] T011 [US2] `portal/schema/`, `portal/data/` — TASK-PORT-01. Define strict inventory projection and fixtures. Compare against actual installation results. Reject synthetic secrets even in search and build output.
- [ ] T012 [US2] `src/CyberAus.OpenWAF.Web/`, `portal/content/` — TASK-PORT-02. Implement the menu, root portable types, MudBlazor theme, component pages and Hugo build. Validate the final artwork and external link labelling.
- [ ] T013 [US2] `portal/` — TASK-PORT-04. Stage the versioned output and routes for 005. Test atomic publication, rollback and revocation despite failed generation.
- [ ] T014 [US2] Check SC-003-02. Compare the release and inventory digests to the rendered entries. Test local paths offline and versioned external references separately when connected. Store the redacted run and failure history under the feature evidence reference.

#### US3 · Commission and recover using published material

- [ ] T015 [US3] Write failing assertions under `tests/administration/us3/` for `FR-003-07`, `FR-003-08`, `FR-003-09`. Cover `PORT-02`, `PORT-05`, `PORT-07`, `ENDPOINT-01`. An independent operator starts with the installer notes and an offline workstation.
- [ ] T016 [US3] `portal/recovery/` — TASK-PORT-05. Package pre-installation and recovery material separately and validate on a clean offline workstation.
- [ ] T017 [US3] `tests/administration/` — TASK-PORT-06. Automate PORT-01 through PORT-07 and the UI matrix, run the independent walkthrough and pass the built assets to 005 for release checks.
- [ ] T018 [US3] Check SC-003-03. Stop each service independently in the replica. Restore it before the next case. Capture the operator record and repeat every affected step after documentation fixes. Store the redacted run and failure history under the feature evidence reference.

### 3. Control implementation and operator verification

Use the order IDs for cross-feature dependencies. Each order binds a product or integration deliverable, customer work and an independently checkable result. For an external control, implement the evidence intake and verify the site outcome separately. A fixture alone cannot satisfy the site obligation. Store evidence under the protected deployment and run prefix. A filename below is the evidence leaf.

#### IAM-10 · Create the authentication path register

FR-003-01 · Identity engineer · Depends on `INV-10`.

**Statement references** — `E8-ML2-MFA-01`, `E8-ML2-MFA-02`, `E8-ML2-MFA-03`, `E8-ML2-MFA-04`, `E8-ML2-MFA-05`, `E8-ML2-MFA-06`, `E8-ML2-MFA-07`, `E8-ML2-MFA-08`

- [ ] T019 [US1] IAM-10 · `config/access-paths.yaml`, `tests/access-coverage` — Declare each UI, API, console, remote support, local recovery and provider login. Record user class, data sensitivity, provider, MFA requirement, permitted assurance method and enforcement point. Compare paths against routes and identity configuration. Classify workloads separately from humans.
- [ ] T020 [US1] IAM-10 · Site identity owner — Include staff and customers using first- and third-party services. Record provider evidence of MFA for sensitive services and its availability on third-party non-sensitive services. Approve recovery paths explicitly.
- [ ] T021 [US1] TEST-IAM-10 · Use JSON Schema and route manifest comparison. Introduce a local login without a policy and an undeclared API route. Both fail coverage. Verify one test per applicable user class and service combination, including ordinary users. Save `authentication-coverage.json`. Onboarding, route or provider changes and monthly reconciliation.

**Failure response** — Refuse unverified access. Keep policy changes reversible through an independent emergency channel. Revoke temporary test identities and verify removal.

#### END-10 · Classify installed user software by asset

FR-003-09 · Platform engineer · Depends on `INV-10`.

**Statement references** — `E8-ML2-MAC-01`, `E8-ML2-MAC-02`, `E8-ML2-MAC-03`, `E8-ML2-MAC-04`, `E8-ML2-MAC-05`, `E8-ML2-USR-01`, `E8-ML2-USR-02`, `E8-ML2-USR-03`, `E8-ML2-USR-04`, `E8-ML2-USR-05`, `E8-ML2-USR-06`, `E8-ML2-USR-07`, `E8-ML2-USR-08`, `E8-ML2-USR-09`, `E8-ML2-USR-10`, `E8-ML2-USR-11`, `E8-ML2-USR-12`, `E8-ML2-USR-13`, `E8-ML2-USR-14`

- [ ] T022 [US3] END-10 · `policies/image-content.yaml`, `tools/classify-endpoints` — Block interactive browser, Office and PDF packages in the minimal gateway release using the SBOM and installed-package check. Run Chromium in a separate test image. For each software family generate an installed, absent-with-evidence or unknown result per asset.
- [ ] T023 [US3] END-10 · Endpoint owner — Inventory administrative workstations, jump hosts, CI workers and customer endpoints independently. Route installed families to their policy tasks. Associate any exclusion with that asset, build and inventory date.
- [ ] T024 [US3] TEST-END-10 · Use Syft, package inventory and endpoint register. A clean gateway fixture supports an appliance-only absence finding. Adding a PDF reader opens the PDF policy task. Missing workstation inventory remains unknown. The Chromium runner is assessed separately. Save `software-applicability.json`. Per build, deployment and inventory change.

**Failure response** — Reapply the last approved managed policy and isolate any endpoint whose effective settings cannot be confirmed. Refresh its individual evidence.

#### IAM-11 · Require phishing-resistant sign-in for human system access

FR-003-02 · Identity engineer · Depends on `IAM-10`.

**Statement references** — `E8-ML2-MFA-01`, `E8-ML2-MFA-02`, `E8-ML2-MFA-03`, `E8-ML2-MFA-04`, `E8-ML2-MFA-05`, `E8-ML2-MFA-07`, `E8-ML2-MFA-08`, `E8-ML2-MFA-09`, `E8-ML2-MFA-10`, `E8-ML2-MFA-12`

- [ ] T025 [US1] IAM-11 · `deploy/identity/authelia/`, `tests/administration/sign-in/` — Use local Authelia and the private NGINX authorisation endpoint. Require password and WebAuthn with user verification. Require equivalent verified MFA for human console, jump-host, direct and recovery paths. For Grafana require authorisation code with PKCE, an exact redirect, assurance and role checks. Validate issuer, audience, lifetime and assurance server-side. Never place client secrets in WebAssembly. Enforce a current grant at each privileged destination, including any future API.
- [ ] T026 [US1] IAM-11 · Site identity owner — Enrol separate authenticators for recovery, map approved issuers and obtain actual policy and event samples from external providers. Do not silently accept password-only fallback.
- [ ] T027 [US1] TEST-IAM-11 · Use Playwright Chromium, test identity provider and API client. In isolated Chromium use a virtual authenticator with the test Authelia service. Verify password plus WebAuthn with user verification. Refuse password alone, disabled factors, missing verification, wrong issuer or role and expired or revoked access. Repeat at Grafana and all enabled direct paths. Import actual host-login evidence. Save `sign-in-results.json`. Each identity policy change, build and commissioning.

**Failure response** — Refuse unverified access. Keep policy changes reversible through an independent emergency channel. Revoke temporary test identities and verify removal.

#### IAM-12 · Enforce customer MFA for sensitive online services

FR-003-02 · Application engineer · Depends on `IAM-10`.

**Statement references** — `E8-ML2-MFA-06`, `E8-ML2-MFA-09`, `E8-ML2-MFA-11`

- [ ] T028 [US1] IAM-12 · `commissioning/customer-access.yaml`, `tests/administration/customer-access/` — Classify customer-facing authentication in each protected application. Supply a commissioning check and an evidence importer. The application owner enforces MFA before access to sensitive data, offers a phishing-resistant option and verifies recovery at equivalent assurance. OpenWAF must preserve these decisions. Do not introduce an appliance customer identity service.
- [ ] T029 [US1] IAM-12 · Site identity owner — Confirm enrolment, recovery and support handling with a synthetic customer. For a separately operated application collect its provider-side policy and tested result.
- [ ] T030 [US1] TEST-IAM-12 · Use Playwright Chromium and API client. Verify password-only access is denied, a customer can enrol and use the phishing-resistant option, and recovery cannot restore sensitive access at a weaker assurance level. Save `customer-mfa.json`. Before publishing a sensitive flow and after login changes.

**Failure response** — Refuse unverified access. Keep policy changes reversible through an independent emergency channel. Revoke temporary test identities and verify removal.

#### ADM-10 · Enforce privileged access leases

FR-003-03 · Application engineer · Depends on `IAM-10`.

**Statement references** — `E8-ML2-ADM-01`, `E8-ML2-ADM-02`, `E8-ML2-ADM-03`

- [ ] T031 [US1] ADM-10 · `config/grants.schema.json`, `tests/grant-lifecycle` — Persist actor, approver, scope, approval, last privileged use, revalidation and revocation times. Check authorisation before each privileged action. Check the current grant at the enforcement point, including active API sessions. Use approval as the inactivity anchor until first use. Disable system and application privilege at 45 days idle and all grants including repositories at 12 months without revalidation. Honour shorter grants first. Sweep every 5 minutes for stale assignments and terminate active time-limited sessions at their expiry.
- [ ] T032 [US1] ADM-10 · Site access owner — Connect the authoritative group or grant store. Name an approver, restrict scopes and set the permitted support duration. Track access outside the gateway.
- [ ] T033 [US1] TEST-ADM-10 · Use xUnit or pytest clock and session fixtures. Use a fake clock at each threshold minus one second, exactly on it and just after. Refuse unapproved grants. Ordinary login does not reset inactivity. Force revocation and restart during a short session. No new privileged operation succeeds after revocation or expiry. Save `grant-transitions.json`. At authorisation, on grant change, scheduled reconciliation and restart.

**Failure response** — Refuse unverified access. Keep policy changes reversible through an independent emergency channel. Revoke temporary test identities and verify removal.

#### ADM-11 · Separate administration from normal use

FR-003-01 · Site network administrator · Depends on `IAM-10`.

**Statement references** — `E8-ML2-ADM-04`, `E8-ML2-ADM-05`, `E8-ML2-ADM-06`, `E8-ML2-ADM-07`, `E8-ML2-ADM-08`, `E8-ML2-ADM-09`, `E8-ML2-ADM-10`, `E8-ML2-ADM-11`

- [ ] T034 [US1] ADM-11 · `deploy/management/`, `commissioning/admin-paths.yaml` — Bind management listeners to the management network only. Restrict management ingress to the approved jump server path and require a dedicated administrative identity. Supply a matrix of permitted sources, destinations, ports and roles. Deny general email, web and internet privileges to admin accounts. Scope approved online exceptions by service.
- [ ] T035 [US1] ADM-11 · Site access owner — Provision a hardened privileged environment independent of ordinary user hosts, with separate accounts. Apply sign-in restrictions in both directions including the documented local-admin scope. Restrict egress at the enforcement point.
- [ ] T036 [US1] TEST-ADM-11 · Use Goss, HTTPS client and site policy export. From named test locations prove only the authorised admin and jump path can perform a harmless read. Verify refusal for an ordinary account, direct public path and non-approved web destination. Collect effective network, host placement and account policies. Save `management-paths.json`. At commissioning and on network, identity or role change.

**Failure response** — Refuse unverified access. Keep policy changes reversible through an independent emergency channel. Revoke temporary test identities and verify removal.

#### ADM-12 · Provision and rotate service and recovery credentials

FR-003-03 · Site identity administrator · Depends on `IAM-10`.

**Statement references** — `E8-ML2-ADM-12`

- [ ] T037 [US1] ADM-12 · `deploy/credentials/`, `runbooks/recover-access.md` — Replace defaults during commissioning. Provision long, unique generated credentials for service, local administrator and emergency identities via a protected store. Reference secret IDs at runtime. Use per-service identities with minimum access. Emit only identifier, owner, rotation date and success status.
- [ ] T038 [US1] ADM-12 · Site access owner — Assign emergency custodians, test offline recovery in isolation, rotate after use and revoke prior access. Keep recovery material independent of the production host.
- [ ] T039 [US1] TEST-ADM-12 · Use Credential store test adapter and synthetic service. Rotate the test credential. The prior credential is refused, the service continues with its replacement and neither value appears in logs, source, image history or evidence. Save `credential-rotation.json`. On provisioning, scheduled rotation, recovery use and role removal.

**Failure response** — Refuse unverified access. Keep policy changes reversible through an independent emergency channel. Revoke temporary test identities and verify removal.

#### MAC-10 · Apply managed Office macro settings

FR-003-09 · Endpoint administrator · Depends on `END-10`.

**Statement references** — `E8-ML2-MAC-01`, `E8-ML2-MAC-02`, `E8-ML2-MAC-03`, `E8-ML2-MAC-04`, `E8-ML2-MAC-05`

- [ ] T040 [US3] MAC-10 · `commissioning/office-macros.yaml`, `tests/office-policy` — Define five imported results per Office application and user group. Require an effective policy export, representative device, time, policy version and a locked-settings check. Keep registry branch and policy names specific to the installed Office edition.
- [ ] T041 [US3] MAC-10 · Endpoint owner — Use managed Office policy to disable macros by default. Restrict exceptions to an approved group with a recorded business need. Block internet-origin macros, enable antivirus scanning of macro content, prevent macro calls to Win32 APIs and lock the settings against user changes.
- [ ] T042 [US3] TEST-MAC-10 · Use Managed policy export and benign document fixtures. Compare effective policy for ordinary and approved test users. Use an inert signed training document and an internet-labelled copy. Validate the ordinary-user denial, continued internet restriction for approved users, scan and API policies, and inability to change them. Any missing setting remains open. Save `office-macro-policy.json`. At enrolment, on policy change and at each exception review.

**Failure response** — Reapply the last approved managed policy and isolate any endpoint whose effective settings cannot be confirmed. Refresh its individual evidence.

#### USR-10 · Apply managed browser policy

FR-003-09 · Endpoint administrator · Depends on `END-10`.

**Statement references** — `E8-ML2-USR-01`, `E8-ML2-USR-02`, `E8-ML2-USR-03`, `E8-ML2-USR-04`, `E8-ML2-USR-05`

- [ ] T043 [US3] USR-10 · `commissioning/browser-baseline.yaml`, `tests/browser-policy` — Version the browser settings baseline by platform and browser release. Record both ASD and vendor settings, resolve conflicts to the stricter value, and ingest the effective managed policy. Check the actual managed installation separately from Playwright automation.
- [ ] T044 [US3] USR-10 · Endpoint owner — Disable or remove Internet Explorer 11. Disable browser processing of internet Java content. Enforce managed advertisement filtering and lock security settings. Assess Chromium runners according to their role.
- [ ] T045 [US3] TEST-USR-10 · Use Browser policy export and isolated managed browser. Check managed policy, a synthetic blocked advertising resource, an allowed control resource, absence of Java plugin capability and policy persistence after user changes and restart. Missing policy evidence fails the applicable check. Save `browser-policy.json`. At browser update, baseline change and commissioning.

**Failure response** — Reapply the last approved managed policy and isolate any endpoint whose effective settings cannot be confirmed. Refresh its individual evidence.

#### USR-11 · Enforce Office and PDF application restrictions

FR-003-09 · Endpoint administrator · Depends on `END-10`.

**Statement references** — `E8-ML2-USR-06`, `E8-ML2-USR-07`, `E8-ML2-USR-08`, `E8-ML2-USR-09`, `E8-ML2-USR-10`, `E8-ML2-USR-11`, `E8-ML2-USR-12`, `E8-ML2-USR-13`, `E8-ML2-USR-14`

- [ ] T046 [US3] USR-11 · `commissioning/document-apps.yaml`, `tests/document-policy` — Model required outcomes by installed suite, PDF reader and version. Include setting ID, enforcement state, lock state, exported value and the stricter applicable ASD or vendor setting. Treat unsupported capabilities as gaps.
- [ ] T047 [US3] USR-11 · Endpoint owner — Enable managed prevention of Office child processes, executable creation and code injection, and disable OLE package activation. Prevent PDF reader child processes. Apply supported endpoint controls in block mode. Protect policy from user changes. Verify the exact reader is covered.
- [ ] T048 [US3] TEST-USR-11 · Use Effective policy export and synthetic document tests. Validate an effective policy export per software family. Demonstrate that ordinary documents still open and settings remain locked. Feed the importer a missing OLE policy, an audit-only rule and a mismatched reader version. Each causes a separate failure. Save `document-policy.json`. On install, software update or policy change.

**Failure response** — Reapply the last approved managed policy and isolate any endpoint whose effective settings cannot be confirmed. Refresh its individual evidence.

### 4. Integration, portal and operations

Reconcile the six work orders in phase 2 with this acceptance table. These are the same orders.

| Order | 003 responsibility | Acceptance |
| --- | --- | --- |
| TASK-PORT-01 | Validate the installation inventory and create one sanitised entry per managed component. Reject duplicate IDs, missing versions, unsafe links and secret-bearing input. | PORT-01, PORT-06 |
| TASK-PORT-02 | Build the responsive MudBlazor menu and Hugo guides. Bundle local assets and apply the same approved colours. | PORT-02, PORT-07 |
| TASK-PORT-03 | Package the unprivileged management NGINX service, private routes and Compose fragment. | PORT-03, PORT-04, PORT-05 |
| TASK-PORT-04 | Regenerate on installation, upgrade, removal, reconfiguration, documentation change and rollback. Check local links, destinations and revisions before switching the portal and routes together. | PORT-01, PORT-06 |
| TASK-PORT-05 | Ship pre-installation instructions and a separate recovery bundle covering portal, certificate, identity and configuration failures. | PORT-02, PORT-05, PORT-07 |
| TASK-PORT-06 | Automate browser, protocol, isolation and release checks. Include generated content, dependencies, routes and the final image in security verification. | PORT-01 through PORT-07 |



| Case | Gate | Exercise | Required result |
| --- | --- | --- | --- |
| PORT-01 | P0 | Install, upgrade, remove and roll back a synthetic optional extension. Compare the cards and versions with independent installation records. | Every managed app appears exactly once. No removed component retains an active route. Headless entries open the local management procedure. |
| PORT-02 | P0 | Use Playwright Chromium without internet access. Follow Get started, Configuration, Implementation, Recovery and all three local guides per component. | Local links, assets and navigation work. External references are clearly identified and checked separately online. |
| PORT-03 | P0 | Exercise the approved management path, ordinary client path and management hostname on the public listener. Check both configured address families before and after restart. | Public and ordinary paths cannot serve the portal or admin interfaces. Only the authorised management path succeeds. |
| PORT-04 | P0 | Follow each native UI link with permitted and unprivileged identities, then access the destination directly. | Destination enforces permissions independently. Redirects and cookies remain scoped. No secrets or unapproved links appear in the site or logs. |
| PORT-05 | P0 | Stop management NGINX and repeat the protected allow and denial pair. Restart it and stop the WAF in the replica. | Application protection stays effective during a portal outage. Recovery documentation remains readable through management access during a WAF outage. |
| PORT-06 | P0 | Submit malformed inventory, a disallowed destination, a missing local guide and a synthetic secret in separate builds. | Each candidate fails validation. Prior documentation stays available and visibly versioned. Removed routes stay revoked. Include portal artefacts in SEC-01 through SEC-06. |
| PORT-07 | P1 | Have an independent operator use only the installer notes and portal to onboard a fixture site, verify enforcement, make a change and roll it back. | Operator completes each step and records the outcomes without private engineering notes. Log gaps as documentation defects. |


- [ ] T049 Complete the 003 contribution to TASK-PORT-01 through TASK-PORT-06. Supply version, purpose, dependencies, native or headless administration, local developer, operations and how-to guides plus the upstream destination in `docs/administration/`. Check PORT-01 through PORT-07 with 003.
- [ ] T050 Replace stand-ins with versioned producer output. Verify enrolment, denied and expired access, private routes and guide revisions with an independent operator. Obtain customer endpoint policy records. Capture effective settings and expiry separately for managed and customer-hosted deployments.
- [ ] T051 Review all applicable [matrix rows](../specs/control-matrix.json) with the designated owners. Implement and verify the product duties. Register operator evidence, unsupported paths, treatment, recheck and any time-limited exceptions separately.

### 5. Final candidate and handoff

005 coordinates one decision for the candidate. Each implementing agent must complete the following work on its contribution after the final change, repair findings and provide evidence to 005.

- [ ] T052 SEC-01 · Freeze the candidate from a clean build. Produce `release-manifest.json` and a per-platform SBOM covering images, rules, extensions, portal, generated guides, installer, updater and recovery assets.
- [ ] T053 SEC-02 · Check source, configuration generation, secrets and direct and transitive dependencies. Include packaged browser code and the authorisation, error and redaction paths.
- [ ] T054 SEC-03 · Scan the exact shipped images and rendered deployment. Check host coverage, actual privileges, mounts, listeners, origin restrictions, logging and enforcement on an isolated installation.
- [ ] T055 SEC-04 · Track every confirmed finding to the affected component and owner. Repair the source, dependency, image, rule or configuration. Remove or replace affected functionality where appropriate. Preserve evidence of the original problem.
- [ ] T056 SEC-05 · Add a regression assertion, rebuild from versioned inputs, regenerate the inventory and rescan. Repeat functional, security, update, isolation and recovery checks. Match each correction to evidence on the new candidate.
- [ ] T057 SEC-06 · Require matching local and CI decisions. Prove that stale data, failed or missing checks, changed digests and unresolved findings stop automatic promotion. Promote only the verified candidate and compare deployed digests with approved ones.
- [ ] T058 Complete [the review](#doc-specs-003-administration-checklist-md). After implementation write `specs/003-administration/handoff.md` with actual revisions, commands, observations, residual gaps, site actions and rollback steps. Leave unexecuted checks open.

---

<a id="doc-specs-003-administration-checklist-md"></a>

`specs/003-administration/checklist.md`

## 003 · Secure administration and documentation · Review checklist

OpenWAF · 21 December 2026 · Management and identity engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

Review [requirements](#doc-specs-003-administration-spec-md), [implementation plan](#doc-specs-003-administration-plan-md) and [tasks](#doc-specs-003-administration-tasks-md) against the actual candidate. Record the reviewer, revision, result and evidence reference for each item. An unchecked item is pending.


### Design and contracts

- [ ] CHK001 The scope matches design feature 003 and its implementation wave. Every in-scope behaviour is stated and deferred extensions remain outside this release.
- [ ] CHK002 The [local principles](#doc-specs-003-administration-constitution-part-md) and repository rules hold. Use the read-only WebAssembly client with the root shared assembly and local guides. Private NGINX, Authelia and each native interface enforce access. No custom API is required.
- [ ] CHK003 Proposed paths have been checked against the actual checkout, ownership and build. No unresolved template content or conflicting defaults remain.
- [ ] CHK004 Naming uses domain nouns and verb phrases. Where .NET is used, the namespace, assembly names, reference direction, serialisation and actual server access checks agree.
- [ ] CHK005 Profile duties are separate. All commissioning values have an owner, verification step and consequence if absent.
- [ ] CHK006 Changes cover configuration validation, observed activation, interruption, expiry, reversal and invalid input where applicable.

### Stories and operational evidence

- [ ] CHK007 US1 · Sign in and lose access when permission ends has working evidence for SC-003-01, FR-003-01 through FR-003-03 and `PORT-03`, `PORT-04`, `IDENTITY-01`.
- [ ] CHK008 US2 · Discover installed software and its procedures has working evidence for SC-003-02, FR-003-04 through FR-003-06 and `PORT-01`, `PORT-06`, `PORT-02`, `UI-01`.
- [ ] CHK009 US3 · Commission and recover using published material has working evidence for SC-003-03, FR-003-07 through FR-003-09 and `PORT-02`, `PORT-05`, `PORT-07`, `ENDPOINT-01`.
- [ ] CHK010 There is exactly one card per installed managed component, with all five authorised destinations.
- [ ] CHK011 A revoked operator cannot reach a native destination via an old link or restored session.
- [ ] CHK012 A fresh operator can reverse a site change without private notes.

### Coverage and handoff

- [ ] CHK013 Each work order has completed dependencies, engineering evidence, site responsibility and a verified or explicitly outstanding operator result. Check `IAM-10`, `END-10`, `IAM-11`, `IAM-12`, `ADM-10`, `ADM-11`, `ADM-12`, `MAC-10`, `USR-10`, `USR-11`.
- [ ] CHK014 Every applicable control, asset, variant and domain maps to a requirement, current test, evidence, reviewer and next review. No missing evidence has been interpreted as an exclusion.
- [ ] CHK015 All six portal orders are traceable. PORT-01 through PORT-07 have the required observations for this milestone. The shipped local and recovery instructions match the running revision.
- [ ] CHK016 SEC-01 through SEC-06 were run on the final candidate. Each correction has an original record, regression, rebuilt identity and rescan. No automatic approval relies on a waiver.
- [ ] CHK017 Release, commissioning and assessment decisions are recorded independently. The implementation handoff includes reproducible checks, outstanding operator work, measured outcomes and rollback.

---

<a id="doc-specs-004-monitoring-constitution-part-md"></a>

`specs/004-monitoring/constitution-part.md`

## 004 · Monitoring and incident response · Constitution addendum

OpenWAF · 21 December 2026 · Security operations engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

These principles apply within `specs/004-monitoring/` and its implementation. Apply them together with the repository rules. Record a conflict before changing a boundary.

### 004.1 · Independent evidence

Keep gateway dispatch, origin receipt, collector receipt and independent enforcement observations distinct. A health response cannot assert enforcement.

### 004.2 · Data minimisation

Export only approved fields. Treat matched data, identifiers, URL parameters and diagnostic material as potentially sensitive.

### 004.3 · Continuity

Collector, dashboard and identity failures must leave customer protection and local audit operating. Bound buffering without hiding loss.

### Ownership

Keep the customer collector separate from the dashboard and the public request path. Publish a projection for other features without giving those features write access to the evidence.

Changes to any of these principles require a recorded design decision, corresponding requirement and negative test, and review by the affected interface owner. Recheck the [plan](#doc-specs-004-monitoring-plan-md) and [acceptance criteria](#doc-specs-004-monitoring-spec-md) before integration.

---

<a id="doc-specs-004-monitoring-spec-md"></a>

`specs/004-monitoring/spec.md`

## 004 · Monitoring and incident response · Specification

OpenWAF · 21 December 2026 · Security operations engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

### Outcome and scope

Let the duty officer establish what happened to a request and what evidence is missing, even during a delivery outage.

Own event contracts, local protection of records, customer delivery, private metrics, dashboards, alerts and the incident timeline. Site staff own the independent collector, retention and real notifications. Community reporting is deferred.

The source is the 21 December 2026 OpenWAF design, sections “Feature Decomposition”, “Functional requirements” (004), “Runtime requirements” and “Test requirements”. [Local principles](#doc-specs-004-monitoring-constitution-part-md) apply. Story priorities order development within this feature. They do not waive any release gate.

### User stories

#### US1 · Explain a request and protect its record · P1

An operator needs to distinguish a deliberate denial from application failure before changing policy.

**Independent test** — Replay a known set of allow, deny, authentication, process, update and origin events with a synthetic secret in each prohibited field.


| Given | When | Then |
| --- | --- | --- |
| A denial and a separate failed upstream call | the operator filters by request ID | the actor or controlled pseudonym, route, policy, outcome and independent observations distinguish the two |
| An event is malformed or the clock drifts outside tolerance | the join runs | the result shows an evidence gap and the invalid input cannot fabricate a successful transaction |


**SC-004-01** — Attribute each fixture event to the correct source and outcome. No synthetic secret may appear in exported fields. The result requires every applicable expected observation for `LOG-01`, `MON-01`, `MON-02`.

#### US2 · Keep customer audit delivery accountable · P2

The customer needs a record outside appliance administration and a visible gap when the destination is down.

**Independent test** — Use an isolated TLS collector with its own receipt store and a bounded replica queue. Capture allowed destinations.


| Given | When | Then |
| --- | --- | --- |
| The collector is down | requests continue and the queue fills | enforcement continues, the queue stays within budget and pressure or loss is visible locally |
| The trusted peer returns | delivery resumes | unique receipts reconcile to inputs or each gap is identified |


**SC-004-02** — Remain inside the queue limit, account for all missing and duplicate events, and deliver zero community reports. The result requires every applicable expected observation for `LOG-02`, `MON-02`.

#### US3 · Detect failures and rehearse response · P3

The security lead needs an actionable incident with an owner and timeline when observations become stale or suspicious.

**Independent test** — Feed synthetic failures to provisioned dashboards and an isolated notification sink. Use real private authorisation in integration.


| Given | When | Then |
| --- | --- | --- |
| Service health is green but the last enforcement result is stale | the alert evaluator runs | the two observations remain separate and an assigned alert is raised |
| An incident is acknowledged | staff contain, recover and close the exercise | a restricted timeline links the evidence, decisions, communications and recovery checks |


**SC-004-03** — Obtain the correct alert and acknowledgement within each agreed budget and retain the exercise timeline without external notification. The result requires every applicable expected observation for `MON-01`, `MON-03`, `LOG-02`, `LOG-01`.

### Functional requirements

Each row is mandatory in its applicable profile. The work items have independent operator and verification tasks in [the backlog](#doc-specs-004-monitoring-tasks-md).

| Requirement | Story | Required behaviour | Cases | Control work |
| --- | --- | --- | --- | --- |
| FR-004-01 | US1 | Version the event format. Include unique event ID, correlation and transaction IDs as applicable, UTC time and source, actor or client, target, action, result and active revision. Include site, mode, rule, policy digest and dispatch for decisions. Preserve contradictory records. | LOG-01, MON-01 | LOG-12 |
| FR-004-02 | US1 | Collect allowed and failed authentication, privilege changes, process launches, execution decisions, configuration and release changes. Reconcile expected sources against 001. Restrict raw diagnostics. Exclude credentials, full URLs, cookies, bodies and rule match values from ordinary records and reports. | LOG-01, MON-02 | LOG-10, LOG-11 |
| FR-004-03 | US2 | Use authenticated TCP with TLS and trusted peer name validation. Keep community output disabled. Reject untrusted destinations. Isolate retention and deletion rights from appliance administrators. | LOG-02, MON-02 | — |
| FR-004-04 | US2 | Persist the bounded queue and report pressure, loss, absent sources and last successful delivery. Reconcile after restart and outage by event ID, including duplicate and out-of-order delivery. | LOG-02, MON-02 | — |
| FR-004-05 | US3 | Keep metrics and dashboards private. Provision Grafana roles, data source and alerts. Hide secrets and customer identifiers in labels. Test independent monitoring and notification loss. | MON-01, MON-03, LOG-02 | — |
| FR-004-06 | US3 | Detect repeated failed authentication, unexpected privilege and execution, stale policy or advisory coverage, missing records and delivery failure. Record severity, owner, escalation and acknowledgement. | MON-01, LOG-01 | IR-10 |
| FR-004-07 | US3 | Exercise triage, containment, evidence preservation, recovery, escalation and closure. Direct simulated communications to the test sink only. | MON-01, LOG-02 | IR-11 |


### Information exchanged

| Concept | Required fields | Responsibility |
| --- | --- | --- |
| Decision and audit event | Event and correlation identifiers, time, client or actor, site or target, active revision, action and outcome. Include rule, mode, policy digest and dispatch result for inspection decisions. | 004 correlates events from the gateway, administrator and updater with customer collector receipts. |
| Verification result | Run, case and request IDs, observer, expected and actual decisions, receipts, state revisions, completeness, verdict and evidence references | The independent verifier joins observations for the same request and preserves contradictory or missing evidence. |


### Edge cases and acceptance

Include a secret canary, clock skew, collector loss, an invalid peer and a missing source. Verify a positive control before interpreting a negative response. Observe producer, independently administered collector, monitoring status and the separate test recipient. Check recovery and reconcile unique event IDs. Follow the [test contract](#doc-specs-acceptance-md) for timing, evidence, cleanup and failure classification. Feature checks supplement the original P0 and P1 families. Record them against the associated requirement.

| Case | Gate | Exercise | Required result | Requirements |
| --- | --- | --- | --- | --- |
| LOG-01 | P0 | Correlate an allow, denial, authentication failure, backend failure and configuration change across local and customer records. | Source, decision, actor, policy, time, target and outcome agree. Synthetic secrets stay out of ordinary logs and exported reports. | FR-004-01, FR-004-02, FR-004-06 |
| LOG-02 | P1 | Interrupt the customer collector with community sharing off. Exercise a bounded queue on a replica. | Enforcement continues, delivery failure is visible, recovered records reconcile, and no community events leave the system. | FR-004-03, FR-004-04, FR-004-05, FR-004-07 |
| MON-01 | Feature check | Stop metrics collection and then the notification channel independently. Keep a healthy service response while withholding the enforcement observation. | Show three distinct failures. Never report a fresh enforcement test or acknowledged incident based on service health. | FR-004-01, FR-004-05, FR-004-06, FR-004-07 |
| MON-02 | Feature check | Try a wrong collector identity and a synthetic duplicate, missing, late and out-of-order receipt. Exceed the agreed queue budget on the replica. | Reject the peer, preserve bounded storage, count unique receipts once, expose loss and reconcile recoverable records. No plaintext fallback. | FR-004-02, FR-004-03, FR-004-04 |
| MON-03 | Feature check | Use an approved analyst, an unmapped user, a revoked account and an anonymous session. Observe egress during dashboard startup and refresh. | Only approved roles see permitted data. No direct public access, unsolicited reporting, external plugin fetches or privileged metrics operations. | FR-004-05 |


### Control acceptance links

Use the work-order test as well as each functional case. For external obligations, the product contribution is the site evidence check. The assessor verifies the actual site result.

| Requirement | Work order | Acceptance case | Evidence |
| --- | --- | --- | --- |
| FR-004-01 | LOG-12 | TEST-LOG-12 | collector-reconciliation.json |
| FR-004-02 | LOG-10 | TEST-LOG-10 | identity-event-receipts.json |
| FR-004-02 | LOG-11 | TEST-LOG-11 | process-event-receipts.json |
| FR-004-06 | IR-10 | TEST-IR-10 | triage-timeline.json |
| FR-004-07 | IR-11 | TEST-IR-11 | incident-exercise.json |


### Assumptions and dependencies

001 supplies inventory, execution and clock state. 002 supplies decisions. 003 supplies sign-in and privilege events and Grafana access policy. 005 supplies update, recovery and scan status. Import independent observer results read-only.

The site security lead must supply collector identity, trust, destination, queue and retention limits, clock tolerance, permitted fields, expected source cadence, severity thresholds, severity owners and notification targets before acceptance. Missing parameters leave delivery and response unverified.

The first independent result is a controlled development milestone. Product and site acceptance require the integrated observations in the [plan](#doc-specs-004-monitoring-plan-md), [backlog](#doc-specs-004-monitoring-tasks-md) and [review checklist](#doc-specs-004-monitoring-checklist-md).

---

<a id="doc-specs-004-monitoring-plan-md"></a>

`specs/004-monitoring/plan.md`

## 004 · Monitoring and incident response · Implementation plan

OpenWAF · 21 December 2026 · Security operations engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

### First result

Reconcile a permitted request, a denial and an origin error from fixtures. Disconnect and recover a test collector without enabling community sharing.

### Design and interfaces

Join immutable event IDs and request identifiers in UTC. Deliver the allowed projection via rsyslog to independent custody. Use private Prometheus metrics and Grafana OSS for visibility and notification. Test failures in collection and notification separately.

**Proposed repository targets** — `schemas/event.schema.json`, `deploy/monitoring/rsyslog/`, `deploy/monitoring/prometheus/`, `deploy/monitoring/grafana/`, `tests/monitoring/` and `docs/monitoring/`.

**Inputs** — 001 supplies inventory, execution and clock state. 002 supplies decisions. 003 supplies sign-in and privilege events and Grafana access policy. 005 supplies update, recovery and scan status. Import independent observer results read-only.

**Outputs** — Publish the event schema, source health and delivery records, alert tests, customer reconciliation, response timeline and protected diagnostics. Give 003 private navigation metadata and 005 recovery and licence inputs.

**State and migration** — Protect local logs and disk queues from application identities. Store receipts, retention records and restricted incident evidence under separate customer control. Keep dashboards and rules in version control. Reload validated rules as a set, preserve delivery offsets and roll back configuration without replaying alerts as new incidents.

### Selected components

| Component | Settings and responsibility |
| --- | --- |
| rsyslog | Forward approved security events over TCP with TLS, peer name validation and a bounded disk-assisted queue. Protect local records, alarm on delivery loss and reconcile at the independently administered customer collector. |
| Prometheus and Grafana OSS | Collect metrics privately with Prometheus. Use Grafana OSS for dashboards and Grafana-managed alert rules and notifications. Keep both outside the application request path. Restrict direct Prometheus access and expose Grafana only through approved management access. |


### Configuration lifecycle

Use the versioned declaration and approved manifest as inputs. Keep site secrets behind protected references. Validate types, ranges, relationships and schema versions before staging. Reject conflicting or unsupported settings. Store observed state separately. A site change must preserve mandatory controls and pass the same validation as installation.

| Group | Input, default and restriction | Activation, migration and recovery |
| --- | --- | --- |
| Delivery | Approved peer, authenticated TLS, agreed rate, protected disk budget, outage allowance and retention. No community output. | Check trust before reload, retain queued IDs during rotation and reconcile with customer receipts. |
| Metrics and alerts | Explicit scrape permissions, bounded labels, missing-source intervals, severity, owner and destination. | Validate provisioned configuration, verify sample and notification receipt after reload and restore the last working set on failure. |
| Audit schema | Only approved fields leave restricted storage. Reject unsupported versions or flag incomplete projections. | Upgrade readers before producers. Preserve previous event identity and reconcile duplicates after migration. |


### Implementation sequence

| Story | Requirement range | Build in this order | Verification |
| --- | --- | --- | --- |
| US1 | FR-004-01 to FR-004-02 | Define source-specific required fields and allow-listed projections. Validate one current and one incompatible fixture per producer. Collect protected records. Test rejection, redaction and log rotation with synthetic canaries and independently recorded counts. | SC-004-01 |
| US2 | FR-004-03 to FR-004-04 | Pin peer trust and queue bounds. Record delivery progress independently of the dashboard and reject insecure fallback. Compare emitter and customer ledgers across restart and saturation. Record queue depth, discarded IDs where known and outbound destinations. | SC-004-02 |
| US3 | FR-004-05 to FR-004-07 | Restrict scraping and queries. Export distinct service, last independent verification, source freshness and queue observations. Provision the approved data source, private role mapping, dashboard, alert routing and loss-of-signal rules. Confirm actual recipient receipt. Write an operator incident exercise and redacted diagnostic export procedure. Document the escalation owner and alternate observation path. | SC-004-03 |


### Management integration

- Scope the identity session to the dedicated private sign-in and portal hostname. Use separate application sessions for native consoles. Use Authelia's OIDC integration with the authorisation code flow, PKCE, exact redirects, required MFA and explicit role mapping for Grafana. Deny anonymous access, unapproved role mappings and alternate password sign-in. Check the current grant at each privileged enforcement point. A login session alone cannot enforce a lease or terminate an active connection.
- Keep Prometheus private, disable its administrative and lifecycle HTTP operations and exclude secrets and customer identifiers from labels. In Grafana disable usage reporting, product and plugin update checks and automatic third-party plugin installation. Use the packaged Prometheus data source, provision approved alerts and test the customer's notification route. Feature 005 owns security update checks. Verify no unsolicited outbound traffic.
- Keep rsyslog and the customer collector independent of dashboards. Dashboard or identity outages must leave protection and local audit collection working. Test loss of metrics and alert delivery independently.

### Reconciliation and loss

Start with one synthetic event. Verify the collector actually received and retained it under separate custody. Size the queue from measured peak bytes per second, expected outage duration and approved disk headroom. Confirm protected storage, restricted readers and independent deletion rights. Track an input total and the distinct sets received, pending, lost and unexplained. Keep duplicates separate. A write to a transport socket cannot establish collector storage.

Exercise one outage at a time, including stopped dashboards, expired peer trust, missing scrape, message loss and notification failure. Use the independent observer to report stale monitoring even when the dashboard is down. Reconcile after restart and restoration. Retain redacted records of permitted and attempted flows, intrusion alerts and actions. Include the Grafana OSS AGPLv3 distribution obligations in the licence review.

### Integration and verification

Use pytest, rsyslog, OpenSSL, curl, Prometheus, Grafana OSS, Playwright Chromium and a controlled notification sink. Exercise both installation profiles with correlated producer records, timestamps, collector receipts and a notification sink. Include a secret canary, clock skew, collector loss, an invalid peer and a missing source. Observe producer, independently administered collector, monitoring status and the separate test recipient. Check recovery and reconcile unique event IDs.

Obtain protected collector receipts, check retention and separation, and verify that the nominated response owner receives a test alert.

Record time, platform, actual revisions and result references against [each case](#doc-specs-004-monitoring-spec-md). Re-run affected checks after every correction. Apply the [shared evidence rules](#doc-specs-acceptance-md) and the [control assignments](../specs/control-matrix.json).

### Constitution review

Keep the customer collector separate from the dashboard and the public request path. Publish a projection for other features without giving those features write access to the evidence. The design is consistent with the supplied project conventions and [feature principles](#doc-specs-004-monitoring-constitution-part-md). Recheck against the checkout before implementation and after integration. A planned test provides no evidence of execution.

### Commissioning inputs

**NEEDS CLARIFICATION** — The site security lead must supply collector identity, trust, destination, queue and retention limits, clock tolerance, permitted fields, expected source cadence, severity thresholds, severity owners and notification targets before acceptance. Missing parameters leave delivery and response unverified.

Use synthetic values in isolated fixtures. Record actual decisions under site custody. Never copy a fixture address or trust relationship into an installation.

---

<a id="doc-specs-004-monitoring-tasks-md"></a>

`specs/004-monitoring/tasks.md`

## 004 · Monitoring and incident response · Implementation tasks

OpenWAF · 21 December 2026 · Security operations engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

Use the [specification](#doc-specs-004-monitoring-spec-md) and [plan](#doc-specs-004-monitoring-plan-md). Paths are proposed targets relative to the repository root. Track tasks by feature and local task number. Only tasks marked `[P]` may proceed together within a phase once their inputs exist. Each story can start against the shared examples. Use real producer output before signing off.

### 1. Interfaces and test data

- [ ] T001 Confirm the Wave 0 contract with the supplying teams. Record versions, assumptions and independently reviewed results in `tests/monitoring/contracts/`. Keep the customer collector separate from the dashboard and the public request path. Publish a projection for other features without giving those features write access to the evidence.
- [ ] T002 [P] Create the positive fixtures in `tests/monitoring/fixtures/valid/` using correlated producer records, timestamps, collector receipts and a notification sink.
- [ ] T003 [P] Create separate negative fixtures in `tests/monitoring/fixtures/invalid/` covering a secret canary, clock skew, collector loss, an invalid peer and a missing source.
- [ ] T004 Connect the fixture suites to the shared local and CI commands. Show that incorrect inputs fail for the expected reason. Observe producer, independently administered collector, monitoring status and the separate test recipient. Check recovery and reconcile unique event IDs.

### 2. Build by story

Phase 3 work can start as soon as its listed dependencies exist. Complete the relevant work orders before closing each story. The story check here covers the functional slice.

#### US1 · Explain a request and protect its record

- [ ] T005 [US1] Write failing assertions under `tests/monitoring/us1/` for `FR-004-01`, `FR-004-02`. Cover `LOG-01`, `MON-01`, `MON-02`. Replay a known set of allow, deny, authentication, process, update and origin events with a synthetic secret in each prohibited field.
- [ ] T006 [US1] `schemas/event.schema.json` — Define source-specific required fields and allow-listed projections. Validate one current and one incompatible fixture per producer.
- [ ] T007 [US1] `deploy/monitoring/rsyslog/` — Collect protected records. Test rejection, redaction and log rotation with synthetic canaries and independently recorded counts.
- [ ] T008 [US1] Check SC-004-01. Search the exported evidence and labels for every canary. Reconcile all expected sources, outcomes, times and IDs. Preserve ambiguity as incomplete evidence. Store the redacted run and failure history under the feature evidence reference.

#### US2 · Keep customer audit delivery accountable

- [ ] T009 [US2] Write failing assertions under `tests/monitoring/us2/` for `FR-004-03`, `FR-004-04`. Cover `LOG-02`, `MON-02`. Use an isolated TLS collector with its own receipt store and a bounded replica queue. Capture allowed destinations.
- [ ] T010 [US2] `deploy/monitoring/rsyslog/` — Pin peer trust and queue bounds. Record delivery progress independently of the dashboard and reject insecure fallback.
- [ ] T011 [US2] `tests/monitoring/delivery/` — Compare emitter and customer ledgers across restart and saturation. Record queue depth, discarded IDs where known and outbound destinations.
- [ ] T012 [US2] Check SC-004-02. Measure maximum queue use, count missing and duplicate receipts and verify the application remains protected. Drain the queue, restore the collector and confirm no unexplained differences. Store the redacted run and failure history under the feature evidence reference.

#### US3 · Detect failures and rehearse response

- [ ] T013 [US3] Write failing assertions under `tests/monitoring/us3/` for `FR-004-05`, `FR-004-06`, `FR-004-07`. Cover `MON-01`, `MON-03`, `LOG-02`, `LOG-01`. Feed synthetic failures to provisioned dashboards and an isolated notification sink. Use real private authorisation in integration.
- [ ] T014 [US3] `deploy/monitoring/prometheus/` — Restrict scraping and queries. Export distinct service, last independent verification, source freshness and queue observations.
- [ ] T015 [US3] `deploy/monitoring/grafana/` — Provision the approved data source, private role mapping, dashboard, alert routing and loss-of-signal rules. Confirm actual recipient receipt.
- [ ] T016 [US3] `docs/monitoring/` — Write an operator incident exercise and redacted diagnostic export procedure. Document the escalation owner and alternate observation path.
- [ ] T017 [US3] Check SC-004-03. Compare alert and acknowledgement times with the agreed site targets. Revoke exercise accounts, restore sources and show alerts clear only after the underlying observation recovers. Store the redacted run and failure history under the feature evidence reference.

### 3. Control implementation and operator verification

Use the order IDs for cross-feature dependencies. Each order binds a product or integration deliverable, customer work and an independently checkable result. For an external control, implement the evidence intake and verify the site outcome separately. A fixture alone cannot satisfy the site obligation. Store evidence under the protected deployment and run prefix. A filename below is the evidence leaf.

#### LOG-12 · Protect and forward events independently of telemetry

FR-004-01 · Platform engineer · Depends on `INV-10`.

**Statement references** — `E8-ML2-MFA-13`, `E8-ML2-MFA-14`, `E8-ML2-ADM-13`, `E8-ML2-ADM-14`, `E8-ML2-ADM-15`, `E8-ML2-EXE-08`, `E8-ML2-EXE-09`, `E8-ML2-USR-15`, `E8-ML2-USR-16`, `E8-ML2-USR-17`

- [ ] T018 [US1] LOG-12 · `deploy/monitoring/rsyslog/`, `tests/monitoring/delivery/` — Provide authenticated encrypted forwarding to the customer collector, using rsyslog with a verified TLS peer and a bounded disk-assisted queue. Set an explicit disk budget from expected rate and outage duration. Emit queue pressure, loss and last-delivery health. Keep community sharing off by default. Start with a synthetic event so the collector can be commissioned before individual sources.
- [ ] T019 [US1] LOG-12 · Customer collector custodian — Use a separate protected collector with restricted read access, separate retention authority and encrypted storage. Prevent appliance operators from changing or erasing received records. Assign independent delivery monitoring.
- [ ] T020 [US1] TEST-LOG-12 · Use rsyslog and isolated TLS collector. With sharing disabled, interrupt the test collector, enqueue labelled events, restore it and reconcile unique IDs. Check refusal of an untrusted peer. A synthetic gateway administrator cannot modify received records. Exercise queue saturation on a replica and require a visible loss alarm. Save `collector-reconciliation.json`. On commissioning, collector changes and recovery. Check delivery continuously.

**Failure response** — Keep local protection active, preserve the event sequence, raise an independent delivery alarm and reconcile received events after service returns.

#### LOG-10 · Emit identity and privilege audit records

FR-004-02 · Application engineer · Depends on `IAM-10`, `LOG-12`.

**Statement references** — `E8-ML2-MFA-13`, `E8-ML2-ADM-13`, `E8-ML2-ADM-14`

- [ ] T021 [US1] LOG-10 · `schemas/event.schema.json`, `tests/monitoring/audit/` — Record event ID, correlation ID, UTC timestamp, asset, actor reference, target, action, outcome, reason and policy version. Emit administrative grant, use, revocation, account and group changes. Connect upstream identity-provider events so denied MFA attempts that never reach the app are included.
- [ ] T022 [US1] LOG-10 · Customer collector custodian — Route identity, directory, jump host, application and support grant events to the operator collector. Keep raw credentials, tokens and cookies out of event fields.
- [ ] T023 [US1] TEST-LOG-10 · Use Test IdP, API client and collector reader. Perform one successful and one rejected fixture sign-in and a privilege change. Match each source event to the correct off-host record. Include failure at the IdP before redirect. No test secret may occur. Save `identity-event-receipts.json`. On integration, at commissioning and after identity changes.

**Failure response** — Keep local protection active, preserve the event sequence, raise an independent delivery alarm and reconcile received events after service returns.

#### LOG-11 · Capture process and execution decisions

FR-004-02 · Platform engineer · Depends on `INV-10`, `LOG-12`.

**Statement references** — `E8-ML2-EXE-08`, `E8-ML2-USR-15`, `E8-ML2-USR-16`

- [ ] T024 [US1] LOG-11 · `deploy/audit/`, `commissioning/process-logs.yaml` — On Debian configure the auditd or equivalent supported audit mechanism for process execution and command-line context. Route approved and denied execution-policy decisions to a restricted log stream. Separate sensitive process evidence from public reports. Prevent applications passing secrets on command lines.
- [ ] T025 [US1] LOG-11 · Customer collector custodian — For Windows configure process creation auditing with command lines, PowerShell module and script-block logging and protected transcription collection. Route event channels and transcript files through appropriate separate inputs. Limit access to sensitive records.
- [ ] T026 [US1] TEST-LOG-11 · Use auditd, endpoint event forwarding and collector reader. Run a harmless labelled process and a benign PowerShell fixture where applicable. Match the command, actor and timestamp centrally, link transcript and event references, and verify one allowed and denied application-control record. A missing channel leaves that asset incomplete. Save `process-event-receipts.json`. At enrolment, on policy change and daily health check.

**Failure response** — Keep local protection active, preserve the event sequence, raise an independent delivery alarm and reconcile received events after service returns.

#### IR-10 · Route and triage security events

FR-004-06 · Security operations lead · Depends on `LOG-12`, `LOG-10`, `LOG-11`.

**Statement references** — `E8-ML2-MFA-15`, `E8-ML2-MFA-16`, `E8-ML2-ADM-16`, `E8-ML2-ADM-17`, `E8-ML2-EXE-10`, `E8-ML2-EXE-11`, `E8-ML2-USR-18`, `E8-ML2-USR-19`

- [ ] T027 [US3] IR-10 · `deploy/monitoring/grafana/`, `docs/monitoring/triage.md` — Create rules for absent log sources, unexpected privilege changes, repeated failed authentication and unexpected software decisions. Route a case with asset, evidence IDs, first-seen time, owner and severity. Start response timers from event receipt. Escalate if a severity target expires.
- [ ] T028 [US3] IR-10 · Incident coordinator — Assign primary and alternate duty roles. Define severity-specific review and escalation times before commissioning. Review gateway and other exposed server coverage and record the incident decision for each exercised event family.
- [ ] T029 [US3] TEST-IR-10 · Use Replay fixtures and simulated ticket destination. Replay a labelled fixture per family at the test collector. Verify timely case creation, delivery, triage and incident decision. Withhold acknowledgement to demonstrate alternate routing. Missing targets block site acceptance. Save `triage-timeline.json`. Continuously for alerts and following changes to log routing or rules.

**Failure response** — Keep local protection active, preserve the event sequence, raise an independent delivery alarm and reconcile received events after service returns.

#### IR-11 · Exercise escalation and the incident plan

FR-004-07 · Incident coordinator · Depends on `IR-10`.

**Statement references** — `E8-ML2-MFA-17`, `E8-ML2-MFA-18`, `E8-ML2-MFA-19`, `E8-ML2-ADM-18`, `E8-ML2-ADM-19`, `E8-ML2-ADM-20`, `E8-ML2-EXE-12`, `E8-ML2-EXE-13`, `E8-ML2-EXE-14`, `E8-ML2-USR-20`, `E8-ML2-USR-21`, `E8-ML2-USR-22`

- [ ] T030 [US3] IR-11 · `runbooks/incident-response.md`, `tests/incident-tabletop` — Ship a tabletop template with separate decisions for evidence preservation, containment, CISO or delegate escalation, ASD notification and recovery. Include a simulation-only outbound destination and internal record of the timeline. Never use real notification endpoints in tests.
- [ ] T031 [US3] IR-11 · Incident coordinator — Confirm the actual plan, responsible contacts and reporting procedure. On incident identification activate the plan and arrange prompt internal and ASD reporting. Retain private evidence and designate a follow-up owner.
- [ ] T032 [US3] TEST-IR-11 · Use Tabletop exercise and isolated test inbox. Exercise each event family through a simulated incident decision. Check plan activation, both notification records, fallback contact, acknowledgement and re-test date. An absent notification record remains a gap. Save `incident-exercise.json`. At commissioning, after plan changes and at the operator’s exercise interval.

**Failure response** — Keep local protection active, preserve the event sequence, raise an independent delivery alarm and reconcile received events after service returns.

### 4. Integration, portal and operations

003 coordinates the following work. Supply the records for 004 to the same build. The portal cases are defined in [003](#doc-specs-003-administration-spec-md).

| Order | 003 responsibility | Acceptance |
| --- | --- | --- |
| TASK-PORT-01 | Validate the installation inventory and create one sanitised entry per managed component. Reject duplicate IDs, missing versions, unsafe links and secret-bearing input. | PORT-01, PORT-06 |
| TASK-PORT-02 | Build the responsive MudBlazor menu and Hugo guides. Bundle local assets and apply the same approved colours. | PORT-02, PORT-07 |
| TASK-PORT-03 | Package the unprivileged management NGINX service, private routes and Compose fragment. | PORT-03, PORT-04, PORT-05 |
| TASK-PORT-04 | Regenerate on installation, upgrade, removal, reconfiguration, documentation change and rollback. Check local links, destinations and revisions before switching the portal and routes together. | PORT-01, PORT-06 |
| TASK-PORT-05 | Ship pre-installation instructions and a separate recovery bundle covering portal, certificate, identity and configuration failures. | PORT-02, PORT-05, PORT-07 |
| TASK-PORT-06 | Automate browser, protocol, isolation and release checks. Include generated content, dependencies, routes and the final image in security verification. | PORT-01 through PORT-07 |


- [ ] T033 Complete the 004 contribution to TASK-PORT-01 through TASK-PORT-06. Supply version, purpose, dependencies, native or headless administration, local developer, operations and how-to guides plus the upstream destination in `docs/monitoring/`. Check PORT-01 through PORT-07 with 003.
- [ ] T034 Replace stand-ins with versioned producer output. Obtain protected collector receipts, check retention and separation, and verify that the nominated response owner receives a test alert. Capture effective settings and expiry separately for managed and customer-hosted deployments.
- [ ] T035 Review all applicable [matrix rows](../specs/control-matrix.json) with the designated owners. Implement and verify the product duties. Register operator evidence, unsupported paths, treatment, recheck and any time-limited exceptions separately.

### 5. Final candidate and handoff

005 coordinates one decision for the candidate. Each implementing agent must complete the following work on its contribution after the final change, repair findings and provide evidence to 005.

- [ ] T036 SEC-01 · Freeze the candidate from a clean build. Produce `release-manifest.json` and a per-platform SBOM covering images, rules, extensions, portal, generated guides, installer, updater and recovery assets.
- [ ] T037 SEC-02 · Check source, configuration generation, secrets and direct and transitive dependencies. Include packaged browser code and the authorisation, error and redaction paths.
- [ ] T038 SEC-03 · Scan the exact shipped images and rendered deployment. Check host coverage, actual privileges, mounts, listeners, origin restrictions, logging and enforcement on an isolated installation.
- [ ] T039 SEC-04 · Track every confirmed finding to the affected component and owner. Repair the source, dependency, image, rule or configuration. Remove or replace affected functionality where appropriate. Preserve evidence of the original problem.
- [ ] T040 SEC-05 · Add a regression assertion, rebuild from versioned inputs, regenerate the inventory and rescan. Repeat functional, security, update, isolation and recovery checks. Match each correction to evidence on the new candidate.
- [ ] T041 SEC-06 · Require matching local and CI decisions. Prove that stale data, failed or missing checks, changed digests and unresolved findings stop automatic promotion. Promote only the verified candidate and compare deployed digests with approved ones.
- [ ] T042 Complete [the review](#doc-specs-004-monitoring-checklist-md). After implementation write `specs/004-monitoring/handoff.md` with actual revisions, commands, observations, residual gaps, site actions and rollback steps. Leave unexecuted checks open.

---

<a id="doc-specs-004-monitoring-checklist-md"></a>

`specs/004-monitoring/checklist.md`

## 004 · Monitoring and incident response · Review checklist

OpenWAF · 21 December 2026 · Security operations engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

Review [requirements](#doc-specs-004-monitoring-spec-md), [implementation plan](#doc-specs-004-monitoring-plan-md) and [tasks](#doc-specs-004-monitoring-tasks-md) against the actual candidate. Record the reviewer, revision, result and evidence reference for each item. An unchecked item is pending.


### Design and contracts

- [ ] CHK001 The scope matches design feature 004 and its implementation wave. Every in-scope behaviour is stated and deferred extensions remain outside this release.
- [ ] CHK002 The [local principles](#doc-specs-004-monitoring-constitution-part-md) and repository rules hold. Keep the customer collector separate from the dashboard and the public request path. Publish a projection for other features without giving those features write access to the evidence.
- [ ] CHK003 Proposed paths have been checked against the actual checkout, ownership and build. No unresolved template content or conflicting defaults remain.
- [ ] CHK004 Naming uses domain nouns and verb phrases. Where .NET is used, the namespace, assembly names, reference direction, serialisation and actual server access checks agree.
- [ ] CHK005 Profile duties are separate. All commissioning values have an owner, verification step and consequence if absent.
- [ ] CHK006 Changes cover configuration validation, observed activation, interruption, expiry, reversal and invalid input where applicable.

### Stories and operational evidence

- [ ] CHK007 US1 · Explain a request and protect its record has working evidence for SC-004-01, FR-004-01 through FR-004-02 and `LOG-01`, `MON-01`, `MON-02`.
- [ ] CHK008 US2 · Keep customer audit delivery accountable has working evidence for SC-004-02, FR-004-03 through FR-004-04 and `LOG-02`, `MON-02`.
- [ ] CHK009 US3 · Detect failures and rehearse response has working evidence for SC-004-03, FR-004-05 through FR-004-07 and `MON-01`, `MON-03`, `LOG-02`, `LOG-01`.
- [ ] CHK010 A single trace explains a denial, an upstream error and missing observations without exposing customer data.
- [ ] CHK011 Queue saturation and recovery have measured limits, explicit gaps and receipt reconciliation.
- [ ] CHK012 On-call staff receive a test alert and rehearse escalation without transmitting a real report.

### Coverage and handoff

- [ ] CHK013 Each work order has completed dependencies, engineering evidence, site responsibility and a verified or explicitly outstanding operator result. Check `LOG-12`, `LOG-10`, `LOG-11`, `IR-10`, `IR-11`.
- [ ] CHK014 Every applicable control, asset, variant and domain maps to a requirement, current test, evidence, reviewer and next review. No missing evidence has been interpreted as an exclusion.
- [ ] CHK015 All six portal orders are traceable. PORT-01 through PORT-07 have the required observations for this milestone. The shipped local and recovery instructions match the running revision.
- [ ] CHK016 SEC-01 through SEC-06 were run on the final candidate. Each correction has an original record, regression, rebuilt identity and rescan. No automatic approval relies on a waiver.
- [ ] CHK017 Release, commissioning and assessment decisions are recorded independently. The implementation handoff includes reproducible checks, outstanding operator work, measured outcomes and rollback.

---

<a id="doc-specs-005-maintenance-constitution-part-md"></a>

`specs/005-maintenance/constitution-part.md`

## 005 · Updates, backup and recovery · Constitution addendum

OpenWAF · 21 December 2026 · Release engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

These principles apply within `specs/005-maintenance/` and its implementation. Apply them together with the repository rules. Record a conflict before changing a boundary.

### 005.1 · Release integrity

Identify the entire release by immutable inputs. Revalidate eligibility and active revision before activation and rollback.

### 005.2 · Effective state

Measure effectiveness from running components, kernel and site behaviour. A completed job cannot close a finding by itself.

### 005.3 · Recovery first

Prove recovery and access revocation before enabling unattended mutation. Isolate routes if no verified combination remains.

### 005.4 · Independent approval

Only a clean, tested candidate can be promoted. Preserve original failures and link corrections to a rebuilt candidate.

### Ownership

Use the 001 installation operation, 002 validator, 003 identity and content state and 004 audit format. The recovery custodian and approval reviewer operate independently.

Changes to any of these principles require a recorded design decision, corresponding requirement and negative test, and review by the affected interface owner. Recheck the [plan](#doc-specs-005-maintenance-plan-md) and [acceptance criteria](#doc-specs-005-maintenance-spec-md) before integration.

---

<a id="doc-specs-005-maintenance-spec-md"></a>

`specs/005-maintenance/spec.md`

## 005 · Updates, backup and recovery · Specification

OpenWAF · 21 December 2026 · Release engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

### Outcome and scope

Let an operator move to a verified release, prove the installed state and recover a working, authorised appliance.

Own maintenance schedules, candidate selection, security verification, backup and recovery. Invoke 001 host operations and 002 validation. Customer host changes and backup custody remain with the site.

The source is the 21 December 2026 OpenWAF design, sections “Feature Decomposition”, “Functional requirements” (005), “Runtime requirements” and “Test requirements”. [Local principles](#doc-specs-005-maintenance-constitution-part-md) apply. Story priorities order development within this feature. They do not waive any release gate.

### User stories

#### US1 · Find exposed components and assign deadlines · P1

An operator needs to know which deployed assets require action and when.

**Independent test** — Use controlled-clock inventories for both profiles, one outdated running kernel, an offline feed and overlapping asset classifications.


| Given | When | Then |
| --- | --- | --- |
| An online service has a critical vendor fix | the advisory is imported late | the deadline is calculated from vendor release and escalated if already missed |
| The last successful scan predates a material change | the status is read | coverage remains incomplete until a fresh assessment covers the changed assets |


**SC-005-01** — Match every expected UTC deadline and report all stale or missing coverage. The result requires every applicable expected observation for `MAINT-01`, `SEC-03`, `MAINT-04`.

#### US2 · Restore before automating changes · P2

The recovery custodian must be able to rebuild without relying on the damaged gateway.

**Independent test** — Use an independent restic worker, protected recovery material and a clean isolated deployment.


| Given | When | Then |
| --- | --- | --- |
| A complete export exists | an independent operator restores to a clean host | state, permissions and eligible versions match and elapsed recovery and data age meet the agreed limits |
| A credential or approval was revoked after backup | the recovered site is checked | current revocations take effect before access or protected traffic resumes |


**SC-005-02** — Meet both recovery objectives and restore zero revoked privileges. The result requires every applicable expected observation for `OPS-01`, `MAINT-03`.

#### US3 · Activate an eligible update and recover interruptions · P3

The site needs approved changes without losing local edits, reviving prohibited releases or serving an uninspected route.

**Independent test** — Exercise staged candidates on a disposable site with controllable process termination and independently observed traffic.


| Given | When | Then |
| --- | --- | --- |
| An approved candidate was validated against revision a | the operator commits B before activation | activation stops, preserves B and requires fresh validation |
| Activation is interrupted or a signed candidate regresses | the operation resumes | the site serves one verified combination or remains isolated with an actionable record |


**SC-005-03** — Recover one eligible combination or maintain isolation after every interruption. Preserve all newer operator revisions. The result requires every applicable expected observation for `UPD-01`, `MAINT-02`, `MAINT-01`, `MAINT-04`, `UPD-02`.

#### US4 · Release the exact candidate that passed · P4

The maintainer must show a corrected build is the one approved and installed.

**Independent test** — Use a controlled candidate with seeded faulty reports. Run identical local and CI decision logic, repair fixtures and compare the final installation.


| Given | When | Then |
| --- | --- | --- |
| Coverage is missing or stale, a finding remains open or an image digest changes | promotion is evaluated | automatic promotion is refused with specific reasons |
| A correction changes an input | the candidate is rebuilt | a new manifest, SBOM, regression result and retest replace eligibility for the old candidate while retaining its history |


**SC-005-04** — Block every defective release fixture and obtain identical local and CI decisions for the complete corrected candidate. The result requires every applicable expected observation for `SEC-01`, `SEC-02`, `SEC-03`, `SEC-04`, `SEC-05`, `SEC-06`, `OPS-01`.

### Functional requirements

Each row is mandatory in its applicable profile. The work items have independent operator and verification tasks in [the backlog](#doc-specs-005-maintenance-tasks-md).

| Requirement | Story | Required behaviour | Cases | Control work |
| --- | --- | --- | --- | --- |
| FR-005-01 | US1 | Reconcile actual inventory and expected coverage. Refresh feeds and assess on schedule, change and remediation. Expose failed, expired, unprocessed or missing data. | MAINT-01, SEC-03 | VUL-10, VUL-11 |
| FR-005-02 | US1 | Compute and preserve the earliest applicable deadline per asset from vendor release. Escalate unknown severity, exposure, exploit status, release time, missing fix or infeasible scheduling to the named owner. | MAINT-01, MAINT-04 | VUL-12 |
| FR-005-03 | US2 | Export aligned configuration, policy, identity file and consistent SQLite state, application state, permissions, release and document references. Recover key material under separate control. Back up on schedule and before migration or major upgrade. | OPS-01, MAINT-03 | BAK-10 |
| FR-005-04 | US2 | Separate worker, repository, deletion, pruning and recovery authority from production. Check integrity, retention and unauthorised modification. | MAINT-03, OPS-01 | BAK-11 |
| FR-005-05 | US2 | Prove a clean restore at commissioning, after recovery-format changes and on schedule. Verify revocations, fresh sign-in, isolation, actual versions, portal, logs and both request outcomes. Block unattended mutation until the measured objectives pass. | OPS-01, MAINT-03 | BAK-12 |
| FR-005-06 | US3 | Check policy availability every 15 minutes. Verify manifest signature, trust, expiry, revocation, platform, compatibility and digests. Validate the complete staged site using 002. Check the expected active revision again under exclusive activation control. | UPD-01, MAINT-02 | APP-10 |
| FR-005-07 | US3 | Use the managed Debian window and urgent path for approved packages. Coordinate APT locks and authorised reboots. In the container profile request host action and evidence from the operator. | MAINT-01, MAINT-04, UPD-02 | OS-10 |
| FR-005-08 | US3 | Persist activation progress. After restart or failure revalidate eligibility before rollback. Reconcile running images, services, kernel, policy and guides. Retest allowed and denied traffic. Reopen findings if a fix is ineffective. | UPD-01, UPD-02, MAINT-02, MAINT-04 | VUL-13 |
| FR-005-09 | US4 | Freeze and inventory the complete build, validate source and dependencies and scan the exact packaged and running deployment on each supported platform. | SEC-01, SEC-02, SEC-03 | — |
| FR-005-10 | US4 | Assign and repair findings at source. Retain the failing record, add a regression and rebuild, rescan and retest the changed candidate. | SEC-04, SEC-05 | — |
| FR-005-11 | US4 | Require matching local and CI decisions and current complete evidence. Approve immutable identities only. Check actual installation and distinguish product, site and assessment outcomes. | SEC-06, OPS-01 | — |


### Information exchanged

| Concept | Required fields | Responsibility |
| --- | --- | --- |
| Inventory and installed component | Observation time, component ID, name, purpose, version, digest where applicable, source, support status and management metadata | 001 reconciles actual components with the release. 003 projects managed entries into the portal. |
| Release manifest | Commit, dependency locks, platform, software and image identities, configuration, policy and portal revisions | 005 identifies the candidate. 001 reports what is running. Verification compares the two. |
| Recovery set | Backup manifest, aligned application state, configuration, rules, release references and protected recovery material | 005 restores an eligible combination and verifies current authorisations before reopening the site. |
| Finding | Affected component and version, advisory or rule, exposure, severity, owner, fix and disposition | The owning feature corrects the source. 005 links the original finding to the rebuilt release and retest. |
| Verification result | Run, case and request IDs, observer, expected and actual decisions, receipts, state revisions, completeness, verdict and evidence references | The independent verifier joins observations for the same request and preserves contradictory or missing evidence. |


### Edge cases and acceptance

Include a stale feed, a wrong platform, a prohibited rollback, a concurrent edit and an incomplete recovery set. Verify a positive control before interpreting a negative response. Compare the approved release with host and container observations, a separately controlled repository, clean restore and fresh external probes. Independently reproduce local and CI outcomes. Follow the [test contract](#doc-specs-acceptance-md) for timing, evidence, cleanup and failure classification. Feature checks supplement the original P0 and P1 families. Record them against the associated requirement.

| Case | Gate | Exercise | Required result | Requirements |
| --- | --- | --- | --- | --- |
| UPD-01 | P0 | Replace a policy with a signed candidate that blocks a required harmless workflow. | Functional regression stops promotion or restores an approved combination. Recheck both allow and deny after recovery. | FR-005-06, FR-005-08 |
| UPD-02 | P1 | Interrupt an image or policy update. Exercise an incompatible release and a prohibited rollback candidate. | One coherent approved version survives or protected routes remain isolated. Events show actual active versions. | FR-005-07, FR-005-08 |
| OPS-01 | P1 | Have an independent operator install from the published instructions and restore on a clean instance. | No private build inputs required. Recovered policy, site bindings and access restrictions pass the same checks. | FR-005-03, FR-005-04, FR-005-05, FR-005-11 |
| SEC-01 | P0 | Compare shipped management NGINX, generated site, proxy, WAF engine, rules, plugins, management app, updater and recovery components to the manifest. | Every shipped variant has a matching digest and inventory. Goat and Trex stay separate unless distributed. | FR-005-09 |
| SEC-02 | P0 | Check application source, configuration generator, update logic, dependencies and packaged browser code. | All required checks completed and findings reconciled. | FR-005-09 |
| SEC-03 | P0 | Scan release images and rendered deployment. Inspect actual service privileges, origin restrictions and management isolation on a disposable install. | Independent coverage record matches the release and no mandatory check is missing. | FR-005-01, FR-005-09 |
| SEC-04 | P0 | Trace each confirmed finding through its source correction, including base images and third-party components. | Each correction persists through a clean build. Any remaining exposure blocks automatic release. | FR-005-10 |
| SEC-05 | P0 | Rescan and repeat the Goat allow/deny pair, false-positive corpus, origin isolation, startup and recovery tests. | All corrected findings have closure evidence. No mandatory regression or new unresolved issue remains. | FR-005-10 |
| SEC-06 | P0 | Exercise the negative gate fixtures and promote only the verified candidate. | Every defective fixture stops promotion. The passing deployment matches the approved image, configuration and rules. | FR-005-11 |
| MAINT-01 | Feature check | Advance controlled UTC time across feed expiry, failed refresh, new unprocessed information, month end, urgent patch and an interrupted timer. | Apply the earliest original deadline. Report incomplete coverage immediately when required. A retry never resets the clock. | FR-005-01, FR-005-02, FR-005-07 |
| MAINT-02 | Feature check | Try an altered digest, expired or revoked signer, incompatible schema, wrong platform and concurrent administrator change. Then activate a valid release. | Reject each invalid input without losing the operator change. Only the eligible candidate becomes active, with matching running identities. | FR-005-06, FR-005-08 |
| MAINT-03 | Feature check | Restore an aligned backup containing a subsequently revoked grant. Repeat with missing key material, incompatible state and a failed integrity check. | Reapply current revocations and verify service before reopening. Each deficient restore stays isolated. Record actual recovery time and data age. | FR-005-03, FR-005-04, FR-005-05 |
| MAINT-04 | Feature check | Compare managed and customer-operated hosts after remediation. Supply an installed package with an old running service or kernel. | Reopen the finding and retain its original deadline. Require customer evidence for the external host and never install into that host from an application container. | FR-005-02, FR-005-07, FR-005-08 |


### Control acceptance links

Use the work-order test as well as each functional case. For external obligations, the product contribution is the site evidence check. The assessor verifies the actual site result.

| Requirement | Work order | Acceptance case | Evidence |
| --- | --- | --- | --- |
| FR-005-01 | VUL-10 | TEST-VUL-10 | feed-health.json |
| FR-005-03 | BAK-10 | TEST-BAK-10 | backup-manifest.json |
| FR-005-01 | VUL-11 | TEST-VUL-11 | scan-coverage.json |
| FR-005-04 | BAK-11 | TEST-BAK-11 | backup-access-matrix.json |
| FR-005-02 | VUL-12 | TEST-VUL-12 | patch-deadlines.json |
| FR-005-05 | BAK-12 | TEST-BAK-12 | disaster-recovery-report.json |
| FR-005-07 | OS-10 | TEST-OS-10 | apt-transactions.json |
| FR-005-06 | APP-10 | TEST-APP-10 | release-transition.json |
| FR-005-08 | VUL-13 | TEST-VUL-13 | activation-report.json |


### Assumptions and dependencies

Consume 001 inventory and host operations, 002 site validator and proof, 003 identity state, guide and portal hashes, 004 source and restore observations. Use site trust roots and a separately administered recovery worker.

The release owner must verify signing authorities, expiry and revocation sources, exact supported builds and platforms before promotion. The customer approves maintenance and reboot windows, backup schedule, custody, retention, recovery time and data-age objectives before any unattended changes.

The first independent result is a controlled development milestone. Product and site acceptance require the integrated observations in the [plan](#doc-specs-005-maintenance-plan-md), [backlog](#doc-specs-005-maintenance-tasks-md) and [review checklist](#doc-specs-005-maintenance-checklist-md).

---

<a id="doc-specs-005-maintenance-plan-md"></a>

`specs/005-maintenance/plan.md`

## 005 · Updates, backup and recovery · Implementation plan

OpenWAF · 21 December 2026 · Release engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

### First result

Reject a signed release that breaks a normal transaction. Interrupt activation, recover a coherent eligible release and restore a saved site on a clean replica.

### Design and interfaces

Start with two disposable manifests. Exercise the same selector, validator and recoverable activation sequence as deployment. Coordinate Debian timers with 001. Take consistent exports for the independent restic worker and prove clean-host recovery before scheduling unattended installs.

**Proposed repository targets** — `schemas/release-manifest.schema.json`, `tools/maintenance/`, `deploy/maintenance/`, `tools/recovery/`, `tests/maintenance/`, `tests/release/` and `docs/maintenance/`.

**Inputs** — Consume 001 inventory and host operations, 002 site validator and proof, 003 identity state, guide and portal hashes, 004 source and restore observations. Use site trust roots and a separately administered recovery worker.

**Outputs** — Return candidate identity, replacement or refusal, running-state reconciliation, scan and remediation records, restore measurements and separate release and installation decisions.

**State and migration** — Keep signed release manifests, dependency locks, advisory observations, last approved revision, activation progress and findings in protected durable storage. Persist due times across retries and restart. Migrate from a verified export, retain the prior compatible schema and isolate if current authorisation or version eligibility cannot be restored.

### Selected components

| Component | Settings and responsibility |
| --- | --- |
| restic | Back up consistent exports from a separately administered worker. Keep repository credentials, pruning authority and recovery secrets off the production gateway. Verify repository integrity and restore to a clean host. |


### Configuration lifecycle

Use the versioned declaration and approved manifest as inputs. Keep site secrets behind protected references. Validate types, ranges, relationships and schema versions before staging. Reject conflicting or unsupported settings. Store observed state separately. A site change must preserve mandatory controls and pass the same validation as installation.

| Group | Input, default and restriction | Activation, migration and recovery |
| --- | --- | --- |
| Trust and activation | Require approved release channels, signer identities, platform, expiry, revocations and digest. Automation starts disabled. | Revalidate eligibility under the activation lock. Interrupted or incompatible migration requires recovery before admission. |
| Timers and deadlines | Use the maintenance schedule below. Site windows cannot extend an applicable deadline. | Coordinate persistent host timers with 001. Do not schedule an unapproved reboot. Reconcile missed work after restart. |
| Recovery | Explicit backup and restore schedules, independent custodians and approved recovery objectives required. | Check exports before migration. Retest after recovery-format changes and restore only a coherent eligible set. |


### Implementation sequence

| Story | Requirement range | Build in this order | Verification |
| --- | --- | --- | --- |
| US1 | FR-005-01 to FR-005-02 | Implement advisory ingestion, coverage reconciliation, deadline calculation and owner escalation with a controlled clock. Coordinate refresh and assessment jobs with 001 host timers. Record skipped runs, locks, retry limits and last success. | SC-005-01 |
| US2 | FR-005-03 to FR-005-05 | Produce a versioned export manifest and consistent state set. Validate integrity and eligibility before importing to an isolated host. Document the independent restic worker, custody, restore order, revocation reconciliation, elapsed time and recovered data-age measurement. | SC-005-02 |
| US3 | FR-005-06 to FR-005-08 | Validate signed manifests, platform and immutable identities. Reuse site validation and reject an outdated base revision. Persist and resume each phase, coordinate 001 operations, compare actual state and preserve current revocations. Gate unattended operation on completed restore proof. Interrupt before and after each durable change. Include rollback across schema changes, a prohibited downgrade and a failed functional check. | SC-005-03 |
| US4 | FR-005-09 to FR-005-11 | Bind commit, dependency locks, supported platforms, component identities, configuration, rules, portal, recovery assets, licence review and evidence digests. Implement the shared decision function and mutation fixtures. Verify scan coverage, correction lineage, installed identities and independence of exception approval. | SC-005-04 |


### Maintenance schedule

The following schedules are project settings. Site operators supply maintenance windows, recovery objectives, retention and queue budgets.

| Activity | Timing and decision |
| --- | --- |
| Inventory | Reconcile on installation or change and daily. Track missing or unsupported assets separately. |
| Advisory feeds and assessments | Refresh feeds every six hours. Report failures immediately. Mark coverage incomplete after 24 hours without a successful refresh or earlier if the feed expires or newer information is unprocessed. Assess every 12 hours, on change and after remediation. |
| Debian packages | Refresh APT indexes every six hours. Schedule approved security installs daily within the maintenance window, with an expedited path for urgent deadlines. Coordinate timers and reboots. Verify the running kernel and services. |
| Patch deadlines | Count from vendor release. For online services and internet-facing server or device operating systems, use 48 hours for critical issues or those with a working exploit and 14 days for other confirmed cases. Apply the earliest relevant deadline across classifications. |
| Application and policy releases | Check for policy updates every 15 minutes. Verify provenance, signatures and immutable identities. Stage and exercise the candidate before activation. Record policy, image and configuration revisions separately. |
| Backup and recovery | Use the approved schedule and back up before migration or major upgrade. Exercise a clean restore at commissioning, after recovery format changes and on the agreed schedule. |

For managed Debian, the appliance maintains the supplied host. For container-only deployment, the customer administrator changes the host OS, firmware and network policy. Supply checks and a record of outstanding site obligations. A container assessment covers only the components it can observe.

#### Patch timing


| Class | Minimum assessment | Maximum from vendor release |
| --- | --- | --- |
| Online service or exposed server or network-device OS | Daily | 48 hours for vendor-critical or working exploit. 14 days for confirmed non-critical with no working exploit. |
| Browser, extension, office suite, mail client, PDF or security product | Weekly | 14 days |
| Other applications | Fortnightly | One calendar month |
| Workstation, internal server or internal network-device OS | Fortnightly | One calendar month |


Run OpenWAF assessments every 12 hours and after relevant changes or remediation. Keep the earliest applicable deadline. Add a calendar month in UTC, clamping to the destination month’s last day. Verify before, at and after the deadline. Record vendor release, discovery, installation, restart, effective and verified times separately. Recalculate from original release if the classification changes. Escalate uncertainty and infeasible windows immediately, keep overdue items visible and retain a patch ticket after any mitigation. Require applicable vendor evidence before crediting a mitigation.

#### Activation and recovery order

1. Validate trust, key rotation, expiry, revocation, platform, schema and immutable inputs. Acquire the expected revision and stage without affecting service.
2. Confirm the required recovery proof and export. Exercise 002 validation, legitimate transactions, denial and service readiness on the disposable candidate. Keep the first installation isolated for these checks.
3. Under one change lock, confirm the expected revision still matches and the release remains eligible. Persist progress before each irreversible transition. Use 001 host operations. Distinguish container replacement, a service restart and a host reboot.
4. Compare active policy, image, configuration, grants, guides, effective kernel, audit and independent observations. Recover an eligible set after failure or remain isolated. Test an interruption at each transition and resumes after a second interruption.
5. Reassess, record the selected release and verify the observed installation. Require fresh evidence after correction. Never enable unattended activation from a scheduler success alone.

### Candidate security and remediation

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

### Integration and verification

Use pytest, systemctl, journalctl, Goss, APT, restic, Syft, Trivy and NuGet audit where .NET is shipped. Exercise both installation profiles with two release manifests, advisory snapshots, a restore set and current revocations. Include a stale feed, a wrong platform, a prohibited rollback, a concurrent edit and an incomplete recovery set. Compare the approved release with host and container observations, a separately controlled repository, clean restore and fresh external probes. Independently reproduce local and CI outcomes.

Reconcile installed identities and prove an independent clean restore against the approved recovery targets before enabling automation.

Record time, platform, actual revisions and result references against [each case](#doc-specs-005-maintenance-spec-md). Re-run affected checks after every correction. Apply the [shared evidence rules](#doc-specs-acceptance-md) and the [control assignments](../specs/control-matrix.json).

### Constitution review

Use the 001 installation operation, 002 validator, 003 identity and content state and 004 audit format. The recovery custodian and approval reviewer operate independently. The design is consistent with the supplied project conventions and [feature principles](#doc-specs-005-maintenance-constitution-part-md). Recheck against the checkout before implementation and after integration. A planned test provides no evidence of execution.

### Commissioning inputs

**NEEDS CLARIFICATION** — The release owner must verify signing authorities, expiry and revocation sources, exact supported builds and platforms before promotion. The customer approves maintenance and reboot windows, backup schedule, custody, retention, recovery time and data-age objectives before any unattended changes.

Use synthetic values in isolated fixtures. Record actual decisions under site custody. Never copy a fixture address or trust relationship into an installation.

---

<a id="doc-specs-005-maintenance-tasks-md"></a>

`specs/005-maintenance/tasks.md`

## 005 · Updates, backup and recovery · Implementation tasks

OpenWAF · 21 December 2026 · Release engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

Use the [specification](#doc-specs-005-maintenance-spec-md) and [plan](#doc-specs-005-maintenance-plan-md). Paths are proposed targets relative to the repository root. Track tasks by feature and local task number. Only tasks marked `[P]` may proceed together within a phase once their inputs exist. Each story can start against the shared examples. Use real producer output before signing off.

### 1. Interfaces and test data

- [ ] T001 Confirm the Wave 0 contract with the supplying teams. Record versions, assumptions and independently reviewed results in `tests/maintenance/contracts/`. Use the 001 installation operation, 002 validator, 003 identity and content state and 004 audit format. The recovery custodian and approval reviewer operate independently.
- [ ] T002 [P] Create the positive fixtures in `tests/maintenance/fixtures/valid/` using two release manifests, advisory snapshots, a restore set and current revocations.
- [ ] T003 [P] Create separate negative fixtures in `tests/maintenance/fixtures/invalid/` covering a stale feed, a wrong platform, a prohibited rollback, a concurrent edit and an incomplete recovery set.
- [ ] T004 Connect the fixture suites to the shared local and CI commands. Show that incorrect inputs fail for the expected reason. Compare the approved release with host and container observations, a separately controlled repository, clean restore and fresh external probes. Independently reproduce local and CI outcomes.

### 2. Build by story

Phase 3 work can start as soon as its listed dependencies exist. Complete the relevant work orders before closing each story. The story check here covers the functional slice.

#### US1 · Find exposed components and assign deadlines

- [ ] T005 [US1] Write failing assertions under `tests/maintenance/us1/` for `FR-005-01`, `FR-005-02`. Cover `MAINT-01`, `SEC-03`, `MAINT-04`. Use controlled-clock inventories for both profiles, one outdated running kernel, an offline feed and overlapping asset classifications.
- [ ] T006 [US1] `tools/maintenance/assessment/` — Implement advisory ingestion, coverage reconciliation, deadline calculation and owner escalation with a controlled clock.
- [ ] T007 [US1] `deploy/maintenance/` — Coordinate refresh and assessment jobs with 001 host timers. Record skipped runs, locks, retry limits and last success.
- [ ] T008 [US1] Check SC-005-01. Assert exact UTC deadlines for overlapping classes, leap years, overdue and unknown inputs. Report every missing asset or source. Clear stale status only after successful reassessment. Store the redacted run and failure history under the feature evidence reference.

#### US2 · Restore before automating changes

- [ ] T009 [US2] Write failing assertions under `tests/maintenance/us2/` for `FR-005-03`, `FR-005-04`, `FR-005-05`. Cover `OPS-01`, `MAINT-03`. Use an independent restic worker, protected recovery material and a clean isolated deployment.
- [ ] T010 [US2] `tools/recovery/` — Produce a versioned export manifest and consistent state set. Validate integrity and eligibility before importing to an isolated host.
- [ ] T011 [US2] `docs/maintenance/recovery/` — Document the independent restic worker, custody, restore order, revocation reconciliation, elapsed time and recovered data-age measurement.
- [ ] T012 [US2] Check SC-005-02. Time the restore from declared incident start to verified service. Measure the age of the latest consistent recovered data at the incident point. Compare both with approved targets and preserve negative restore evidence. Store the redacted run and failure history under the feature evidence reference.

#### US3 · Activate an eligible update and recover interruptions

- [ ] T013 [US3] Write failing assertions under `tests/maintenance/us3/` for `FR-005-06`, `FR-005-07`, `FR-005-08`. Cover `UPD-01`, `MAINT-02`, `MAINT-01`, `MAINT-04`, `UPD-02`. Exercise staged candidates on a disposable site with controllable process termination and independently observed traffic.
- [ ] T014 [US3] `tools/maintenance/selection/` — Validate signed manifests, platform and immutable identities. Reuse site validation and reject an outdated base revision.
- [ ] T015 [US3] `tools/maintenance/activation/` — Persist and resume each phase, coordinate 001 operations, compare actual state and preserve current revocations. Gate unattended operation on completed restore proof.
- [ ] T016 [US3] `tests/maintenance/activation/` — Interrupt before and after each durable change. Include rollback across schema changes, a prohibited downgrade and a failed functional check.
- [ ] T017 [US3] Check SC-005-03. Exercise one successful update and each rejection. Inspect actual state after restart, exercise both request outcomes again and retain the original due time on incomplete remediation. Store the redacted run and failure history under the feature evidence reference.

#### US4 · Release the exact candidate that passed

- [ ] T018 [US4] Write failing assertions under `tests/maintenance/us4/` for `FR-005-09`, `FR-005-10`, `FR-005-11`. Cover `SEC-01`, `SEC-02`, `SEC-03`, `SEC-04`, `SEC-05`, `SEC-06`, `OPS-01`. Use a controlled candidate with seeded faulty reports. Run identical local and CI decision logic, repair fixtures and compare the final installation.
- [ ] T019 [US4] `schemas/release-manifest.schema.json` — Bind commit, dependency locks, supported platforms, component identities, configuration, rules, portal, recovery assets, licence review and evidence digests.
- [ ] T020 [US4] `tests/release/` — Implement the shared decision function and mutation fixtures. Verify scan coverage, correction lineage, installed identities and independence of exception approval.
- [ ] T021 [US4] Check SC-005-04. Match local and CI outcomes for every positive and negative fixture. Compare actual per-platform digests and activation evidence with the approved manifest. Any unexplained difference blocks promotion. Store the redacted run and failure history under the feature evidence reference.

### 3. Control implementation and operator verification

Use the order IDs for cross-feature dependencies. Each order binds a product or integration deliverable, customer work and an independently checkable result. For an external control, implement the evidence intake and verify the site outcome separately. A fixture alone cannot satisfy the site obligation. Store evidence under the protected deployment and run prefix. A filename below is the evidence leaf.

#### VUL-10 · Check advisory and scanner freshness

FR-005-01 · Security engineer · Depends on `INV-10`.

**Statement references** — `E8-ML2-APP-02`, `E8-ML2-OS-02`

- [ ] T022 [US1] VUL-10 · `ops/advisories`, `tests/fixtures/advisories` — Record source, publication time, last successful refresh, feed hash and scanner version. Refresh every 6 hours from the approved upstream or signed offline mirror. Flag feed errors immediately. Default to incomplete after 24 hours without successful synchronisation, on evidence of a newer unprocessed feed or if the provider expiry passes earlier.
- [ ] T023 [US1] VUL-10 · Vulnerability manager — Designate a feed owner and an offline import path. Supply vendor fixes and support dates for components outside scanner coverage.
- [ ] T024 [US1] TEST-VUL-10 · Use pytest with a fake feed and clock. Freeze time, simulate a failed refresh and feed expiry. Ensure the last successful time is unchanged and the affected scan cannot return clean. A verified refresh restores eligibility. Save `feed-health.json`. Every refresh and before each assessment.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

#### BAK-10 · Create a consistent recovery set

FR-005-03 · Platform engineer · Depends on `INV-10`.

**Statement references** — `E8-ML2-BAK-01`, `E8-ML2-BAK-02`, `E8-ML2-BAK-03`

- [ ] T025 [US2] BAK-10 · `tools/recovery/`, `schemas/recovery-set.json` — Implement a backup job using a consistent application export or native database snapshot and matching configuration, policy revisions, software release digest, migration version and protected key references. Make the export available only to the scoped backup worker. Have that worker write an encrypted snapshot and an integrity-checked manifest. Mark the set complete only after all members succeed.
- [ ] T026 [US2] BAK-10 · Independent backup custodian — Set approved RPO, RTO and retention by business criticality. Schedule backups within the RPO and before risky changes. Preserve recovery keys and exact release artefacts separately from the host. Monitor the last complete set from outside the appliance.
- [ ] T027 [US2] TEST-BAK-10 · Use Native data export and restic. Write a labelled test record during backup and validate recovery to the declared cut. Omit one member. The incomplete snapshot cannot replace the last complete reference and the job alerts. Save `backup-manifest.json`. Per approved schedule and before migration or major upgrade.

**Failure response** — Preserve the last complete protected set. Isolate any failed restore, alert the backup owner and re-test from a verified set before reconnecting.

#### VUL-11 · Schedule component and operating system assessments

FR-005-01 · Platform engineer · Depends on `VUL-10`.

**Statement references** — `E8-ML2-APP-03`, `E8-ML2-APP-04`, `E8-ML2-APP-05`, `E8-ML2-OS-03`, `E8-ML2-OS-04`

- [ ] T028 [US1] VUL-11 · `ops/systemd/assessment.timer`, `tools/assess` — Run a persistent 12-hour timer and an event job on release or change. Use Trivy on enrolled image digests, supported filesystems and SBOMs. Match active OS builds and unmanaged software to vendor advisories. Emit a per-asset coverage result, missed update list and next due time. Deduplicate overlapping classifications by earliest deadline.
- [ ] T029 [US1] VUL-11 · Vulnerability manager — Supply endpoint and network device reports where equivalent local inventory cannot be obtained. Enforce maximum age of one day for online services and exposed OS, seven days for office suites, browsers and extensions, email clients, PDF readers and security tools, 14 days for the rest.
- [ ] T030 [US1] TEST-VUL-11 · Use Trivy, systemd and vendor report adapter. Provide a current container report alongside a missing host report and an unsupported firmware report. Host and firmware remain uncovered. With a stopped timer the independent monitor flags overdue assets. Save `scan-coverage.json`. Every 12 hours, after changes and after remediation.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

#### BAK-11 · Separate backup custody from production

FR-005-04 · Backup administrator · Depends on `BAK-10`.

**Statement references** — `E8-ML2-BAK-03`, `E8-ML2-BAK-05`, `E8-ML2-BAK-06`, `E8-ML2-BAK-07`, `E8-ML2-BAK-08`

- [ ] T031 [US2] BAK-11 · `deploy/backup-receiver/`, `tests/backup-roles` — Provide an isolated backup target such as an independently administered restic repository. Use a dedicated backup worker with scoped access. Pull from a restricted application export on the host. Keep repository credentials, pruning authority and recovery secrets off the production host. Retain an independently protected recovery copy. Test actual repository permissions, including read isolation.
- [ ] T032 [US2] BAK-11 · Independent backup custodian — Separate backup administrator, ordinary, application administrator and production service roles. Configure independent retention and immutable or offline protection. Restrict production users from reading others’ backups and from altering or deleting stored sets.
- [ ] T033 [US2] TEST-BAK-11 · Use Isolated test repository and role fixtures. Use disposable snapshots for two test tenants. Verify ordinary users and non-backup admins cannot read the other set, change or delete protected sets. Prove the backup administrator can perform an authorised restore. Append-only storage alone does not prove read isolation. Save `backup-access-matrix.json`. At deployment, permission and storage changes, and recovery exercises.

**Failure response** — Preserve the last complete protected set. Isolate any failed restore, alert the backup owner and re-test from a verified set before reconnecting.

#### VUL-12 · Implement the patch deadline calculator

FR-005-02 · Application engineer · Depends on `VUL-11`.

**Statement references** — `E8-ML2-APP-06`, `E8-ML2-APP-07`, `E8-ML2-APP-08`, `E8-ML2-APP-09`, `E8-ML2-OS-05`, `E8-ML2-OS-06`, `E8-ML2-OS-07`

- [ ] T034 [US1] VUL-12 · `tools/patch-deadlines`, `tests/deadlines` — Use UTC vendor release time. Assign 48 hours for critical OR working-exploit cases on online services or exposed device/server OS. Use 14 days for confirmed non-critical cases there without a working exploit. Use 14 days for office suites, browsers, browser extensions, email clients, PDF readers and security products, one calendar month for remaining applications and internal OS. Clamp month-end. Keep the earliest applicable due date. Re-evaluate severity changes without resetting the clock. Escalate unknowns immediately.
- [ ] T035 [US1] VUL-12 · Vulnerability manager — Define the on-call destination. Alert at 75% elapsed, on first discovery past that point, and at a missed deadline. Escalate conflicts with change windows before expiry.
- [ ] T036 [US1] TEST-VUL-12 · Use xUnit or pytest with injected clock. Table-test both urgent triggers independently, overlapping categories, unknown severity and late discovery. A 1 March 09:00 UTC release seen 19 hours later is due 3 March 09:00 UTC. At the deadline accept verified activation at that instant. One second late retains a breach. January 31 maps to February 28 or 29. Save `patch-deadlines.json`. Each feed or inventory change and hourly for pending cases.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

#### BAK-12 · Restore onto a clean host and measure recovery

FR-005-05 · Recovery lead · Depends on `BAK-10`, `BAK-11`.

**Statement references** — `E8-ML2-BAK-02`, `E8-ML2-BAK-04`

- [ ] T037 [US2] BAK-12 · `tools/recovery/`, `tests/maintenance/recovery/` — Build an isolated restore job that provisions a fresh VM, checks manifest integrity and release eligibility, restores the aligned snapshot and applies current revocations before admitting traffic. Measure elapsed time and recovered data age. Run service, network, policy and browser checks where applicable.
- [ ] T038 [US2] BAK-12 · Independent backup custodian — Schedule a full disaster recovery exercise with the operator. Confirm the recovered business transaction, measured loss, duration and closure of failed objectives. Approve the next exercise date.
- [ ] T039 [US2] TEST-BAK-12 · Use Disposable VM, restic, Goss and Playwright Chromium where applicable. Recover a labelled transaction, configuration and policy at one point in time. Verify revoked access remains blocked. Refuse a mismatched or corrupt set. Fail if recovered age exceeds RPO, elapsed time exceeds RTO or a required workflow fails. Save `disaster-recovery-report.json`. During commissioning, after restore-format changes and on the approved exercise schedule.

**Failure response** — Preserve the last complete protected set. Isolate any failed restore, alert the backup owner and re-test from a verified set before reconnecting.

#### OS-10 · Install approved Debian security updates

FR-005-07 · Platform engineer · Depends on `VUL-12`.

**Statement references** — `E8-ML2-OS-05`, `E8-ML2-OS-06`, `E8-ML2-OS-07`

- [ ] T040 [US3] OS-10 · `deploy/debian/apt/`, `ops/systemd/patch-window.timer` — Ship an APT configuration drop-in with approved signed origins and an unattended-upgrades policy. Configure one scheduler for index refresh every 6 hours and approved installs within the window. Coordinate native APT timers, use a persistent timer for missed runs and handle lock contention with bounded retries. Include an expedited path for deadlines that cannot wait for the next window. Disable unscheduled automatic reboots.
- [ ] T041 [US3] OS-10 · Customer host administrator — Bind the release codename, mirrors, emergency window and maintenance notification target. For customer-managed hosts provide the equivalent host procedure and an import adapter. Never give the app container host package-manager access.
- [ ] T042 [US3] TEST-OS-10 · Use Debian VM, APT, unattended-upgrades and systemctl. Use a disposable Debian VM and a controlled signed package fixture. Confirm refresh alone leaves the installed version unchanged. Confirm eligible update, rejection of an unapproved origin, recovery after lock contention and idempotence on a second run. Save `apt-transactions.json`. At installation, every scheduled cycle and on urgent notification.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

#### APP-10 · Rebuild and replace application releases

FR-005-06 · Release engineer · Depends on `VUL-12`.

**Statement references** — `E8-ML2-APP-06`, `E8-ML2-APP-07`, `E8-ML2-APP-08`, `E8-ML2-APP-09`

- [ ] T043 [US3] APP-10 · `build/release/`, `schemas/release-manifest.schema.json` — Update affected package locks or base image digest. Rebuild once, generate an SBOM, verify provenance and signatures, and stage the candidate by immutable digest. Run the application smoke test and relevant security controls before switching traffic. Keep separate records for security rules, browser runners, host utilities and other non-image packages.
- [ ] T044 [US3] APP-10 · Site release owner — Assign each third-party product and backend a patch owner. Obtain effective version evidence for items outside the shipped release. Retain a vendor reference and validation test for a temporary vendor treatment.
- [ ] T045 [US3] TEST-APP-10 · Use OCI runtime, Syft and curl. An unsigned or altered candidate is refused. A tested candidate with the expected digest takes traffic. Reject an updated tag still resolving to the old runtime digest. A failed smoke test retains or restores an approved release. Save `release-transition.json`. Per release, applicable advisory and rollback.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

#### VUL-13 · Verify activation and reopen incomplete fixes

FR-005-08 · Platform engineer · Depends on `OS-10`, `APP-10`.

**Statement references** — `E8-ML2-APP-06`, `E8-ML2-APP-07`, `E8-ML2-APP-08`, `E8-ML2-APP-09`, `E8-ML2-OS-05`, `E8-ML2-OS-06`, `E8-ML2-OS-07`

- [ ] T046 [US3] VUL-13 · `tools/verify-activation`, `ops/restart-plan.md` — For each deployed class, connect the relevant installer from OS-10 or APP-10, or its site equivalent. Compare expected component versions with active processes, booted kernel and live image digests. Drain traffic or enter the declared maintenance mode before required restarts. Reassess affected components and run a synthetic transaction. Persist release, install, activation and verification times independently.
- [ ] T047 [US3] VUL-13 · Vulnerability manager — Coordinate host restarts or failover. Record remaining exposure after a rollback. A WAF mitigation needs vendor applicability and measured effectiveness before credit as vendor treatment.
- [ ] T048 [US3] TEST-VUL-13 · Use uname, dpkg-query, OCI inspection, Trivy and curl. Install a kernel fixture without activating it. Keep the finding open. After the approved restart, verify the running build, fresh scan and service transaction. A rollback to an affected version reopens the finding and retains the initial deadline. Save `activation-report.json`. After install, restart, treatment, failover or rollback.

**Failure response** — Keep the last verified release and original due time. Escalate stale data and failed activation. Restore only an approved compatible release, then check the running version again.

### 4. Integration, portal and operations

003 coordinates the following work. Supply the records for 005 to the same build. The portal cases are defined in [003](#doc-specs-003-administration-spec-md).

| Order | 003 responsibility | Acceptance |
| --- | --- | --- |
| TASK-PORT-01 | Validate the installation inventory and create one sanitised entry per managed component. Reject duplicate IDs, missing versions, unsafe links and secret-bearing input. | PORT-01, PORT-06 |
| TASK-PORT-02 | Build the responsive MudBlazor menu and Hugo guides. Bundle local assets and apply the same approved colours. | PORT-02, PORT-07 |
| TASK-PORT-03 | Package the unprivileged management NGINX service, private routes and Compose fragment. | PORT-03, PORT-04, PORT-05 |
| TASK-PORT-04 | Regenerate on installation, upgrade, removal, reconfiguration, documentation change and rollback. Check local links, destinations and revisions before switching the portal and routes together. | PORT-01, PORT-06 |
| TASK-PORT-05 | Ship pre-installation instructions and a separate recovery bundle covering portal, certificate, identity and configuration failures. | PORT-02, PORT-05, PORT-07 |
| TASK-PORT-06 | Automate browser, protocol, isolation and release checks. Include generated content, dependencies, routes and the final image in security verification. | PORT-01 through PORT-07 |


- [ ] T049 Complete the 005 contribution to TASK-PORT-01 through TASK-PORT-06. Supply version, purpose, dependencies, native or headless administration, local developer, operations and how-to guides plus the upstream destination in `docs/maintenance/`. Check PORT-01 through PORT-07 with 003.
- [ ] T050 Replace stand-ins with versioned producer output. Reconcile installed identities and prove an independent clean restore against the approved recovery targets before enabling automation. Capture effective settings and expiry separately for managed and customer-hosted deployments.
- [ ] T051 [US4] Run GATE-01 through GATE-06 from [shared acceptance](#doc-specs-acceptance-md) in `tests/release/`. Exercise both profiles and compare local and CI verdicts, including invalidated exclusions and absent customer evidence.
- [ ] T052 Review all applicable [matrix rows](../specs/control-matrix.json) with the designated owners. Implement and verify the product duties. Register operator evidence, unsupported paths, treatment, recheck and any time-limited exceptions separately.

### 5. Final candidate and handoff

005 coordinates one decision for the candidate. Each implementing agent must complete the following work on its contribution after the final change, repair findings and provide evidence to 005.

- [ ] T053 SEC-01 · Freeze the candidate from a clean build. Produce `release-manifest.json` and a per-platform SBOM covering images, rules, extensions, portal, generated guides, installer, updater and recovery assets.
- [ ] T054 SEC-02 · Check source, configuration generation, secrets and direct and transitive dependencies. Include packaged browser code and the authorisation, error and redaction paths.
- [ ] T055 SEC-03 · Scan the exact shipped images and rendered deployment. Check host coverage, actual privileges, mounts, listeners, origin restrictions, logging and enforcement on an isolated installation.
- [ ] T056 SEC-04 · Track every confirmed finding to the affected component and owner. Repair the source, dependency, image, rule or configuration. Remove or replace affected functionality where appropriate. Preserve evidence of the original problem.
- [ ] T057 SEC-05 · Add a regression assertion, rebuild from versioned inputs, regenerate the inventory and rescan. Repeat functional, security, update, isolation and recovery checks. Match each correction to evidence on the new candidate.
- [ ] T058 SEC-06 · Require matching local and CI decisions. Prove that stale data, failed or missing checks, changed digests and unresolved findings stop automatic promotion. Promote only the verified candidate and compare deployed digests with approved ones.
- [ ] T059 Complete [the review](#doc-specs-005-maintenance-checklist-md). After implementation write `specs/005-maintenance/handoff.md` with actual revisions, commands, observations, residual gaps, site actions and rollback steps. Leave unexecuted checks open.

---

<a id="doc-specs-005-maintenance-checklist-md"></a>

`specs/005-maintenance/checklist.md`

## 005 · Updates, backup and recovery · Review checklist

OpenWAF · 21 December 2026 · Release engineer · [Repository instructions](#doc-agents-md) · [Acceptance](#doc-specs-acceptance-md)

Review [requirements](#doc-specs-005-maintenance-spec-md), [implementation plan](#doc-specs-005-maintenance-plan-md) and [tasks](#doc-specs-005-maintenance-tasks-md) against the actual candidate. Record the reviewer, revision, result and evidence reference for each item. An unchecked item is pending.


### Design and contracts

- [ ] CHK001 The scope matches design feature 005 and its implementation wave. Every in-scope behaviour is stated and deferred extensions remain outside this release.
- [ ] CHK002 The [local principles](#doc-specs-005-maintenance-constitution-part-md) and repository rules hold. Use the 001 installation operation, 002 validator, 003 identity and content state and 004 audit format. The recovery custodian and approval reviewer operate independently.
- [ ] CHK003 Proposed paths have been checked against the actual checkout, ownership and build. No unresolved template content or conflicting defaults remain.
- [ ] CHK004 Naming uses domain nouns and verb phrases. Where .NET is used, the namespace, assembly names, reference direction, serialisation and actual server access checks agree.
- [ ] CHK005 Profile duties are separate. All commissioning values have an owner, verification step and consequence if absent.
- [ ] CHK006 Changes cover configuration validation, observed activation, interruption, expiry, reversal and invalid input where applicable.

### Stories and operational evidence

- [ ] CHK007 US1 · Find exposed components and assign deadlines has working evidence for SC-005-01, FR-005-01 through FR-005-02 and `MAINT-01`, `SEC-03`, `MAINT-04`.
- [ ] CHK008 US2 · Restore before automating changes has working evidence for SC-005-02, FR-005-03 through FR-005-05 and `OPS-01`, `MAINT-03`.
- [ ] CHK009 US3 · Activate an eligible update and recover interruptions has working evidence for SC-005-03, FR-005-06 through FR-005-08 and `UPD-01`, `MAINT-02`, `MAINT-01`, `MAINT-04`, `UPD-02`.
- [ ] CHK010 US4 · Release the exact candidate that passed has working evidence for SC-005-04, FR-005-09 through FR-005-11 and `SEC-01`, `SEC-02`, `SEC-03`, `SEC-04`, `SEC-05`, `SEC-06`, `OPS-01`.
- [ ] CHK011 Deadlines and stale coverage survive restarts and include every affected asset.
- [ ] CHK012 Recovery evidence precedes activation of unattended changes. A restored grant cannot revive revoked access.
- [ ] CHK013 Release, installation and observed digests match, the local and CI decisions agree and each correction has a rebuilt regression result.

### Coverage and handoff

- [ ] CHK014 Each work order has completed dependencies, engineering evidence, site responsibility and a verified or explicitly outstanding operator result. Check `VUL-10`, `BAK-10`, `VUL-11`, `BAK-11`, `VUL-12`, `BAK-12`, `OS-10`, `APP-10`, `VUL-13`.
- [ ] CHK015 Every applicable control, asset, variant and domain maps to a requirement, current test, evidence, reviewer and next review. No missing evidence has been interpreted as an exclusion.
- [ ] CHK016 All six portal orders are traceable. PORT-01 through PORT-07 have the required observations for this milestone. The shipped local and recovery instructions match the running revision.
- [ ] CHK017 SEC-01 through SEC-06 were run on the final candidate. Each correction has an original record, regression, rebuilt identity and rescan. No automatic approval relies on a waiver.
- [ ] CHK018 Release, commissioning and assessment decisions are recorded independently. The implementation handoff includes reproducible checks, outstanding operator work, measured outcomes and rollback.
