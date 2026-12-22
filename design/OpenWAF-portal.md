# CyberAus OpenWAF portal and documentation

**Proposed design 0.1 · 21 December 2026 · MIT for CyberAus-authored deliverables**

Give an operator one private address from which to commission OpenWAF, find the administrator interface for an installed component, understand how the components interact and recover a service. Ship the portal in the standard deployment alongside the WAF. The first release needs no custom server application or database.

## 1. Deployment decision

| Service | Listener and audience | Responsibility |
| --- | --- | --- |
| Public OpenWAF gateway | Public service IP, TCP 443. Optional TCP 80 for deliberate redirection. | Enforce web policies and reach approved application origins. No routes to management hosts. |
| Management NGINX | Dedicated management IP, TCP 443, restricted to the approved administration path | Serve the static Hugo site. Forward approved management hostnames to native administration interfaces on the private network. |
| Native administration interfaces | Private container or management network only | Preserve each component’s own authorisation, audit trail and configuration workflow. |
| Hugo builder | No listener | Render versioned Markdown and sanitised installation data into HTML during provisioning or upgrade. Exit after validation. |

Use separate service definitions in one Compose project. The two listeners can use the same port on distinct, explicitly bound IPs. If the site has only one suitable address, bind the management service to host loopback and use the approved management tunnel, or provide a dedicated management address. Never publish a new administration port on all interfaces as a fallback. Verify actual IPv4 and IPv6 behaviour, including after a restart.

Give the portal its own NGINX process and image. Attach it only to approved management networks. It needs no application origin access, container runtime socket, host root mount, privileged mode or permission to restart services. Run unprivileged on an internal high port, mount the published directory read-only and provide only the required temporary writable paths. Keep the gateway operational with the portal stopped. Keep local recovery documentation accessible with the gateway stopped.

A separate container shares the host kernel. Place the management endpoint behind the site's isolated administrative path and enforce access on the network and at the identity layer. Where the threat model requires stronger isolation, use a separate management host. Restrict HTTPS to the approved jump path and require phishing-resistant sign-in using an existing approved identity integration. Reject unauthorised access at the destination even when the menu is bypassed.

### Links and routing

Use the operator's own internal DNS suffix. Illustrative names are `openwaf.mgmt.example` for the portal and `waf.mgmt.example` for one native UI. Prefer one hostname per native UI to preserve application-relative paths, redirects, cookies and WebSocket support. Configure public base URLs and trusted headers per application. Do not share a parent-domain session cookie. No general-purpose forwarding endpoint. If the app already has a secure management address, link directly and omit the extra proxy route.

A static menu links authorised users to the appropriate destination. It does not grant access or report live health. Show **Installed**, version and last successful inventory generation time. If live status or configuration changes become requirements, evaluate a separate authenticated service with narrowly scoped operations. Retain the static recovery path.

## 2. Menu and content

The landing page should answer “Where do I start?” and “Which app do I need?” in one screen.

- **Get started** — commissioning checklist and first successful protected request.
- **Configure OpenWAF** — common operational changes with verification and rollback.
- **How OpenWAF works** — topology, traffic flow, dependencies, logs and configuration ownership.
- **Installed applications** — cards generated from the installation inventory.
- **Troubleshooting and recovery** — restore the last known-good configuration, validate it and locate authorised support.

Each application card shows the product name, installed version, purpose and the following links.

| Link | Destination |
| --- | --- |
| Administration | Authenticated native UI, or a local management procedure clearly labelled “CLI” or “Configuration file” for headless software |
| Developer | Local integration notes, configuration schema, supported extensions, build and test instructions, plus relevant upstream technical references |
| Operations | Local startup, shutdown, dependencies, service logs, health, updates, backup and recovery |
| How-to | Task-oriented instructions for that component with expected results and undo steps |
| Upstream documentation | An explicitly external link for the installed release or nearest supported version, labelled if it tracks latest |

Do not invent a web interface for a ruleset, library or background service. Include independently managed components and extensions. Do not turn every transitive package in the SBOM into a menu item. Publish only CyberAus-authored guidance and third-party material licensed for redistribution.

### Required walkthroughs

