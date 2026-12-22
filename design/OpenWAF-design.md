# CyberAus OpenWAF

**Design document · Component decisions for the first release** · 21 December 2026 · [cyber-aus-wg/OpenWAF](https://github.com/cyber-aus-wg/OpenWAF)

OpenWAF is an open-source reverse proxy and web application firewall (WAF) for deployment at the edge of a local area network. It uses NGINX, ModSecurity and the OWASP Core Rule Set. The first demonstration will place an authenticated ASP.NET application hosted on IIS behind OpenWAF. Independent records will show which requests reached the application.

[Features](#feature-decomposition) · [Functional requirements](#functional-requirements) · [Object model](#object-model-requirements) · [Runtime](#runtime-requirements) · [Third-party settings](#third-party-applications-and-relevant-settings) · [Implementation](#implementation-plan) · [Tests](#test-requirements)

## Problem statement

A business may need to keep an existing web application available while it investigates an exposure, schedules a patch or plans an upgrade. An IIS application running ASP.NET is the initial example. Changing the application or moving its traffic through a cloud service may be impractical.

A reverse proxy gives the business a place to apply a common web policy. The business still needs to know whether ordinary work succeeds, whether a denied request actually stops at the gateway and whether clients can reach the application by another route. A denial page alone answers none of those questions.

The operator also inherits the work of configuring, updating and recovering the gateway. A collection of individually installed tools leaves the operator to work out which settings belong together, which versions are active and how to recover after a bad change.

## Solution statement

Package existing open-source components as one on-premises appliance. Publish the approved web application through a reverse proxy with integrated inspection. Associate each hostname with its origin, TLS configuration and WAF policy. Restrict access to the application server, referred to here as the origin, so ordinary clients must pass through OpenWAF.

Distribute centrally maintained, signed policies for local validation and enforcement. Supply a separate private administration portal, offline documentation, protected logs, automatic maintenance and tested recovery. Keep normal operation independent of a cloud service.

## Design intent

I want CyberAus to give a business and its IT provider a practical way to reduce exposure from the outside in, with as little disruption to the existing application as possible. The business should be able to keep serving its customers while it addresses the underlying problem.

I want the work to be repeatable. A second operator should be able to install the appliance, protect a site, verify the result, explain a decision and reverse a change using the published material. CyberAus should concentrate on integrating, configuring, automating and testing the available software. Treat configuration as software and test its effect on a running system.

## Goals

| Goal | Evidence of success |
| --- | --- |
| Preserve legitimate operations | An authorised transaction through OpenWAF has the expected response and exactly the intended effect at the origin. |
| Enforce a site policy | A designated denial identifies the enforcing rule, has no upstream dispatch and produces no matching origin receipt or application change. |
| Remove alternate entry paths | After removing the comparison route, an ordinary client cannot reach the healthy origin, portal or native administration interfaces directly. |
| Make the appliance operable locally | An operator can commission, configure and recover a site from the supplied guides without internet access to documentation. |
| Maintain protection through change | A faulty candidate is rejected or safely reversed. The operator can establish which software, policy and configuration are actually running. |
| Make the result independently reviewable | A reviewer can reproduce the test and reconcile the client, gateway and origin records against the exact release. |

## Scope

**First release.** Installation and isolation, web application protection, private administration and documentation, monitoring and incident response, updates, backup and recovery. Support a managed Debian appliance and a container deployment on a customer-managed host. Provide the tests and operator procedures for both responsibilities.

**First reference application.** IIS and an authenticated ASP.NET test application provide the working example. Protection applies to the configured web traffic that crosses the gateway. The application owner remains responsible for application authorisation, patching and remediation. Other network services and independent remote access paths remain outside the web policy.

**Later extensions.** Reserve 006 for time-limited provider support and 007 for voluntary community threat reporting. Neither is a prerequisite for the first release.

| Extension | Intended behaviour | Existing capability it reuses |
| --- | --- | --- |
| 006 Remote support | The business approves a named provider, target and period. The provider completes a support task. Access ends on expiry or revocation and reconnection is refused. | 003 access decisions and 004 audit records |
| 007 Community intelligence | An opt-in agent reports approved, anonymised event data to a central service. Exclude raw requests, credentials, cookies and customer identifiers. | 004 event records and redaction. Customer log delivery continues with sharing off. |

## Constraints

- Run on premises using open-source, self-hostable components. Use one Docker Compose project with separate services. Require no cloud registration or community reporting for protection, management or local logging.
- Release CyberAus-authored code, tests, examples, deployment definitions and documentation under MIT. Preserve the licences and notices of third-party components. Keep the temporary Windows test environment outside the distributed appliance.
- Publish a self-contained design, specifications, implementation instructions and tests. Keep private generation inputs out of version control and the release. Use synthetic examples and secret references. Keep site configuration, credentials and raw operational evidence private.
- Prefer existing component configuration. Use Blazor WebAssembly for the portal. If server-side application behaviour is required, use ASP.NET Core Minimal APIs. The read-only menu requires no custom backend or database. Authelia manages its own identity data separately.
- Target the applicable Essential Eight Maturity Level Two requirements. Identify what the appliance implements, what it shares with the operator and what the site must supply. A product test result cannot establish the maturity of an entire deployment.

## Feature Decomposition

The five feature numbers identify ownership. Work can start in parallel once the shared examples exist. Each feature supplies its configuration fragments, component guides, tests and evidence.

| ID | Feature and responsibilities | Shared artefacts owned | First independently testable result |
| --- | --- | --- | --- |
| 001 | **Appliance installation and isolation**. Install, bind services, restrict traffic, inspect the running deployment and reconcile inventory. | Root Compose project, network bindings, installer, inventory and host operations | Install stand-in services and confirm permitted paths and listeners before and after restart. |
| 002 | **Web application protection**. Route by hostname, validate TLS, apply limits and enforce policy. | Site definition, public gateway configuration, rules and candidate validation | An ordinary write reaches a test origin once. A marked write stops at the gateway. Invalid policy leaves the active policy intact. |
| 003 | **Secure administration and documentation**. Enforce management access and publish the menu and guides. | Management NGINX, access rules, portal, Hugo content and navigation | Render the installed applications from sample inventory. Check authorised and revoked access, including direct native UI access. |
| 004 | **Monitoring and incident response**. Correlate decisions, forward protected records and alert operators. | Event format, collection, delivery, diagnostics and response procedures | Distinguish a denial from an origin failure and reconcile events after a collector outage. |
| 005 | **Updates, backup and recovery**. Select, stage, validate, activate and recover approved releases. | Release manifest, scheduler, release checks, backup and restore procedures | Reject a regression, recover an interrupted activation and restore a saved configuration to a clean host. |

Routing and WAF configuration share one owner because they determine the treatment of the same request. Feature 002 validates the two together. Feature 001 runs a specified release on the host. Feature 005 chooses the eligible release and uses the same host operations for installation, upgrade and recovery.

Trex, Goat and independent verification form a parallel test responsibility. They do not add a sixth product feature. Additional rule packs, component links and control checks belong to the feature that implements them.

## Functional requirements

### 001 · Install and isolate

- Reconcile the declared deployment with installed packages, running kernel, active container digests and release inventory. Report missing, unexpected and unsupported components.
- Declare allowed and prohibited paths between clients, gateway, origins, administration, log collection and update sources. Record source and destination zones, addresses, address family, protocol, port, identity, enforcement point and independent observation point.
- Verify the host input and Docker forwarding paths independently. Bind only the declared listeners. Refuse to serve a protected route until its active policy is verified. Preserve isolation through restart.

### 002 · Protect an application

- Configure the public hostname, certificate reference, upstream address and identity, trusted proxy hops, policy, inspection mode, request limits, timeouts and applicable exceptions together. Reject unknown hosts and cross-site routing.
- Verify the public and configured upstream TLS connections independently. Preserve application authentication, authorisation, redirects, paths, cookies, content and supported transfers. Prevent unintended replay of writes.
- Record the final decision and whether the request was sent upstream. Distinguish a WAF denial from an authentication failure, application response or unavailable origin.
- Permit detection-only testing on a replica. A site that requires enforcement cannot be commissioned in detection-only mode. Scope an exception to the approved site, route and rule. Restore normal enforcement on expiry.
- Validate a proposed configuration against the expected active revision. Refuse an invalid, stale or unapproved change. Keep the previous approved combination available for recovery.

### 003 · Administer and document

- Require an approved management path and phishing-resistant sign-in. Check the current role and grant at the destination, including direct access. Verify WebAuthn user verification, attempted use of a disabled factor and behaviour during identity-service failure. Expire and revoke privileged access, terminate affected sessions and record the outcome.
- Provide one private starting address. Show the name, purpose, installed version and management method of each managed application. Display the last successful inventory generation time. Display live health only when supported by a verified source.
- Link to the authorised native console or a labelled command-line or configuration-file procedure. Supply local developer, operations and how-to guides, plus a clearly labelled external link to the relevant upstream documentation.
- Provide four walkthroughs covering first access and commissioning, configuration and reversal, implementation and traffic flow, and troubleshooting and recovery. Include a certificate change, a scoped rule exception and rollback. Explain which settings survive redeployment.
- Supply initial connection instructions with the installer and an independent recovery copy. Keep the guides usable when the gateway or WebAssembly application is unavailable.

### 004 · Observe and respond

- Correlate allowed and denied traffic, authentication, privilege, execution, policy, configuration and update events using synchronised timestamps and identifiers. Protect sensitive audit data. Redact operator reports.
- Deliver records to the customer's protected collector over an authenticated, encrypted connection. Bound the local queue. Report pressure, loss, missing sources and last successful delivery. Reconcile delivery after an outage.
- Alert on repeated authentication failures, unexpected privilege or execution decisions, stale policy or advisory information and missing observations. Assign an owner and severity to incidents and retain the response timeline.
- Keep service health and the last independent enforcement check visible as separate observations. Local protection and customer audit delivery operate with community sharing disabled.

### 005 · Maintain and recover

- Schedule inventory, advisory refresh, vulnerability assessment and approved updates. Apply the earliest applicable patch deadline and escalate items that cannot meet it. Verify the running version after installation and reopen incomplete remediation.
- Validate signed releases and policies, stage by immutable digest and run the same site checks used by 002. Prevent an upgrade from overwriting a newer operator change. Recover a coherent approved release after interruption.
- Back up configuration, policies, application state, approved release references and the means of recovering keys. Separate backup custody from production administration. Restore to a clean host, apply current revocations and retest before admitting traffic.
- Prove restoration and measure recovery time and recovered data age before enabling unattended changes.

## Object model requirements

The model describes information exchanged by the five features. A versioned file and a validated example are sufficient for file-based exchanges. The names below describe domain concepts and leave storage and component-specific syntax to the feature specifications.

| Concept | Required information | Relationship and responsibility |
| --- | --- | --- |
| Deployment | Profile, addresses, allowed and prohibited paths, services, readiness and active release | 001 compares the declared deployment with observed host and container state. |
| Inventory and installed component | Observation time, component ID, name, purpose, version, digest where applicable, source, support status and management metadata | 001 reconciles actual components with the release. 003 projects managed entries into the portal. |
| Site and origin | Public hostname, certificate reference, upstream address and identity, trusted proxies, limits, timeouts and policy reference | 002 resolves the hostname to the intended origin and active policy together. |
| Policy and exception | Rule bundle and digest, revision, mode, rule identifier, exception scope and expiry | 002 validates a change against its site. 005 uses the same validation before activation. |
| Access grant | Actor, approver, target and scope, approval, last use, revalidation, expiry and revocation | 003 checks the grant on privileged actions and records changes through 004. |
| Portal entry | Component ID, name, version, purpose, management method and destination, three local guide paths and upstream documentation link | 003 produces one entry per installed managed component from sanitised inventory. |
| Decision and audit event | Event and correlation identifiers, time, client or actor, site or target, active revision, action and outcome. Include rule, mode, policy digest and dispatch result for inspection decisions. | 004 correlates events from the gateway, administrator and updater with customer collector receipts. |
| Release manifest | Commit, dependency locks, platform, software and image identities, configuration, policy and portal revisions | 005 identifies the candidate. 001 reports what is running. Verification compares the two. |
| Recovery set | Backup manifest, aligned application state, configuration, rules, release references and protected recovery material | 005 restores an eligible combination and verifies current authorisations before reopening the site. |
| Finding | Affected component and version, advisory or rule, exposure, severity, owner, fix and disposition | The owning feature corrects the source. 005 links the original finding to the rebuilt release and retest. |
| Verification result | Run, case and request IDs, observer, expected and actual decisions, receipts, state revisions, completeness, verdict and evidence references | The independent verifier joins observations for the same request and preserves contradictory or missing evidence. |

**Shared examples for parallel development.** Supply a deployment with an optional component present and absent, a site with an approved and rejected revision, administrator and ordinary identities, an expired grant, sample decision and change records, and two release manifests. Validate each example against its actual producer and consumer when they are integrated.

**Model rules.** A request ID identifies one transaction. A run groups the transactions in a comparison. A gateway decision records dispatch separately from the origin's independent receipt. A portal entry cannot confer a permission. A release manifest describes intended contents, while inventory describes observations.

For example, an operator changes one site's policy. The validator checks the site and proposed bundle against the active revision. On activation, the next decision records the new digest. The verifier can then associate the request with the policy that actually handled it, even after a later rollback.

**.NET conventions.** Put shared types and portable validation directly in the root assembly and namespace `CyberAus.OpenWAF`. Use `CyberAus.OpenWAF.Web` for the client, `CyberAus.OpenWAF.Tests` for .NET tests and `CyberAus.OpenWAF.Api` only if an API is required. Keep privileged operations and secrets outside the client and shared types. Name classes with nouns or noun phrases and methods with verb phrases.

## Runtime requirements

### Traffic and administration

```mermaid
flowchart TD
    Client[Web client] -->|HTTPS| Gateway["Public NGINX and ModSecurity"]
    Gateway -->|Allowed request| Origin[Private application origin]
    Gateway -->|Denied request| Denial[Response to client]
    Admin[Authorised administrator] -->|Approved management path| Management[Private management NGINX]
    Management -->|Access check| Identity[Authelia]
    Management --> Portal[Blazor portal]
    Management --> Docs[Hugo guides]
    Management -->|Private route| Dashboard[Grafana OSS]
    Dashboard -->|Metrics query| Metrics[Prometheus]
    Gateway -->|Decisions| Logs[Protected local logs]
    Management -->|Access records| Logs
    Logs -->|rsyslog over TLS| Collector[Customer collector]
```

| Path | Runtime requirement |
| --- | --- |
| Public client to gateway | Bind TCP 443 to the public service address. TCP 80 is optional for deliberate redirection. No management hostname, metrics or test controls on this listener. |
| Gateway to origin | Forward allowed requests only to the site's approved origin. Validate upstream TLS when configured. Restrict direct client access at the host or site network boundary. |
| Administrator to management | Bind TCP 443 to a separate management address. If only one suitable address exists, use loopback with the approved management tunnel or provide a dedicated address. Never publish management on every interface. |
| Management to native interfaces | Use an approved private hostname per UI where needed. Preserve redirects and independently scoped cookies. Link directly to an already secured management endpoint where appropriate. Authorise the user again at the destination. |
| Host and services to supporting systems | Declare DNS, time, log collection, update and other required outbound paths. Verify both address families or demonstrate that an unused family is disabled. |

Keep management NGINX unprivileged on its own network with a read-only published site and only required temporary writable paths. It needs no origin access, host root mount, container runtime socket or restart privilege. Use separate service identities and replace default credentials during commissioning.

### Failure behaviour

| Event | Required outcome |
| --- | --- |
| Inspection fails or the appliance restarts | Keep the protected route closed until enforcement is verified, or continue through a verified enforcing instance. Never fall back to uninspected origin traffic. |
| Origin unavailable | Return the declared unavailable response. Bound retries and avoid duplicate writes. Record the origin failure separately from security decisions. |
| Portal stopped or gateway stopped | A portal outage leaves protection working. A gateway outage leaves the private recovery guides available. |
| Portal build or validation fails | Keep the last successful documentation and display its revision. Alert the operator. Revoke removed routes regardless of menu regeneration. |
| Collector or internet unavailable | Continue local enforcement. Buffer delivery within the declared limit and report gaps. Keep approved local administration and guides available. Report stale update information. |
| Invalid update, failed health check or interruption | Retain or restore an eligible, coherent release. If that cannot be done, isolate affected routes. Check the actual versions and repeat allow and deny tests. |

### Maintenance and ownership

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

## Third-party applications and relevant settings

**Decision for specification generation · 21 December 2026.** Standardise on the OWASP CRS project's NGINX image, with the ModSecurity connector, libModSecurity 3 and the CRS 4.25 LTS rules. Use a separate NGINX service with Authelia for administration. The two services have independent listeners, credentials, configuration and failure behaviour.

Product selection is complete. Wave 0 verifies the packaged combination. If a check fails, record the incompatibility against the responsible feature and review the decision before changing products. The gateway and Authelia versions below identify the first compatibility check. For each release, lock supported, patched builds by immutable digest and retain the component versions, licences, notices and evidence. Use the [Grafana OSS distribution](https://grafana.com/grafana/download?edition=oss) under AGPLv3. Include its distribution requirements in release review and keep its licence separate from the MIT project material.

### Deployment and operation

| Feature | Selected application | Required configuration and reason |
| --- | --- | --- |
| 001 | Debian 13, APT, unattended-upgrades and systemd | Use the managed host schedule above, signed origins, coordinated persistent timers, bounded lock retries and controlled reboots. Keep host maintenance outside application containers. |
| 001 | Docker Engine and the Docker Compose plugin | Use a single project, explicitly bound addresses and separate bridge networks for public and management services. Drop unnecessary privileges. Give application services no runtime socket. Assemble from pinned images. |
| 001 | Debian iptables-nft and ip6tables-nft with Docker's iptables backend | Use the nftables kernel facilities through the iptables compatibility tools. Filter host listeners on the input path and forwarded container traffic in the Docker-managed forwarding path using DOCKER-USER. Keep Docker's own filtering enabled. Verify actual packet paths, including published ports, both address families and restart. |
| 001 | fapolicyd and auditd | Use a file trust list generated from approved artefacts and SHA-256 integrity checks. Observe first on a replica, then enforce default-deny execution after host, interpreter, bind-mount and overlay tests. Collect execution and denial events with auditd. Record any uncovered path as a gap. |
| 002 | NGINX OSS, ModSecurity-nginx and libModSecurity 3 | Use the upstream combined build to keep the dynamic module and NGINX binary aligned. Bind public HTTPS only to the service address. Run unprivileged. Reject unknown hosts and never proxy to an origin without the intended policy. |
| 002 | OWASP Core Rule Set 4.25.x LTS and versioned CyberAus policy | Use the matching LTS rule bundle, local signed policy revisions and site-scoped exceptions. Separate upstream rule updates from local policy changes. Re-run the compatibility and legitimate traffic suites for both. |
| 003 | Separate unprivileged NGINX OSS | Include the HTTP auth request module. Serve the portal at `/` and the static guides at `/docs/` with independent route handling. Authorise both through Authelia. Restrict routing to approved private hosts. Use an independent management image without the public WAF modules, rules or origin routes. |
| 003 | Authelia, local user file and SQLite | One local identity instance for this appliance. Keep password hashes in a protected file, persistent identity data in SQLite and encryption keys in protected storage. Use in-memory sessions. After restart require a fresh login. Include identity state and key recovery in 005. |
| 003 | Blazor WebAssembly, MudBlazor 9.16.0 and Hugo | Retain the read-only responsive menu, local branding and independent offline guides. Pin the Hugo builder. Publish version-matched assets and keep the builder outside the running appliance. |
| 004 | rsyslog | Forward approved security events over TCP with TLS, peer name validation and a bounded disk-assisted queue. Protect local records, alarm on delivery loss and reconcile at the independently administered customer collector. |
| 004 | Prometheus and Grafana OSS | Collect metrics privately with Prometheus. Use Grafana OSS for dashboards and Grafana-managed alert rules and notifications. Keep both outside the application request path. Restrict direct Prometheus access and expose Grafana only through approved management access. |
| 005 | restic | Back up consistent exports from a separately administered worker. Keep repository credentials, pruning authority and recovery secrets off the production gateway. Verify repository integrity and restore to a clean host. |

### Gateway configuration for 002

Start from `ghcr.io/coreruleset/modsecurity-crs:4.25-nginx-lts` for discovery. Resolve and verify the specific platform manifest before deployment. A moving tag alone cannot identify an approved build. Explicitly enable upstream certificate verification because the image defaults to it being off. Check the NGINX, connector, library and rule versions separately, even when the CRS version has not changed.

| Setting | Initial configuration | Verification |
| --- | --- | --- |
| Public listener | Publish the service IP on TCP 443 to the unprivileged container's TLS listener on 8443. Leave HTTP unpublished unless a deliberate redirect is required. | Only listed public sites respond. No public route reaches administration. |
| Upstream TLS | Set `PROXY_SSL_VERIFY=on`, `PROXY_SSL_SERVER_NAME=on` and `PROXY_SSL_CA_CERT_FILE` to the approved trust bundle. Set `proxy_ssl_name` explicitly to the expected origin DNS identity when using an address or upstream alias. | A trusted matching certificate succeeds. A wrong identity or untrusted chain prevents the HTTP transaction. Inspect the rendered NGINX configuration for every site. |
| Inspection | Set `MODSEC_RULE_ENGINE=On`, `MODSEC_REQ_BODY_ACCESS=On` and `MODSEC_REQ_BODY_LIMIT_ACTION=Reject`. Set size limits per application and align NGINX and engine limits. | Normal bodies pass, oversized bodies follow the declared rejection policy, and mandatory inspection never degrades to partial inspection. |
| Inbound policy | Start with `BLOCKING_PARANOIA=1`, `DETECTION_PARANOIA=1` and `ANOMALY_INBOUND=5`. Use `MODSEC_RESP_BODY_ACCESS=Off` for the initial inbound profile. | Record this as request protection. No response-body protection claim. Review legitimate traffic before increasing sensitivity. Use expiring exceptions scoped to the affected rule and route. |
| Evidence | Generate the request ID at the gateway. Bind ModSecurity transaction ID and the upstream request ID to that value. Record dispatch, site, revision, rule and outcome. Restrict raw audit data and allow-list fields before export. | Reconcile each transaction with the independent origin record. Check for secrets in matched data, URLs and audit messages as well as headers and bodies. |

The example site uses `www.example.com.au`, upstream `https://192.168.1.50:443`, profile `aspnet-framework`, blocking mode, policy `cyberaus-standard`, local certificates and local logging. Supply the actual origin certificate identity at commissioning. The example IP alone does not establish that identity.

### Private administration and monitoring

- Use the NGINX `auth_request` integration with Authelia's internal `/api/authz/auth-request` endpoint. Rebuild trusted request metadata at the management proxy. Deny by default and require the approved administrator group with `two_factor`. Protect the portal, guides and native interfaces. Keep the sign-in endpoints reachable on the private path without creating an authentication loop.
- Require password plus WebAuthn with `selection_criteria.user_verification=required`. Disable TOTP, password-only access, passkey-only login, persistent login and self-service password reset for this profile. Do not configure a weaker second-factor fallback. Use the site's trusted time service and TLS-protected SMTP relay for enrolment. Exercise controlled recovery and re-enrolment.
- Scope the identity session to the dedicated private sign-in and portal hostname. Use separate application sessions for native consoles. Use Authelia's OIDC integration with the authorisation code flow, PKCE, exact redirects, required MFA and explicit role mapping for Grafana. Deny anonymous access, unapproved role mappings and alternate password sign-in. Check the current grant at each privileged enforcement point. A login session alone cannot enforce a lease or terminate an active connection.
- Keep Prometheus private, disable its administrative and lifecycle HTTP operations and exclude secrets and customer identifiers from labels. In Grafana disable usage reporting, product and plugin update checks and automatic third-party plugin installation. Use the packaged Prometheus data source, provision approved alerts and test the customer's notification route. Feature 005 owns security update checks. Verify no unsolicited outbound traffic.
- Keep rsyslog and the customer collector independent of dashboards. Dashboard or identity outages must leave protection and local audit collection working. Test loss of metrics and alert delivery independently.

### Why these choices

| Decision | Alternatives considered | Compatibility and security rationale |
| --- | --- | --- |
| OWASP-packaged NGINX and ModSecurity | Traefik with Coraza, BunkerWeb | The upstream image packages a matched proxy, connector, engine and rules. Coraza lists its Traefik WASM integration as experimental. BunkerWeb would add a configuration scheduler alongside OpenWAF's release and policy lifecycle. |
| Docker Compose with iptables-nft | Podman, Ansible Core, native Docker nftables backend | Keep one deployment model. The Docker documentation marks its native nftables backend experimental. The Debian compatibility tools preserve the chosen forwarding controls. No additional provisioning framework is required. |
| Authelia | Authentik, Keycloak | NGINX has a documented authorisation integration. A single instance with a local file and SQLite fits the appliance. It avoids a separate database server and additional identity management services. Revisit the storage model if multiple identity instances become a requirement. |
| Prometheus, Grafana OSS and rsyslog | Loki and a second local log store | Grafana can use the selected identity provider and evaluate alerts against Prometheus. The customer collector already provides the separate security record. Avoid another copy of sensitive logs on the appliance. |

### Later extension choices

These decisions reserve integration points. Keep both extensions out of the standard installation and its exposed ports.

| Extension | Selection | Conditions for enabling it |
| --- | --- | --- |
| 006 Remote support | Apache Guacamole behind the private management boundary | Use Guacamole for the remote session. OpenWAF owns approval, target, expiry and revocation. Keep guacd private. Demonstrate active disconnect at expiry, direct-path isolation and refused reconnection after revocation or restart before enabling provider access. |
| 007 Community intelligence | Separate opt-in rsyslog export to a CyberAus-controlled receiver, with MISP for curated intelligence at the central service | Create a distinct sanitised event before transport. Do not forward raw customer logs, default source metadata or stable site identifiers. Validate privacy at the receiver. MISP receives reviewed intelligence, outside the appliance. Prove opt-out, queue isolation and uninterrupted customer logging. |

CrowdSec and Wazuh are excluded from the initial exporter. Reuse 004's event production and delivery mechanisms without enrolling sites in a separate network or deploying another endpoint manager. IntelMQ and n6 are excluded from the first sharing service. Keep one receiving path and one destination for reviewed intelligence.

### Compatibility evidence and limits

A local Linux amd64 check on 21 December 2026 used **NGINX 1.30.9, ModSecurity-nginx 1.0.5, libModSecurity 3.0.18 and CRS 4.25.2 LTS**. The image index was `sha256:e822859afc720fbdce9801ed43c55d0c11e7b6728874f3558ff4d5cc393dd428`. The Linux amd64 manifest was `sha256:f53985c6fe56a4fc93abd6cb3c4f0753b5c8c9c469445b72dbf50c7f26195ad1`. The configuration and 26 layer digests matched the manifest. These identify the trial artefacts only.

| Component check | Observed result |
| --- | --- |
| HTTPS to a temporary loopback origin | All three ordinary writes arrived once each. Both marked requests returned 403 with test rule 10001 and no upstream dispatch. Gateway request IDs matched the corresponding audit and origin observations. |
| Invalid policy and upstream identity | Configuration validation rejected the invalid policy. A denial and an allow still worked on the unchanged running configuration. A mismatched upstream certificate identity returned 502 without another application receipt. |
| NGINX and Authelia 4.39.28 | The local profile passed configuration validation. NGINX returned 401 for an anonymous request and withheld the private page when Authelia was stopped. SMTP configuration was validated separately without sending mail. |

The checks used extracted gateway components with local configuration and disposable fixtures. The identity check used a separate NGINX process and local notification sink. The trial exposed the default external time lookup, so configure an approved site time source and test operation without internet access. They did not exercise the complete image entrypoint, Compose networking, the production identity flow, Grafana, the Windows reference application or security scanning. The synthetic rule tested enforcement mechanics. Keep the full integration, shipped-rule regression and release checks below.

### Decision references

- [OWASP image settings and release tags](https://github.com/coreruleset/modsecurity-crs-docker), [CRS support policy](https://github.com/coreruleset/coreruleset/blob/main/SECURITY.md), [CRS anomaly scoring](https://coreruleset.org/docs/2-how-crs-works/2-1-anomaly_scoring/) and [paranoia levels](https://coreruleset.org/docs/2-how-crs-works/2-2-paranoia_levels/). Schedule the upgrade review before the published 4.25 LTS support window ends in Q3 2027.
- [NGINX security advisories](https://nginx.org/en/security_advisories.html), [NGINX upstream TLS](https://nginx.org/en/docs/http/ngx_http_proxy_module.html#proxy_ssl_verify), [ModSecurity releases](https://github.com/owasp-modsecurity/ModSecurity/releases) and [connector releases](https://github.com/owasp-modsecurity/ModSecurity-nginx/releases).
- [Coraza integration status](https://github.com/corazawaf/coraza#integrations), [BunkerWeb scheduler](https://docs.bunkerweb.io/latest/integrations/), [Docker on Debian](https://docs.docker.com/engine/install/debian/), [Docker firewall backends](https://docs.docker.com/engine/network/firewall-nftables/) and [Debian execution controls](https://manpages.debian.org/trixie/fapolicyd/fapolicyd.conf.5.en.html).
- [Authelia with NGINX](https://www.authelia.com/integration/proxies/nginx/), [WebAuthn settings](https://www.authelia.com/configuration/second-factor/webauthn/), [session scope](https://www.authelia.com/configuration/session/introduction/), [SQLite limits](https://www.authelia.com/configuration/storage/sqlite/) and [Grafana integration](https://www.authelia.com/integration/openid-connect/clients/grafana/).
- [Prometheus security model](https://prometheus.io/docs/operating/security/), [Grafana settings](https://grafana.com/docs/grafana/latest/setup-grafana/configure-grafana/), [restic repository protection](https://restic.readthedocs.io/en/stable/060_forget.html#security-considerations-in-append-only-mode), [Guacamole session management](https://guacamole.apache.org/doc/gug/administration.html) and [MISP](https://www.misp-project.org/features.html).

### Verification and build tools

| Application | Use and relevant settings |
| --- | --- |
| xUnit and pytest | Test .NET logic and infrastructure orchestration with controlled time, valid and invalid inputs, interrupted operations and known defective examples. |
| Goss, systemctl, journalctl, ss and dig | Compare service state, timers, permissions, bound sockets and DNS with approved expectations from the relevant network zone. |
| curl and OpenSSL | Exercise HTTP behaviour and verify TLS identity, chain and failure handling on each applicable connection. |
| Playwright Chromium | Use an isolated runner, synthetic identities and fresh browser contexts. Check application operations and the responsive offline portal. |
| go-ftw | Run the pinned CRS regression set compatible with the selected release on a disposable replica. Record unsupported cases. |
| k6 | Compare matched workloads under agreed concurrency, duration and resource limits on a replica. |
| Syft, Trivy and NuGet audit | Generate a software bill of materials (SBOM) per platform, check shipped artefacts and rendered configuration, and audit direct and transitive .NET dependencies with `NuGetAuditMode=all`. |
| Windows Server 2025 and IIS | Temporary reference environment for the authenticated Goat API. Enable independent request records. Both test paths must reach the same application instance and state. |

## Portal and documentation requirements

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

### Artwork and theme

Use the CyberAus Working Group badge, `artwork/cyber-aus-wg.png`, as the colour source, and `artwork/logo.png` or `logo-dark.png` as the product logo. When the badge changes, validate its format and dimensions, exclude transparency and exterior white space, and group the remaining colours. Derive the brand colours, surfaces, text and interaction states during development. Review the result and commit the approved theme. Keep browser startup independent of image analysis.

The initial palette comes from that badge. Its text and control pairs must meet WCAG 2.2 AA. The theme also defines distinct colours for information, success, warnings and errors.

| MudBlazor property | Light | Dark |
| --- | --- | --- |
| Primary | `#0E2947` | `#F8D365` |
| Secondary | `#8D510B` | `#98C9FF` |
| Tertiary | `#445C75` | `#F5D18E` |
| Background | `#FAF8F3` | `#03142B` |
| Surface | `#FFFFFF` | `#0F2338` |

Place `OpenWafTheme.cs` under `src/CyberAus.OpenWAF.Web/`. Bind `OpenWafTheme.CreateTheme()` to `MudThemeProvider` and support system, light and dark preferences. The implementation plan contains the complete mapping of the 67 properties per mode. Check rendered colours and revalidate the mapping on dependency upgrades.

## Implementation plan

### Wave 0 · Repository and shared contracts

1. Establish the MIT licence, README, private input exclusions and `artwork/logo.png`. Keep design material in `design/`, feature specifications in `specs/`, code in `src/`, deployment definitions in `deploy/`, documentation in `docs/` and tests in `tests/`.
2. Use the design and private guidance to produce public `AGENTS.md` and five self-contained feature specifications. Include acceptance criteria, examples, implementation tasks, tests and expected evidence.
3. Agree the shared examples in the object model, the network paths, the means of reading the active revision and the local and continuous integration test entry points. This unlocks parallel development.
4. Verify the selected OWASP NGINX image with its packaged connector, library and CRS 4.25 LTS rules under Compose. Check the rendered site, valid and invalid TLS identity, allow and denial evidence, rejection of invalid configuration and actual port isolation. Record versions, digests and licences before integration.

### Wave 1 · Parallel implementation

Start 001 with a minimal deployment and 002 with one site and policy. In parallel, 003 renders sample inventory, 004 consumes example records and 005 uses two disposable release candidates. The independent team develops the Trex checks and verifier against synthetic receipts before the temporary Windows environment is needed. Each contributor works in a separate branch or worktree.

With two contributors, group 001 with 005 and 002 with 004. Bring 003 into the main build after the first request demonstration. With additional contributors, the portal and independent verification can begin immediately.

### Wave 2 · Integration

| Milestone | Features | Completion condition |
| --- | --- | --- |
| First protected request | 001, 002, 004 and the verifier | Reconcile an allowed write, a marked denial and a second allowed write. Keep administration closed if 003 is unfinished. |
| Reproducible Goat demonstration | Same group with Trex, IIS and Goat | Run the full comparison, remove the reference path and verify origin isolation and protection after restart. |
| Independent commissioning | 001, 002, 003 and 004 | An operator follows the published instructions to add a site, verify and explain a decision, make a change and undo it. |
| Maintenance and recovery | 005 with the assembled appliance | Restore a clean installation, test a successful update, a signed regression, interruption and rollback. Verify the active release and access restrictions. Enable unattended changes last. |

The full Goat run and independent commissioning can overlap. The first demonstration can proceed before the portal and maintenance work are complete.

### Wave 3 · Hardening and release

Complete the applicable control implementation tasks, exercise the assembled appliance and run final security verification. Rebuild and retest after every correction. Install the verified candidate on a clean host and check its actual digests. Assess the pilot and supported release separately.

## Test requirements

### Test method

Test the intended policy, rendered configuration, effective running state and independently observed result. Use independently reviewed expectations for security boundaries. Tests that compare a generated configuration only with itself cannot detect an incorrect decision.

| When | Required work |
| --- | --- |
| Every change | Unit-test configuration validation, hostname selection, policy precedence, exception expiry, redaction, correlation, verdict logic and regression cases. Include deliberately defective examples. |
| Every candidate | Run component and integration tests on a disposable deployment. Verify application transactions, browser behaviour, TLS, network paths, service identities, restarts and recovery. Store observations separately from the candidate. |
| Scheduled Windows session | Verify time synchronisation, fixture identity and reset behaviour. Run comparison and deployment checks. Export sanitised evidence before teardown. A required session that has not run leaves the candidate pending. |
| Commissioning and change | Verify actual network restrictions, active policy, TLS, collector delivery and expected workflows. Repeat after configuration or material infrastructure changes and at least every six months where ISM-1037 applies. |
| Operation | Use safe read-only checks, policy freshness, collector health and independent observer status. Reserve state changes, deliberate faults, load and restoration exercises for the replica. |

### Reference scenario — Does the goat survive?

Trex sends one authenticated transaction per intended operation. The private reference path and the OpenWAF path must reach the same IIS instance, Goat build and backing state. Use a common run ID, unique request IDs and fresh credentials as required. Disable caching and automatic retries for this test operation. Keep reset and fixture controls on the private test path.

The harmless test operation changes Goat from **Alive** to **Eaten**. A dedicated test rule denies only the marked transaction. Use fresh test state and preserve the history of earlier observations.

| Step | Action | Independent expectation |
| --- | --- | --- |
| 1 | Read through both paths. | Same instance, build and state. Confirm active policy digest, enforcement mode and working IIS and Goat observations. |
| 2 | Reset to Alive. Send the marked operation directly. | One IIS receipt, one Goat invocation and one change to Eaten. The operation is valid at the application. |
| 3 | Reset. Send the unmarked equivalent through OpenWAF. | One allow, one IIS receipt, one invocation and one change to Eaten. |
| 4 | Reset and record the new revision. | Confirm Alive and a fresh observation window without concurrent writes. |
| 5 | Send the marked operation through OpenWAF. | The intended enforcing rule denies it. No upstream dispatch, IIS receipt or Goat invocation. Record Alive and the unchanged revision immediately. |
| 6 | Repeat the unmarked operation through OpenWAF. | One successful write changes the same healthy instance to Eaten. |
| 7 | Reconcile observer records and reset. | Wait for the declared delivery window. Account for delayed records, preserve the verdict and confirm the final reset. |
| 8 | Remove the comparison exception. | The protected workflow continues to work. An ordinary client cannot reach the origin directly. Confirm the network restriction independently. |

A prohibited origin receipt or unintended change is a failure even if another observer is missing. A response code, timeout or unchanged screen alone cannot prove a block. Missing or incomplete observations make an otherwise unproven result inconclusive. A defective runner, identity or reset is a test error. Preserve the initial attempt and reopen a verdict if late evidence changes it.

This exercise proves the enforcement and observation path for the test rule. Assess the shipped rule set independently with legitimate workflows and appropriate regression cases.

### Acceptance coverage

The existing test plan contains 47 families. Ranges below are inclusive. P0 applies before pilot. Supported release also requires applicable P1 cases. A missing mandatory result, inconclusive verdict or test error blocks acceptance.

| Owner | P0 | P1 | Acceptance focus |
| --- | --- | --- | --- |
| Independent verifier | RIG-01–04 | — | Detect mismatched instances, duplicate IDs, bad resets, late or missing evidence and misattributed denials. |
| 001 | NET-01–02, RES-03 | NET-05 | Origin isolation, effective listeners, safe restart and local operation without internet connectivity. |
| 002 | WAF-01–04 | WAF-05–07 | Enforcement versus detection, invalid policies, exception expiry, compatible rule regressions, body handling and enabled rate limits. |
| 002 | API-01–04, WEB-01 where a UI exists | WEB-02, WEB-03 where supported | Authentication and role parity, single writes, legitimate inputs, session isolation, redirects, cookies, assets and supported transfers. |
| 002 | NET-03–04, TLS-01, RES-01–02 | PERF-01–02 | Host isolation, forwarding trust, certificates, inspection and origin outages, comparative performance and sustained load. |
| 003 | PORT-01–06 | PORT-07 | Correct inventory, offline guides, access restrictions, independent service failure, invalid input and unaided commissioning. |
| 004 | LOG-01 | LOG-02 | Attribution, redaction, collector outage, queue recovery and no community export when disabled. |
| 005 | UPD-01, SEC-01–06 | UPD-02, OPS-01 | Regressing and interrupted updates, release security, prohibited rollback, independent installation and clean restore. |

**Responsive portal checks.** Exercise Playwright Chromium at 320, 390, 599, 600, 959, 960, 1279, 1280 and 1920 CSS pixels. Verify light and dark modes, system preference, keyboard focus, 200% zoom, long labels, no page overflow and direct access to guides when WebAssembly fails. Verify local operation without the internet and check labelled upstream links separately.

**Performance and policy quality.** Agree load, durations, delivery delays, evidence freshness, resource ceilings, recovery objectives and tolerated non-critical false positives before assessment. Compare direct and protected latency at p50, p95 and p99, throughput, errors, CPU and memory. Report incorrect denials against legitimate requests and incorrectly forwarded requests against expected denials. Give sample sizes, unsupported cases and gaps. Exclude the synthetic rule from shipped-policy effectiveness results.

### Essential Eight work

Carry the 30 implementation tasks into the feature specifications. The project control mapping covers 107 statement references across eight strategies. For each applicable asset and deployment profile, record responsibility, implementation, acceptance test, evidence, gaps and revalidation. Keep the customer’s endpoint and organisational obligations visible.

| Coordinator | Work items | Required result |
| --- | --- | --- |
| 001 | INV-10–11, EXE-10–13 | Reconcile supported assets, remove unsupported software, define permitted execution and independently verify host and applicable workstation controls. |
| 003 | IAM-10–12, ADM-10–12 | Account for each sign-in path, verify MFA and role checks, separate administration, expire privileges and rotate service and recovery credentials. |
| 003 | END-10, MAC-10, USR-10–11 | Establish which assets have browsers, Office or PDF software. Prove absence on the gateway and obtain site evidence for applicable endpoint and macro policies. |
| 004 | LOG-10–12, IR-10–11 | Protect identity, process and execution records. Verify receipt, triage alerts and exercise escalation and recovery with simulated notifications. |
| 005 | VUL-10–13, OS-10, APP-10 | Detect stale sources, schedule assessments, calculate deadlines, update the host and applications and prove effective activation. |
| 005 | BAK-10–12 | Produce a consistent recovery set, separate custody and verify clean-host restoration against operator objectives. |

Use the [ASD Essential Eight maturity model](https://www.cyber.gov.au/publication/essential-eight-maturity-model) and [assessment process guide](https://www.cyber.gov.au/publication/essential-eight-assessment-process-guide) for the assessed environment. Record missing evidence and approved exceptions separately. Product readiness, installation acceptance and site maturity are separate decisions.

### Release security and remediation

The implementing agent owns correction and retesting. Run the following checks after the final code, policy, packaging or configuration change. Periodic operational scans continue separately.

| Check | Required action and evidence |
| --- | --- |
| SEC-01 | Freeze the candidate from a clean build. Produce `release-manifest.json` and a per-platform SBOM covering images, rules, extensions, portal, generated guides, installer, updater and recovery assets. |
| SEC-02 | Check source, configuration generation, secrets and direct and transitive dependencies. Include packaged browser code and the authorisation, error and redaction paths. |
| SEC-03 | Scan the exact shipped images and rendered deployment. Check host coverage, actual privileges, mounts, listeners, origin restrictions, logging and enforcement on an isolated installation. |
| SEC-04 | Track every confirmed finding to the affected component and owner. Repair the source, dependency, image, rule or configuration. Remove or replace affected functionality where appropriate. Preserve evidence of the original problem. |
| SEC-05 | Add a regression assertion, rebuild from versioned inputs, regenerate the inventory and rescan. Repeat functional, security, update, isolation and recovery checks. Match each correction to evidence on the new candidate. |
| SEC-06 | Require matching local and CI decisions. Prove that stale data, failed or missing checks, changed digests and unresolved findings stop automatic promotion. Promote only the verified candidate and compare deployed digests with approved ones. |

Retain restricted evidence. Produce sanitised `security-findings.json`, `scan-coverage.json`, test results, per-platform SBOMs and `release-decision.json` for the same candidate. An implementing agent cannot approve its own exception. Publishing a scan report alone leaves remediation incomplete.

## Deployment inputs and verification

| Input or verification | How to close it |
| --- | --- |
| Release artefacts | Lock the selected products to supported builds and per-platform digests. Verify trust, compatibility and security on the assembled deployment. |
| Site addresses, certificates, origin trust, local time, enrolment relay, administrator group, collector and notification destinations | Confirm the site values at commissioning. Test WebAuthn enrolment and sign-in, disabled and revoked users, role changes, session expiry, collector delivery and notification receipt. |
| Request limits, timeouts, performance and recovery targets, retention and queue capacity | Agree the operating budgets with the site and verify them under measured conditions. |
| Final brand palette | Compare the proposed theme with the square PNG and verify the rendered portal and documentation. |

## Companion material

- `OpenWAF-implementation-plan.md` — implementation order and full theme mapping.
- `OpenWAF-feature-decomposition.md` — feature ownership, examples and integration dependencies.
- `OpenWAF-portal.md` — administration boundaries and documentation requirements. The implementation plan assigns the menu to Blazor WebAssembly and the guides to Hugo.
- `OpenWafTheme.cs` — initial MudBlazor theme.
- `OpenWAF-test-plan.md` — individual cases, verdicts, evidence and release criteria.
- `essential-eight-tasks.md` — implementation tasks and site responsibilities.
