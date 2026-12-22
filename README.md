# CyberAus OpenWAF

A self-hosted reverse proxy and web application firewall for the LAN edge. It
is intended as an on-premises, open-source appliance that an independent
operator can install, verify, maintain and recover.

## Status

Planning. The specifications and repository checks exist. No appliance feature
is implemented, built, deployed or assessed.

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
services. Only feature 001 owns the root `compose.yaml` (not yet created). Each
other feature contributes its own service definitions.

| Area | Selected components |
| --- | --- |
| Gateway (002) | NGINX, ModSecurity-nginx, libModSecurity 3, OWASP CRS 4.25.x LTS |
| Management (003) | Separate private NGINX, Authelia, standalone Blazor WebAssembly, MudBlazor, Hugo |
| Monitoring (004) | rsyslog, Prometheus, Grafana OSS |
| Recovery (005) | restic, with updates coordinated through 001 |

Deferred: 006 provider access and 007 community reporting. Local access expiry
and customer audit delivery are required now.

## Features

| Feature | Specification | Plan | Tasks |
| --- | --- | --- | --- |
| 001 Appliance installation and isolation | [spec](specs/001-appliance/spec.md) | [plan](specs/001-appliance/plan.md) | [tasks](specs/001-appliance/tasks.md) |
| 002 Web application protection | [spec](specs/002-protection/spec.md) | [plan](specs/002-protection/plan.md) | [tasks](specs/002-protection/tasks.md) |
| 003 Secure administration and documentation | [spec](specs/003-administration/spec.md) | [plan](specs/003-administration/plan.md) | [tasks](specs/003-administration/tasks.md) |
| 004 Monitoring and incident response | [spec](specs/004-monitoring/spec.md) | [plan](specs/004-monitoring/plan.md) | [tasks](specs/004-monitoring/tasks.md) |
| 005 Updates, backup and recovery | [spec](specs/005-maintenance/spec.md) | [plan](specs/005-maintenance/plan.md) | [tasks](specs/005-maintenance/tasks.md) |

Progress: [status](status.md), [changelog](CHANGELOG.md), [engineering notes](NOTES.md).

Shared: [agent instructions](AGENTS.md), [acceptance](specs/acceptance.md),
[control matrix](specs/control-matrix.json).

[OpenWAF-specifications.md](design/OpenWAF-specifications.md) is a dated reading copy
(21 December 2026) of these documents, including a snapshot of the agent
instructions. Edit the individual documents. The copy is not regenerated and
will fall behind.

## Verify the repository

Python 3, standard library only, no network access:

```bash
python3 tools/verify_repository.py
python3 -m unittest discover -s tests/repository -p 'test_*.py'
```

These are structural checks. See [tests](tests/README.md).

## Wave 0 prerequisites

1. Check the licence, exclusions, public design and the square logo. The
   [design documents](design/README.md) and [logo](artwork/README.md) are
   supplied; the final palette is not yet verified against the logo.
2. Agree the [shared contracts](schemas/README.md) and
   [synthetic fixtures](tests/fixtures/README.md). None is defined yet.
3. Establish one local and CI entry point per test suite.
4. Run the packaged gateway compatibility check before real gateway integration.

After the contracts and examples are accepted, features proceed on the
`experimental` branch. The first integrated demonstration is an authorised write, then a
harmless marked denial with no origin receipt, then another successful control
write.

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

[MIT](LICENSE) for CyberAus-authored material. Third-party components keep
their own licences and notices, including Grafana OSS under AGPLv3.
