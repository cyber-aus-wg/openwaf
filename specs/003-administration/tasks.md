# 003 · Secure administration and documentation · Implementation tasks

OpenWAF · 21 December 2026 · Management and identity engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

Use the [specification](spec.md) and [plan](plan.md). Paths are proposed targets relative to the repository root. Track tasks by feature and local task number. Only tasks marked `[P]` may proceed together within a phase once their inputs exist. Each story can start against the shared examples. Use real producer output before signing off.

## 1. Interfaces and test data

- [ ] T001 Confirm the Wave 0 contract with the supplying teams. Record versions, assumptions and independently reviewed results in `tests/administration/contracts/`. Use the read-only WebAssembly client with the root shared assembly and local guides. Private NGINX, Authelia and each native interface enforce access. No custom API is required.
- [ ] T002 [P] Create the positive fixtures in `tests/administration/fixtures/valid/` using a safe inventory projection, valid and expired grants, role changes and an offline guide set.
- [ ] T003 [P] Create separate negative fixtures in `tests/administration/fixtures/invalid/` covering a duplicate component, unsafe link, expired session, stale menu and missing guide.
- [ ] T004 Connect the fixture suites to the shared local and CI commands. Show that incorrect inputs fail for the expected reason. Observe private browser and direct requests, the external denied path, destination authorisation, rendered assets and a separate recovery copy. Confirm no public origin or control access.

## 2. Build by story

Phase 3 work can start as soon as its listed dependencies exist. Complete the relevant work orders before closing each story. The story check here covers the functional slice.

### US1 · Sign in and lose access when permission ends

- [ ] T005 [US1] Write failing assertions under `tests/administration/us1/` for `FR-003-01`, `FR-003-02`, `FR-003-03`. Cover `PORT-03`, `PORT-04`, `IDENTITY-01`. Use ordinary, approved, expired and revoked fixture identities on private and ordinary paths.
- [ ] T006 [US1] `deploy/identity/` — Configure Authelia, controlled recovery, sign-in, session and storage policy. Validate virtual authenticator and role cases in an isolated browser.
- [ ] T007 [US1] `deploy/management/` — TASK-PORT-03. Build the separate TLS service and authorised private routes. Verify sign-in loops, redirects, destination roles, origin isolation and port exposure with 001.
- [ ] T008 [US1] `tests/administration/access/` — Verify independently that loss of 003 does not disable 002. Test session termination at every actual enforcement point including the native Grafana destination.
- [ ] T009 [US1] Check SC-003-01. Use Playwright Chromium, curl, TLS checks, server access decisions, current role records and independently received authentication events. Store the redacted run and failure history under the feature evidence reference.

### US2 · Discover installed software and its procedures

- [ ] T010 [US2] Write failing assertions under `tests/administration/us2/` for `FR-003-04`, `FR-003-05`, `FR-003-06`. Cover `PORT-01`, `PORT-06`, `PORT-02`, `UI-01`. Use a fixture release with a changed version, a removed application and a malformed new entry.
- [ ] T011 [US2] `portal/schema/`, `portal/data/` — TASK-PORT-01. Define strict inventory projection and fixtures. Compare against actual installation results. Reject synthetic secrets even in search and build output.
- [ ] T012 [US2] `src/CyberAus.OpenWAF.Web/`, `portal/content/` — TASK-PORT-02. Implement the menu, root portable types, MudBlazor theme, component pages and Hugo build. Validate the final artwork and external link labelling.
- [ ] T013 [US2] `portal/` — TASK-PORT-04. Stage the versioned output and routes for 005. Test atomic publication, rollback and revocation despite failed generation.
- [ ] T014 [US2] Check SC-003-02. Compare the release and inventory digests to the rendered entries. Test local paths offline and versioned external references separately when connected. Store the redacted run and failure history under the feature evidence reference.

### US3 · Commission and recover using published material

- [ ] T015 [US3] Write failing assertions under `tests/administration/us3/` for `FR-003-07`, `FR-003-08`, `FR-003-09`. Cover `PORT-02`, `PORT-05`, `PORT-07`, `ENDPOINT-01`. An independent operator starts with the installer notes and an offline workstation.
- [ ] T016 [US3] `portal/recovery/` — TASK-PORT-05. Package pre-installation and recovery material separately and validate on a clean offline workstation.
- [ ] T017 [US3] `tests/administration/` — TASK-PORT-06. Automate PORT-01 through PORT-07 and the UI matrix, run the independent walkthrough and pass the built assets to 005 for release checks.
- [ ] T018 [US3] Check SC-003-03. Stop each service independently in the replica. Restore it before the next case. Capture the operator record and repeat every affected step after documentation fixes. Store the redacted run and failure history under the feature evidence reference.

