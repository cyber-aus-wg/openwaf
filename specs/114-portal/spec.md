# 114 · Operator portal, guides and dashboards

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [113 · Rule lifecycle and transport parity](../113-rules/spec.md)

## Problem and scope

Operators need private access to the right tools and offline recovery information, independent of protection availability. A catalogue entry cannot authorise access. Keep private NGINX and required Grafana coverage. Offline recovery remains usable when the application fails.

**Information exchanged** · Sanitised component inventory, portal entry, guide references, wizard state, update settings, audit summary and dashboard role.

**Limit** · One author for each UI area. No new management runtime or optional dashboard topology is authorised by this feature.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Present the actual inventory and recovery guides · P1

**OW-114-01** · A second operator can find each installed component, current version, supported action and local instructions without online help.

**Adverse case** · An unsafe destination, missing guide, removed grant or broken content build cannot publish an untrusted menu or keep an unauthorised route alive.

**Independent acceptance** · Verify PORT-01 through PORT-07 with the correct role and an independent operator. Check offline access, revoked links, no secrets in generated output and recovery with the gateway or WASM stopped.

**Inherited obligations** · FR-003-04, FR-003-05, FR-003-06, FR-003-07, FR-003-08.

### US2 · Complete setup and rule management · P2

**OW-114-02** · An operator can complete a browser journey, understand the current revision and use permitted update actions.

**Adverse case** · A lost activation response, expired session, invalid form, disconnected update source or narrow display cannot expose an unauthorised action or reissue a command.

**Independent acceptance** · Use Playwright Chromium at 320, 390, 599, 600, 959, 960, 1279, 1280 and 1920 CSS px, both themes, long labels and 200% zoom. Observe connected outcomes, focus, history, pending state and redacted exports.

**Inherited obligations** · FR-006-13, FR-006-14, FR-008-13.

### US3 · Expose only approved monitoring views · P2

**OW-114-03** · An incident responder can trace a failure from a private view to the verified delivery evidence and procedure.

**Adverse case** · Missing metrics, role mismatch and delivery failure cannot appear healthy or expose a public dashboard.

**Independent acceptance** · Stop each observation dependency on an isolated stack, check private access and alerts, observe ongoing protection and prove equivalent independent evidence where external services apply.

