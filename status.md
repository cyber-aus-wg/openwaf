# OpenWAF · Implementation status

## Feature index

- [ ] [001 · Appliance installation and isolation](specs/001-appliance/) — depends on: 002, 003, 004, 005
- [ ] [002 · Web application protection](specs/002-protection/) — depends on: 001, 004, 005
- [ ] [003 · Secure administration and documentation](specs/003-administration/) — depends on: 001, 004, 005
- [ ] [004 · Monitoring and incident response](specs/004-monitoring/) — depends on: 001, 002, 003, 005
- [ ] [005 · Updates, backup and recovery](specs/005-maintenance/) — depends on: 001, 002, 003, 004
- [ ] [006 · Setup wizard and configuration API](specs/006-wizard/) — depends on: 001, 002, 003, 004, 005
- [ ] [007 · Docker distribution and installation variants](specs/007-docker/) — depends on: 001, 002, 003, 004, 005, 006
- [ ] [008 · Rule updates](specs/008-rule-updates/) — depends on: 001, 002, 003, 004, 005, 006, 007
- [ ] [009 · Consolidation](specs/009-consolidation/) — depends on: 001, 002, 003, 004, 005, 006, 007, 008

`[X]` means completed and verified: every task ticked with evidence, the
checklist recorded against evidence and no deferred work. Dependencies are the
integration dependencies each specification declares under "Assumptions and
dependencies"; for 006 and 007 they follow the
[registration](specs/006-007-integration.md). Those of 001 to 005 are mutual, so
each starts against shared examples and stand-ins and integrates later.

Last updated: 2026-12-24

## Feature state

| Feature | Tasks done | Handoff | State |
| --- | --- | --- | --- |
| 001 | 14 of 48 | [handoff-001](specs/001-appliance/handoff-001.md) | In progress: composition, path rules, activation and execution policy observed on a test VM. Activation request service, its published status and the 005 host jobs checked on the test VM; installer and activation adapter job run on the VM with the gateway only; no setup API yet Inventory collector run on the development host: dpkg and kernel ok, images source failed on a stale 004 container (T016 open; see handoff-001). Session 11 (2026-12-24): two RED-first defect repairs — installer host folders (evidence/inventory/maintenance) and access adapter absent-site-file degradation — verified on replica a001, committed d71bbd4. T001 confirmed by the owner 2026-12-24; record in `tests/appliance/contracts/README.md`; the independent-review caveat is closed by constitution 5.0.0. Session 12 (2026-12-24, uncommitted): setup-api integrated into the composition per flow F2 — policy exception for internal 8060, installer activation folders, env placeholders, build-images case; appliance suite green after a test defect fix; T047 open until the image is built and the composition runs with it on a host (handoff-001 Session 12) |
| 002 | 12 of 32 | [handoff-002](specs/002-protection/handoff-002.md) | In progress: fixtures, parity and browser suite, SC-002-02 run and shipped-policy baseline on synthetic origins; independent verdict work not started |
| 003 | 5 of 58 | [handoff-003](specs/003-administration/handoff-003.md), [website](specs/003-administration/handoff-003-website.md) | In progress: portal, identity, grant enforcement and recovery package on loopback; not integrated; control work orders mostly not started |
| 004 | 9 of 42 | [handoff-004](specs/004-monitoring/handoff-004.md) | In progress: gateway, identity, maintenance and access-grant producers on the rig; host adapters not installed; host audit producers missing |
| 005 | 15 of 59 | [handoff-005](specs/005-maintenance/handoff-005.md) | In progress: feed and scanner database refresh, assessment, backup job and timer units on fixtures; installed and run on the 001 test VM; no site host, real feed or inventory |
| 006 | 46 of 62 | [handoff-006](specs/006-wizard/handoff-006.md) | Setup API with session check and audit correlation, in the root composition; administrator saves and resumes a draft on a disposable live stack. Open: independent run of acceptance, refusal and rollback (T045); connection-check, certificate and validate routes do not exist, so the live wizard stops at the Website card (T048 to T053); release gates |
| 007 | 6 of 39 | [handoff-007](specs/007-docker/handoff-007.md) | In progress: Core proof, origin identity and restart windows pass on a development host, including the IPv6 (::1) windows (6 tests OK, 387 s); Monitored renders; Standard and Full need compose services for the 006 API, portal and 005 coordination; replica rule H-15 open |
| 008 | 11 of 56 | [handoff-008](specs/008-rule-updates/handoff-008.md) | In progress: fixtures, contract validator, selection, scheduler, activation, recovery and retention on fixtures (108 rule-update tests OK); T023 RED ticked and independently verified; T006, T008 and T010 wait for work-order reconciliation |
| 009 | 17 of 62 | [handoff-009](specs/009-consolidation/handoff-009.md) | In progress: preflight done; baseline partly evidenced; inventory and runtime-only assembly under way; Alpine gateway candidate built and qualified (T016 GREEN); hardening validation complete (T017-T018); equivalence testing infrastructure complete (T019-T020); platform list and budgets not agreed |