## 3. Control implementation and operator verification

Use the order IDs for cross-feature dependencies. Each order binds a product or integration deliverable, customer work and an independently checkable result. For an external control, implement the evidence intake and verify the site outcome separately. A fixture alone cannot satisfy the site obligation. Store evidence under the protected deployment and run prefix. A filename below is the evidence leaf.

### IAM-10 · Create the authentication path register

FR-003-01 · Identity engineer · Depends on `INV-10`.

**Statement references** — `E8-ML2-MFA-01`, `E8-ML2-MFA-02`, `E8-ML2-MFA-03`, `E8-ML2-MFA-04`, `E8-ML2-MFA-05`, `E8-ML2-MFA-06`, `E8-ML2-MFA-07`, `E8-ML2-MFA-08`

- [ ] T019 [US1] IAM-10 · `config/access-paths.yaml`, `tests/access-coverage` — Declare each UI, API, console, remote support, local recovery and provider login. Record user class, data sensitivity, provider, MFA requirement, permitted assurance method and enforcement point. Compare paths against routes and identity configuration. Classify workloads separately from humans.
- [ ] T020 [US1] IAM-10 · Site identity owner — Include staff and customers using first- and third-party services. Record provider evidence of MFA for sensitive services and its availability on third-party non-sensitive services. Approve recovery paths explicitly.
- [ ] T021 [US1] TEST-IAM-10 · Use JSON Schema and route manifest comparison. Introduce a local login without a policy and an undeclared API route. Both fail coverage. Verify one test per applicable user class and service combination, including ordinary users. Save `authentication-coverage.json`. Onboarding, route or provider changes and monthly reconciliation.

**Failure response** — Refuse unverified access. Keep policy changes reversible through an independent emergency channel. Revoke temporary test identities and verify removal.

### END-10 · Classify installed user software by asset

FR-003-09 · Platform engineer · Depends on `INV-10`.

**Statement references** — `E8-ML2-MAC-01`, `E8-ML2-MAC-02`, `E8-ML2-MAC-03`, `E8-ML2-MAC-04`, `E8-ML2-MAC-05`, `E8-ML2-USR-01`, `E8-ML2-USR-02`, `E8-ML2-USR-03`, `E8-ML2-USR-04`, `E8-ML2-USR-05`, `E8-ML2-USR-06`, `E8-ML2-USR-07`, `E8-ML2-USR-08`, `E8-ML2-USR-09`, `E8-ML2-USR-10`, `E8-ML2-USR-11`, `E8-ML2-USR-12`, `E8-ML2-USR-13`, `E8-ML2-USR-14`

- [ ] T022 [US3] END-10 · `policies/image-content.yaml`, `tools/classify-endpoints` — Block interactive browser, Office and PDF packages in the minimal gateway release using the SBOM and installed-package check. Run Chromium in a separate test image. For each software family generate an installed, absent-with-evidence or unknown result per asset.
- [ ] T023 [US3] END-10 · Endpoint owner — Inventory administrative workstations, jump hosts, CI workers and customer endpoints independently. Route installed families to their policy tasks. Associate any exclusion with that asset, build and inventory date.
- [ ] T024 [US3] TEST-END-10 · Use Syft, package inventory and endpoint register. A clean gateway fixture supports an appliance-only absence finding. Adding a PDF reader opens the PDF policy task. Missing workstation inventory remains unknown. The Chromium runner is assessed separately. Save `software-applicability.json`. Per build, deployment and inventory change.

**Failure response** — Reapply the last approved managed policy and isolate any endpoint whose effective settings cannot be confirmed. Refresh its individual evidence.

### IAM-11 · Require phishing-resistant sign-in for human system access

FR-003-02 · Identity engineer · Depends on `IAM-10`.

**Statement references** — `E8-ML2-MFA-01`, `E8-ML2-MFA-02`, `E8-ML2-MFA-03`, `E8-ML2-MFA-04`, `E8-ML2-MFA-05`, `E8-ML2-MFA-07`, `E8-ML2-MFA-08`, `E8-ML2-MFA-09`, `E8-ML2-MFA-10`, `E8-ML2-MFA-12`

