# 001 · Appliance installation and isolation · Specification

OpenWAF · 21 December 2026 · Platform engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

## Outcome and scope

An installer can prove which services are running and which clients can reach them, including immediately after boot.

Own the single root Compose project, managed Debian 13 host, bindings, isolation, reconciliation and host operations. Supply a host requirements profile and an evidence reader for customer-managed installations. The host administrator retains privileged changes there. 002 owns site semantics and 005 selects releases.

The source is the 21 December 2026 OpenWAF design, sections “Feature Decomposition”, “Functional requirements” (001), “Runtime requirements” and “Test requirements”. [Local principles](constitution-part.md) apply. Story priorities order development within this feature. They do not waive any release gate.

## User stories

### US1 · Install and reconcile a deployment · P1

The operator needs an accurate list of assets before scheduling policy, identity or maintenance work.

**Independent test** — Install a disposable Debian appliance and import a customer-host fixture against the same expected release.


| Given | When | Then |
| --- | --- | --- |
| One expected component and an optional component | the component is added, removed or rolled back | the observed inventory and versions follow the real change and missing or extra entries remain explicit |
| A valid image report but no host report | the customer variant is evaluated | the image result remains scoped to the image and the host check remains open |


**SC-001-01** — Account for every expected, unexpected, missing and unsupported component in both profiles. Refuse all mismatched host reports. The result requires every applicable expected observation for `HOST-02`, `HOST-01`, `NET-02`.

### US2 · Restrict traffic and preserve enforcement through restart · P2

A healthy private origin must only receive approved traffic.

**Independent test** — Observe an authorised client, ordinary client and management station while restarting a disposable host.


| Given | When | Then |
| --- | --- | --- |
| A reachable healthy origin | a normal client uses the direct path after the comparison exception is removed | the network denies it while normal gateway traffic still succeeds |
| A starting service without an active policy | the host or containers restart | no protected route opens early and no management interface becomes public |


**SC-001-02** — Observe zero unauthorised listener, origin or management exposures before, during and after restart. The result requires every applicable expected observation for `NET-01`, `NET-02`, `RES-03`, `NET-05`, `HOST-03`.

### US3 · Prove and maintain execution policy · P3

Inventory alone cannot demonstrate what runs.

**Independent test** — Run approved and unapproved inert fixtures on a disposable host, then compare operator workstation reports.


| Given | When | Then |
| --- | --- | --- |
| A previously trusted file replaced at its original path | execution is evaluated | the integrity change is detected and the unapproved fixture is refused |
| An annual review has lapsed | the old evidence is presented again | the review is overdue and the existing decision remains in history |


**SC-001-03** — Prove each approved and refused execution outcome with a matching record for every applicable location. Record every unverified path as a gap. The result requires every applicable expected observation for `HOST-01`, `HOST-03`.

## Functional requirements

Each row is mandatory in its applicable profile. The work items have independent operator and verification tasks in [the backlog](tasks.md).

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
| FR-001-09 | US2 | Accept setup activation requests through one host service. Take only a typed request (draft digest, expected revision, operation ID) and the candidate it names from a dedicated volume. Revalidate, activate at most once through the existing staged path and report the outcome. Grant no container host or runtime authority. | HOST-04 | — |


## Information exchanged

| Concept | Required fields | Responsibility |
| --- | --- | --- |
| Deployment | Profile, addresses, allowed and prohibited paths, services, readiness and active release | 001 compares the declared deployment with observed host and container state. |
| Inventory and installed component | Observation time, component ID, name, purpose, version, digest where applicable, source, support status and management metadata | 001 reconciles actual components with the release. 003 projects managed entries into the portal. |
| Release manifest | Commit, dependency locks, platform, software and image identities, configuration, policy and portal revisions | 005 identifies the candidate. 001 reports what is running. Verification compares the two. |


## Edge cases and acceptance

