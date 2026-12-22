# CyberAus common guidance for network appliance specifications

**Private engineering input · Australian profile · v0.6.0 · 21 December 2026**

Use during specification generation. The suggested project location is `.private/common-guidance.md`. Keep this guidance, its companion `australian-control-map.json` and the generation prompts in the ignored private directory. Verify that Git does not already track them. Keep credentials and customer evidence outside the repository. Publish self-contained product requirements, test specifications and public source references. Check the generated text and history for private material before publication.

## CyberAus project conventions

Apply these conventions to the generated design, AGENTS.md, implementation tasks, public specifications and tests. Keep each project independent of private platforms, internal packages, naming prefixes and prescribed architectural layers.

### Open-source release

- Release CyberAus-authored public code, tests, build scripts, deployment definitions, examples and documentation under MIT. Include the standard MIT text in the repository root LICENSE with the applicable copyright notice. Use the SPDX identifier `MIT` in project and package metadata.
- Keep mandatory components open source and self-hostable. Record third-party licences separately and preserve their notices, attribution and distribution obligations. Check the shipped image and extensions as well as direct dependencies. Flag any unresolved licence issue for release review.
- Verify a clean checkout can build and run the public test suite using published instructions and open-source dependencies. Keep private generation inputs out of the build, packages, images and source archives.

### Conditional .NET design

Prefer configuration of existing components when it meets the design. Introduce .NET only for required application behaviour. Use ASP.NET Core Minimal APIs for HTTP services and Blazor WebAssembly for browser applications. When both are needed, let them reference the same product assembly. Generate only the selected hosts. Keep code together by feature and add projects only for a concrete build, deployment or reuse need.

Use `CyberAus.<Product>` as the default product root. The shared class library owns the root assembly name and namespace. Put shared models, request and response types, enums and portable validation there, directly under the product namespace. Avoid a separate `.Shared` or `.Contracts` namespace. Keep secrets, privileged operations and host-specific dependencies out of the shared assembly. Enforce authorisation and validation on the server.

Resolve `<Product>` from the product identifier in the design. There is no default product name. If the identifier is missing, preserve the placeholder in draft specifications and record the missing input before generating projects. Use the same resolved identifier for project directories, project files, assemblies, namespaces, package metadata and tests. Reject unresolved tokens in implementation output.

- `CyberAus.<Product>` holds shared types such as `Policy`, `AccessGrant` and `VerificationResult`.
- `CyberAus.<Product>.Api` hosts Minimal API endpoints when an HTTP service is required.
- `CyberAus.<Product>.Web` hosts Blazor WebAssembly when a browser interface is required.
- `CyberAus.<Product>.Tests` holds xUnit tests. Use Playwright Chromium for browser workflows.

### Naming and verification

Use readable PascalCase identifiers and consistent domain vocabulary. Name classes with singular or collective nouns and noun phrases. Name methods with verb phrases, usually a verb followed by its object. Use the standard Async suffix for task-based asynchronous methods. Avoid unnecessary abbreviations.

- `Policy` declares `ValidateRule` and `AllowsRequest`.
- `AccessGrant` declares `Revoke` and `HasExpired`.
- `UpdateManager` declares `CheckForUpdatesAsync` and `ApplyUpdateAsync`.

Require a naming review during specification and implementation review. For .NET builds, verify assembly names, root namespaces and reference direction. Test shared type serialisation across any client/server boundary. For each API operation, test the actual HTTP contract, including invalid input and denied access. For browser workflows, verify the intended outcome against a running service.

## 1. Instructions to the specification generator

Read the product design, deployment variants, this file and the control map. Apply the rules below to each supported variant. For example, a supplied Debian appliance and a container installed on a customer host have different responsibilities even when they run the same gateway image.

1. Identify components, assets, trust boundaries, identities, data, customer dependencies and supported operating modes. Include host, firmware where relevant, containers, management plane, update channel, test runner and recovery environment.
2. Generate a capability inventory and a directed communications matrix. Record owner, purpose, source and destination zones, interface, address family, protocol, port, identity, authentication, data class, expected decision, enforcement point and observation location for each declared path. Include outbound and prohibited paths.
3. Resolve the applicable Australian controls below. For each one, specify the required outcome, who provides it, how to verify it and what remains outside product control. Flag missing architecture, missing evidence and conflicting requirements separately.
4. Expand the applicable engineering and testing sections into concrete, independently implementable public specifications. Derive configuration schemas, lifecycle behaviour, failure handling, operator tasks and test cases. Record defaults, constraints, dependencies, restart needs and migration rules for each setting.
5. Emit a relationship table from source control to requirement, component, acceptance criterion, test and evidence. Preserve stable IDs across revisions. Reuse a test across related controls while reporting coverage separately for each affected asset and domain. Retain retired IDs and reasons.
6. Produce an operator checklist, a register of open decisions and exceptions, and distinct acceptance plans for build, installation and ongoing operation. Give each gap an owner, consequence and next verification step. A missing design decision that affects enforcement remains open.
7. Keep the public output usable without private files. Include required tools, constraints, fixtures and expected outcomes directly. Generate implementation instructions in the project's public AGENTS.md. Do not publish private prompting, site data, or a dependency on a file that recipients cannot read.
8. Include the six final release security tasks in every public implementation backlog and AGENTS.md. Bind them to the definition of done for each candidate. These engineering tasks supplement the 30 Essential Eight tasks and apply independently of the deployment profile.
9. Generate the management portal, offline documentation, six portal work orders and seven acceptance tests in section 8 for every appliance. Include them in the product specifications, task list, public AGENTS.md and definition of done. An incomplete documentation set blocks release.

**Example of the required expansion.** A declaration that the appliance updates itself implies a trusted release source, advisory monitoring, coverage of installed components, deadlines, a candidate check, interrupted-update handling, activation checks, protected rollback and evidence of the version actually serving requests. A single test that the scheduler ran covers only the scheduler.

## 2. Australian control profiles and assessment boundaries