- [ ] T025 [US1] IAM-11 · `deploy/identity/authelia/`, `tests/administration/sign-in/` — Use local Authelia and the private NGINX authorisation endpoint. Require password and WebAuthn with user verification. Require equivalent verified MFA for human console, jump-host, direct and recovery paths. For Grafana require authorisation code with PKCE, an exact redirect, assurance and role checks. Validate issuer, audience, lifetime and assurance server-side. Never place client secrets in WebAssembly. Enforce a current grant at each privileged destination, including any future API.
- [ ] T026 [US1] IAM-11 · Site identity owner — Enrol separate authenticators for recovery, map approved issuers and obtain actual policy and event samples from external providers. Do not silently accept password-only fallback.
- [ ] T027 [US1] TEST-IAM-11 · Use Playwright Chromium, test identity provider and API client. In isolated Chromium use a virtual authenticator with the test Authelia service. Verify password plus WebAuthn with user verification. Refuse password alone, disabled factors, missing verification, wrong issuer or role and expired or revoked access. Repeat at Grafana and all enabled direct paths. Import actual host-login evidence. Save `sign-in-results.json`. Each identity policy change, build and commissioning.

**Failure response** — Refuse unverified access. Keep policy changes reversible through an independent emergency channel. Revoke temporary test identities and verify removal.

### IAM-12 · Enforce customer MFA for sensitive online services

FR-003-02 · Application engineer · Depends on `IAM-10`.

**Statement references** — `E8-ML2-MFA-06`, `E8-ML2-MFA-09`, `E8-ML2-MFA-11`

- [ ] T028 [US1] IAM-12 · `commissioning/customer-access.yaml`, `tests/administration/customer-access/` — Classify customer-facing authentication in each protected application. Supply a commissioning check and an evidence importer. The application owner enforces MFA before access to sensitive data, offers a phishing-resistant option and verifies recovery at equivalent assurance. OpenWAF must preserve these decisions. Do not introduce an appliance customer identity service.
- [ ] T029 [US1] IAM-12 · Site identity owner — Confirm enrolment, recovery and support handling with a synthetic customer. For a separately operated application collect its provider-side policy and tested result.
- [ ] T030 [US1] TEST-IAM-12 · Use Playwright Chromium and API client. Verify password-only access is denied, a customer can enrol and use the phishing-resistant option, and recovery cannot restore sensitive access at a weaker assurance level. Save `customer-mfa.json`. Before publishing a sensitive flow and after login changes.

**Failure response** — Refuse unverified access. Keep policy changes reversible through an independent emergency channel. Revoke temporary test identities and verify removal.

### ADM-10 · Enforce privileged access leases

FR-003-03 · Application engineer · Depends on `IAM-10`.

**Statement references** — `E8-ML2-ADM-01`, `E8-ML2-ADM-02`, `E8-ML2-ADM-03`

- [ ] T031 [US1] ADM-10 · `config/grants.schema.json`, `tests/grant-lifecycle` — Persist actor, approver, scope, approval, last privileged use, revalidation and revocation times. Check authorisation before each privileged action. Check the current grant at the enforcement point, including active API sessions. Use approval as the inactivity anchor until first use. Disable system and application privilege at 45 days idle and all grants including repositories at 12 months without revalidation. Honour shorter grants first. Sweep every 5 minutes for stale assignments and terminate active time-limited sessions at their expiry.
- [ ] T032 [US1] ADM-10 · Site access owner — Connect the authoritative group or grant store. Name an approver, restrict scopes and set the permitted support duration. Track access outside the gateway.
- [ ] T033 [US1] TEST-ADM-10 · Use xUnit or pytest clock and session fixtures. Use a fake clock at each threshold minus one second, exactly on it and just after. Refuse unapproved grants. Ordinary login does not reset inactivity. Force revocation and restart during a short session. No new privileged operation succeeds after revocation or expiry. Save `grant-transitions.json`. At authorisation, on grant change, scheduled reconciliation and restart.

**Failure response** — Refuse unverified access. Keep policy changes reversible through an independent emergency channel. Revoke temporary test identities and verify removal.

### ADM-11 · Separate administration from normal use

FR-003-01 · Site network administrator · Depends on `IAM-10`.

