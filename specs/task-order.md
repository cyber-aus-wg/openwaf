# Task order — execution waves from the dependency tree

**Derived 2026-12-24** from [`task-depends-tree.md`](task-depends-tree.md) and the
feature `tasks.md` files. Not authoritative: `tasks.md` tick state and the
dependency tree win; regenerate after ticks or dependency changes.

## Method

- **Already satisfied:** every `[X]` task in `tasks.md` (152 of 458). Its
  dependents may be scheduled; edges to done tasks are ignored.
- **Hard edges** drive the schedule: specific task references in the tree's
  `depends:` subnodes — same-feature tasks, cross-feature tasks such as
  `= IAM-10 (003 T021)`, ranges (`T005–T007`), and section references
  (`⟵ §4` = every earlier task in that section of the same feature).
- **Gates** are bare feature references (`⟶ 001`, `⟶ real producers 002–005`):
  the specs resolve these with stand-ins first, so they do not block the
  build wave — but a gated task cannot be *closed* until the named feature's
  producer work exists. Gates are flagged ⚠ on each task and registered below.
- **Loop:** repeatedly take every open task whose hard dependencies are done
  or already scheduled (Kahn waves). Concatenating the waves in order is a
  valid sequential execution. Within a wave no task depends on another, so
  members may run in parallel — **unless they share a file**: `[P]` marks the
  pairs the author pre-approved for parallel work; other wave members need a
  file-ownership check (CONTRIBUTING: one owner per path) before parallel runs.
- Result: **31 waves, 306 open tasks, all placed, no cycle.**

## Baseline already satisfied

- **001 · Appliance** (17): T001, T002, T003, T005, T006, T007, T009, T010, T011, T013, T014, T044, T045, T046, T047, T048, T016
- **002 · Protection** (13): T001, T002, T003, T005, T006, T007, T008, T010, T011, T012, T013, T014, T018
- **003 · Administration** (9): T001, T002, T003, T006, T010, T013, T016, T021, T033
- **004 · Monitoring** (12): T001, T002, T003, T007, T010, T011, T014, T016, T018, T021, T024, T030
- **005 · Maintenance** (18): T001, T002, T003, T005, T006, T007, T010, T011, T014, T015, T016, T019, T020, T022, T023, T024, T034, T036
- **006 · Wizard** (47): T001, T002, T003, T004, T005, T006, T007, T008, T009, T010, T011, T012, T013, T014, T015, T016, T017, T018, T019, T020, T021, T022, T023, T024, T025, T026, T027, T028, T029, T030, T031, T032, T033, T034, T035, T036, T037, T038, T039, T040, T041, T042, T043, T044, T046, T047, T048
- **007 · Docker** (6): T003, T004, T005, T006, T007, T008
- **008 · Rule updates** (12): T001, T003, T004, T005, T007, T009, T012, T014, T016, T018, T020, T023
- **009 · Consolidation** (18): T001, T002, T004, T005, T007, T009, T011, T015, T016, T017, T018, T019, T020, T024, T031, T038, T044, T049

## Waves

### Wave 1 — 66 tasks

