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
| 001 | 9 of 43 | [handoff-001](specs/001-appliance/handoff-001.md) | In progress: composition, path rules, activation and execution policy observed on a test VM; no installer |
| 002 | 6 of 32 | [handoff-002](specs/002-protection/handoff-002.md) | In progress: gateway publish and policy slice on synthetic origins; independent verdict work not started |
| 003 | 5 of 58 | [handoff-003](specs/003-administration/handoff-003.md), [website](specs/003-administration/handoff-003-website.md) | In progress: portal, identity fragment and public website; control work orders not started |
| 004 | 8 of 42 | [handoff-004](specs/004-monitoring/handoff-004.md) | In progress: component rig and gateway event adapter; other producers missing |
| 005 | 14 of 59 | [handoff-005](specs/005-maintenance/handoff-005.md) | In progress: release, recovery and gate logic on fixtures; no timers or feeds |

## Current activity

A first implementation pass has covered all five features. No feature is
complete, nothing is installable and no acceptance case is claimed as passed.
The first proof (authorised write once, denied write never, control write once)
holds on a Debian 13 test VM with a synthetic origin.

## Wave 0 prerequisites

- [x] Licence, ignore rules, public design, README and five feature packages present
- [x] Square logo supplied and its header checked
- [x] Repository checks run locally and in the CI definition
- [x] Development tools installed and pinned (`tools/install-dev-tools.sh`)
- [x] Constitution ratified (`.specify/memory/constitution.md`)
- [x] First commit on `main` (09f2875, pushed to origin)
- [x] `experimental` branch created from `main`
- [ ] Twelve shared contracts defined ([catalogue](schemas/README.md)): drafted and example-tested; producer and consumer tests arrive with each feature
- [X] Thirteen shared fixtures created ([catalogue](tests/fixtures/README.md))
- [X] One local and CI entry point per test suite (`tools/test.sh`; the changed CI workflow has not yet run on GitHub)
- [X] Packaged OWASP CRS NGINX image check under Compose, linux/amd64 (6 of 6 pass; [what it shows](tests/protection/packaged/README.md))
- [X] Proposed theme verified against the Working Group badge, with WCAG 2.2 AA contrast (`tools/test.sh branding`)

## Outstanding integration work

| Feature and task | Waits for | Released when |
| --- | --- | --- |
| 001 T016, T018 | A Docker host with the appliance, and a release SBOM from 005 | Images are collected and joined |

## Blockers and unresolved decisions

| Item | Owner | Affects |
| --- | --- | --- |
| Before the repository is made public: an input file removed from tracking remains in the history of `main`. Choose between publishing a fresh history, rewriting it, or accepting the disclosure | Repository owner | Publication |
| Confirm the author email shown in commit history, and that the group is content for the MIT licence to cover the product logo file | Repository owner | Publication |
| Legal review of `DISCLAIMER.md`; a binding indemnity would need a licence that carries one, such as Apache-2.0 | Repository owner | Publication |
| Owners for the `ops/`, `build/`, `config/`, `commissioning/`, `runbooks/` and `records/` roots | Integration owner | Parallel work |
| Site values, budgets and approvals named in each specification's dependencies section | Site and release roles | Commissioning and acceptance, not development |
| Temporary Windows Server 2025 and IIS session for Goat | Independent verification | Reproducible Goat demonstration |
| Independent reviewer and verifier, separate from the implementer | Independent verification | Review tasks in every feature and all acceptance cases |
| Test-only Python origin images carry three fixable setuptools findings; Debian host packages not scanned; 1 critical libxml2 finding in the gateway has no published fix ([report](specs/005-maintenance/security-scan-2026-12-22.md)) | 005 | Release gates |

## Next implementation action

001: the installer, in the order given in its handoff. Then wire the remaining
event producers (004) and the scheduled jobs (005).