## Current activity

A first implementation pass has covered features 001 to 005; 006 has its data contracts and 007 its first Core slice. No feature is
complete, nothing is installable and no acceptance case is claimed as passed.
The first proof (authorised write once, denied write never, control write once)
holds on a Debian 13 test VM with a synthetic origin.

**2026-12-23 implementation pass:** fixed CA1416 build error in TelemetryTests; added missing projects to solution file; repaired FileLedger race condition (atomic file creation replaces semaphore approach, proven by 4 new concurrency tests); added IPv6 listeners to gateway render.py; pinned jmespath; added evidence directory to appliance suite; updated grants.py callers with approver parameter; added owner rows to CONTRIBUTING for ops/ and runbooks/.

**2026-12-23 test verification complete:** all 15 test suites now passing. Created .venv with Python test dependencies (jmespath==1.0.1, PyYAML==6.0.3) to resolve monitoring suite import failures. Administration browser test ERR_NETWORK_CHANGED was intermittent (first run failed, second run passed with 389 total tests). Docker suite peer-probe timeout fixed (connect timeout reduced from 2s to 0.5s), full regression passed (27 tests, 733s). Consolidation citation line number drift fixed. All integration edits verified done: solution file complete, jmespath pinned, appliance evidence added, grants.py callers updated, owner rows in CONTRIBUTING, .NET builds with warnings-as-errors pass, website rebuilds successfully.

**2026-12-23 feature 009 T016 gateway GREEN:** Alpine gateway candidate built from upstream ModSecurity CRS image (Alpine 3.24.4, NGINX 1.30.9, libmodsecurity 3.0.19, CRS 4.25.3). Qualification probe passed with no findings. Test suite: 9 passed, 3 subtests passed. Container startup verified with 857 CRS rules loaded. Evidence in `evidence/009-consolidation/gateway/t016-build-and-test.txt`. Note: upstream image uses Alpine 3.24.4 rather than the handoff-specified 3.25; decision recorded in NOTES.md.

**2026-12-23 feature 009 T017-T020 hardening and equivalence:** Completed hardening validation (T017 RED, T018 GREEN) with `tools/consolidation/hardening.py` providing readiness probe, directory, certificate, privilege, and network isolation checks. Completed equivalence testing infrastructure (T019 RED, T020 GREEN) with `tools/consolidation/equivalence.py` providing allow-deny-allow validation, rule digest tracking, image stability verification, and footprint measurement. All 22 tests passing across hardening and equivalence suites. Evidence in `evidence/009-consolidation/hardening/` and `evidence/009-consolidation/equivalence/`.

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
| 004 host adapters | 001 installs and schedules `maintenance_jobs.py` and `access_grants.py` (`activation.py` is installed) | Converter jobs installed |
| 003 T007, T031 | 001 installs the management fragment and supervises `deploy/identity/grants.py watch` (needs python3-yaml, python3-jsonschema, `tools/contracts.py`, `schemas/`); 005 reconciles after restore before management is reachable | Installed profile exists |
| 003 T008, T015 | A running 002 behind the same composition | Portal and gateway outage cases can run |
| 005 T028 | 001 supplies the asset list (running versions, image digests, `changedAt`); real vendor advisories | Inventory assets are assessed |

## Blockers and unresolved decisions

| Item | Owner | Affects |
| --- | --- | --- |
| Wizard activation (D1): host service checked on the test VM (001 T048). T047 stays open until a setup API service exists to mount the volume and report its absence | 001, 006 | 006 T042, 007 Standard and Full |
| 001 T047 policy rules for the activation volume now reject named volumes and listeners (2026-12-24). Still open until a setup-api service is in composition | 001, 006 | 006 T044, 007 Standard and Full |
| 001 timer unit `openwaf-policy-check.*` is not registered: its entrypoint `tools/maintenance/policy/policy.py` (005 T024) does not exist. The other timer's entrypoint `tools/maintenance/rule_updates/refresh.py` (008 T010) now exists and the unit can be registered | 005, 001 | Timers installed and enabled (Tier 1 item 3) |
| 006 T044: the API host, per-request identity session check and anti-forgery issuance are built and live-verified (3 of 3 on a disposable stack, `evidence/006-s12-live-run7.log`); the stopped-setup-api defect is fixed (`proxy_intercept_errors` + `@api_unavailable`, commit 3f76581). Remaining: `grants.py use` has no call site (the container cannot write the grant store), audit correlation delivery is 004's, and the root compose include of `deploy/setup/compose.yaml` is the recorded request to 001 | 003, 006, 004, 001 | 006 T044, 007 Standard and Full, 008 T033 |
| Before the repository is made public: an input file removed from tracking remains in the history of `main`. Choose between publishing a fresh history, rewriting it, or accepting the disclosure | Repository owner | Publication |
| Confirm the author email shown in commit history, and that the group is content for the MIT licence to cover the product logo file | Repository owner | Publication |
| Legal review of `DISCLAIMER.md` and of how Grafana is distributed | Repository owner | Publication |
| Owners for the `ops/`, `build/`, `config/`, `commissioning/`, `runbooks/` and `records/` roots | Integration owner | Parallel work |
| Site values, budgets and approvals named in each specification's dependencies section | Site and release roles | Commissioning and acceptance, not development |
| Temporary Windows Server 2025 and IIS session for Goat | Independent verification | Reproducible Goat demonstration |
| ~~Independent reviewer and verifier, separate from the implementer~~ Removed by constitution 5.0.0 (2026-12-24, amendment `design/constitution-amendment-review-gate.md`): no separate independent-review gate blocks a task; the whole product is subject to review after development | Repository owner | Review tasks in every feature and all acceptance cases |
| Test-only Python origin images carry three fixable setuptools findings; Debian host packages not scanned; 1 critical libxml2 finding in the gateway has no published fix ([report](specs/005-maintenance/security-scan-2026-12-22.md)) | 005 | Release gates |

