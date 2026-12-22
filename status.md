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
| 001 | 4 of 43 | [handoff-001](specs/001-appliance/handoff-001.md) | In progress |
| 002 | 0 of 32 | Not started | Not started |
| 003 | 0 of 58 | Not started | Not started |
| 004 | 0 of 42 | Not started | Not started |
| 005 | 0 of 59 | Not started | Not started |

## Current activity

Wave 0 is complete apart from the two open items above. Pre-publication review done. Feature 001 is in progress: US1 logic done.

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
- [ ] Proposed theme verified against the logo: **checked and failed**, see blockers

## Outstanding integration work

| Feature and task | Waits for | Released when |
| --- | --- | --- |
| 001 T007 | 002 and 003 service fragments | A gateway fragment passes `deploy/appliance/compose_policy.py` |
| 001 T016, T018 | A Docker host with the appliance, and a release SBOM from 005 | Images are collected and joined |

## Blockers and unresolved decisions

| Item | Owner | Affects |
| --- | --- | --- |
| Before the repository is made public: an input file removed from tracking remains in the history of `main`. Choose between publishing a fresh history, rewriting it, or accepting the disclosure | Repository owner | Publication |
| Confirm the author email shown in commit history, the copyright holder in `LICENSE`, and whether the MIT licence covers the logo and name | Repository owner | Publication |
| The logo is navy and teal; the 003 plan palette uses warm gold and brown highlights. Choose: derive the accent from the logo teal, or supply the warm-highlight logo | Repository owner with 003 | 003 theme (T012 and the palette table) |
| Owners for the `ops/`, `build/`, `config/`, `commissioning/`, `runbooks/` and `records/` roots | Integration owner | Parallel work |
| Site values, budgets and approvals named in each specification's dependencies section | Site and release roles | Commissioning and acceptance, not development |
| Temporary Windows Server 2025 and IIS session for Goat | Independent verification | Reproducible Goat demonstration |
| Disposable Debian 13 replica for host, firewall and execution-policy tests | 001 | Host-level tasks in 001 and 005 |

## Next implementation action

001 T009: failing US2 assertions. Then the 002 gateway fragment, which releases 001 T007.
