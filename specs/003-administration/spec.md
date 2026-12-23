# 003 · Secure administration and documentation · Specification

OpenWAF · 21 December 2026 · Management and identity engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

## Outcome and scope

An authorised operator can commission a protected site, find each installed component and recover it with only the supplied material.

Own the isolated management endpoint, sign-in, role and lease enforcement, installation menu, offline manuals and recovery copy. No provider sessions in this release. Keep site endpoint controls distinct from gateway behaviour.

The source is the 21 December 2026 OpenWAF design, sections “Feature Decomposition”, “Functional requirements” (003), “Runtime requirements” and “Test requirements”. [Local principles](constitution-part.md) apply. Story priorities order development within this feature. They do not waive any release gate.

## User stories

### US1 · Sign in and lose access when permission ends · P1

Every management endpoint needs a verifiable boundary before it is exposed.

**Independent test** — Use ordinary, approved, expired and revoked fixture identities on private and ordinary paths.


| Given | When | Then |
| --- | --- | --- |
| A valid administrator with a verified second factor | the administrator follows a native link | the destination checks the approved role and records the real actor |
| An active privileged session | approval expires or is revoked | access terminates and a restart or direct URL does not restore the grant |


**SC-003-01** — Allow only currently approved administrators. Deny each invalid factor, destination, expired grant and revoked session including direct access. The result requires every applicable expected observation for `PORT-03`, `PORT-04`, `IDENTITY-01`.

### US2 · Discover installed software and its procedures · P2

The operator needs the approved route and version-matched instructions even with no internet access.

**Independent test** — Use a fixture release with a changed version, a removed application and a malformed new entry.


| Given | When | Then |
| --- | --- | --- |
| Installed software with and without a web interface | the portal is generated | the menu lists each managed application once with its correct administration method and guides |
| A component has been removed | generation of the replacement fails | the previous guide is visibly versioned, the operator is alerted and the removed route remains revoked |


**SC-003-02** — Match every managed component exactly once. Require working local guides and no page overflow at all specified viewport widths. The result requires every applicable expected observation for `PORT-01`, `PORT-06`, `PORT-02`, `UI-01`.

### US3 · Commission and recover using published material · P3

Loss of the portal must leave a usable recovery procedure.

**Independent test** — An independent operator starts with the installer notes and an offline workstation.


| Given | When | Then |
| --- | --- | --- |
| WebAssembly does not load | the operator opens the local guide directly | the private guide is readable under normal access control |
| The host is unavailable | the operator opens the separate recovery copy | the documented recovery route remains usable without opening management publicly |


**SC-003-03** — An independent operator completes commissioning, change, undo and recovery from published material. No missing endpoint evidence counts as a pass. The result requires every applicable expected observation for `PORT-02`, `PORT-05`, `PORT-07`, `ENDPOINT-01`.

## Functional requirements

Each row is mandatory in its applicable profile. The work items have independent operator and verification tasks in [the backlog](tasks.md).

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


## Information exchanged

| Concept | Required fields | Responsibility |
| --- | --- | --- |
| Inventory and installed component | Observation time, component ID, name, purpose, version, digest where applicable, source, support status and management metadata | 001 reconciles actual components with the release. 003 projects managed entries into the portal. |
| Access grant | Actor, approver, target and scope, approval, last use, revalidation, expiry and revocation | 003 checks the grant on privileged actions and records changes through 004. |
| Portal entry | Component ID, name, version, purpose, management method and destination, three local guide paths and upstream documentation link | 003 produces one entry per installed managed component from sanitised inventory. |


## Edge cases and acceptance

Include a duplicate component, unsafe link, expired session, stale menu and missing guide. Verify a positive control before interpreting a negative response. Observe private browser and direct requests, the external denied path, destination authorisation, rendered assets and a separate recovery copy. Confirm no public origin or control access. Follow the [test contract](../acceptance.md) for timing, evidence, cleanup and failure classification. Feature checks supplement the original P0 and P1 families. Record them against the associated requirement.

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


## Control acceptance links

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


## Portal work orders

| Order | 003 responsibility | Acceptance |
| --- | --- | --- |
| TASK-PORT-01 | Validate the installation inventory and create one sanitised entry per managed component. Reject duplicate IDs, missing versions, unsafe links and secret-bearing input. | PORT-01, PORT-06 |
| TASK-PORT-02 | Build the responsive MudBlazor menu and Hugo guides. Bundle local assets and apply the same approved colours. | PORT-02, PORT-07 |
| TASK-PORT-03 | Package the unprivileged management NGINX service, private routes and Compose fragment. | PORT-03, PORT-04, PORT-05 |
| TASK-PORT-04 | Regenerate on installation, upgrade, removal, reconfiguration, documentation change and rollback. Check local links, destinations and revisions before switching the portal and routes together. | PORT-01, PORT-06 |
| TASK-PORT-05 | Ship pre-installation instructions and a separate recovery bundle covering portal, certificate, identity and configuration failures. | PORT-02, PORT-05, PORT-07 |
| TASK-PORT-06 | Automate browser, protocol, isolation and release checks. Include generated content, dependencies, routes and the final image in security verification. | PORT-01 through PORT-07 |


## Assumptions and dependencies

001 supplies observed inventory, network bindings and host state. Component owners provide Markdown and approved management metadata. 004 provides Grafana and collector integration. 005 stages and restores the matching portal with current revocations.

The identity administrator supplies the management hostname, jump path, trusted time, SMTP relay, role mapping, issuer, allowed redirects and recovery authority. Verify how each native application ends a session on revocation. The artwork owner supplies the final square PNG.

The first independent result is a controlled development milestone. Product and site acceptance require the integrated observations in the [plan](plan.md), [backlog](tasks.md) and [review checklist](checklist.md).

**Registered features** — 006 adds private setup routes and views and uses this identity service (FR-006-03, FR-006-04, FR-006-11, FR-006-13; WIZ-03, WIZ-04, WIZ-11, WIZ-13). 007 ships management in Standard and Full (FR-007-05, DCK-05). These [006](../006-wizard/spec.md) and [007](../007-docker/spec.md) features are governed by the [006/007 amendment](../../design/constitution-amendment-006-007.md).