**001 · Appliance**
- T004 — connect fixtures to local/CI
- T008 — SC-001-01 check
- T012 — SC-001-02 check
- T015 — SC-001-03 check
- T017 — site asset owner import
**002 · Protection**
- T004 — connect fixtures to local/CI
- T009 — SC-002-01
- T019 — SC-002-03
- T020 — origin restriction / disclosure (ISM-1862, 1192, 0631) ⚠ gate: 001
- T022 — observations to consumers ⚠ gate: 001, 003, 004, 005
**003 · Administration**
- T004 — connect fixtures to local/CI
- T007 — deploy/management TLS private routes (TASK-PORT-03) ⚠ gate: 001
- T009 — SC-003-01
- T011 — portal schema/data, strict inventory (TASK-PORT-01) ⚠ gate: 001
- T012 — menu, MudBlazor, Hugo build (TASK-PORT-02)
- T014 — SC-003-02
- T018 — SC-003-03 replica stop/restore
- T025 — Authelia WebAuthn + Grafana OIDC ⚠ gate: 004
- T028 — customer-access commissioning check
- T031 — grants schema, grant-lifecycle ⚠ gate: 001, 005, 006, 008
- T034 — management bindings, admin-paths ⚠ gate: 001
- T037 — credentials, recover-access runbook
**004 · Monitoring**
- T004 — connect fixtures to local/CI
- T008 — SC-004-01
- T012 — SC-004-02
- T017 — SC-004-03
- T019 — customer collector custodian
- T022 — custodian routes identity events
- T025 — custodian Windows auditing
- T027 — Grafana rules, triage doc
- T031 — coordinator confirms actual plan
**005 · Maintenance**
- T004 — connect fixtures to local/CI
- T008 — SC-005-01
- T012 — SC-005-02 restore timing
- T017 — SC-005-03
- T021 — SC-005-04 local/CI match
- T028 — 12-hour assessment timer
- T035 — vulnerability manager alert destination
- T040 — APT / patch-window timer
- T043 — build/release from manifest
**006 · Wizard**
- T045 — run independently (real services)
- T049 — RED responsive/accessible timeline (WIZ-13)
- T051 — RED browser
**007 · Docker**
- T001 — registration, approval, dependencies ⚠ gate: 006
- T009 — run independently
**008 · Rule updates**
- T002 — inspect 002/005/006/007 interfaces ⚠ gate: 002, 005, 006, 007
- T006 — GREEN
- T008 — GREEN ⚠ gate: 005
- T010 — GREEN ⚠ gate: 005
- T013 — GREEN ⚠ gate: 002
- T015 — GREEN ⚠ gate: 002, 005
- T017 — GREEN ⚠ gate: 002, 005
- T019 — GREEN ⚠ gate: 005
- T021 — GREEN ⚠ gate: 002
- T024 — GREEN ⚠ gate: 003, 005
**009 · Consolidation**
- T003 [P] — [P] independent baseline inventories
- T006 — GREEN
- T008 — GREEN
- T010 — GREEN ⚠ gate: 005
- T012 — GREEN
- T021 — verify SC-009-02
- T025 — GREEN
- T032 — GREEN ⚠ gate: 005, 008
- T039 — RED
- T045 — GREEN
- T050 — GREEN ⚠ gate: 005

### Wave 2 — 36 tasks

**001 · Appliance**
- T018 — TEST-INV-10
**002 · Protection**
- T015 — failing assertions (FR-002-09..12)
**003 · Administration**
- T005 — failing assertions (FR-003-01..03, PORT-03/04) ⚠ gate: 001, 002
- T008 — loss of 003 must not disable 002 ⚠ gate: 002
- T015 — failing assertions (FR-003-07..09, PORT-02/05/07) ⚠ gate: 002
- T026 — site owner enrolment, providers
- T029 — site owner, synthetic customer
- T032 — site access owner: grant store
- T035 — site owner privileged environment
- T038 — site owner custodians, offline test
**004 · Monitoring**
- T005 — failing assertions (FR-004-01/02)
- T009 — failing assertions (FR-004-03/04)
- T013 — failing assertions (FR-004-05..07)
- T020 — TEST-LOG-12
- T023 — TEST-LOG-10
- T026 — TEST-LOG-11
- T028 — incident coordinator duty roles
- T032 — TEST-IR-11
**005 · Maintenance**
- T009 — failing assertions (FR-005-03..05)
- T013 — failing assertions (FR-005-06..08) ⚠ gate: 001
- T018 — failing assertions (FR-005-09..11, SEC-01..06)
- T029 — vulnerability manager vendor reports
- T041 — customer host admin mirrors/windows
- T044 — site release owner patch owners
**006 · Wizard**
- T050 — GREEN timeline, one active card
- T052 — GREEN prove complete workflow ⚠ gate: 001, 002
**007 · Docker**
- T002 — freeze examples / expected observations
- T010 — RED
**008 · Rule updates**
- T011 — verify SC-008-01
- T022 — verify SC-008-02
- T025 — RED
**009 · Consolidation**
- T013 — clean rebuild ⚠ gate: 005
- T022 — RED
- T026 — behaviour assertions
- T040 — GREEN ⚠ gate: 003, 004
- T046 — eight installations ⚠ gate: 001, 005, 007, 008

### Wave 3 — 28 tasks