1. **Getting started.** List prerequisites, management network, trusted certificate setup, initial administrator enrolment and management URL discovery. Use a disposable site and synthetic origin. Record the baseline, add a protected hostname, select a policy, validate, activate, run an ordinary request and an inert enforcement check, then verify origin isolation. Provide expected results and a recovery action at each step. Ship the initial connection instructions with the installer as well as on the site.
2. **Configuring the system.** Specify the authoritative setting, owner, valid values, defaults, reload behaviour and restoration procedure for DNS, upstream identity, TLS, routes, request limits, timeouts, WAF mode, exclusions, logs, updates and optional telemetry. Include worked procedures to add a site, rotate a certificate, resolve a false positive with a scoped expiring exception, deploy a policy and revert a failed change. Document whether a native UI change will survive redeployment.
3. **Implementation overview.** Generate the deployed component list. Trace one allowed and one blocked request from client to origin and logs. Show management boundaries and the separate update path. Link each component to the three local guides and upstream documentation. Explain which service owns each decision and how to confirm it.
4. **Recovery.** Include a copy outside the running appliance. Address inability to reach the portal, expired management certificates, identity service outages and failed configuration reloads. Preserve normal authorisation and the approved emergency access procedure. No public fallback.

## 3. Generation contract

Keep Markdown, templates, application metadata and tests in the MIT repository. Keep actual site addresses and release evidence private. Build from the installed release manifest and approved management configuration. Never derive the menu from privileged runtime discovery or publish an unfiltered environment dump.

Example fixture for testing the generator, with no implied selection of a particular WAF engine.

```yaml
id: sample-waf
name: Sample WAF
version: "1.2.3"
purpose: Applies site policies to HTTP requests
admin:
  kind: web
  url: https://waf.mgmt.example/
guides:
  developer: /apps/sample-waf/developer/
  operations: /apps/sample-waf/operations/
  how_to: /apps/sample-waf/how-to/
upstream_docs: https://docs.example/sample-waf/1.2/
```

Permit only the fields in the schema. Restrict web administration links to approved HTTPS management origins and guides to local paths. Reject credentials, tokens, query strings, unrecognised schemes, duplicate IDs, missing versions and unapproved destinations. For CLI or file management use a local procedure as the admin destination. Escape all labels. Never copy keys, complete configuration, credentials or sensitive audit records into content, search indexes, generated HTML or build logs.

### Implementation tasks

| ID | Deliverable | Acceptance |
| --- | --- | --- |
| TASK-PORT-01 | Inventory adapter and schema in `portal/data/` and `portal/schema/` | One entry per installed managed component. Optional components follow installation, removal and rollback. |
| TASK-PORT-02 | Hugo layout and Markdown under `portal/content/` | All required routes, cards and guides render with bundled local assets. The local site works without internet access. |
| TASK-PORT-03 | Unprivileged NGINX image, management routes and Compose service | Only the management address publishes the portal. Unauthorised users cannot reach linked applications directly. |
| TASK-PORT-04 | Provisioning and upgrade hook | Render with a pinned Hugo build tool. Validate local links and management configuration. Stage the site and associated routes as a versioned release, then switch atomically. Retain the previous set. |
| TASK-PORT-05 | Recovery bundle and pre-installation guide | An operator can locate the portal and perform approved recovery while the data plane is stopped. |
| TASK-PORT-06 | Playwright, HTTP, network and release checks | Execute the portal cases in the OpenWAF test plan. Include the portal image, route definitions, generated HTML and dependencies in final scanning and remediation. |

Rebuild when an app is installed, removed, upgraded or reconfigured, when documentation changes and when a release rolls back. Validate component IDs and versions against actual installation results. If generation fails, retain the last successful documentation, expose its revision and raise an operator alert. Revoke access to removed applications independently of a failed menu rebuild. A stale link must never resurrect a route.

## References

- [Hugo build and output](https://gohugo.io/getting-started/usage/) and [Hugo data sources](https://gohugo.io/content-management/data-sources/)
- [NGINX static files and proxying](https://nginx.org/en/docs/beginners_guide.html)
- [Docker service separation](https://docs.docker.com/engine/containers/multi-service_container/) and [port publishing](https://docs.docker.com/engine/network/port-publishing/)
- [ASD networking guidance](https://www.cyber.gov.au/ism/2026-12/guidelines-for-networking) — ISM-1863 and ISM-2160