**Statement references** — `E8-ML2-ADM-04`, `E8-ML2-ADM-05`, `E8-ML2-ADM-06`, `E8-ML2-ADM-07`, `E8-ML2-ADM-08`, `E8-ML2-ADM-09`, `E8-ML2-ADM-10`, `E8-ML2-ADM-11`

- [ ] T034 [US1] ADM-11 · `deploy/management/`, `commissioning/admin-paths.yaml` — Bind management listeners to the management network only. Restrict management ingress to the approved jump server path and require a dedicated administrative identity. Supply a matrix of permitted sources, destinations, ports and roles. Deny general email, web and internet privileges to admin accounts. Scope approved online exceptions by service.
- [ ] T035 [US1] ADM-11 · Site access owner — Provision a hardened privileged environment independent of ordinary user hosts, with separate accounts. Apply sign-in restrictions in both directions including the documented local-admin scope. Restrict egress at the enforcement point.
- [ ] T036 [US1] TEST-ADM-11 · Use Goss, HTTPS client and site policy export. From named test locations prove only the authorised admin and jump path can perform a harmless read. Verify refusal for an ordinary account, direct public path and non-approved web destination. Collect effective network, host placement and account policies. Save `management-paths.json`. At commissioning and on network, identity or role change.

**Failure response** — Refuse unverified access. Keep policy changes reversible through an independent emergency channel. Revoke temporary test identities and verify removal.

### ADM-12 · Provision and rotate service and recovery credentials

FR-003-03 · Site identity administrator · Depends on `IAM-10`.

**Statement references** — `E8-ML2-ADM-12`

- [ ] T037 [US1] ADM-12 · `deploy/credentials/`, `runbooks/recover-access.md` — Replace defaults during commissioning. Provision long, unique generated credentials for service, local administrator and emergency identities via a protected store. Reference secret IDs at runtime. Use per-service identities with minimum access. Emit only identifier, owner, rotation date and success status.
- [ ] T038 [US1] ADM-12 · Site access owner — Assign emergency custodians, test offline recovery in isolation, rotate after use and revoke prior access. Keep recovery material independent of the production host.
- [ ] T039 [US1] TEST-ADM-12 · Use Credential store test adapter and synthetic service. Rotate the test credential. The prior credential is refused, the service continues with its replacement and neither value appears in logs, source, image history or evidence. Save `credential-rotation.json`. On provisioning, scheduled rotation, recovery use and role removal.

**Failure response** — Refuse unverified access. Keep policy changes reversible through an independent emergency channel. Revoke temporary test identities and verify removal.

### MAC-10 · Apply managed Office macro settings

FR-003-09 · Endpoint administrator · Depends on `END-10`.

**Statement references** — `E8-ML2-MAC-01`, `E8-ML2-MAC-02`, `E8-ML2-MAC-03`, `E8-ML2-MAC-04`, `E8-ML2-MAC-05`

- [ ] T040 [US3] MAC-10 · `commissioning/office-macros.yaml`, `tests/office-policy` — Define five imported results per Office application and user group. Require an effective policy export, representative device, time, policy version and a locked-settings check. Keep registry branch and policy names specific to the installed Office edition.
- [ ] T041 [US3] MAC-10 · Endpoint owner — Use managed Office policy to disable macros by default. Restrict exceptions to an approved group with a recorded business need. Block internet-origin macros, enable antivirus scanning of macro content, prevent macro calls to Win32 APIs and lock the settings against user changes.
- [ ] T042 [US3] TEST-MAC-10 · Use Managed policy export and benign document fixtures. Compare effective policy for ordinary and approved test users. Use an inert signed training document and an internet-labelled copy. Validate the ordinary-user denial, continued internet restriction for approved users, scan and API policies, and inability to change them. Any missing setting remains open. Save `office-macro-policy.json`. At enrolment, on policy change and at each exception review.

**Failure response** — Reapply the last approved managed policy and isolate any endpoint whose effective settings cannot be confirmed. Refresh its individual evidence.

### USR-10 · Apply managed browser policy

FR-003-09 · Endpoint administrator · Depends on `END-10`.

**Statement references** — `E8-ML2-USR-01`, `E8-ML2-USR-02`, `E8-ML2-USR-03`, `E8-ML2-USR-04`, `E8-ML2-USR-05`