**001 · Appliance**
- T019 — support evidence / retire runbook
- T022 — manifest builder, execution policy
- T025 — endpoint import spec
- T028 — fapolicyd on representative VM
**002 · Protection**
- T016 — independent verifier, receipt contract
- T017 — Trex + Goat integration
**003 · Administration**
- T017 — automate PORT-01..07 + UI matrix (TASK-PORT-06) ⚠ gate: 005
- T019 — access-paths register
- T022 — image-content policy, classify-endpoints
- T027 — TEST-IAM-11
- T030 — TEST-IAM-12
- T036 — TEST-ADM-11
- T039 — TEST-ADM-12
**004 · Monitoring**
- T006 — event schema
- T015 — Grafana provisioning, role mapping ⚠ gate: 003
- T029 — TEST-IR-10
**005 · Maintenance**
- T025 — backup job (restic)
- T030 — TEST-VUL-11
- T042 — TEST-OS-10
- T045 — TEST-APP-10
**006 · Wizard**
- T053 — run independently
**007 · Docker**
- T011 — GREEN
**008 · Rule updates**
- T026 — GREEN ⚠ gate: 005
**009 · Consolidation**
- T014 — verify SC-009-01
- T023 — GREEN ⚠ gate: 005
- T027 — RED
- T041 — RED
- T047 — RED

### Wave 4 — 16 tasks

**001 · Appliance**
- T020 — site owner replaces expired OS
- T023 — site platform admin approves set
- T026 — site admin deploys on Windows
- T029 — site admin recovery route
**002 · Protection**
- T021 — independent verifier RIG-01..04, WAF-01 ⚠ gate: 001, 003, 004, 005
**003 · Administration**
- T020 — site identity owner: staff/customers
- T023 — endpoint owner inventory
**004 · Monitoring**
- T033 — contribution to TASK-PORT-01..06 ⚠ gate: 003
**005 · Maintenance**
- T026 — backup custodian RPO/RTO
- T046 — verify-activation, restart plan
**006 · Wizard**
- T054 — regress TASK-PORT-01..06, PORT-01..07 ⚠ gate: 003, 007
**007 · Docker**
- T012 — RED
**008 · Rule updates**
- T027 — RED
**009 · Consolidation**
- T028 — GREEN CLI
- T042 — GREEN ⚠ gate: 003, 004
- T048 — GREEN ⚠ gate: 005

### Wave 5 — 15 tasks

**001 · Appliance**
- T021 — TEST-INV-11
- T024 — TEST-EXE-10
- T027 — TEST-EXE-12
- T030 — TEST-EXE-11
**002 · Protection**
- T023 — contribution to TASK-PORT-01..06 ⚠ gate: 003
**003 · Administration**
- T024 — TEST-END-10
**004 · Monitoring**
- T034 — replace stand-ins, collector receipts
**005 · Maintenance**
- T027 — TEST-BAK-10
- T047 — vulnerability manager restart coordination
**006 · Wizard**
- T055 — control crosswalk (006-007) ⚠ gate: 007
- T056 — SEC-01  └─
**007 · Docker**
- T013 — GREEN ⚠ gate: 003, 006
**008 · Rule updates**
- T028 — GREEN
**009 · Consolidation**
- T029 — RED API
- T051 — verify SC-009-05

### Wave 6 — 13 tasks

**001 · Appliance**
- T031 — review tracking, record schema
**002 · Protection**
- T024 — replace stand-ins
**003 · Administration**
- T040 — office-macros commissioning
- T043 — browser-baseline
- T046 — document-apps model
**004 · Monitoring**
- T035 — control-matrix review
**005 · Maintenance**
- T031 — isolated backup target
- T048 — TEST-VUL-13
**006 · Wizard**
- T057 — SEC-02  └─
- T058 — SEC-03  └─
**007 · Docker**
- T014 — RED
**008 · Rule updates**
- T029 — verify SC-008-03
**009 · Consolidation**
- T030 — GREEN ⚠ gate: 005, 008

### Wave 7 — 11 tasks

