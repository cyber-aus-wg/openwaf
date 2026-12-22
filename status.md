# OpenWAF · Implementation status

## Feature index

- [ ] [001 · Appliance installation and isolation](specs/001-appliance/) — depends on: 002, 003, 004, 005
- [ ] [002 · Web application protection](specs/002-protection/) — depends on: 001, 004, 005
- [ ] [003 · Secure administration and documentation](specs/003-administration/) — depends on: 001, 004, 005
- [ ] [004 · Monitoring and incident response](specs/004-monitoring/) — depends on: 001, 002, 003, 005
- [ ] [005 · Updates, backup and recovery](specs/005-maintenance/) — depends on: 001, 002, 003, 004

`[X]` means completed and verified: every task ticked with evidence, the
checklist recorded against evidence and no deferred work. Dependencies are the
integration dependencies each specification declares under "Assumptions and
dependencies". They are mutual, so each feature starts against shared examples
and stand-ins and integrates later.

Last updated: 2026-12-22

## Feature state

| Feature | Tasks done | Handoff | State |
| --- | --- | --- | --- |
| 001 | 0 of 43 | Not started | Not started |
| 002 | 0 of 32 | Not started | Not started |
| 003 | 0 of 58 | Not started | Not started |
| 004 | 0 of 42 | Not started | Not started |
| 005 | 0 of 59 | Not started | Not started |

## Current activity

Wave 0, repository foundation. No feature implementation has started.

## Wave 0 prerequisites

- [x] Licence, ignore rules, public design, README and five feature packages present
- [x] Square logo supplied and its header checked
- [x] Repository checks run locally and in the CI definition
- [x] Development tools installed and pinned (`tools/install-dev-tools.sh`)
- [x] Constitution ratified (`.specify/memory/constitution.md`)
- [x] First commit on `main` (09f2875, pushed to origin)
- [x] `experimental` branch created from `main`
- [ ] Twelve shared contracts defined ([catalogue](schemas/README.md))
- [ ] Thirteen shared fixtures created ([catalogue](tests/fixtures/README.md))
- [ ] One local and CI entry point per test suite
- [ ] Packaged OWASP CRS NGINX image check under Compose (gates gateway integration)
- [ ] Proposed theme verified against the logo

## Outstanding integration work

None yet. Record each deferred item here with the feature, task, the
dependency it waits for and the condition that releases it.

## Blockers and unresolved decisions

| Item | Owner | Affects |
| --- | --- | --- |
| `design/network-appliance-common-guidance.md` describes itself as private input and is now committed and pushed on `main`; confirm that publication is intended | Repository owner | Publication boundary |
| Whether contracts named under `config/` and `portal/schema/` move to `schemas/` | Integration owner with 003 | Contract definition |
| Owners for the `ops/`, `build/`, `config/`, `commissioning/`, `runbooks/` and `records/` roots | Integration owner | Parallel work |
| Site values, budgets and approvals named in each specification's dependencies section | Site and release roles | Commissioning and acceptance, not development |
| Temporary Windows Server 2025 and IIS session for Goat | Independent verification | Reproducible Goat demonstration |
| Disposable Debian 13 replica for host, firewall and execution-policy tests | 001 | Host-level tasks in 001 and 005 |

## Next implementation action

Complete the open Wave 0 prerequisites, starting with the shared contracts and
fixtures. Then begin 001 at T001.
