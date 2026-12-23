# OpenWAF · Implementation status

## Feature index

- [ ] [001 · Appliance installation and isolation](specs/001-appliance/) — depends on: 002, 003, 004, 005
- [ ] [002 · Web application protection](specs/002-protection/) — depends on: 001, 004, 005
- [ ] [003 · Secure administration and documentation](specs/003-administration/) — depends on: 001, 004, 005
- [ ] [004 · Monitoring and incident response](specs/004-monitoring/) — depends on: 001, 002, 003, 005
- [ ] [005 · Updates, backup and recovery](specs/005-maintenance/) — depends on: 001, 002, 003, 004
- [ ] [006 · Setup wizard and configuration API](specs/006-wizard/) — depends on: 001, 002, 003, 004, 005
- [ ] [007 · Docker distribution and installation variants](specs/007-docker/) — depends on: 001, 002, 003, 004, 005, 006

`[X]` means completed and verified: every task ticked with evidence, the
checklist recorded against evidence and no deferred work. Dependencies are the
integration dependencies each specification declares under "Assumptions and
dependencies"; for 006 and 007 they follow the
[registration](specs/006-007-integration.md). Those of 001 to 005 are mutual, so
each starts against shared examples and stand-ins and integrates later.

Last updated: 2026-12-23

## Feature state

| Feature | Tasks done | Handoff | State |
| --- | --- | --- | --- |
| 001 | 13 of 48 | [handoff-001](specs/001-appliance/handoff-001.md) | In progress: composition, path rules, activation and execution policy observed on a test VM; no installer. Activation request service, its published status and the 005 host jobs checked on the test VM; no setup API yet |
| 002 | 12 of 32 | [handoff-002](specs/002-protection/handoff-002.md) | In progress: fixtures, parity and browser suite, SC-002-02 run and shipped-policy baseline on synthetic origins; independent verdict work not started |
| 003 | 6 of 58 | [handoff-003](specs/003-administration/handoff-003.md), [website](specs/003-administration/handoff-003-website.md) | In progress: portal, identity, grant enforcement and recovery package on loopback; not integrated; control work orders mostly not started |
| 004 | 9 of 42 | [handoff-004](specs/004-monitoring/handoff-004.md) | In progress: gateway and identity events; activation converter not wired; maintenance and host producers missing |
| 005 | 17 of 59 | [handoff-005](specs/005-maintenance/handoff-005.md) | In progress: feed and scanner database refresh, assessment, backup job and timer units on fixtures; installed and run on the 001 test VM; no site host, real feed or inventory |
| 006 | 6 of 62 | [handoff-006](specs/006-wizard/handoff-006.md) | US1 data contracts built (T002-T007), with explicit rebase and offered-settings limits; WIZ-01 and WIZ-02 open (no WebAssembly, HTTP or identity run); started ahead of order at the user's request |
| 007 | 4 of 39 | [handoff-007](specs/007-docker/handoff-007.md) | In progress: Core gateway-only first run, site declarations and first proof pass on a development host (T003-T006); IPv6 blocked on the Docker daemon; independent run pending |

## Current activity

A first implementation pass has covered features 001 to 005; 006 has its data contracts and 007 its first Core slice. No feature is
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
- [ ] Shared contracts defined ([catalogue](schemas/README.md)): drafted and example-tested; producer and consumer tests arrive with each feature
- [X] Thirteen shared fixtures created ([catalogue](tests/fixtures/README.md))
- [X] One local and CI entry point per test suite (`tools/test.sh`; the changed CI workflow has not yet run on GitHub)
- [X] Packaged OWASP CRS NGINX image check under Compose, linux/amd64 (6 of 6 pass; [what it shows](tests/protection/packaged/README.md))
- [X] Proposed theme verified against the Working Group badge, with WCAG 2.2 AA contrast (`tools/test.sh branding`)

## Outstanding integration work

| Feature and task | Waits for | Released when |
| --- | --- | --- |
| 001 T016, T018 | A Docker host with the appliance, and a release SBOM from 005 | Images are collected and joined |
| 002 T022 | 004, 001 and 005 consume `observations.jsonl` and `identity.json`; 003 publishes the procedures | Output consumed and checked |
| 004 activation events | 001 runs `deploy/monitoring/adapter/activation.py` on the host and installs the adapter files | Converter job installed |
| 003 T007, T031 | 001 installs the management fragment and supervises `deploy/identity/grants.py watch` (needs python3-yaml, python3-jsonschema, `tools/contracts.py`, `schemas/`); 005 reconciles after restore before management is reachable | Installed profile exists |
| 003 T008, T015 | A running 002 behind the same composition | Portal and gateway outage cases can run |
| 005 T028 | 001 supplies the asset list (running versions, image digests, `changedAt`); real vendor advisories | Inventory assets are assessed |

## Blockers and unresolved decisions

| Item | Owner | Affects |
| --- | --- | --- |
| Wizard activation (D1): host service checked on the test VM (001 T048). T047 stays open until a setup API service exists to mount the volume and report its absence | 001, 006 | 006 T042, 007 Standard and Full |
| Before the repository is made public: an input file removed from tracking remains in the history of `main`. Choose between publishing a fresh history, rewriting it, or accepting the disclosure | Repository owner | Publication |
| Confirm the author email shown in commit history, and that the group is content for the MIT licence to cover the product logo file | Repository owner | Publication |
| Legal review of `DISCLAIMER.md`; a binding indemnity would need a licence that carries one, such as Apache-2.0 | Repository owner | Publication |
| Owners for the `ops/`, `build/`, `config/`, `commissioning/`, `runbooks/` and `records/` roots | Integration owner | Parallel work |
| Site values, budgets and approvals named in each specification's dependencies section | Site and release roles | Commissioning and acceptance, not development |
| Temporary Windows Server 2025 and IIS session for Goat | Independent verification | Reproducible Goat demonstration |
| Independent reviewer and verifier, separate from the implementer | Independent verification | Review tasks in every feature and all acceptance cases |
| Test-only Python origin images carry three fixable setuptools findings; Debian host packages not scanned; 1 critical libxml2 finding in the gateway has no published fix ([report](specs/005-maintenance/security-scan-2026-12-22.md)) | 005 | Release gates |

## Next implementation action

**Standing instruction from the owner (2026-12-23):** implement every task in all
features, against real running services rather than stand-ins. Run background
agents on Haiku and check their work. The checkpoint
commit that carries this file is on `experimental` and `main`; continue from it. A task that needs a person,
environment or site value that is not available stays unticked and is listed with
what it needs. "Real services" means the actual components on the test VM or an
isolated Compose project; tests still use synthetic identities and never contact
real notification endpoints (constitution VI).

Start waves of Haiku agents on unblocked tasks, one per feature with separate
paths, after reading the handoffs. First items: the 001 installer and the
activation converter job (004); the management fragment and grant watcher (003,
001); rerun the 005 maintenance proof on the test VM; signed policy `limits` for
006 (002); 007 US1 origin-identity and restart-window cases.
