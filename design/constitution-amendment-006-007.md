# Constitution amendment for 006 and 007

**Status: applied as constitution 2.0.0 on 2026-12-23.** The repository owner,
who also owns the interfaces of 001 to 005, accepted D1 to D5 and approved the
changes. No independent review is recorded. The paths below are now permitted as
designed; none is implemented or tested.

Drafted 2026-12-23. Registration: [006 and 007](../specs/006-007-integration.md).
The text below records the change as proposed; the
[constitution](../.specify/memory/constitution.md) is authoritative.

## Decision requested

Admit [006 setup wizard](../specs/006-wizard/spec.md) and
[007 Docker distribution](../specs/007-docker/spec.md) as features. Provider
access and community reporting, which held those numbers, stay deferred and
unnumbered.

**Proposed version: 1.1.0 → 2.0.0.** Principle X now says the portal is
read-only. 006 adds a private write function beside it, which redefines that
rule, and Governance makes a redefinition MAJOR.

## Text changes

### III. Isolation and Least Privilege: add

- The private setup functions (`/setup` and `/api/setup`) are reachable only on
  the management listener. The setup service holds no host, container runtime,
  restart, signing or release authority. It requests activation of a site
  revision from a host service that 001 owns, which accepts one typed request
  (draft digest, expected revision and operation ID) from a dedicated volume.
  Where that service is absent, the wizard cannot activate.
- A site revision made by the wizard is not signed. It is bound to the
  operator's authorised operation record. Policy bundles remain signed off the
  appliance.
- Installation variants are rendered from the single service definition that 001
  owns. A variant that omits a service needs a verified equivalent control, or
  the deployment is blocked. A variant never weakens inspection, identity or
  origin isolation.

### IV. Configure Before Code: replace the last bullet

Now:

> 006 provider access and 007 community reporting stay deferred and out of the
> standard installation and its exposed ports.

Proposed:

> Provider access and community reporting stay deferred, unnumbered and out of
> every installation variant and its exposed ports.

### V. Authority at the Destination: add

- First-run enrolment is possible only through a local, single-use, expiring
  mechanism on the private path. It ends when the first administrator is
  enrolled and grants no configuration access by itself.

### X. Operable by Someone Else: replace the third bullet

Now:

> The portal is read-only, derived from verified inventory, and shows each
> managed component exactly once. Removed routes are revoked even when
> regeneration fails.

Proposed:

> The portal catalogue is read-only, derived from verified inventory, and shows
> each managed component exactly once. Removed routes are revoked even when
> regeneration fails. Configuration changes are made only through the separate
> private setup functions.
>
> A variant without bundled management ships its guides and recovery copy with
> the bundle. Its portal cases are `NotApplicable` only with evidence that no
> portal is installed.

### Technical Constraints, Stack: add

> 006 adds a private ASP.NET Core Minimal API and a protected server-side draft
> store. The store holds no secrets or keys and is not active configuration. The
> Core and Standard variants may omit the 004 observation services only where
> the site supplies verified equivalents. Local security logs and protected
> delivery are required in every variant.

### Feature Addenda: add two rows

| Feature | Binding addendum principles | Sole owner of |
| --- | --- | --- |
| 006 Setup wizard | Private mutation; drafts convey no authority; secret exclusion; contracts first | Setup views, setup API, saved drafts |
| 007 Docker distribution | No weakening by variant; approved bindings; consistent release state; same evidence duties | Variant templates, bundles and distribution |

The addenda are [006](../specs/006-wizard/constitution-part.md) and
[007](../specs/007-docker/constitution-part.md). Approval adopts them and removes
their "Proposed addition" line.

## Proposed network and control paths

Each stays disabled until implemented and its denial test passes. Ports marked "to assign" are fixed in the
design before implementation.