**001 · Appliance**
- T032 — site admin removes obsolete perms
**002 · Protection**
- T025 — control-matrix review
**003 · Administration**
- T041 — endpoint owner managed policy
- T044 — endpoint owner IE/Java removal
- T047 — endpoint owner controls
**004 · Monitoring**
- T036 — SEC-01  └─
**005 · Maintenance**
- T032 — custodian role separation
**006 · Wizard**
- T059 — SEC-04  └─
**007 · Docker**
- T015 — GREEN ⚠ gate: 004
**008 · Rule updates**
- T030 — RED
**009 · Consolidation**
- T033 — verify SC-009-03

### Wave 8 — 12 tasks

**001 · Appliance**
- T033 — TEST-EXE-13
**002 · Protection**
- T026 — SEC-01  └─
**003 · Administration**
- T042 — TEST-MAC-10
- T045 — TEST-USR-10
- T048 — TEST-USR-11
**004 · Monitoring**
- T037 — SEC-02  └─
- T038 — SEC-03  └─
**005 · Maintenance**
- T033 — TEST-BAK-11
**006 · Wizard**
- T060 — SEC-05  └─
**007 · Docker**
- T016 — RED
**008 · Rule updates**
- T031 — GREEN ⚠ gate: 003, 006
**009 · Consolidation**
- T034 — RED

### Wave 9 — 10 tasks

**001 · Appliance**
- T034 — contribution to TASK-PORT-01..06 ⚠ gate: 003
**002 · Protection**
- T027 — SEC-02  └─
- T028 — SEC-03  └─
**003 · Administration**
- T049 — contribution to TASK-PORT-01..06
**004 · Monitoring**
- T039 — SEC-04  └─
**005 · Maintenance**
- T037 — isolated restore job
**006 · Wizard**
- T061 — SEC-06  └─
**007 · Docker**
- T017 — GREEN ⚠ gate: 001, 003, 004, 005
**008 · Rule updates**
- T032 — RED
**009 · Consolidation**
- T035 — RED

### Wave 10 — 9 tasks

**001 · Appliance**
- T035 — replace stand-ins, producer output ⚠ gate: 002, 005
**002 · Protection**
- T029 — SEC-04  └─
**003 · Administration**
- T050 — replace stand-ins, independent operator ⚠ gate: 001, 002, 004, 005
**004 · Monitoring**
- T040 — SEC-05  └─
**005 · Maintenance**
- T038 — custodian DR exercise
**006 · Wizard**
- T062 — review, status, handoff
**007 · Docker**
- T018 — RED
**008 · Rule updates**
- T033 — GREEN ⚠ gate: 006
**009 · Consolidation**
- T036 — GREEN

### Wave 11 — 9 tasks

**001 · Appliance**
- T036 — control-matrix review with owners
**002 · Protection**
- T030 — SEC-05  └─
**003 · Administration**
- T051 — control-matrix review
**004 · Monitoring**
- T041 — SEC-06  └─
**005 · Maintenance**
- T039 — TEST-BAK-12
**007 · Docker**
- T019 — GREEN ⚠ gate: 002
**008 · Rule updates**
- T034 — RED
**009 · Consolidation**
- T037 — connected scenarios ⚠ gate: 004, 006, 008
- T043 — verify SC-009-04

### Wave 12 — 8 tasks

**001 · Appliance**
- T037 — SEC-01 freeze, manifest + SBOM
**002 · Protection**
- T031 — SEC-06  └─
**003 · Administration**
- T052 — SEC-01  └─
**004 · Monitoring**
- T042 — review + handoff
**005 · Maintenance**
- T049 — contribution to TASK-PORT-01..06 ⚠ gate: 003
**007 · Docker**
- T020 — run independently
**008 · Rule updates**
- T035 — GREEN
**009 · Consolidation**
- T052 — re-run P0/P1 shared families

### Wave 13 — 10 tasks

**001 · Appliance**
- T038 — SEC-02 source/config/deps scan
- T039 — SEC-03 shipped-image scan
**002 · Protection**
- T032 — review + handoff
**003 · Administration**
- T053 — SEC-02  └─
- T054 — SEC-03  └─
**005 · Maintenance**
- T050 — replace stand-ins, prove restore
**007 · Docker**
- T021 — RED
**008 · Rule updates**
- T036 — GREEN
**009 · Consolidation**
- T053 — reconcile eight strategies, control-matrix
- T054 — update offline docs

### Wave 14 — 7 tasks