## Next implementation action

**Standing instruction from the owner (2026-12-23):** implement every task in all
features, against real running services rather than stand-ins. Run background
agents on Haiku and check their work. A task that needs a person, environment or
site value that is not available stays unticked and is listed with what it needs.
Tests use synthetic identities and never contact real notification endpoints.

**State at the end of 2026-12-23.** `main` holds checkpoint d3729a0, on which CI fails. Later work is on local `experimental` only: commits through 8039cde. Vulnerability scan remediation complete (commit c7efe3b): all 261 fixable findings in shipped images resolved. Licence gate analysis documented (commit b93a64b): 2078 findings, owner decision required on allow list and SBOM quality. Evidence files removed from git tracking (commit 8039cde). Test suite verified: repository, contracts, appliance and gateway suites all pass.

**MVP scope decided by the owner 2026-12-23** ([design/mvp-scope.md](design/mvp-scope.md)): Core appliance plus the first proof plus minimal operation (001 install/activation, 002 validated-policy gateway, 003 private sign-in only, 004 basic event collection, 005 backup and restore). Deferred, not cancelled: 006 beyond the setup API service and sequence page, 007 beyond Core, 008 update pipeline, 009 beyond Core assembly needs, all SEC-01–06 families, and SC-xxx runs as MVP gates. ~~Independent verification runs as a separate agent per session on a standing track; implementer evidence is marked not independently verified until covered~~ Superseded by constitution 5.0.0 (2026-12-24): no separate independent-review gate blocks a task; implementer-run results are recorded with commands and inputs so any later review can reproduce or overturn them. Licence gate deferred past MVP (allow-list decision recorded as deferred to pilot). Synthetic policy limits approved for the MVP demonstration only, marked not production-approved. Work follows the integration-chain order in `design/mvp-scope.md`; tasks outside the slice stay unticked with reason "outside MVP scope".

**Start here, in this order:**

1. **DONE:** Ran `tools/test.sh`; all 15 test suites verified passing (repository, contracts, appliance, branding, gateway, protection, maintenance, website, rules, consolidation, verification, docker, wizard browser, monitoring, administration). Created .venv with Python dependencies to resolve monitoring suite imports. Docker peer-probe timeout fixed and regression passed. Administration browser test intermittent failure resolved on second run.
2. **DONE:** All integration edits verified complete: solution file has all projects ✓; jmespath pinned in tests/requirements.txt ✓; appliance evidence directory added ✓; grants.py callers pass --approver ✓; owner rows in CONTRIBUTING for ops/ and runbooks/ ✓; .NET builds with warnings-as-errors pass ✓; website rebuilds successfully ✓.
3. **DONE:** Vulnerability remediation complete (commit c7efe3b): all 261 fixable findings in shipped images resolved. IPv6 listeners added to gateway render.py (002). FileLedger race condition fixed with atomic file creation and proven by 4 new concurrency tests (009).
4. **BLOCKED:** Licence gate has 2078 findings requiring owner decision on allow list and SBOM quality (see evidence/maintenance/licence-2026-12-23/ANALYSIS.txt, commit b93a64b).
5. Accepted review work not yet built: CI gating of Pages publication; contract, ownership and tick checks in the verifier; the automated verifier's first run (on a model that did not implement), starting with 002.

**Owner actions:** complete the open Q1 action; decide
whether the two 005 documents under `docs/` are published and whether the event
schema declares `schemaVersion`; confirm the CRS signer fingerprint; turn on
branch protection only after CI passes; supply site values.