| # | Source → destination | Protocol, port | Authenticated role | Logging | Denial test | Removal |
| --- | --- | --- | --- | --- | --- | --- |
| F1 | Administrator → management NGINX `/setup`, `/api/setup` | HTTPS, private address 443 | Administrator, password and WebAuthn | Access log and 004 sign-in events | Public-side peer and unauthenticated direct request refused | Remove the two locations |
| F2 | Management NGINX → setup API | HTTP on a new internal network, port to assign | Identity re-checked by the API | API audit record | Forged identity header from another container refused | Remove service and network |
| F3 | Setup API → Authelia | HTTP 9091, `identity` network | Current grant lookup | Identity and API audit | Revoked or expired grant refused | Remove the network membership |
| F4 | Connection check helper (separate, unprivileged) → approved origin | HTTPS, approved port | No user credentials sent | Destination and result | Unlisted destination, redirect and rebinding refused | Remove the helper and its egress network |
| F5 | Setup API → 001 host service | Dedicated volume, no network | Administrator grant and operation ID | Intent and outcome | Stale revision and altered request cause no publication | Remove the volume and service |
| F6 | Setup API → 004 delivery | Producer log volume, no network | Service identity | Is the log | Missing audit path blocks activation | Remove the volume mount |
| F7 | Certificate provisioning → ACME authority | HTTPS 443, outbound | ACME account key | Order and result | Unapproved authority refused | Remove egress and account |
| F8 | ACME authority → gateway, HTTP-01 | **Not permitted in the first release.** Port 80 stays closed; use certificate import or DNS-01 | None | None | Port 80 refuses connections | Nothing to remove |

## Requirements and negative tests

All are planned. **None has been executed.**

| Rule | Requirements | Cases |
| --- | --- | --- |
| Setup is private and authorised at the destination | FR-006-03, FR-006-04, FR-006-11 | WIZ-03, WIZ-04, WIZ-11 |
| Only approved destinations are contacted | FR-006-05 | WIZ-05 |
| Drafts and refusals change nothing active | FR-006-02, FR-006-10 | WIZ-02, WIZ-10 |
| Variants do not weaken protection or isolation | FR-007-03, FR-007-04, FR-007-07, FR-007-08 | DCK-03, DCK-04, DCK-07, DCK-08 |
| Missing services do not expose or silence anything | FR-007-06, FR-007-12 | DCK-06, DCK-12 |

## Decisions

Accepted by the repository owner on 2026-12-23.

| # | Question | Decision |
| --- | --- | --- |
| D1 | How does the setup API request activation? | A small 001 host service that accepts one typed request from a dedicated volume. No container gains host or runtime authority |
| D2 | Is a site declaration from the wizard signed? | No. Policy bundles stay signed off the appliance; the site revision is bound to the operator's authorised operation record |
| D3 | Is HTTP-01 allowed? | Not in the first release. Certificate import and DNS-01 |
| D4 | Where does the connection check run? | In a separate unprivileged helper limited to approved destinations |
| D5 | Do the portal gates apply without a portal? | `NotApplicable`, only with evidence that no portal is installed |

The setup API reaches the D4 helper over an internal network only; the port is
fixed with F2.

## Affected owners

| Feature | What changes for it | Review |
| --- | --- | --- |
| 001 | Activation request interface; variant rendering from its service definition | Approved by owner, 2026-12-23 |
| 002 | Validation called for wizard candidates; same site contract for 007 import | Approved by owner, 2026-12-23 |
| 003 | New private routes, enrolment, setup views in its web client | Approved by owner, 2026-12-23 |
| 004 | New audit producer; variants without bundled observation | Approved by owner, 2026-12-23 |
| 005 | Recovery covers drafts and identity; bundles and variant switching | Approved by owner, 2026-12-23 |

## Approval

| Role | Name | Date | Decision (D1 to D5 and version) |
| --- | --- | --- | --- |
| Repository owner | Accepted | 2026-12-23 | D1 to D5 as above; 2.0.0 |
| Independent reviewer | | | |
