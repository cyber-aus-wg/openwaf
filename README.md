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

The [active schedule](specs/README.md) begins with the compiled foundation. The first target is the [installed MVP](design/mvp-scope.md). Earlier work includes synthetic tests on a Debian 13 VM. Check the existing implementation against its actual evidence before relying on it. See [status.md](status.md) for the next task.

## Deployment profiles

| Profile | Responsibility |
| --- | --- |
| `managed-debian` | The project supplies Debian 13 host configuration, maintenance hooks and execution policy. |
| `customer-host` | The site operates host, firmware, runtime and perimeter and supplies evidence for them. |

In both, the customer owns the network perimeter, applications, endpoints, log
collector, approvals, backups and incident obligations. See
[shared acceptance](specs/acceptance.md).

## Architecture

C# is the default for custom executable behaviour. The [architecture amendment](design/OpenWAF-v2.md) separates the shared contracts, services, host operations and clients. Feature 108 owns the root Compose project and integrates service fragments.

| Area | Selected components |
| --- | --- |
| Gateway · 102 | NGINX, ModSecurity-nginx, libModSecurity 3, OWASP CRS 4.25.x LTS |
| Management · 103, 107, 114 | Private NGINX, Authelia, ASP.NET Core, standalone Blazor WebAssembly, MudBlazor and Hugo |
| Monitoring · 104, 111, 114 | Compiled telemetry adapters, rsyslog, Prometheus and Grafana OSS |
| Recovery and maintenance · 105, 106, 112, 113 | restic, host worker and compiled administration commands |

Provider access and community reporting remain deferred. Local access expiry and customer audit delivery are required.

## Features

Read the [feature index](specs/README.md) for prerequisites, specifications, plans and task lists. [Feature 100](specs/100-foundation/tasks.md) supplies the shared contracts. Services, gateway, identity, events and recovery can then progress concurrently on disjoint paths. The first complete installation is assessed at 109. System integration and release evidence have separate owners at 116 and 117.

The nine earlier queues are retired. Use the [task map](specs/task-map.csv) to follow an original item and the [archive](specs/archive/README.md) for prior evidence.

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

Read the [migration instructions](START-OPENWAF-V2.md) and follow [the implement workflow](.specify/instructions/implement.md). Use the same published candidate for the private sign-in, event capture, backup and clean-host restore. Confirm a healthy origin records one authorised write, zero writes from the denied transaction and one further authorised write.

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