Include a missing observation, an unexpected binding, a stale host record and an unapproved binary. Verify a positive control before interpreting a negative response. Observe host sockets and effective forwarding from separate client, management and origin peers. Compare a fresh inventory and a customer evidence import after restart. Follow the [test contract](../acceptance.md) for timing, evidence, cleanup and failure classification. Feature checks supplement the original P0 and P1 families. Record them against the associated requirement.

| Case | Gate | Exercise | Required result | Requirements |
| --- | --- | --- | --- | --- |
| NET-01 | P0 | Run step 8 from the normal client and a separate authorised management location. Confirm the network policy decision. | Only declared paths work. A dead origin never counts as a successful restriction. | FR-001-04, FR-001-05 |
| NET-02 | P0 | Compare listeners, published container ports and approved paths before and after restart. | The public zone exposes only the declared frontend. Administration, metrics, fixture controls and runtime sockets remain restricted. | FR-001-02, FR-001-04, FR-001-05 |
| NET-05 | P1 | On a clean deployment disable outbound internet connectivity and voluntary sharing. | Approved local service, management and logging remain functional. No mandatory cloud registration. Stale update intelligence is reported. | FR-001-06 |
| RES-03 | P0 | Restart host and containers during ordinary traffic. | No public management exposure or startup interval with unprotected routing. Readiness follows active policy verification. | FR-001-04, FR-001-06 |
| HOST-01 | Feature check | Substitute an unexpected mount, default credential or runtime-socket exposure in an isolated candidate. | Reject each candidate. The clean deployment runs with distinct restricted identities and the declared writable paths. | FR-001-02, FR-001-07 |
| HOST-02 | Feature check | Import a valid customer-host report, then omit the boot observation and change its asset ID in independent copies. | Accept the first fixture only. Do not infer host state from the image or perform a host change. | FR-001-01, FR-001-03 |
| HOST-03 | Feature check | Compare the running baseline after an approved change, then simulate drift and a missed assessment using a controlled clock. | Schedule the change check, block unexplained drift and report stale evidence to the independent observer. | FR-001-06, FR-001-08 |
| HOST-04 | Feature check | Submit one valid request, then stale, altered, replayed, malformed, oversized and linked-path requests, interrupt the service mid-activation and remove it. | The valid request activates once. Every other request is refused with the active revision unchanged. Interruption ends admitted on a verified revision or isolated. Without the service nothing activates. | FR-001-09 |


## Control acceptance links

Use the work-order test as well as each functional case. For external obligations, the product contribution is the site evidence check. The assessor verifies the actual site result.

| Requirement | Work order | Acceptance case | Evidence |
| --- | --- | --- | --- |
| FR-001-01 | INV-10 | TEST-INV-10 | inventory-diff.json |
| FR-001-01 | INV-11 | TEST-INV-11 | support-status.json |
| FR-001-07 | EXE-10 | TEST-EXE-10 | execution-manifest-diff.json |
| FR-001-08 | EXE-12 | TEST-EXE-12 | endpoint-execution.json |
| FR-001-07 | EXE-11 | TEST-EXE-11 | execution-decisions.json |
| FR-001-08 | EXE-13 | TEST-EXE-13 | execution-review.json |


## Assumptions and dependencies

005 supplies expected platform identity and release revision. 002 supplies policy readiness and public routes. 003 supplies the private binding. 004 supplies the event contract. Use stand-ins until each consumer is ready.

The site network administrator supplies addresses, address families, interfaces, resolver, time service, jump path and approved egress. The platform owner identifies supported platforms and execution-policy coverage. Block affected bindings or claims until proved.

The first independent result is a controlled development milestone. Product and site acceptance require the integrated observations in the [plan](plan.md), [backlog](tasks.md) and [review checklist](checklist.md).

**Registered features** — 006 requests activation through this feature (FR-006-10, WIZ-10). 007 renders its variants from this feature's composition (FR-007-01, FR-007-03, FR-007-04, FR-007-07; DCK-01, DCK-03, DCK-04, DCK-07). These [006](../006-wizard/spec.md) and [007](../007-docker/spec.md) features are governed by the [006/007 amendment](../../design/constitution-amendment-006-007.md).