**Inherited obligations** · FR-004-05.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-003-04 | Validate the sanitised inventory, declared fields, unique IDs, local paths, allowed HTTPS destinations, versions and links. Escape labels. Never derive authority from the inventory. Display installed versions together with the inventory generation time. | PORT-01, PORT-06 |
| FR-003-05 | Provide a responsive branded menu with the four walkthroughs and installed component cards. Make essential assets available offline. | PORT-02, UI-01 |
| FR-003-06 | Rebuild and validate on install, upgrade, configuration, component or guide change and rollback. Keep old verified content on failure and revoke removed access immediately. | PORT-01, PORT-06 |
| FR-003-07 | Ship bootstrap and recovery notes outside the appliance. Cover first access, enrolment, certificate or identity outage, rollback, recovery and checks after restore. | PORT-02, PORT-05 |
| FR-003-08 | Prove independent onboarding, configuration and reversal. Cover updated guides, native destinations and all shipped assets in release checks. | PORT-07, PORT-05 |
| FR-006-13 | Use a responsive accessible timeline, one active card and offline contextual help. Keep the existing component catalogue and guides independent. | WIZ-13 |
| FR-006-14 | Prove the complete browser to gateway workflow with independently recorded observations and safe diagnostic export. | WIZ-14 |
| FR-008-13 | Show settings, check now, review, import, apply, retry and eligible recovery. Show installed, available and pending versions separately with last check, last success and next action. | RULE-13 |
| FR-004-05 | Keep metrics and dashboards private. Provision Grafana roles, data source and alerts. Hide secrets and customer identifiers in labels. Test independent monitoring and notification loss. | MON-01, MON-03, LOG-02 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| PORT-01 | Install, upgrade, remove and roll back a synthetic optional extension. Compare the cards and versions with independent installation records. | Every managed app appears exactly once. No removed component retains an active route. Headless entries open the local management procedure. |
| PORT-06 | Submit malformed inventory, a disallowed destination, a missing local guide and a synthetic secret in separate builds. | Each candidate fails validation. Prior documentation stays available and visibly versioned. Removed routes stay revoked. Include portal artefacts in SEC-01 through SEC-06. |
| PORT-02 | Use Playwright Chromium without internet access. Follow Get started, Configuration, Implementation, Recovery, all three local guides per component and the labelled upstream reference for the installed version. | Local links, assets and navigation work. External references are clearly identified and checked separately online. |
| UI-01 | Run the width, colour, focus, zoom and failure matrix in the administration plan with long names and an offline browser. | Content remains operable, keyboard focus stays visible and guides load directly when the WebAssembly entry fails. |
| PORT-05 | Stop management NGINX and repeat the protected allow and denial pair. Restart it and stop the WAF in the replica. | Application protection stays effective during a portal outage. Recovery documentation remains readable through management access during a WAF outage. |
| PORT-07 | Have an independent operator use only the installer notes and portal to onboard a fixture site, verify enforcement, make a change and roll it back. | Operator completes each step and records the outcomes without private engineering notes. Log gaps as documentation defects. |
| WIZ-13 | Check mobile drawer, keyboard focus, zoom, long labels, both themes, stopped API, blocked WebAssembly and lost identity. | No horizontal document overflow or orphan focus. Local guide and separate recovery routes work within their trust boundaries. Protection continues. |
| WIZ-14 | Run allowed, marked synthetic denial and allowed again, inspect a collector outage and restore the prior configuration. | Each allowed write arrives once. Denial matches the expected rule with no dispatch, receipt or state change. Missing proof remains inconclusive. |
| RULE-13 | Use Chromium with keyboard and phone layout. Reload mid-update, lose a response, retry and view an unavailable Current option. | Recover status by operation identity. Explain restrictions and next steps. Never report a downloaded or pending revision as active. |
| MON-01 | Stop metrics collection and then the notification channel independently. Keep a healthy service response while withholding the enforcement observation. | Show three distinct failures. Never report a fresh enforcement test or acknowledged incident based on service health. |
| MON-03 | Use an approved analyst, an unmapped user, a revoked account and an anonymous session. Observe egress during dashboard startup and refresh. | Only approved roles see permitted data. No direct public access, unsolicited reporting, external plugin fetches or privileged metrics operations. |
| LOG-02 | Interrupt the customer collector with community sharing off. Exercise a bounded queue on a replica. | Enforcement continues, delivery failure is visible, recovered records reconcile, and no community events leave the system. |

## Portal work orders

103 supplies the management fragment for TASK-PORT-03. Check it together with the portal here. 108 integrates root Compose.

| Order | Deliverable |
| --- | --- |
| TASK-PORT-01 | Validate the installation inventory and create one sanitised entry per managed component. Reject duplicate IDs, missing versions, unsafe links and secret-bearing input. |
| TASK-PORT-02 | Build the responsive MudBlazor menu and Hugo guides. Bundle local assets and apply the same approved colours. |
| TASK-PORT-03 | Package the unprivileged management NGINX service, private routes and Compose fragment. |
| TASK-PORT-04 | Regenerate on installation, upgrade, removal, reconfiguration, documentation change and rollback. Check local links, destinations and revisions before switching the portal and routes together. |
| TASK-PORT-05 | Ship pre-installation instructions and a separate recovery bundle covering portal, certificate, identity and configuration failures. |
| TASK-PORT-06 | Automate browser, protocol, isolation and release checks. Include generated content, dependencies, routes and the final image in security verification. |

## Success criteria

**SC-114-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-114-02** · Hand over the following reproducible output to the next consumer. Published accessible portal, offline guides, role observations and complete browser journeys.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