**001 · Appliance**
- T040 — SEC-04 track + repair findings
**003 · Administration**
- T055 — SEC-04  └─
**005 · Maintenance**
- T051 — GATE-01..06 (shared acceptance)
- T052 — control-matrix review
**007 · Docker**
- T022 — GREEN ⚠ gate: 005
**008 · Rule updates**
- T037 — themes/widths ⚠ gate: 004
**009 · Consolidation**
- T055 — SEC-01  └─

### Wave 15 — 7 tasks

**001 · Appliance**
- T041 — SEC-05 regression, rebuild, rescan
**003 · Administration**
- T056 — SEC-05  └─
**005 · Maintenance**
- T053 — SEC-01  └─
**007 · Docker**
- T023 — RED
**008 · Rule updates**
- T038 — RED
**009 · Consolidation**
- T056 — SEC-02  └─
- T057 — SEC-03  └─

### Wave 16 — 7 tasks

**001 · Appliance**
- T042 — SEC-06 local/CI decisions, promotion gate
**003 · Administration**
- T057 — SEC-06  └─
**005 · Maintenance**
- T054 — SEC-02  └─
- T055 — SEC-03  └─
**007 · Docker**
- T024 — GREEN ⚠ gate: 005
**008 · Rule updates**
- T039 — GREEN ⚠ gate: 001, 007
**009 · Consolidation**
- T058 — SEC-04  └─

### Wave 17 — 6 tasks

**001 · Appliance**
- T043 — review + handoff
**003 · Administration**
- T058 — review + handoff
**005 · Maintenance**
- T056 — SEC-04  └─
**007 · Docker**
- T025 — run independently
**008 · Rule updates**
- T040 — RED
**009 · Consolidation**
- T059 — SEC-05  └─

### Wave 18 — 4 tasks

**005 · Maintenance**
- T057 — SEC-05  └─
**007 · Docker**
- T026 — RED
**008 · Rule updates**
- T041 — GREEN ⚠ gate: 004
**009 · Consolidation**
- T060 — SEC-06  └─

### Wave 19 — 4 tasks

**005 · Maintenance**
- T058 — SEC-06  └─
**007 · Docker**
- T027 — GREEN
**008 · Rule updates**
- T042 — verify SC-008-04
**009 · Consolidation**
- T061 — repair every fixable finding, repeat SEC-01..06

### Wave 20 — 4 tasks

**005 · Maintenance**
- T059 — review + handoff
**007 · Docker**
- T028 — RED
**008 · Rule updates**
- T043 — RED
**009 · Consolidation**
- T062 — constitution review + checklist + handoff

### Wave 21 — 2 tasks

**007 · Docker**
- T029 — GREEN
**008 · Rule updates**
- T044 — GREEN ⚠ gate: 005

### Wave 22 — 2 tasks

**007 · Docker**
- T030 — run independently
**008 · Rule updates**
- T045 — verify SC-008-05

### Wave 23 — 2 tasks

**007 · Docker**
- T031 — regress TASK-PORT-01..06, PORT-01..07 ⚠ gate: 003, 006
**008 · Rule updates**
- T046 — all 16 RULE cases + WAF-05, UPD, MAINT, OPS

### Wave 24 — 4 tasks

**007 · Docker**
- T032 — control crosswalk (006-007) ⚠ gate: 006
- T033 — SEC-01  └─
**008 · Rule updates**
- T047 — reconcile control-matrix both profiles
- T048 — update offline docs

### Wave 25 — 3 tasks

**007 · Docker**
- T034 — SEC-02  └─
- T035 — SEC-03  └─
**008 · Rule updates**
- T049 — SEC-01  └─

### Wave 26 — 3 tasks

**007 · Docker**
- T036 — SEC-04  └─
**008 · Rule updates**
- T050 — SEC-02  └─
- T051 — SEC-03  └─

### Wave 27 — 2 tasks

**007 · Docker**
- T037 — SEC-05  └─
**008 · Rule updates**
- T052 — SEC-04  └─

### Wave 28 — 2 tasks

**007 · Docker**
- T038 — SEC-06  └─
**008 · Rule updates**
- T053 — SEC-05  └─

### Wave 29 — 2 tasks