- [ ] T043 [US3] USR-10 · `commissioning/browser-baseline.yaml`, `tests/browser-policy` — Version the browser settings baseline by platform and browser release. Record both ASD and vendor settings, resolve conflicts to the stricter value, and ingest the effective managed policy. Check the actual managed installation separately from Playwright automation.
- [ ] T044 [US3] USR-10 · Endpoint owner — Disable or remove Internet Explorer 11. Disable browser processing of internet Java content. Enforce managed advertisement filtering and lock security settings. Assess Chromium runners according to their role.
- [ ] T045 [US3] TEST-USR-10 · Use Browser policy export and isolated managed browser. Check managed policy, a synthetic blocked advertising resource, an allowed control resource, absence of Java plugin capability and policy persistence after user changes and restart. Missing policy evidence fails the applicable check. Save `browser-policy.json`. At browser update, baseline change and commissioning.

**Failure response** — Reapply the last approved managed policy and isolate any endpoint whose effective settings cannot be confirmed. Refresh its individual evidence.

### USR-11 · Enforce Office and PDF application restrictions

FR-003-09 · Endpoint administrator · Depends on `END-10`.

**Statement references** — `E8-ML2-USR-06`, `E8-ML2-USR-07`, `E8-ML2-USR-08`, `E8-ML2-USR-09`, `E8-ML2-USR-10`, `E8-ML2-USR-11`, `E8-ML2-USR-12`, `E8-ML2-USR-13`, `E8-ML2-USR-14`

- [ ] T046 [US3] USR-11 · `commissioning/document-apps.yaml`, `tests/document-policy` — Model required outcomes by installed suite, PDF reader and version. Include setting ID, enforcement state, lock state, exported value and the stricter applicable ASD or vendor setting. Treat unsupported capabilities as gaps.
- [ ] T047 [US3] USR-11 · Endpoint owner — Enable managed prevention of Office child processes, executable creation and code injection, and disable OLE package activation. Prevent PDF reader child processes. Apply supported endpoint controls in block mode. Protect policy from user changes. Verify the exact reader is covered.
- [ ] T048 [US3] TEST-USR-11 · Use Effective policy export and synthetic document tests. Validate an effective policy export per software family. Demonstrate that ordinary documents still open and settings remain locked. Feed the importer a missing OLE policy, an audit-only rule and a mismatched reader version. Each causes a separate failure. Save `document-policy.json`. On install, software update or policy change.

**Failure response** — Reapply the last approved managed policy and isolate any endpoint whose effective settings cannot be confirmed. Refresh its individual evidence.

## 4. Integration, portal and operations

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
- [ ] T051 Review all applicable [matrix rows](../control-matrix.json) with the designated owners. Implement and verify the product duties. Register operator evidence, unsupported paths, treatment, recheck and any time-limited exceptions separately.

## 5. Final candidate and handoff

005 coordinates one decision for the candidate. Each implementing agent must complete the following work on its contribution after the final change, repair findings and provide evidence to 005.

- [ ] T052 SEC-01 · Freeze the candidate from a clean build. Produce `release-manifest.json` and a per-platform SBOM covering images, rules, extensions, portal, generated guides, installer, updater and recovery assets.
- [ ] T053 SEC-02 · Check source, configuration generation, secrets and direct and transitive dependencies. Include packaged browser code and the authorisation, error and redaction paths.
- [ ] T054 SEC-03 · Scan the exact shipped images and rendered deployment. Check host coverage, actual privileges, mounts, listeners, origin restrictions, logging and enforcement on an isolated installation.
- [ ] T055 SEC-04 · Track every confirmed finding to the affected component and owner. Repair the source, dependency, image, rule or configuration. Remove or replace affected functionality where appropriate. Preserve evidence of the original problem.
- [ ] T056 SEC-05 · Add a regression assertion, rebuild from versioned inputs, regenerate the inventory and rescan. Repeat functional, security, update, isolation and recovery checks. Match each correction to evidence on the new candidate.
- [ ] T057 SEC-06 · Require matching local and CI decisions. Prove that stale data, failed or missing checks, changed digests and unresolved findings stop automatic promotion. Promote only the verified candidate and compare deployed digests with approved ones.
- [ ] T058 Complete [the review](checklist.md). Maintain `specs/003-administration/handoff-003.md` throughout and finalise it after implementation with actual revisions, commands, observations, residual gaps, site actions and rollback steps. Leave unexecuted checks open.