| Source | Use during generation |
| --- | --- |
| [Essential Eight maturity model](https://www.cyber.gov.au/publication/essential-eight-maturity-model), November 2023, Appendix B | Use Maturity Level Two (ML2) as the **required CyberAus engineering baseline** for this profile. Confirm the customer's scope, required edition and target. Keep all eight strategies visible. A different level requires the corresponding catalogue. |
| [ASD Essentials for enterprise IT](https://www.cyber.gov.au/essentials/publication/essentials-for-enterprise-it), October 2026 | Apply each action to the relevant domains. Begin with boundary and identity services. Carry governance and visibility responsibilities through every phase. |
| [ISM networking](https://www.cyber.gov.au/ism/2026-12/guidelines-for-networking) and [ISM gateways](https://www.cyber.gov.au/ism/2026-12/guidelines-for-gateways), December 2026 | Add selected device and gateway controls to the project baseline where relevant. Determine the customer’s actual ISM scope separately. These selections are not a complete ISM assessment. |
| [Linux hardening](https://www.cyber.gov.au/publication/hardening-linux-workstations-and-servers), [edge device guidance](https://www.cyber.gov.au/publication/mitigation-strategies-for-edge-devices-practitioner-guidance) and [appliance monitoring](https://www.cyber.gov.au/publication/guidance-on-digital-forensics-and-protective-monitoring-specifications-for-producers-of-network-devices-and-appliances) | Select implementation measures suitable for the distribution, service role and hardware. Require evidence of the effective result. |

ASD is maintaining both approaches during transition. Retain applicable customer obligations and record the chosen edition. [ASD’s transition guidance](https://www.cyber.gov.au/essentials/publication/transitioning-from-the-essential-eight) explains why a maturity rating cannot be converted into an effectiveness rating. A phase sets implementation order. An appliance test establishes only its stated outcome for the assessed version and location.

### Control map contract

The JSON is a local planning index. The original ASD publications govern interpretation. Use these arrays. Load control map v0.3.0 or a reviewed successor with the same task contract.

- `essential_eight_ml2` maps 107 statements by local ID, strategy and one-based position within that strategy in Appendix B. Repeated logging and incident duties retain their original positions. The IDs prefixed E8-ML2 are local references.
- `essential_eight_tasks` defines 30 implementation tasks. Join each statement’s `implementation_task_ids` to the task IDs. IDs identify work, not test outcomes.
- `enterprise_it` maps 58 ASD action IDs to their published domains. Apply the 37 tagged Boundary services to a gateway. Also assess every other domain against the assets, including any identity service, privileged environment and critical business process. Assess the two capability domains across the organisation. Follow the [asset scoping guide](https://www.cyber.gov.au/essentials/publication/asset-scoping-guide-for-enterprise-it).
- `selected_ism` maps 19 controls by ID, revision and chapter. A software container, virtual host, physical network device and organisational gateway can each have different scope.

Treat the owner code as a proposed allocation. **P** means product engineering, **S** means shared responsibility, **O** means organisation or external provider. Split shared items into explicit product and operator obligations. Assign a named role per obligation. Record one applicability disposition per asset and source record.

| Disposition | Required output |
| --- | --- |
| Product | A requirement and a reproducible product test with evidence |
| Shared | Product test, integration check and site evidence request |
| External | Responsible role, evidence request, acceptance criterion and review date |
| Excluded | Reason and evidence that the capability is absent from this scope, plus a trigger to re-evaluate |
| Unresolved | Specific question for the design register, assigned owner and affected decision |

Absence of a required mechanism is a gap. An unsupported platform feature cannot automatically become an exclusion. An approved exception stays visible with scope, compensating measures, evidence, risk approver, expiry and review trigger. Preserve the original failed result.

### Mandatory Essential Eight acceptance gates

Use ML2 for every generated application and supported deployment profile. This is the CyberAus engineering baseline. Record any stricter site requirements separately. If the design omits a required product capability, add an explicit implementation requirement, acceptance test and remediation task. If the capability depends on the operator, specify the integration, configuration procedure and evidence needed to prove the result. Do not downgrade the target to match an implementation.

1. **Specification gate.** Generate a versioned, public, project-specific control matrix covering each of the 107 distinct Appendix B statement IDs across all eight strategies. Expand by asset and variant. Compare the exact expected ID set with the generated set. Reject omissions, duplicate keys within a scope, invented IDs, unresolved applicability and unsupported exclusions. Record the actual obligations and acceptance criteria in each row so contributors can work without the private map.
2. **Application gate.** Generate a CI check that blocks product acceptance for each applicable product or shared product obligation lacking an implementation, reproducible verification or current passing evidence for the exact build. Bind results to source revision, package or image digest, configuration, policy and test versions. Exercise a real deployment of each supported variant. A build can pass while site commissioning remains pending.
3. **Deployment gate.** Generate an installation check and customer evidence checklist for shared and external obligations. Require independently verified effective settings and operating evidence across all in-scope assets. Missing operator evidence blocks the deployment assurance claim. Do not infer customer controls from host software, optional features or a provider declaration alone.
4. **Maintenance gate.** Assign expiry and invalidation triggers to evidence. Reopen affected checks on material changes, expired exceptions, new advisory deadlines, configuration drift, failed restore exercises or evidence loss. Keep the service availability decision separate from assurance status. Assign corrective work, re-test and preserve the original finding.
5. **Reporting gate.** Report coverage, open gaps, overdue treatments, approved exceptions, evidence currency and the accountable reviewer separately for each strategy. Never average results across strategies. Only report attainment for the defined assessed scope and period after review against all eight strategies. Record accepted compensating arrangements separately from automated passes. No product-only rating, blanket certification or automatic organisational maturity claim.

**Required tests for the generated gates.** Start with a complete synthetic matrix. Remove one control while duplicating another, remove a shared operator record, reuse evidence from a different build, expire a review and mark a mandatory failure as skipped. Each independent mutation must block the relevant gate. Also demonstrate that an evidenced exclusion for an absent component applies only to the specified asset and is invalidated when that component is installed.

## 3. Essential Eight implementation instructions

### Resolve the work before implementation starts

Use the task catalogue as the starting backlog. Each applicable statement must resolve to an assigned change to code, deployment configuration, operating procedure or site policy. “Ensure MFA”, “apply hardening”, “investigate patching” and “verify compliance” are incomplete tickets. Resolve them to the actual component, setting, enforcement point and observable result.

1. Read the product design and enumerate variants and asset owners. Expand each referenced task once per distinct variant and asset scope. Retain all statement links, including repeated event and incident duties. The task catalogue uses local IDs. Keep the original chapter, edition and statement reference on each generated requirement.
2. Emit the product ticket and, for a shared task, a linked site ticket. Put a specific output in each. Use the proposed path or identify its equivalent in the project. Resolve tools, configuration keys, deployment boundary, attachment point, role, time limits and any prerequisite IDs. Generate an importer and sample record when proof comes from elsewhere. A pending site value stays visible with its owner and due point.
3. Generate a corresponding executable acceptance test or operator exercise with a passing fixture and an independently failing fixture. Include tools, setup, trigger, evidence filename, failure action, cleanup and expected observations. Reuse test code but report results by task, control, asset and deployment.
4. Emit a self-contained task list, machine-readable project matrix and commissioning checklist. The public task list is an implementation brief. The private control catalogue is not a runtime dependency. Use actual product names from the design.
5. Reject generation if the 107 statements and task backlinks disagree, an ID has no task, a dependency is missing or cyclic, or an applicable task lacks a concrete change, test or owner. A resolved exclusion still requires evidence. Never satisfy a product task solely by handing the operator an advisory.

**Deployment boundary.** On a supplied Debian appliance, package the systemd units, host policies and collectors with the installer. On a customer-owned host, ship the image, host requirements, import schema and an acceptance fixture. The host administrator performs privileged steps and provides effective-state records. Do not mount the host runtime socket, give the container host administration or install a second scheduler to compensate for missing site evidence. If the design has no gateway, do not generate WAF functionality. Assess each capability in its actual location.

**Execution order.** Start with INV-10. Use its asset IDs in the VUL-10, IAM-10, EXE-10, END-10, LOG-12 and BAK-10 branches. Establish the collector with a synthetic message before connecting sources. Reconcile implementation and site evidence at commissioning. Apply the task graph within scope. A conditional dependency such as host login evidence can be fulfilled by an operator test for that asset.

**Reference backlog.** The following outputs apply when the corresponding capability is present. Concrete tool choices and the operational schedules in the tasks are CyberAus defaults. Keep the minimum control thresholds in force when adapting them.


#### Inventory and patching

- **INV-10 · Build the asset reconciler** — `tools/inventory + schemas/asset.schema.json`. Collect installed Debian package versions with dpkg-query, the running kernel with uname, runtime image digests from a host-side collector and the Syft SBOM for every release. Join on site, asset ID, component and version. Record exposure, owner, support end date, data source and last observation. Report missing and unexpected assets separately. Retain `inventory-diff.json`.
- **VUL-10 · Check advisory and scanner freshness** — `ops/advisories + tests/fixtures/advisories`. Record source, publication time, last successful refresh, feed hash and scanner version. Refresh every 6 hours from the approved upstream or signed offline mirror. Flag feed errors immediately. Default to incomplete after 24 hours without successful synchronisation, on evidence of a newer unprocessed feed or if the provider expiry passes earlier. Retain `feed-health.json`.
- **VUL-11 · Schedule component and operating system assessments** — `ops/systemd/assessment.timer + tools/assess`. Run a persistent 12-hour timer and an event job on release or change. Use Trivy on enrolled image digests, supported filesystems and SBOMs. Match active OS builds and unmanaged software to vendor advisories. Emit a per-asset coverage result, missed update list and next due time. Deduplicate overlapping classifications by earliest deadline. Retain `scan-coverage.json`.
- **VUL-12 · Implement the patch deadline calculator** — `tools/patch-deadlines + tests/deadlines`. Use UTC vendor release time. Assign 48 hours for critical OR working-exploit cases on online services or exposed device/server OS. Use 14 days for confirmed non-critical cases there without a working exploit. Use 14 days for office suites, browsers, browser extensions, email clients, PDF readers and security products, one calendar month for remaining applications and internal OS. Clamp month-end. Keep the earliest applicable due date. Re-evaluate severity changes without resetting the clock. Escalate unknowns immediately. Retain `patch-deadlines.json`.
- **OS-10 · Install approved Debian security updates** — `deploy/debian/apt/ + ops/systemd/patch-window.timer`. Ship an APT configuration drop-in with approved signed origins and an unattended-upgrades policy. Configure one scheduler for index refresh every 6 hours and approved installs within the window. Coordinate native APT timers, use a persistent timer for missed runs and handle lock contention with bounded retries. Include an expedited path for deadlines that cannot wait for the next window. Disable unscheduled automatic reboots. Retain `apt-transactions.json`.
- **APP-10 · Rebuild and replace application releases** — `build/release + deploy/release-manifest.json`. Update affected package locks or base image digest. Rebuild once, generate an SBOM, verify provenance and signatures, and stage the candidate by immutable digest. Run the application smoke test and relevant security controls before switching traffic. Keep separate records for security rules, browser runners, host utilities and other non-image packages. Retain `release-transition.json`.
- **VUL-13 · Verify activation and reopen incomplete fixes** — `tools/verify-activation + ops/restart-plan.md`. For each deployed class, connect the relevant installer from OS-10 or APP-10, or its site equivalent. Compare expected component versions with active processes, booted kernel and live image digests. Drain traffic or enter the declared maintenance mode before required restarts. Reassess affected components and run a synthetic transaction. Persist release, install, activation and verification times independently. Retain `activation-report.json`.
- **INV-11 · Remove end-of-support software** — `policies/support.json + ops/retire.md`. Store vendor support evidence and dates for base OS, images, recovery media and priority products. Warn 90 and 30 days before support ends. Reject unsupported releases and prevent fallback to a retired image. Provide a tested replacement or decommissioning procedure. Retain `support-status.json`.

#### Identity and privileges

- **IAM-10 · Create the authentication path register** — `config/access-paths.yaml + tests/access-coverage`. Declare each UI, API, console, remote support, local recovery and provider login. Record user class, data sensitivity, provider, MFA requirement, permitted assurance method and enforcement point. Compare paths against routes and identity configuration. Classify workloads separately from humans. Retain `authentication-coverage.json`.
- **IAM-11 · Require phishing-resistant sign-in for human system access** — `deploy/identity/workforce + tests/sign-in`. Use a self-hosted OIDC provider such as Keycloak with WebAuthn user verification required. Bind a named assurance level to the verified flow. Use authorisation code flow with PKCE and approved redirect URIs. Validate issuer, audience, lifetime and required assurance server-side. Require equivalent verified MFA on console, jump-host, direct and fallback paths. Enforce the policy on the API even when Blazor hides a control. For Minimal APIs, bind the assurance and role checks to the management route group. Never put a client secret in WebAssembly. Retain `sign-in-results.json`.
- **IAM-12 · Enforce customer MFA for sensitive online services** — `deploy/identity/customer + tests/customer-access`. Where customer login exists, require MFA before access to sensitive customer data. Offer WebAuthn with required user verification. For other MFA options require possession plus knowledge, or a possession factor unlocked with a PIN or biometric. Apply a server-side policy to every customer endpoint, including post-recovery access. Retain `customer-mfa.json`.
- **ADM-10 · Enforce privileged access leases** — `config/grants.schema.json + tests/grant-lifecycle`. Persist actor, approver, scope, approval, last privileged use, revalidation and revocation times. Check authorisation before each privileged action. Check the current grant at the enforcement point, including active API sessions. Use approval as the inactivity anchor until first use. Disable system and application privilege at 45 days idle and all grants including repositories at 12 months without revalidation. Honour shorter grants first. Sweep every 5 minutes for stale assignments and terminate active time-limited sessions at their expiry. Retain `grant-transitions.json`.
- **ADM-11 · Separate administration from normal use** — `deploy/management/ + commissioning/admin-paths.yaml`. Bind management listeners to the management network only. Restrict management ingress to the approved jump server path and require a dedicated administrative identity. Supply a matrix of permitted sources, destinations, ports and roles. Deny general email, web and internet privileges to admin accounts. Scope approved online exceptions by service. Retain `management-paths.json`.
- **ADM-12 · Provision and rotate service and recovery credentials** — `deploy/credentials/ + runbooks/recover-access.md`. Replace defaults during commissioning. Provision long, unique generated credentials for service, local administrator and emergency identities via a protected store. Reference secret IDs at runtime. Use per-service identities with minimum access. Emit only identifier, owner, rotation date and success status. Retain `credential-rotation.json`.

#### Application control

- **EXE-10 · Generate the approved execution manifest** — `build/execution-manifest + policies/execution.json`. From approved release inputs produce a signed inventory of executable files, libraries, interpreters, scripts and installers, including product extensions. Map paths, content identities, versions and permitted roles across image layers, host files and mounted volumes. Reject location-only trust in writable folders. Record platform-specific executable types. Retain `execution-manifest-diff.json`.
- **EXE-11 · Enforce the Debian execution policy** — `deploy/debian/fapolicyd/ + tests/execution`. On a representative VM, evaluate fapolicyd with an explicit file trust source built from approved release artefacts, SHA-256 content integrity checking and deny-by-default execution rules. Stage trust updates with package changes. Verify local policy support before enforcing. Test interpreter inputs, library loads, host, bind mounts, overlay filesystems and writable paths individually. Require a second enforcement point or record a gap for unsupported paths. Retain `execution-decisions.json`.
- **EXE-12 · Deploy workstation and Windows execution controls** — `commissioning/workstation-execution.csv + tests/endpoint-import`. Provide an import format for device ID, active policy ID, enforcement state, blocklist revision, file class, path class, decision and central event ID. Require per-device evidence. Do not install Windows components in the appliance. Retain `endpoint-execution.json`.
- **EXE-13 · Schedule rule review and independent revalidation** — `ops/review-execution + records/execution-review.schema.json`. Track the policy digest, accountable reviewer and last validation date. Issue a reminder 30 days before the annual limit. Re-run the supported execution fixture suite after each policy change and at least annually. Retain `execution-review.json`.

#### Macros and user applications

- **END-10 · Classify installed user software by asset** — `policies/image-content.yaml + tools/classify-endpoints`. Block interactive browser, Office and PDF packages in the minimal gateway release using the SBOM and installed-package check. Run Chromium in a separate test image. For each software family generate an installed, absent-with-evidence or unknown result per asset. Retain `software-applicability.json`.
- **MAC-10 · Apply managed Office macro settings** — `commissioning/office-macros.yaml + tests/office-policy`. Define five imported results per Office application and user group. Require an effective policy export, representative device, time, policy version and a locked-settings check. Keep registry branch and policy names specific to the installed Office edition. Retain `office-macro-policy.json`.
- **USR-10 · Apply managed browser policy** — `commissioning/browser-baseline.yaml + tests/browser-policy`. Version the browser settings baseline by platform and browser release. Record both ASD and vendor settings, resolve conflicts to the stricter value, and ingest the effective managed policy. Check the actual managed installation separately from Playwright automation. Retain `browser-policy.json`.
- **USR-11 · Enforce Office and PDF application restrictions** — `commissioning/document-apps.yaml + tests/document-policy`. Model required outcomes by installed suite, PDF reader and version. Include setting ID, enforcement state, lock state, exported value and the stricter applicable ASD or vendor setting. Treat unsupported capabilities as gaps. Retain `document-policy.json`.

#### Audit and response

- **LOG-10 · Emit identity and privilege audit records** — `schemas/security-event.json + tests/audit-events`. Record event ID, correlation ID, UTC timestamp, asset, actor reference, target, action, outcome, reason and policy version. Emit administrative grant, use, revocation, account and group changes. Connect upstream identity-provider events so denied MFA attempts that never reach the app are included. Retain `identity-event-receipts.json`.
- **LOG-11 · Capture process and execution decisions** — `deploy/audit/ + commissioning/process-logs.yaml`. On Debian configure the auditd or equivalent supported audit mechanism for process execution and command-line context. Route approved and denied execution-policy decisions to a restricted log stream. Separate sensitive process evidence from public reports. Prevent applications passing secrets on command lines. Retain `process-event-receipts.json`.
- **LOG-12 · Protect and forward events independently of telemetry** — `deploy/rsyslog.d/ + tests/collector`. Provide authenticated encrypted forwarding to the customer collector, for example rsyslog with a verified TLS peer and a bounded disk-assisted queue. Set an explicit disk budget from expected rate and outage duration. Emit queue pressure, loss and last-delivery health. Keep community sharing off by default. Start with a synthetic event so the collector can be commissioned before individual sources. Retain `collector-reconciliation.json`.
- **IR-10 · Route and triage security events** — `ops/detection-rules/ + runbooks/triage.md`. Create rules for absent log sources, unexpected privilege changes, repeated failed authentication and unexpected software decisions. Route a case with asset, evidence IDs, first-seen time, owner and severity. Start response timers from event receipt. Escalate if a severity target expires. Retain `triage-timeline.json`.
- **IR-11 · Exercise escalation and the incident plan** — `runbooks/incident-response.md + tests/incident-tabletop`. Ship a tabletop template with separate decisions for evidence preservation, containment, CISO or delegate escalation, ASD notification and recovery. Include a simulation-only outbound destination and internal record of the timeline. Never use real notification endpoints in tests. Retain `incident-exercise.json`.

#### Backup and recovery

- **BAK-10 · Create a consistent recovery set** — `ops/backup + schemas/recovery-set.json`. Implement a backup job using a consistent application export or native database snapshot and matching configuration, policy revisions, software release digest, migration version and protected key references. Make the export available only to the scoped backup worker. Have that worker write an encrypted snapshot and an integrity-checked manifest. Mark the set complete only after all members succeed. Retain `backup-manifest.json`.
- **BAK-11 · Separate backup custody from production** — `deploy/backup-receiver/ + tests/backup-roles`. Provide an isolated backup target such as an independently administered restic repository. Use a dedicated backup worker with scoped access. Pull from a restricted application export on the host. Keep repository credentials, pruning authority and recovery secrets off the production host. Retain an independently protected recovery copy. Test actual repository permissions, including read isolation. Retain `backup-access-matrix.json`.
- **BAK-12 · Restore onto a clean host and measure recovery** — `ops/restore + tests/recovery`. Build an isolated restore job that provisions a fresh VM, checks manifest integrity and release eligibility, restores the aligned snapshot and applies current revocations before admitting traffic. Measure elapsed time and recovered data age. Run service, network, policy and browser checks where applicable. Retain `disaster-recovery-report.json`.

### Required deliverable example

For a customer-hosted container, OS-10 resolves to two separate responsibilities. The host administrator installs the Debian APT policy and supplies a transaction record. The product team implements the evidence reader and tests missing fields, an asset mismatch, late activation and stale data. A valid input includes asset ID, UTC timestamps, origin, component, installed version, running version, restart state and evidence source. VUL-13 checks activation. A newer package on disk with the previous kernel still active must leave the finding open.

**Gate scope.** CI can accept the reader after its fixtures pass. The installation requires current matching evidence from the actual operator. Neither event implies organisation-wide maturity.

### 3.1 Patch applications and operating systems — INV, VUL

Generate separate inventory and compliance records for host packages, booted kernel, firmware, security products, images, libraries, optional extensions and test infrastructure. Reconcile automated inventory at least fortnightly and on install or change. Compare running versions to the deployment manifest and vendor support status. Require current vulnerability data and advisories. Surface unsupported components and missing scan coverage explicitly.

Apply the following ML2 timing rules to the relevant asset classes. Use the stricter applicable deadline where classes overlap. Scan means assess for missing fixes, not merely refresh metadata.

| Class | Minimum scan frequency | Maximum interval from vendor release to applicable patch, update or vendor mitigation |
| --- | --- | --- |
| Online services and OS of internet-facing servers or network devices | Daily | 48 hours for a vendor-critical issue **or** a working exploit. Two weeks for vendor non-critical issues with no working exploit. |
| Browsers and extensions, office suites, email clients, PDF software and security products | Weekly | Two weeks |
| Other applications | Fortnightly | One calendar month |
| OS of workstations, internal servers and internal network devices | Fortnightly | One calendar month |

- Use UTC release timestamps. Keep calendar months distinct from fixed day counts. Specify end-of-month handling. An unknown release time or uncertain exploit status requires urgent triage. Never assume a longer deadline because evidence is missing.
- Generate deadline tests just before, exactly at and after the limit. Include a late advisory, a changed exploit status, a missed timer and an outage spanning a maintenance window. Escalate before a deadline is missed. Track overdue work even when a risk exception exists.
- On Debian, verify package index refresh, eligible update selection, installation, restart requirements and the effective version separately. Use a supported periodic APT mechanism. Verify image replacement by immutable digest. A container release does not update the host.
- Require a fresh vulnerability assessment after treatment. Preserve original release, detection, change, effective runtime and verification times. A compensating WAF rule can reduce exposure. Count a vendor mitigation only when the vendor identifies it for the affected version and its effectiveness is evidenced. Keep the underlying patch task visible.
- A customer-managed host, protected IIS backend or external identity service needs its own patch evidence. Mark unevidenced dependencies explicitly.

### 3.2 Multi-factor authentication and administrative privileges — IAM, ADM

- Inventory every human, customer, service, privileged and emergency access path. Include the host console, management UI, API, recovery, local support and any upstream identity service. Generate the applicable MFA obligations separately. Require phishing-resistant MFA for system and workforce online access. For sensitive customer services require MFA and a phishing-resistant option. Cover applicable third-party services and record any provider limitations.
- Provide management through an isolated management network and a hardened administrative environment. Verify jump-server use where ML2 applies. Restrict ordinary and privileged accounts to their intended environments. Limit privileged use of internet, mail and web services to expressly authorised business needs.
- Validate first grants. Disable privilege on systems and applications after 45 days of inactivity. Require revalidation within 12 months for systems, applications and repositories. Generate tests at the time boundaries, including after restart. Apply shorter approved support grants independently.
- Require separate managed secrets per identity, controlled emergency access and auditable rotation. Monitor emergency paths. Verify grants with a synthetic technician, approved target and fixed expiry. Refuse access before the grant, permit the assigned task, disconnect at expiry or revocation and reject reconnection. Identify any other access channel outside the gateway.
- Prove allowed and denied authentication, account changes and privileged activities reach protected central records under the customer's control.

### 3.3 Application control — EXE

Specify runtime execution control for in-scope internet-facing servers and workstations. Include approved executables, libraries, scripts, installers and other applicable execution types across all locations, including temporary, profile and writable areas. Assess Windows-specific types and recommended blocklists on Windows assets.

Require an enforceable policy appropriate to the platform. Test on the actual supported host and container combination using approved and unapproved inert fixtures. Validate policy after changes and at least annually. Verify both outcomes in central logs. Package signatures, pinned images, AppArmor profiles and read-only mounts contribute evidence for different controls. A claim of application control requires a demonstrated runtime decision. Report gaps where the platform cannot enforce the required coverage.

### 3.4 Microsoft Office macros and user application hardening — END

Keep Office, PDF applications and interactive browsers out of a minimal gateway image by default. Confirm absence using inventory and service evidence. Record the scope of any exclusion. Generate separate obligations for management workstations, jump servers and the Chromium test runner. Reassess any installed desktop applications and platform-specific components against the mapped requirements. Cover protected settings, macro restrictions, process creation and central process auditing where applicable. A web content rule cannot demonstrate workstation policy.

### 3.5 Regular backups — REC

Determine recovery point and recovery time objectives with the operator. Back up a coherent set of configuration, rules, application data, approved release references and the means to recover keys. Store protected backups separately from production, restrict read, alteration and deletion, and test both ordinary and non-backup privileged roles. Restore to a clean host in an isolated exercise. Check consistency, service identity, current revocations and required controls before opening traffic. Measure actual recovery time and data loss. A previous image alone cannot recover mutable state.

## 4. Additional hardening for gateways and network appliances

The following engineering requirements extend the baseline. Apply by capability. Where an upstream firewall, host or operator supplies the control, require an independent observation and assign the site obligation.

| Family | Generation requirements and verification |
| --- | --- |
| NET | Maintain explicit ingress, egress and east-west permissions. Restrict forwarding, source trust, management, DNS, time and update channels. Test both address families or prove an unused family is disabled. Compare effective host and container publication with the network matrix before and after restart. |
| CFG | Minimise packages, services, privileged binaries and open interfaces. Remove defaults and isolate service identities. Set restrictive permissions, mandatory access controls, resource limits and mount policies appropriate to the role. Compare running configuration with an independently approved version. |
| ADM | Apply ISM-1863, 2160 and 1774 where scoped. Separate administration from production forwarding. Keep runtime sockets and host management APIs unavailable to public-facing containers. Verify the site administration path and external denial independently. |
| FIL | For WAF deployments apply ISM-1862. Restrict origin access to the WAF and approved management networks. Check public DNS, redirects, headers and errors for origin disclosure. Verify allowed traffic, a harmless policy denial, and absence of the denied request at a healthy synthetic backend. Verify selected egress controls separately. |
| TLS | Verify hostname, chain, trust anchors, lifetime, renewal and approved protocols independently on public and upstream connections. Test failed renewal, wrong fixture identity and replacement without losing intended protection. |
| SUP | Produce an SBOM and licence inventory. For an open-source-only project, review the complete distributed stack, including extensions and indirect dependencies. Record hardware and firmware assumptions separately. Verify update origin, signatures, integrity, version policy, expiry, key rotation and revocation. Reject untrusted, incomplete and explicitly prohibited releases. |
| LOG | Use synchronised timestamps and correlate operator, target, control, action and result. Test encrypted delivery and storage, access separation, bounded local buffering, outage detection, restart and replay. Verify the receiving collector independently. Include approved and attempted gateway flows, intrusion alerts, privileged changes, process and policy events. Restrict access to sensitive audit data. |
| IR | Generate triage, isolation, evidence preservation, notification and recovery exercises. Have the operator verify escalation to its CISO or delegate, ASD and other applicable recipients under the chosen requirements. No live external notification from tests. Record actions and re-test improvements. |
| GOV | Record control ownership, resourcing, training, supplier reviews, risk decisions, legacy retirement and review periods. Generate evidence requests for human decisions. |
| VER | Maintain an independent monitor for stale reports, broken runners and lost coverage. Preserve the last result and its time without carrying a pass across changed software, policy or scope. |

**Operational schedule for selected ISM controls.** For gateways, verify effective security configuration after every configuration change and with no more than six months between periodic checks (ISM-1037). For applicable network devices, check firmware and running configuration against the approved baseline after patching, on anomalies and at least monthly (ISM-2161). Plan and verify at least monthly device restarts where ISM-1801 applies. A container restart does not establish a device restart. Coordinate service continuity and require post-restart evidence. Separate independent assessment obligations are determined by the operator.

**Logging and voluntary sharing.** Forward security logs to the operator’s protected collector, which may be on premises. Separately test that optional community telemetry is off by default, contains only explicitly permitted fields when enabled and cannot impair enforcement. Use synthetic canary values to check exclusion of secrets, cookies, raw requests and customer identifiers. Turning sharing off must leave customer logs intact. Missing central collection remains a site gap.

## 5. Test generation and tool selection

Generate the smallest set of tests that covers every obligation. Retain the four distinct observations of desired, configured, effective and independently observed behaviour. At least one expectation for every mandatory security boundary must come from an independently reviewed policy or fixture. Deriving the expected and actual values from the same configuration cannot demonstrate correctness.

### Required test families

| Applies when | Tests and preferred tools |
| --- | --- |
| Logic, validators or state machines | Unit, boundary, property, negative, idempotency and regression tests. Use xUnit for .NET, pytest for infrastructure orchestration. Inject time and dependency behaviour. Test a deliberately wrong fixture. |
| Configurable infrastructure | Validate schema, defaults, invalid combinations, migrations and reloads. Use Goss, systemctl, journalctl and read-only runtime inspection to verify actual listeners, files, identities, timers and permissions. |
| Network path | Test from the declared source zone against enrolled destinations. Use ss for socket state, dig for DNS, Goss for declared reachability and a protocol client for the transaction. Confirm permitted and forbidden cases. A silent UDP endpoint alone proves neither outcome. |
| HTTP or TLS | Use curl and OpenSSL with certificate identity verification and verification failure treated as a test failure. Assert the correct application response and relevant audit decision. Include contractual error behaviour. |
| Browser-facing service or proxied application | Use Playwright Chromium in an isolated runner with synthetic data and fresh contexts. Assert a meaningful business transaction, assets, authorised login, logout, sessions and expected errors. Compare with the approved reference workflow. Keep secrets and session state out of results. |
| WAF or policy enforcement | Use a deterministic harmless fixture with a specific expected rule identifier, plus an ordinary request. Where compatible, run the approved OWASP CRS go-ftw regression suite in an isolated replica. Verify real enforcement, exceptions and false positives. |
| Dependencies and persistent state | Contract and real-component integration tests. Exercise interrupted writes, duplicate delivery, clock changes, timeout, unavailable dependencies, controlled restart and recovery. Use disposable instances for state-changing tests. |
| Updates and packaging | Generate inventory with Syft, assess supported packages and images with Trivy and check separately for unrecognised software, unsupported components, stale feeds and configuration weaknesses. Use signed artefacts and independent verification. |
| Availability or performance commitments | Use k6 or equivalent under controlled conditions on a replica. Specify concurrency, duration, latency percentiles, errors, capacity, resource ceilings and recovery. Derive limits from the design or leave a named sizing decision. |
| Operator-dependent outcome | Generate a site test, evidence review or exercise. Require responsible reviewer, scope, date, materials checked, deficiencies and revalidation interval. |

Use equivalent open-source tools when needed, documenting what they prove and any missing coverage. Pin runner versions. Keep browsers, build credentials, package analysis tools and high-privilege test services outside the gateway runtime wherever possible. Do not turn a missing tool into a skipped success.

### Test case contract

For each generated test specify ID, requirement IDs, source references, component and role, environment, observation location, preconditions, synthetic fixture, action, expected and prohibited outcomes, reliable control observation, timeout, evidence, cleanup, triggers, maximum evidence age, release consequence and owner. Support machine-readable results, such as JUnit XML plus a sanitised JSON evidence record. Include the run and deployment IDs, policy and image digests, time range, tool version and evidence location.

**Negative test rule.** Confirm the test agent, route and target are live with appropriate positive controls. Require an observation consistent with the intended enforcement point. A DNS outage, dead backend or unrelated error cannot prove a deny policy. Treat missing independent evidence as inconclusive.

**Environment rule.** Build and disposable environments run invasive changes, load, failure and recovery exercises. Commissioning confirms the actual site configuration and communications paths. Production uses bounded, approved non-destructive checks with synthetic identities. Test against explicit inventory. Keep recovery evidence and logs private.

### Worked examples for generated specifications

| Test | Fixture and action | Pass condition and retained evidence |
| --- | --- | --- |
| VUL-01 · E8-ML2-APP-06 / E8-ML2-OS-05 · IT.PRO-06.2 | Simulate a matching urgent update at 09:00 UTC on 1 March. Discover it 19 hours later. Exercise the instant before, at and after the deadline. | Deadline remains 09:00 UTC on 3 March. Verify completion by that time from the effective version or applicable vendor treatment. A downloaded package or a pending reboot alone fails to establish treatment. Preserve release and activation times and recheck output. |
| FIL-01 · ISM-1862 · IT.PRO-18.2 | Use a synthetic backend in a replica. Exercise the permitted WAF path, an enrolled client outside the authorised origin paths, and an authorised management path. Repeat at site commissioning for declared addresses. | Correct proxied response, expected origin denial and approved management behaviour. Match the denial to firewall evidence and confirm origin health. Record only correlation IDs in the public test report. |
| ADM-01 · IT.PRO-05.2 | Issue a short grant to a test technician. Test before approval, during the grant, at expiry, after revoke and after restart. | Only the assigned target is reachable during the grant. Active access ends within the defined bound, reconnection fails and the old grant stays invalid. The collector has matching events. |
| REC-01 · E8-ML2-BAK-04 · IT.PRO-10.3 | Restore a consistent protected set to an empty isolated host. Run network policy tests and the Playwright reference workflow. | Configuration and data match the selected recovery point, revoked privilege stays revoked, approved availability and recovery objectives are met, and ordinary administrators cannot erase the source backup. |
| VER-01 · ISM-1037 | Introduce a harmless configuration change on a replica. Withhold one required verifier and advance the clock beyond the periodic test deadline. | The change triggers an assessment. Missing evidence prevents acceptance, the expired periodic check is escalated and a complete rerun supersedes prior evidence without erasing history. |

## 6. Maintenance, release and evidence rules

1. **Prepare.** Record current working state and compare the candidate with the approved source, supported versions, advisory status, dependency inventory and policy. Do not bless unexplained drift as a new baseline.
2. **Stage.** Use an isolated candidate for configuration, policy, functional and dependency checks. Test a bad signature, interrupted installation, failure to start and loss of update connectivity. Enforce bounded retries, a single updater and recovery after power interruption.
3. **Activate.** Verify actual host version, active process and image identities, network restrictions, certificate identity, enforcement and a representative application workflow. Preserve local operation if optional services disappear. Required access checks must never silently change to permit.
4. **Recover.** On failure, revert only to a compatible, approved release and compatible data. A prohibited release cannot be silently reinstated. If automatic recovery is unsafe, preserve isolation, invoke the documented recovery procedure and alert the operator. Re-run the checks. Record any residual missed patch deadline.
5. **Maintain.** Re-run the relevant checks after boot, changes, policy reload, restoration, identity changes and updates, on anomalies, and at the defined intervals. Set monitoring intervals shorter than the applicable deadlines. Observe missed schedules from outside the dependency being tested. Record support expiry and decommissioning, including removal of routes, access, grants, secrets and data.
6. **Test the verifier.** A known-good fixture must pass, a controlled bad fixture must fail, a missing dependency must produce an error or inconclusive result, and a changed target must invalidate stale evidence. Check test counts and required IDs independently of runner exit status.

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


### Generate a machine-readable evidence register

Store one entry per requirement, asset and control reference. A shared observation can supply several entries by reference. The following synthetic example shows why a vendor release, an installed package and a verified running process require distinct fields. Expand identifiers to include the deployment and domain when reused across sites.

```json
{
  "requirement": "REQ-VUL-01",
  "control": "E8-ML2-OS-05",
  "edition": "2023-11",
  "asset": "fixture-host-01",
  "test": "VUL-01",
  "owner": "Site operations",
  "releasedUtc": "2026-03-01T09:00:00Z",
  "dueUtc": "2026-03-03T09:00:00Z",
  "installedUtc": "2026-03-02T06:20:00Z",
  "effectiveUtc": null,
  "observedUtc": "2026-03-03T09:01:00Z",
  "observed": "Previous kernel still active. Restart pending.",
  "outcome": "Failed",
  "evidence": "fixture-run-17/boot-state",
  "nextAction": "Escalate overdue activation, perform approved recovery and verify again."
}
```

### Keep three decisions separate

| Decision | Required evidence |
| --- | --- |
| Build ready | All applicable product requirements have current passing tests for the release. Release provenance, licences, required scans, regression and recovery tests are complete. Site responsibilities are documented. |
| Site ready | Product and site evidence covers the selected deployment, including the host, isolation, protected origins, management access, collector, restoration and retained site controls. Declare residual gaps, approved exceptions and scope. A site cannot inherit a pass from an unrelated installation. |
| Assessment | The accountable assessor reviews control coverage and sustained operation across the defined population and period. Keep formal assessment decisions separate from individual test results. |

Record each completed test as `Passed`, `Failed`, `Error`, `Inconclusive`, `Skipped`, `Expired` or `NotApplicable`. Allow only current passes to satisfy mandatory tests. A justified scope exclusion removes the obligation from that specific gate and stays in the register. Record explicit exceptions separately from results. Also show availability, enforcement, vulnerability, configuration, recovery and evidence freshness independently.

For E8, present coverage and gaps per strategy to the assessor. For enterprise IT, maintain separate action-by-domain assessment fields for not assessed, not effective, partially effective and fully effective. Leave them unassessed until reviewed. Use the [assessment evidence guide](https://www.cyber.gov.au/essentials/publication/assessment-evidence-guide-for-enterprise-it) and [E8 assessment process](https://www.cyber.gov.au/publication/essential-eight-assessment-process-guide). Record scope, observations, dates, coverage, uncertainty and assessor rationale. Do not convert a test percentage into either rating.

## 7. Maintaining the guidance

At specification generation and before each baseline release, check the pinned references for updates. The proposed routine is a monthly review plus immediate triage of urgent vendor and ASD advisories. Compare [ASD's machine-readable enterprise IT releases](https://www.cyber.gov.au/e4eit/oscal) with the approved version and review E8 and ISM changes separately. Record the reviewer, effective date, new, changed and retired IDs, impacted products and test deltas. Require review before a new baseline takes effect. Keep earlier evidence linked to the edition under which it was gathered.

For special-purpose tooling, review [Debian APT timers](https://wiki.debian.org/PeriodicUpdates), [Debian file trust](https://manpages.debian.org/trixie/fapolicyd/fapolicyd.conf.5.en.html), [WebAuthn configuration](https://www.keycloak.org/docs/latest/server_admin/), [managed endpoint controls](https://learn.microsoft.com/en-us/windows/security/operating-system-security/virus-and-threat-protection/attack-surface-reduction-rules) and [backup retention](https://restic.readthedocs.io/en/stable/060_forget.html) for the versions in use.

Validate that every source entry has a disposition, every applicable requirement has a test or evidence task, every mandatory test has a result for the correct scope, and every exception has a review date. Check IDs, duplicated or orphaned requirements, broken references, expired evidence and removed capabilities. A missing source or incomplete mapping creates a visible gap. Preserve the last verified baseline during a publishing outage.

## 8. Management portal and offline documentation

Every network appliance must ship a private management portal, version-matched documentation and a recovery guide usable without the running appliance. Generate these deliverables even for a single service or a product with no native web UI. Use the product name and actual capabilities from the design. A product may extend the tasks and tests below. Reuse matching IDs in an existing product plan and preserve its extra assertions.

### Administration boundary

- Deliver the portal and appliance in one installation. The default is a separate unprivileged NGINX container in the same Compose project. Use a pinned Hugo builder to render Markdown and validated inventory data to static HTML during provisioning. The builder exits after validation. Serve a read-only site with bundled assets. For other deployment models specify an equivalent isolated service with the same tests.
- Bind HTTPS explicitly to the dedicated management address. Where a dedicated address is unavailable, bind to loopback behind the approved management tunnel. Never fall back to wildcard port publication. Enforce the approved jump path, phishing-resistant authentication and destination authorisation. Check both IP families and every applicable customer network boundary against ISM-1863 and ISM-2160.
- Link to existing private consoles or use explicitly configured management virtual hosts. Scope cookies, redirects, headers and persistent connections per application. Keep administration off public and ordinary user listeners. Reject arbitrary proxy destinations. Hiding a menu item does not enforce access.
- The portal needs no runtime socket, privileged host mount, control over service lifecycles or application data access. Grant only the specific management connections required. Loss of the portal must leave the appliance operational. Loss of the managed service must leave the guides accessible. Keep a separately accessible recovery copy for loss of the host or identity service.
- Display installed versions and inventory generation time. Only display live health when the design provides a verified live source. Specify any state-changing administration API separately, with its own authorisation, auditing and testing.

### Content contract

Provide the following destinations on the landing page. Include working examples using synthetic values. Write procedures with prerequisites, required role, exact steps, expected result, verification, likely failures and recovery or undo instructions.

1. **Get started.** Cover installation, finding the management address, certificate trust, administrator enrolment and the first successful product-specific operation. Include an independent check of the intended control or service outcome. Supply first-access instructions with the installer so access never depends on reading the portal first.
2. **Configure the system.** List supported settings with source of truth, owner, defaults, constraints, precedence, secret handling, reload or restart behaviour and persistence after redeployment. Demonstrate a change, validation, activation and rollback. Cover networking, identity, certificates, logging, updates, backup and optional telemetry as applicable.
3. **How the appliance works.** Generate an implementation overview from the deployed components. Include a topology diagram, trust boundaries, dependencies, configuration ownership, data and management paths, update flow and logs. Trace a successful operation and a rejected or failed operation to their evidence. Link each component to its local guides and upstream references.
4. **Installed applications.** Include every independently managed installed application, service, rules package and extension exactly once. Keep transitive library inventory in the SBOM. Each entry shows name, version, purpose, dependencies and the five destinations below.
5. **Troubleshooting and recovery.** Include health checks, common symptoms, log locations, support contacts, certificate and identity failures, failed configuration reload, restoration to an approved release and post-recovery checks. Document approved emergency access without exposing a public fallback.

| Component destination | Minimum content |
| --- | --- |
| Administration | Link to the authorised native console. For a headless component link to a local CLI, API or file-based procedure labelled with the actual mechanism. |
| Developer | Integration points, configuration schema, interfaces, extensions, local build and test procedures. |
| Operations | Lifecycle, dependencies, health, log interpretation, maintenance, updates, permissions, backup and restoration. |
| How-to | Worked tasks for that component, including expected results and reversal steps. |
| Upstream documentation | Link to the installed version when available. Identify external or latest-only references. For an internal component without an upstream site, link to its maintained product documentation. |

All essential procedures must work offline. Check external links separately when connected. Bundle only original or redistribution-permitted content. Keep Markdown, templates, schemas, synthetic fixtures and tests in the MIT project. Keep site inventory, management addresses and deployment evidence private.

### Implementation work orders

Assign each task to the implementing agent. Apply the common evidence contract to each test below. Record the product release, site revision and inventory digest together. The site operator supplies approved management origins and the identity integration. The independent operator owns the final walkthrough.

| ID | Deliverable and required change | Acceptance |
| --- | --- | --- |
| TASK-PORT-01 | Create the inventory adapter and schema in `portal/data/` and `portal/schema/`. Join approved management settings with verified installation results. | PORT-01, PORT-06 |
| TASK-PORT-02 | Implement the shared layout, product pages and per-component Markdown in `portal/content/`. Bundle local assets and validate internal links. | PORT-02, PORT-07 |
| TASK-PORT-03 | Package the isolated management service, private routes, TLS and identity integration in the installer. | PORT-03, PORT-04, PORT-05 |
| TASK-PORT-04 | Implement the versioned build, validation, activation and rollback hook. Reconcile removed routes independently. | PORT-01, PORT-06 |
| TASK-PORT-05 | Package the bootstrap notes and recovery bundle separately from the live portal. Test reading the bundle on a clean offline workstation. | PORT-02, PORT-05, PORT-07 |
| TASK-PORT-06 | Implement browser, network, isolation and release checks. Include the builder inputs, generated HTML, assets, management image and routes in SEC-01 through SEC-06. | PORT-01 through PORT-07 |

**Inventory contract.** Require stable ID, name, installed version, purpose, dependencies, administration kind and destination, local developer, operations and how-to paths, and documentation reference. Store inventory timestamp and release ID on the enclosing manifest. Permit only declared fields. Require unique IDs, approved HTTPS management origins and safe site-relative local paths. Reject credentials, tokens, query strings, unsafe schemes, path traversal, unknown destinations and missing files. Escape inventory labels. Exclude secrets, raw configuration and audit records from generated pages, search indexes, downloadable bundles and build logs.

**Lifecycle.** Rebuild on installation, configuration or documentation change, extension addition or removal, upgrade and rollback. Stage and validate the candidate before switching the published version atomically. On failure retain the last verified documentation, show its revision and alert the operator. Revoke obsolete access immediately even when rendering fails. Re-evaluate route permissions against current policy during rollback. Never restore revoked access from an old menu.

### Mandatory portal tests

Run PORT-01 through PORT-06 on a disposable candidate before pilot acceptance. Repeat non-disruptive checks at commissioning and after management changes. Require PORT-07 before supported release and after substantial workflow changes. Adapt fixtures to the product while retaining the outcome.

| ID | Exercise | Required evidence |
| --- | --- | --- |
| PORT-01 | Install, update, remove and roll back a fixture component. Include a headless service. | Independent inventory comparison shows exact membership, versions and working administration destinations. No removed route remains active. |
| PORT-02 | Disconnect internet access. Use Playwright Chromium to follow every local destination and check assets. Open the recovery copy with the appliance stopped. | Link report shows complete local content and no required external requests. The offline copy contains first-access and recovery instructions. |
| PORT-03 | Check management and ordinary clients, management hostnames on service listeners, published container ports and enabled IP families before and after restart. | Only the approved management path succeeds. Independent observations confirm denial elsewhere, including direct access to private consoles. |
| PORT-04 | Open each native console through the menu and directly as an authorised and an unauthorised identity. | Destination permissions hold independently, cookies and redirects stay scoped, and no secrets appear in output. |
| PORT-05 | Stop the portal and repeat representative appliance operations. Restore it, stop the primary service and read the recovery guide. | Expected service behaviour is unchanged in the first case. The private guide remains readable in the second. |
| PORT-06 | Build separate candidates with invalid metadata, an unapproved link, a missing guide and a synthetic secret. Remove a component during a failed build. | Each invalid build is rejected, an alert is recorded, prior documentation remains available and removed access stays revoked. |
| PORT-07 | An independent operator follows only the shipped material to commission a fixture, confirm normal operation, change a setting, verify and undo it. | The operator records each result. Missing instructions become assigned documentation defects and the affected steps are repeated. |

Tool references — [Hugo data sources](https://gohugo.io/content-management/data-sources/), [NGINX static hosting and proxying](https://nginx.org/en/docs/beginners_guide.html) and [Docker port publishing](https://docs.docker.com/engine/network/port-publishing/).