**007 · Docker**
- T039 — review, status, handoff
**008 · Rule updates**
- T054 — SEC-06  └─

### Wave 30 — 1 tasks

**008 · Rule updates**
- T055 — fix all findings, repeat SEC-01..06

### Wave 31 — 1 tasks

**008 · Rule updates**
- T056 — constitution review + checklist + handoff

## Gates register

| Task | Gate feature(s) | Clears when |
|---|---|---|
| 001 T001 | 005 | 005 T050 (real producer output, not stand-in) |
| 001 T007 | 002, 003, 004, 005 | 002 T024, 003 T050, 004 T034, 005 T050 (real producer output, not stand-in) |
| 001 T013 | 004 | 004 T034 (real producer output, not stand-in) |
| 001 T014 | 004 | 004 T034 (real producer output, not stand-in) |
| 001 T034 | 003 | 003 T050 (real producer output, not stand-in) |
| 001 T035 | 002, 005 | 002 T024, 005 T050 (real producer output, not stand-in) |
| 001 T044 | 002, 006 | 002 T024, 006 T054 (real producer output, not stand-in) |
| 001 T047 | 006 | 006 T054 (real producer output, not stand-in) |
| 002 T020 | 001 | 001 T035 (real producer output, not stand-in) |
| 002 T021 | 001, 003, 004, 005 | 001 T035, 003 T050, 004 T034, 005 T050 (real producer output, not stand-in) |
| 002 T022 | 001, 003, 004, 005 | 001 T035, 003 T050, 004 T034, 005 T050 (real producer output, not stand-in) |
| 002 T023 | 003 | 003 T050 (real producer output, not stand-in) |
| 003 T005 | 001, 002 | 001 T035, 002 T024 (real producer output, not stand-in) |
| 003 T007 | 001 | 001 T035 (real producer output, not stand-in) |
| 003 T008 | 002 | 002 T024 (real producer output, not stand-in) |
| 003 T011 | 001 | 001 T035 (real producer output, not stand-in) |
| 003 T015 | 002 | 002 T024 (real producer output, not stand-in) |
| 003 T017 | 005 | 005 T050 (real producer output, not stand-in) |
| 003 T025 | 004 | 004 T034 (real producer output, not stand-in) |
| 003 T031 | 001, 005, 006, 008 | 001 T035, 005 T050, 006 T054, 008 T046 (real producer output, not stand-in) |
| 003 T034 | 001 | 001 T035 (real producer output, not stand-in) |
| 003 T050 | 001, 002, 004, 005 | 001 T035, 002 T024, 004 T034, 005 T050 (real producer output, not stand-in) |
| 004 T015 | 003 | 003 T050 (real producer output, not stand-in) |
| 004 T033 | 003 | 003 T050 (real producer output, not stand-in) |
| 005 T001 | 001, 002, 003, 004 | 001 T035, 002 T024, 003 T050, 004 T034 (real producer output, not stand-in) |
| 005 T005 | 001 | 001 T035 (real producer output, not stand-in) |
| 005 T007 | 001 | 001 T035 (real producer output, not stand-in) |
| 005 T013 | 001 | 001 T035 (real producer output, not stand-in) |
| 005 T015 | 001 | 001 T035 (real producer output, not stand-in) |
| 005 T049 | 003 | 003 T050 (real producer output, not stand-in) |
| 006 T001 | 007 | 007 T031 (real producer output, not stand-in) |
| 006 T015 | 003 | 003 T050 (real producer output, not stand-in) |
| 006 T027 | 002 | 002 T024 (real producer output, not stand-in) |
| 006 T041 | 001, 002 | 001 T035, 002 T024 (real producer output, not stand-in) |
| 006 T052 | 001, 002 | 001 T035, 002 T024 (real producer output, not stand-in) |
| 006 T054 | 003, 007 | 003 T050, 007 T031 (real producer output, not stand-in) |
| 006 T055 | 007 | 007 T031 (real producer output, not stand-in) |
| 007 T001 | 006 | 006 T054 (real producer output, not stand-in) |
| 007 T004 | 006 | 006 T054 (real producer output, not stand-in) |
| 007 T006 | 002, 006 | 002 T024, 006 T054 (real producer output, not stand-in) |
| 007 T013 | 003, 006 | 003 T050, 006 T054 (real producer output, not stand-in) |
| 007 T015 | 004 | 004 T034 (real producer output, not stand-in) |
| 007 T017 | 001, 003, 004, 005 | 001 T035, 003 T050, 004 T034, 005 T050 (real producer output, not stand-in) |
| 007 T019 | 002 | 002 T024 (real producer output, not stand-in) |
| 007 T022 | 005 | 005 T050 (real producer output, not stand-in) |
| 007 T024 | 005 | 005 T050 (real producer output, not stand-in) |
| 007 T031 | 003, 006 | 003 T050, 006 T054 (real producer output, not stand-in) |
| 007 T032 | 006 | 006 T054 (real producer output, not stand-in) |
| 008 T001 | 002, 005, 006, 007 | 002 T024, 005 T050, 006 T054, 007 T031 (real producer output, not stand-in) |
| 008 T002 | 002, 005, 006, 007 | 002 T024, 005 T050, 006 T054, 007 T031 (real producer output, not stand-in) |
| 008 T008 | 005 | 005 T050 (real producer output, not stand-in) |
| 008 T010 | 005 | 005 T050 (real producer output, not stand-in) |
| 008 T013 | 002 | 002 T024 (real producer output, not stand-in) |
| 008 T015 | 002, 005 | 002 T024, 005 T050 (real producer output, not stand-in) |
| 008 T017 | 002, 005 | 002 T024, 005 T050 (real producer output, not stand-in) |
| 008 T019 | 005 | 005 T050 (real producer output, not stand-in) |
| 008 T021 | 002 | 002 T024 (real producer output, not stand-in) |
| 008 T024 | 003, 005 | 003 T050, 005 T050 (real producer output, not stand-in) |
| 008 T026 | 005 | 005 T050 (real producer output, not stand-in) |
| 008 T031 | 003, 006 | 003 T050, 006 T054 (real producer output, not stand-in) |
| 008 T033 | 006 | 006 T054 (real producer output, not stand-in) |
| 008 T037 | 004 | 004 T034 (real producer output, not stand-in) |
| 008 T039 | 001, 007 | 001 T035, 007 T031 (real producer output, not stand-in) |
| 008 T041 | 004 | 004 T034 (real producer output, not stand-in) |
| 008 T044 | 005 | 005 T050 (real producer output, not stand-in) |
| 009 T001 | 006, 008 | 006 T054, 008 T046 (real producer output, not stand-in) |
| 009 T010 | 005 | 005 T050 (real producer output, not stand-in) |
| 009 T013 | 005 | 005 T050 (real producer output, not stand-in) |
| 009 T016 | 002, 007 | 002 T024, 007 T031 (real producer output, not stand-in) |
| 009 T018 | 002, 008 | 002 T024, 008 T046 (real producer output, not stand-in) |
| 009 T020 | 002, 008 | 002 T024, 008 T046 (real producer output, not stand-in) |
| 009 T023 | 005 | 005 T050 (real producer output, not stand-in) |
| 009 T030 | 005, 008 | 005 T050, 008 T046 (real producer output, not stand-in) |
| 009 T032 | 005, 008 | 005 T050, 008 T046 (real producer output, not stand-in) |
| 009 T037 | 004, 006, 008 | 004 T034, 006 T054, 008 T046 (real producer output, not stand-in) |
| 009 T040 | 003, 004 | 003 T050, 004 T034 (real producer output, not stand-in) |
| 009 T042 | 003, 004 | 003 T050, 004 T034 (real producer output, not stand-in) |
| 009 T046 | 001, 005, 007, 008 | 001 T035, 005 T050, 007 T031, 008 T046 (real producer output, not stand-in) |
| 009 T048 | 005 | 005 T050 (real producer output, not stand-in) |
| 009 T050 | 005 | 005 T050 (real producer output, not stand-in) |

## Verification

- Open tasks in `tasks.md`: 306; scheduled exactly once: 306.
- Done tasks treated as satisfied: 152.
- Hard-edge graph is acyclic (Kahn completed with no stuck set).
- `†` dependencies in the tree are structural inferences, not stated in
  `tasks.md`; if one is wrong, fix it in `task-depends-tree.md` and regenerate.
