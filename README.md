# CyberAus OpenWAF

<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="artwork/logo-dark.png">
    <img src="artwork/logo.png" alt="OpenWAF logo" width="220">
  </picture>
  <img src="artwork/cyber-aus-wg-badge.png" alt="CyberAus Working Group badge" width="160">
</p>

An open-source project of the **CyberAus Working Group**, a group of volunteers.

> [!WARNING]
> **Under active development. Not validated for production.** There is no
> installer or release, and nothing has been independently verified or security
> assessed. Do not rely on it, and do not place it in front of a live
> application.

A self-hosted reverse proxy and web application firewall for the LAN edge. It
is intended as an on-premises, open-source appliance that an independent
operator can install, verify, maintain and recover.

## Status

Early development. All nine features are in progress; none is complete. Parts
of features 001 to 005 have been tested with synthetic sites on a development
machine and a Debian 13 test VM; the rest of the work is open. The owner has
set an [MVP scope](design/mvp-scope.md) for the current push: an installable
Core appliance demonstrating the first proof (an authorised write reaching the
origin once, a denied test write reaching it zero times, then another
successful write), with private sign-in, basic event collection, and backup
with restore. Everything else is deferred, not cancelled. [status.md](status.md) lists what is open.

## Deployment profiles

| Profile | Responsibility |
| --- | --- |
| `managed-debian` | The project supplies Debian 13 host configuration, maintenance hooks and execution policy. |
| `customer-host` | The site operates host, firmware, runtime and perimeter and supplies evidence for them. |

In both, the customer owns the network perimeter, applications, endpoints, log
collector, approvals, backups and incident obligations. See
[shared acceptance](specs/acceptance.md).

## Architecture

One on-premises Docker Compose project with separate public and management
services. Only feature 001 owns the root `compose.yaml`; each other feature
contributes its own service definitions.

| Area | Selected components |
| --- | --- |
| Gateway (002) | NGINX, ModSecurity-nginx, libModSecurity 3, OWASP CRS 4.25.x LTS |
| Management (003) | Separate private NGINX, Authelia, standalone Blazor WebAssembly, MudBlazor, Hugo |
| Monitoring (004) | rsyslog, Prometheus, Grafana OSS |
| Recovery (005) | restic, with updates coordinated through 001 |

Deferred: provider access and community reporting. Local access expiry and
customer audit delivery are required now.

## Features

| Feature | Specification | Plan | Tasks |
| --- | --- | --- | --- |
| 001 Appliance installation and isolation | [spec](specs/001-appliance/spec.md) | [plan](specs/001-appliance/plan.md) | [tasks](specs/001-appliance/tasks.md) |
| 002 Web application protection | [spec](specs/002-protection/spec.md) | [plan](specs/002-protection/plan.md) | [tasks](specs/002-protection/tasks.md) |
| 003 Secure administration and documentation | [spec](specs/003-administration/spec.md) | [plan](specs/003-administration/plan.md) | [tasks](specs/003-administration/tasks.md) |
| 004 Monitoring and incident response | [spec](specs/004-monitoring/spec.md) | [plan](specs/004-monitoring/plan.md) | [tasks](specs/004-monitoring/tasks.md) |
| 005 Updates, backup and recovery | [spec](specs/005-maintenance/spec.md) | [plan](specs/005-maintenance/plan.md) | [tasks](specs/005-maintenance/tasks.md) |
| 006 Setup wizard and configuration API | [spec](specs/006-wizard/spec.md) | [plan](specs/006-wizard/plan.md) | [tasks](specs/006-wizard/tasks.md) |
| 007 Docker distribution and installation variants | [spec](specs/007-docker/spec.md) | [plan](specs/007-docker/plan.md) | [tasks](specs/007-docker/tasks.md) |
| 008 Rule updates | [spec](specs/008-rule-updates/spec.md) | [plan](specs/008-rule-updates/plan.md) | [tasks](specs/008-rule-updates/tasks.md) |
| 009 Consolidation | [spec](specs/009-consolidation/spec.md) | [plan](specs/009-consolidation/plan.md) | [tasks](specs/009-consolidation/tasks.md) |

Progress: [status](status.md), [changelog](CHANGELOG.md), [engineering notes](NOTES.md).

Shared: [agent instructions](AGENTS.md), [acceptance](specs/acceptance.md),
[control matrix](specs/control-matrix.json).

[OpenWAF-specifications.md](design/OpenWAF-specifications.md) is a dated reading copy
(21 December 2026) of these documents, including a snapshot of the agent
instructions. Edit the individual documents. The copy is not regenerated and
will fall behind.

## Verify the repository

Structural checks need Python 3 and the pinned packages in
`tests/requirements.txt`; the gateway check also needs Docker:

```bash
tools/test.sh repository contracts
tools/test.sh                  # everything; see the script for tool needs
```

None of these verifies an appliance. See [tests](tests/README.md).

## Next steps

The next step is the integration chain that makes the Core appliance
installable: the setup API service behind the activation request, host timer
registration, and the private configuration API handlers (see the
[MVP scope](design/mvp-scope.md) for the order). The first demonstration (an
authorised write, then a harmless marked denial with no origin receipt, then
another successful write) has run on a test VM with a synthetic origin; it
still needs independent verification with real peers.

## Layout and ownership

| Path | Contents |
| --- | --- |
| [src](src/README.md) | Shared assembly and web client |
| [deploy](deploy/README.md) | Deployment definitions by feature |
| [schemas](schemas/README.md) | Shared contracts |
| [policies](policies/README.md) | Gateway rules and other policy |
| [portal](portal/README.md) | Management portal content and recovery copy |
| [tools](tools/README.md) | Repository and operator utilities |
| [tests](tests/README.md) | Fixtures and verification suites |
| [docs](docs/README.md) | Operator and developer guides |

See [CONTRIBUTING](CONTRIBUTING.md) for working practice.

## Licence

[MIT](LICENSE) (SPDX `MIT`) for CyberAus-authored material. Third-party material
keeps its own licence. See [third-party notices](THIRD-PARTY-NOTICES.md).

Copyright © 2026 CyberAus Working Group. Made by volunteers and provided as is,
with **no warranty and no liability**. Read the
[disclaimer](DISCLAIMER.md) before using it. Names and logos are
[not covered by the licence](artwork/NOTICE.md).
