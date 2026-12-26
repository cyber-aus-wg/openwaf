# Feature / task dependency tree

**Derived view, scanned 2026-12-24.** Source: `tasks.md` in each of the 9 feature
folders (458 tasks), cross-checked against `spec.md` *Assumptions and
dependencies*, `status.md`, and `specs/006-007-integration.md`.

This file is not authoritative. The feature `tasks.md` files win; regenerate
this tree after task ticks or dependency changes. It is a read-only index —
no task is ticked or unticked by it.

## How to read it

- Order = order in that feature's `tasks.md`. Tasks run in listed order unless
  marked `[P]` (parallel within phase).
- `✓` = `[X]` in `tasks.md`, `○` = `[ ]`.
- `depends:` subnode under every task. Legend:
  - `⟵ T###` — previous task in the same phase (structural)
  - `†` — inferred from the file's RED→GREEN / test→implement / implement→SC-check
    pattern, not stated in words
  - `⟶ 00X` — cross-feature dependency stated in a task line, spec assumptions,
    or handoff
  - `= control` — explicit `Depends on …` line above a control group
  - `—` — no dependency stated; sequence only

## Feature tree (documented order)

```text
OpenWAF (458 tasks: 136 ✓, 322 ○)
│
├─ 001 Appliance installation and isolation — 14/48
│  └─ depends ⟶ 002 (policy readiness/routes), 003 (private binding),
│               004 (event contract), 005 (platform/release identity)
│     stand-ins until consumers ready — spec.md:116
│
├─ 002 Web application protection — 12/32
│  └─ depends ⟶ 001 (addresses/readiness), 004 (event fields), 005 (signed candidate)
│
├─ 004 Monitoring and incident response — 9/42
│  └─ depends ⟶ 001 (inventory/execution), 002 (decisions),
│               003 (sign-in/Grafana), 005 (update/recovery status)
│
├─ 003 Secure administration and documentation — 5/58
│  └─ depends ⟶ 001 (inventory/bindings), 004 (Grafana/collector), 005 (portal staging)
│
├─ 005 Updates, backup and recovery — 15/59
│  └─ depends ⟶ 001 (inventory/host ops), 002 (validator/proof),
│               003 (identity/portal hashes), 004 (observations)
│
├─ 006 Setup wizard and configuration API — 46/62
│  └─ depends ⟶ 001, 002, 003, 004, 005  (status.md index)
│
├─ 007 Docker distribution and installation variants — 6/39
│  └─ depends ⟶ 001–006
│
├─ 008 Rule updates — 11/56
│  └─ depends ⟶ 001–007 (T001/T002 state it directly)
│
└─ 009 Consolidation — 18/62  (status.md says 17; tasks.md shows 18 ✓)
   └─ depends ⟶ 001–008
```

**Documented build order** (`006-007-integration.md:16`): `001 → 002 → 004 → 003 → 005`,
then append `006 → 007`; 008 and 009 follow (their dependency lists end the chain).

## The cycles — and how the specs break them

| Cycle | Evidence | Break |
|---|---|---|
| 001 ↔ 006 | 001 T044/T047 (activation request/service for 006); 006 T041–44 (orchestration + API calling 001 activation) | Contract first: 001 T044 (contract) + T045/T046 (host service) before 001 T047 install; 006 T041–44 then call it. Status: T047 blocked until a setup-api service exists in the composition. |
| 001 ↔ 006 ↔ 007 | 007 renders variants from 001 composition and ships 006 in Standard/Full | 007 T003–T008 (Core only) first; Standard/Monitored/Full (T010–T019) after 006 + 003 + 005. |
| 006 → 008 → 006 | 008 T030–T033 expose through the **006** boundary; 008 T024/T026 use 005 activation | 008 S1–S3 (discovery/staging/activation) do not need 006; only S4 T030–T033 do. 006 itself does not depend on 008 — **008 depends on 006**. |
| 001 ↔ 005 | 005 T007 coordinates with 001 host timers; 001 consumes 005 release identity | Fixtures/stand-ins first; 005 T050 "replace stand-ins" is the integration point. |
| All of 001–005 | Feature dependencies are mutual (status.md:20) | Specs say it explicitly: "Use stand-ins until each consumer is ready" / "starts against shared examples and stand-ins and integrates later." Every feature has a `T0xx Replace stand-ins with versioned producer output` task. |

---

## 001 · Appliance — 48 tasks

```text
§1 Interfaces and test data
├─ T001 ✓ Wave 0 contract
│  └─ depends: — (entry; 005 may request a revision via host interface)
├─ T002 ✓ [P] positive fixtures
│  └─ depends: ⟵ T001 †
├─ T003 ✓ [P] negative fixtures
│  └─ depends: ⟵ T001 †
└─ T004 ○ connect fixtures to local/CI
   └─ depends: ⟵ T002, T003

§2 US1 Install and reconcile
├─ T005 ✓ failing assertions (FR-001-01..03)
│  └─ depends: ⟵ §1
├─ T006 ✓ installation profiles, expected inventory
│  └─ depends: ⟵ T005 †
├─ T007 ✓ root compose.yaml, bindings
│  └─ depends: ⟵ T006 †; ⟶ fragments from 002, 003, 004, 005 (spec.md:116)
└─ T008 ○ SC-001-01 check
   └─ depends: ⟵ T005–T007

§2 US2 Restrict traffic / restart
├─ T009 ✓ failing assertions (FR-001-04..06)
│  └─ depends: ⟵ §1
├─ T010 ✓ network matrix, both packet paths
│  └─ depends: ⟵ T009 †
├─ T011 ✓ activation: stage/validate/activate
│  └─ depends: ⟵ T009 †
├─ T012 ○ SC-001-02 check
│  └─ depends: ⟵ T009–T011
├─ T044 ✓ activation-request contract
│  └─ depends: ⟶ 006 (FR-006-10) and 002; ⟵ T011 †
├─ T045 ✓ failing assertions FR-001-09
│  └─ depends: ⟵ T044 †
├─ T046 ✓ host service for FR-001-09
│  └─ depends: ⟵ T045 †
├─ T047 ○ install service + timers
│  └─ depends: ⟵ T046; ⟶ 006 setup-api service in composition (status blocker)
└─ T048 ✓ test-VM HOST-04 check
   └─ depends: ⟵ T046

§2 US3 Execution policy
├─ T013 ✓ failing assertions (FR-001-07/08)
│  └─ depends: ⟵ §1; ⟶ 004 execution observations
├─ T014 ○ execution fixtures → runtime
│  └─ depends: ⟵ T013 †; ⟶ 004
└─ T015 ○ SC-001-03 check
   └─ depends: ⟵ T013–T014

§3 Controls (pattern: product → site-owner → TEST; TEST depends on both)
├─ INV-10 Build the asset reconciler = Wave 0 examples (T001)
│  ├─ T016 ○ tools/inventory, asset schema
│  │  └─ depends: = T001
│  ├─ T017 ○ site asset owner import
│  │  └─ depends: ⟵ T016
│  └─ T018 ○ TEST-INV-10
│     └─ depends: ⟵ T016, T017
├─ INV-11 Remove end-of-support software = INV-10
│  ├─ T019 ○ support evidence / retire runbook
│  │  └─ depends: = INV-10 (T018)
│  ├─ T020 ○ site owner replaces expired OS
│  │  └─ depends: ⟵ T019
│  └─ T021 ○ TEST-INV-11
│     └─ depends: ⟵ T019, T020
├─ EXE-10 Execution manifest = INV-10
│  ├─ T022 ○ manifest builder, execution policy
│  │  └─ depends: = INV-10 (T018)
│  ├─ T023 ○ site platform admin approves set
│  │  └─ depends: ⟵ T022
│  └─ T024 ○ TEST-EXE-10
│     └─ depends: ⟵ T022, T023
├─ EXE-12 Workstation/Windows controls = INV-10
│  ├─ T025 ○ endpoint import spec
│  │  └─ depends: = INV-10 (T018)
│  ├─ T026 ○ site admin deploys on Windows
│  │  └─ depends: ⟵ T025
│  └─ T027 ○ TEST-EXE-12
│     └─ depends: ⟵ T025, T026
├─ EXE-11 Debian execution policy = INV-10
│  ├─ T028 ○ fapolicyd on representative VM
│  │  └─ depends: = INV-10 (T018)
│  ├─ T029 ○ site admin recovery route
│  │  └─ depends: ⟵ T028
│  └─ T030 ○ TEST-EXE-11
│     └─ depends: ⟵ T028, T029
└─ EXE-13 Rule review / revalidation = EXE-10
   ├─ T031 ○ review tracking, record schema
   │  └─ depends: = EXE-10 (T024)
   ├─ T032 ○ site admin removes obsolete perms
   │  └─ depends: ⟵ T031
   └─ T033 ○ TEST-EXE-13
      └─ depends: ⟵ T031, T032

§4 Integration / portal / operations
├─ T034 ○ contribution to TASK-PORT-01..06
│  └─ depends: ⟵ §§2–3; ⟶ 003 (check PORT-01..07 with 003)
├─ T035 ○ replace stand-ins, producer output
│  └─ depends: ⟵ T034; ⟶ real producers 002–005
└─ T036 ○ control-matrix review with owners
   └─ depends: ⟵ T034, T035

§5 Final candidate
├─ T037 ○ SEC-01 freeze, manifest + SBOM
│  └─ depends: ⟵ §4
├─ T038 ○ SEC-02 source/config/deps scan
│  └─ depends: ⟵ T037
├─ T039 ○ SEC-03 shipped-image scan
│  └─ depends: ⟵ T037
├─ T040 ○ SEC-04 track + repair findings
│  └─ depends: ⟵ T038, T039
├─ T041 ○ SEC-05 regression, rebuild, rescan
│  └─ depends: ⟵ T040
├─ T042 ○ SEC-06 local/CI decisions, promotion gate
│  └─ depends: ⟵ T041
└─ T043 ○ review + handoff
   └─ depends: ⟵ T042
```

## 002 · Protection — 32 tasks

```text
§1 Interfaces
├─ T001 ○ Wave 0 contract
│  └─ depends: —
├─ T002 ✓ [P] positive fixtures
│  └─ depends: ⟵ T001 †
├─ T003 ✓ [P] negative fixtures
│  └─ depends: ⟵ T001 †
└─ T004 ○ connect fixtures to local/CI
   └─ depends: ⟵ T002, T003

§2 US1 Publish a site
├─ T005 ✓ failing assertions (FR-002-01..04)
│  └─ depends: ⟵ §1
├─ T006 ✓ site contract, trusted hops, render
│  └─ depends: ⟵ T005 †
├─ T007 ✓ per-site TLS / server name
│  └─ depends: ⟵ T005 †
├─ T008 ✓ application API + browser parity
│  └─ depends: ⟵ T005 †
└─ T009 ○ SC-002-01
   └─ depends: ⟵ T005–T008

§2 US2 Enforce and change policy
├─ T010 ✓ failing assertions (FR-002-05..08)
│  └─ depends: ⟵ §1
├─ T011 ✓ CRS + local signed rules
│  └─ depends: ⟵ T010 †
├─ T012 ✓ signature/scope/expiry validation
│  └─ depends: ⟵ T010 †
├─ T013 ✓ digest-bound Compose fragment
│  └─ depends: ⟵ T011, T012 †
└─ T014 ✓ SC-002-02
   └─ depends: ⟵ T010–T013

§2 US3 Independent verdict
├─ T015 ○ failing assertions (FR-002-09..12)
│  └─ depends: ⟵ §1
├─ T016 ○ independent verifier, receipt contract
│  └─ depends: ⟵ T015 †
├─ T017 ○ Trex + Goat integration
│  └─ depends: ⟵ T015 †
├─ T018 ✓ legitimate corpus, go-ftw, k6
│  └─ depends: ⟵ T015 †
└─ T019 ○ SC-002-03
   └─ depends: ⟵ T015–T018

§3 Controls
├─ T020 ○ origin restriction / disclosure (ISM-1862, 1192, 0631)
│  └─ depends: ⟶ 001
├─ T021 ○ independent verifier RIG-01..04, WAF-01
│  └─ depends: ⟵ T016, T017; ⟶ 001, 003, 004, 005
└─ T022 ○ observations to consumers
   └─ depends: ⟶ 004 (policy changes), 001 + 005 (rule/package identity), 003 (procedures)

§4 Integration
├─ T023 ○ contribution to TASK-PORT-01..06
│  └─ depends: ⟵ §§2–3; ⟶ 003
├─ T024 ○ replace stand-ins
│  └─ depends: ⟵ T023
└─ T025 ○ control-matrix review
   └─ depends: ⟵ T023, T024

§5 Final candidate
├─ T026 ○ SEC-01  └─ depends: ⟵ §4
├─ T027 ○ SEC-02  └─ depends: ⟵ T026
├─ T028 ○ SEC-03  └─ depends: ⟵ T026
├─ T029 ○ SEC-04  └─ depends: ⟵ T027, T028
├─ T030 ○ SEC-05  └─ depends: ⟵ T029
├─ T031 ○ SEC-06  └─ depends: ⟵ T030
└─ T032 ○ review + handoff
   └─ depends: ⟵ T031
```

## 003 · Administration — 58 tasks

```text
§1 Interfaces
├─ T001 ○ Wave 0 contract
│  └─ depends: —
├─ T002 ✓ [P] positive fixtures
│  └─ depends: ⟵ T001 †
├─ T003 ✓ [P] negative fixtures
│  └─ depends: ⟵ T001 †
└─ T004 ○ connect fixtures to local/CI
   └─ depends: ⟵ T002, T003

§2 US1 Sign in / lose access
├─ T005 ○ failing assertions (FR-003-01..03, PORT-03/04)
│  └─ depends: ⟵ §1; ⟶ 001 (installed profile) + 002 (PORT-05 pair, handoff)
├─ T006 ✓ deploy/identity Authelia, WebAuthn, recovery
│  └─ depends: ⟵ T005 †
├─ T007 ○ deploy/management TLS private routes (TASK-PORT-03)
│  └─ depends: ⟵ T006; ⟶ 001 (port exposure, supervision of grants.py watch)
├─ T008 ○ loss of 003 must not disable 002
│  └─ depends: ⟵ T007; ⟶ 002 running behind same composition
└─ T009 ○ SC-003-01
   └─ depends: ⟵ T005–T008

§2 US2 Discover installed software
├─ T010 ✓ failing assertions (FR-003-04..06, PORT-01/06, PORT-02, UI-01)
│  └─ depends: ⟵ §1
├─ T011 ○ portal schema/data, strict inventory (TASK-PORT-01)
│  └─ depends: ⟵ T010 †; ⟶ 001 real installation results
├─ T012 ○ menu, MudBlazor, Hugo build (TASK-PORT-02)
│  └─ depends: ⟵ T010 †; ⟶ final artwork (owner) + shared portal-entry contract
├─ T013 ✓ portal staging, atomic publish, revocation (TASK-PORT-04)
│  └─ depends: ⟵ T011, T012 †
└─ T014 ○ SC-003-02
   └─ depends: ⟵ T010–T013

§2 US3 Commission and recover
├─ T015 ○ failing assertions (FR-003-07..09, PORT-02/05/07)
│  └─ depends: ⟵ §1; ⟶ 002 (PORT-05 allow/denial pair)
├─ T016 ○ portal/recovery package (TASK-PORT-05)
│  └─ depends: ⟵ T015 †
├─ T017 ○ automate PORT-01..07 + UI matrix (TASK-PORT-06)
│  └─ depends: ⟵ T015, T016 †; ⟶ 005 release checks
└─ T018 ○ SC-003-03 replica stop/restore
   └─ depends: ⟵ T015–T017

§3 Controls (product → owner → TEST; TEST depends on both)
├─ IAM-10 Authentication path register
│  ├─ T019 ○ access-paths register
│  │  └─ depends: ⟶ INV-10 (001 T018)  †
│  ├─ T020 ○ site identity owner: staff/customers
│  │  └─ depends: ⟵ T019
│  └─ T021 ○ TEST-IAM-10 → authentication-coverage.json
│     └─ depends: ⟵ T019, T020
├─ END-10 Classify installed user software = INV-10
│  ├─ T022 ○ image-content policy, classify-endpoints
│  │  └─ depends: = INV-10 (001 T018)
│  ├─ T023 ○ endpoint owner inventory
│  │  └─ depends: ⟵ T022
│  └─ T024 ○ TEST-END-10 → software-applicability.json
│     └─ depends: ⟵ T022, T023
├─ IAM-11 Phishing-resistant human sign-in = IAM-10
│  ├─ T025 ○ Authelia WebAuthn + Grafana OIDC
│  │  └─ depends: = IAM-10 (T021); ⟶ 004 Grafana
│  ├─ T026 ○ site owner enrolment, providers
│  │  └─ depends: ⟵ T025
│  └─ T027 ○ TEST-IAM-11 → sign-in-results.json
│     └─ depends: ⟵ T025, T026
├─ IAM-12 Customer MFA = IAM-10
│  ├─ T028 ○ customer-access commissioning check
│  │  └─ depends: = IAM-10 (T021)
│  ├─ T029 ○ site owner, synthetic customer
│  │  └─ depends: ⟵ T028
│  └─ T030 ○ TEST-IAM-12 → customer-mfa.json
│     └─ depends: ⟵ T028, T029
├─ ADM-10 Privileged access leases = IAM-10
│  ├─ T031 ○ grants schema, grant-lifecycle
│  │  └─ depends: = IAM-10 (T021); ⟶ call sites in 001, 005, 006, 008
│  ├─ T032 ○ site access owner: grant store
│  │  └─ depends: ⟵ T031
│  └─ T033 ○ TEST-ADM-10 → grant-transitions.json
│     └─ depends: ⟵ T031, T032
├─ ADM-11 Separate administration = IAM-10
│  ├─ T034 ○ management bindings, admin-paths
│  │  └─ depends: = IAM-10 (T021); ⟶ 001 network
│  ├─ T035 ○ site owner privileged environment
│  │  └─ depends: ⟵ T034
│  └─ T036 ○ TEST-ADM-11 → management-paths.json
│     └─ depends: ⟵ T034, T035
├─ ADM-12 Credential provisioning/rotation = IAM-10
│  ├─ T037 ○ credentials, recover-access runbook
│  │  └─ depends: = IAM-10 (T021)
│  ├─ T038 ○ site owner custodians, offline test
│  │  └─ depends: ⟵ T037
│  └─ T039 ○ TEST-ADM-12 → credential-rotation.json
│     └─ depends: ⟵ T037, T038
├─ MAC-10 Office macro settings = END-10
│  ├─ T040 ○ office-macros commissioning
│  │  └─ depends: = END-10 (T024)
│  ├─ T041 ○ endpoint owner managed policy
│  │  └─ depends: ⟵ T040
│  └─ T042 ○ TEST-MAC-10 → office-macro-policy.json
│     └─ depends: ⟵ T040, T041
├─ USR-10 Browser policy = END-10
│  ├─ T043 ○ browser-baseline
│  │  └─ depends: = END-10 (T024)
│  ├─ T044 ○ endpoint owner IE/Java removal
│  │  └─ depends: ⟵ T043
│  └─ T045 ○ TEST-USR-10 → browser-policy.json
│     └─ depends: ⟵ T043, T044
└─ USR-11 Office/PDF restrictions = END-10
   ├─ T046 ○ document-apps model
   │  └─ depends: = END-10 (T024)
   ├─ T047 ○ endpoint owner controls
   │  └─ depends: ⟵ T046
   └─ T048 ○ TEST-USR-11 → document-policy.json
      └─ depends: ⟵ T046, T047

§4 Integration
├─ T049 ○ contribution to TASK-PORT-01..06
│  └─ depends: ⟵ §§2–3
├─ T050 ○ replace stand-ins, independent operator
│  └─ depends: ⟵ T049; ⟶ 001, 002, 004, 005 real producers
└─ T051 ○ control-matrix review
   └─ depends: ⟵ T049, T050

§5 Final candidate
├─ T052 ○ SEC-01  └─ depends: ⟵ §4
├─ T053 ○ SEC-02  └─ depends: ⟵ T052
├─ T054 ○ SEC-03  └─ depends: ⟵ T052
├─ T055 ○ SEC-04  └─ depends: ⟵ T053, T054
├─ T056 ○ SEC-05  └─ depends: ⟵ T055
├─ T057 ○ SEC-06  └─ depends: ⟵ T056
└─ T058 ○ review + handoff
   └─ depends: ⟵ T057
```

## 004 · Monitoring — 42 tasks

```text
§1 Interfaces
├─ T001 ○ Wave 0 contract
│  └─ depends: —
├─ T002 ✓ [P] positive fixtures
│  └─ depends: ⟵ T001 †
├─ T003 ✓ [P] negative fixtures
│  └─ depends: ⟵ T001 †
└─ T004 ○ connect fixtures to local/CI
   └─ depends: ⟵ T002, T003

§2 US1 Explain a request
├─ T005 ○ failing assertions (FR-004-01/02)
│  └─ depends: ⟵ §1
├─ T006 ○ event schema
│  └─ depends: ⟵ T005 †
├─ T007 ✓ rsyslog protected collection
│  └─ depends: ⟵ T005 †
└─ T008 ○ SC-004-01
   └─ depends: ⟵ T005–T007

§2 US2 Customer audit delivery
├─ T009 ○ failing assertions (FR-004-03/04)
│  └─ depends: ⟵ §1
├─ T010 ✓ rsyslog peer trust, queue bounds
│  └─ depends: ⟵ T009 †
├─ T011 ✓ delivery ledger comparison
│  └─ depends: ⟵ T009 †
└─ T012 ○ SC-004-02
   └─ depends: ⟵ T009–T011

§2 US3 Detect failures / rehearse
├─ T013 ○ failing assertions (FR-004-05..07)
│  └─ depends: ⟵ §1
├─ T014 ✓ Prometheus restricted scraping
│  └─ depends: ⟵ T013 †
├─ T015 ○ Grafana provisioning, role mapping
│  └─ depends: ⟵ T013 †; ⟶ 003 identity policy
├─ T016 ✓ incident exercise, diagnostic export
│  └─ depends: ⟵ T013 †
└─ T017 ○ SC-004-03
   └─ depends: ⟵ T013–T016

§3 Controls (product → custodian/owner → TEST; TEST depends on both)
├─ LOG-12 Forward events independently
│  ├─ T018 ✓ authenticated forwarding, queue
│  │  └─ depends: ⟵ T007 †
│  ├─ T019 ○ customer collector custodian
│  │  └─ depends: ⟵ T018
│  └─ T020 ○ TEST-LOG-12
│     └─ depends: ⟵ T018, T019
├─ LOG-10 Identity / privilege audit = IAM-10, LOG-12
│  ├─ T021 ○ audit event recording
│  │  └─ depends: = IAM-10 (003 T021), LOG-12 (T018)
│  ├─ T022 ○ custodian routes identity events
│  │  └─ depends: ⟵ T021
│  └─ T023 ○ TEST-LOG-10
│     └─ depends: ⟵ T021, T022
├─ LOG-11 Process / execution decisions = INV-10, LOG-12
│  ├─ T024 ○ auditd configuration
│  │  └─ depends: = INV-10 (001 T018), LOG-12 (T018)
│  ├─ T025 ○ custodian Windows auditing
│  │  └─ depends: ⟵ T024
│  └─ T026 ○ TEST-LOG-11
│     └─ depends: ⟵ T024, T025
├─ IR-10 Route and triage events = LOG-12, LOG-10, LOG-11
│  ├─ T027 ○ Grafana rules, triage doc
│  │  └─ depends: = LOG-12 (T018), LOG-10 (T021), LOG-11 (T024)
│  ├─ T028 ○ incident coordinator duty roles
│  │  └─ depends: ⟵ T027
│  └─ T029 ○ TEST-IR-10
│     └─ depends: ⟵ T027, T028
└─ IR-11 Escalation / incident plan = IR-10
   ├─ T030 ✓ tabletop template, runbook
   │  └─ depends: = IR-10 (T027)
   ├─ T031 ○ coordinator confirms actual plan
   │  └─ depends: ⟵ T030
   └─ T032 ○ TEST-IR-11
      └─ depends: ⟵ T030, T031

§4 Integration
├─ T033 ○ contribution to TASK-PORT-01..06
│  └─ depends: ⟵ §§2–3; ⟶ 003
├─ T034 ○ replace stand-ins, collector receipts
│  └─ depends: ⟵ T033
└─ T035 ○ control-matrix review
   └─ depends: ⟵ T033, T034

§5 Final candidate
├─ T036 ○ SEC-01  └─ depends: ⟵ §4
├─ T037 ○ SEC-02  └─ depends: ⟵ T036
├─ T038 ○ SEC-03  └─ depends: ⟵ T036
├─ T039 ○ SEC-04  └─ depends: ⟵ T037, T038
├─ T040 ○ SEC-05  └─ depends: ⟵ T039
├─ T041 ○ SEC-06  └─ depends: ⟵ T040
└─ T042 ○ review + handoff
   └─ depends: ⟵ T041
```

## 005 · Maintenance — 59 tasks

```text
§1 Interfaces
├─ T001 ○ Wave 0 contract
│  └─ depends: —; ⟶ 001, 002, 003, 004 supply inputs
├─ T002 ✓ [P] positive fixtures
│  └─ depends: ⟵ T001 †
├─ T003 ✓ [P] negative fixtures
│  └─ depends: ⟵ T001 †
└─ T004 ○ connect fixtures to local/CI
   └─ depends: ⟵ T002, T003

§2 US1 Exposed components / deadlines
├─ T005 ✓ failing assertions (FR-005-01/02)
│  └─ depends: ⟵ §1; ⟶ 001 inventory
├─ T006 ✓ assessment: advisories, coverage
│  └─ depends: ⟵ T005 †
├─ T007 ✓ refresh/assessment jobs with 001 timers
│  └─ depends: ⟵ T005 †; ⟶ 001 host timers
└─ T008 ○ SC-005-01
   └─ depends: ⟵ T005–T007

§2 US2 Restore before automating
├─ T009 ○ failing assertions (FR-005-03..05)
│  └─ depends: ⟵ §1
├─ T010 ✓ export manifest, consistent state set
│  └─ depends: ⟵ T009 †
├─ T011 ✓ restic worker, custody, restore docs
│  └─ depends: ⟵ T009 †
└─ T012 ○ SC-005-02 restore timing
   └─ depends: ⟵ T009–T011

§2 US3 Activate eligible update
├─ T013 ○ failing assertions (FR-005-06..08)
│  └─ depends: ⟵ §1; ⟶ 001 activation
├─ T014 ✓ signed manifest selection
│  └─ depends: ⟵ T013 †
├─ T015 ✓ activation phases, resume, 001 coordination
│  └─ depends: ⟵ T013 †; ⟶ 001
├─ T016 ✓ interruption tests per durable change
│  └─ depends: ⟵ T015 †
└─ T017 ○ SC-005-03
   └─ depends: ⟵ T013–T016

§2 US4 Release exact candidate
├─ T018 ○ failing assertions (FR-005-09..11, SEC-01..06)
│  └─ depends: ⟵ §1
├─ T019 ✓ release-manifest schema
│  └─ depends: ⟵ T018 †
├─ T020 ✓ shared decision function + mutations
│  └─ depends: ⟵ T018 †
└─ T021 ○ SC-005-04 local/CI match
   └─ depends: ⟵ T018–T020

§3 Controls (product → owner → TEST; TEST depends on both)
├─ VUL-10 Advisory/scanner freshness
│  ├─ T022 ○ advisory sources, freshness record
│  │  └─ depends: ⟶ INV-10 (001 T018)
│  ├─ T023 ○ vulnerability manager feed owner
│  │  └─ depends: ⟵ T022
│  └─ T024 ✓ TEST-VUL-10
│     └─ depends: ⟵ T022, T023
├─ BAK-10 Consistent recovery set = INV-10
│  ├─ T025 ○ backup job (restic)
│  │  └─ depends: = INV-10 (001 T018)
│  ├─ T026 ○ backup custodian RPO/RTO
│  │  └─ depends: ⟵ T025
│  └─ T027 ○ TEST-BAK-10
│     └─ depends: ⟵ T025, T026
├─ VUL-11 Assessment scheduling = VUL-10
│  ├─ T028 ○ 12-hour assessment timer
│  │  └─ depends: = VUL-10 (T024)
│  ├─ T029 ○ vulnerability manager vendor reports
│  │  └─ depends: ⟵ T028
│  └─ T030 ○ TEST-VUL-11
│     └─ depends: ⟵ T028, T029
├─ BAK-11 Separate backup custody = BAK-10
│  ├─ T031 ○ isolated backup target
│  │  └─ depends: = BAK-10 (T027)
│  ├─ T032 ○ custodian role separation
│  │  └─ depends: ⟵ T031
│  └─ T033 ○ TEST-BAK-11
│     └─ depends: ⟵ T031, T032
├─ VUL-12 Patch deadline calculator = VUL-11
│  ├─ T034 ✓ deadline calculator
│  │  └─ depends: = VUL-11 (T030)
│  ├─ T035 ○ vulnerability manager alert destination
│  │  └─ depends: ⟵ T034
│  └─ T036 ✓ TEST-VUL-12
│     └─ depends: ⟵ T034, T035
├─ BAK-12 Restore onto clean host = BAK-10, BAK-11
│  ├─ T037 ○ isolated restore job
│  │  └─ depends: = BAK-10 (T027), BAK-11 (T033)
│  ├─ T038 ○ custodian DR exercise
│  │  └─ depends: ⟵ T037
│  └─ T039 ○ TEST-BAK-12
│     └─ depends: ⟵ T037, T038
├─ OS-10 Debian security updates = VUL-12
│  ├─ T040 ○ APT / patch-window timer
│  │  └─ depends: = VUL-12 (T036)
│  ├─ T041 ○ customer host admin mirrors/windows
│  │  └─ depends: ⟵ T040
│  └─ T042 ○ TEST-OS-10
│     └─ depends: ⟵ T040, T041
├─ APP-10 Rebuild/replace app releases = VUL-12
│  ├─ T043 ○ build/release from manifest
│  │  └─ depends: = VUL-12 (T036)
│  ├─ T044 ○ site release owner patch owners
│  │  └─ depends: ⟵ T043
│  └─ T045 ○ TEST-APP-10
│     └─ depends: ⟵ T043, T044
└─ VUL-13 Verify activation = OS-10, APP-10
   ├─ T046 ○ verify-activation, restart plan
   │  └─ depends: = OS-10 (T042), APP-10 (T045)
   ├─ T047 ○ vulnerability manager restart coordination
   │  └─ depends: ⟵ T046
   └─ T048 ○ TEST-VUL-13
      └─ depends: ⟵ T046, T047

§4 Integration
├─ T049 ○ contribution to TASK-PORT-01..06
│  └─ depends: ⟵ §§2–3; ⟶ 003
├─ T050 ○ replace stand-ins, prove restore
│  └─ depends: ⟵ T049
├─ T051 ○ GATE-01..06 (shared acceptance)
│  └─ depends: ⟵ T018–T021, T050
└─ T052 ○ control-matrix review
   └─ depends: ⟵ T049, T050

§5 Final candidate
├─ T053 ○ SEC-01  └─ depends: ⟵ §4
├─ T054 ○ SEC-02  └─ depends: ⟵ T053
├─ T055 ○ SEC-03  └─ depends: ⟵ T053
├─ T056 ○ SEC-04  └─ depends: ⟵ T054, T055
├─ T057 ○ SEC-05  └─ depends: ⟵ T056
├─ T058 ○ SEC-06  └─ depends: ⟵ T057
└─ T059 ○ review + handoff
   └─ depends: ⟵ T058
```

## 006 · Wizard — 62 tasks (RED→GREEN pairs; GREEN ⟵ its RED)

```text
Preparation
├─ T001 ✓ registration, approval, dependencies
│  └─ depends: — (entry; ⟶ 007 registration)
└─ T002 ✓ freeze examples / expected observations
   └─ depends: ⟵ T001

S1 Safe configuration data
├─ T003 ✓ RED round-trip JSON (WIZ-01)
│  └─ depends: ⟵ T002
├─ T004 ✓ GREEN reuse typed contracts
│  └─ depends: ⟵ T003
├─ T005 ✓ RED drafts vs active state (WIZ-02)
│  └─ depends: ⟵ T004
├─ T006 ✓ GREEN saved drafts, revisions
│  └─ depends: ⟵ T005
└─ T007 ✓ run independently, record
   └─ depends: ⟵ T004, T006

S2 Each card independently (each: RED xUnit → GREEN VM → RED Chromium → GREEN view)
├─ WIZ-03 Welcome      T008 ✓ RED → T009 ✓ GREEN → T010 ✓ RED → T011 ✓ GREEN
│  └─ depends: T008 ⟵ T007; T009 ⟵ T008; T010 ⟵ T009; T011 ⟵ T010
├─ WIZ-04 Administrator T012 ✓ RED → T013 ✓ GREEN → T014 ✓ RED → T015 ✓ GREEN
│  └─ depends: T012 ⟵ T011; T013 ⟵ T012; T014 ⟵ T013; T015 ⟵ T014; ⟶ 003 identity (spec.md:116)
├─ WIZ-05 Website      T016 ✓ RED → T017 ✓ GREEN → T018 ✓ RED → T019 ✓ GREEN
│  └─ depends: T016 ⟵ T015; T017 ⟵ T016; T018 ⟵ T017; T019 ⟵ T018
├─ WIZ-06 Certificate  T020 ✓ RED → T021 ✓ GREEN → T022 ✓ RED → T023 ✓ GREEN
│  └─ depends: T020 ⟵ T019; T021 ⟵ T020; T022 ⟵ T021; T023 ⟵ T022
├─ WIZ-07 Protection   T024 ✓ RED → T025 ✓ GREEN → T026 ✓ RED → T027 ✓ GREEN
│  └─ depends: T024 ⟵ T023; T025 ⟵ T024; T026 ⟵ T025; T027 ⟵ T026; ⟶ 002 validation
├─ WIZ-08 Review       T028 ✓ RED → T029 ✓ GREEN → T030 ✓ RED → T031 ✓ GREEN
│  └─ depends: T028 ⟵ T027; T029 ⟵ T028; T030 ⟵ T029; T031 ⟵ T030
├─ WIZ-09 Verification T032 ✓ RED → T033 ✓ GREEN → T034 ✓ RED → T035 ✓ GREEN
│  └─ depends: T032 ⟵ T031; T033 ⟵ T032; T034 ⟵ T033; T035 ⟵ T034
├─ WIZ-09 Completion   T036 ✓ RED → T037 ✓ GREEN → T038 ✓ RED → T039 ✓ GREEN
│  └─ depends: T036 ⟵ T035; T037 ⟵ T036; T038 ⟵ T037; T039 ⟵ T038
└─ T040 ✓ run independently, record
   └─ depends: ⟵ T011, T015, T019, T023, T027, T031, T035, T039

S3 Services and API
├─ T041 ✓ RED orchestration invocations (WIZ-10)
│  └─ depends: ⟵ T040; ⟶ 001 activation, 002 validation
├─ T042 ✓ GREEN server-side orchestration service
│  └─ depends: ⟵ T041
├─ T043 ✓ RED Minimal API integration tests (WIZ-11)
│  └─ depends: ⟵ T042
├─ T044 ✓ GREEN private Minimal API handlers
│  └─ depends: ⟵ T043
└─ T045 ○ run independently (real services)
   └─ depends: ⟵ T042, T044

S4 Complete and resume a site
├─ T046 ✓ all eight cards green; SetupPage tests
│  └─ depends: ⟵ T040
├─ T047 ✓ RED sequence interruption (WIZ-12)
│  └─ depends: ⟵ T046
├─ T048 ○ GREEN sequence with one authorised session
│  └─ depends: ⟵ T047
├─ T049 ○ RED responsive/accessible timeline (WIZ-13)
│  └─ depends: ⟵ T048
├─ T050 ○ GREEN timeline, one active card
│  └─ depends: ⟵ T049
├─ T051 ○ RED browser→gateway proof (WIZ-14)
│  └─ depends: ⟵ T048
├─ T052 ○ GREEN prove complete workflow
│  └─ depends: ⟵ T051; ⟶ 002 gateway, 001 activation
└─ T053 ○ run independently
   └─ depends: ⟵ T048, T050, T052

Integration / release
├─ T054 ○ regress TASK-PORT-01..06, PORT-01..07
│  └─ depends: ⟵ T053; ⟶ 003, 007
├─ T055 ○ control crosswalk (006-007)
│  └─ depends: ⟵ T054; ⟶ 007
├─ T056 ○ SEC-01  └─ depends: ⟵ T054
├─ T057 ○ SEC-02  └─ depends: ⟵ T056
├─ T058 ○ SEC-03  └─ depends: ⟵ T056
├─ T059 ○ SEC-04  └─ depends: ⟵ T057, T058
├─ T060 ○ SEC-05  └─ depends: ⟵ T059
├─ T061 ○ SEC-06  └─ depends: ⟵ T060
└─ T062 ○ review, status, handoff
   └─ depends: ⟵ T061
```

## 007 · Docker — 39 tasks

```text
Preparation
├─ T001 ○ registration, approval, dependencies
│  └─ depends: — (entry; ⟶ 006 registration)
└─ T002 ○ freeze examples / expected observations
   └─ depends: ⟵ T001

S1 Single gateway (RED→GREEN pairs)
├─ DCK-01 Core bundle    T003 ✓ RED → T004 ✓ GREEN
│  └─ depends: T003 ⟵ T002; T004 ⟵ T003; ⟶ 006 contracts
├─ DCK-02 Renderer       T005 ✓ RED → T006 ✓ GREEN
│  └─ depends: T005 ⟵ T004; T006 ⟵ T005; ⟶ 006 + 002 site contract
└─ DCK-03 Isolation      T007 ✓ RED → T008 ✓ GREEN
   └─ depends: T007 ⟵ T006; T008 ⟵ T007
├─ T009 ○ run independently
   └─ depends: ⟵ T004, T006, T008

S2 Choose the right stack (RED→GREEN pairs)
├─ DCK-04 Four variants   T010 ○ RED → T011 ○ GREEN
│  └─ depends: T010 ⟵ T009; T011 ⟵ T010
├─ DCK-05 Standard        T012 ○ RED → T013 ○ GREEN
│  └─ depends: T012 ⟵ T011; T013 ⟵ T012; ⟶ 006 wizard, 003 management/identity
├─ DCK-06 Monitored       T014 ○ RED → T015 ○ GREEN
│  └─ depends: T014 ⟵ T013; T015 ⟵ T014; ⟶ 004 delivery/metrics
├─ DCK-07 Full            T016 ○ RED → T017 ○ GREEN
│  └─ depends: T016 ⟵ T015; T017 ⟵ T016; ⟶ 001, 003, 004, 005
└─ DCK-08 Same semantics  T018 ○ RED → T019 ○ GREEN
   └─ depends: T018 ⟵ T017; T019 ⟵ T018; ⟶ 002 gateway image/rules
└─ T020 ○ run independently
   └─ depends: ⟵ T011, T013, T015, T017, T019

S3 Persistent installation
├─ DCK-09 Persistence     T021 ○ RED → T022 ○ GREEN
│  └─ depends: T021 ⟵ T020; T022 ⟵ T021; ⟶ 005 persistence/updates
├─ DCK-10 Maintenance     T023 ○ RED → T024 ○ GREEN
│  └─ depends: T023 ⟵ T022; T024 ⟵ T023; ⟶ 005
└─ T025 ○ run independently
   └─ depends: ⟵ T022, T024

S4 Distribute verified release
├─ DCK-11 Packaging       T026 ○ RED → T027 ○ GREEN
│  └─ depends: T026 ⟵ T025; T027 ⟵ T026
├─ DCK-12 Assurance       T028 ○ RED → T029 ○ GREEN
│  └─ depends: T028 ⟵ T027; T029 ⟵ T028
└─ T030 ○ run independently
   └─ depends: ⟵ T027, T029

Integration / release
├─ T031 ○ regress TASK-PORT-01..06, PORT-01..07
│  └─ depends: ⟵ T030; ⟶ 003, 006
├─ T032 ○ control crosswalk (006-007)
│  └─ depends: ⟵ T031; ⟶ 006
├─ T033 ○ SEC-01  └─ depends: ⟵ T031
├─ T034 ○ SEC-02  └─ depends: ⟵ T033
├─ T035 ○ SEC-03  └─ depends: ⟵ T033
├─ T036 ○ SEC-04  └─ depends: ⟵ T034, T035
├─ T037 ○ SEC-05  └─ depends: ⟵ T036
├─ T038 ○ SEC-06  └─ depends: ⟵ T037
└─ T039 ○ review, status, handoff
   └─ depends: ⟵ T038
```

## 008 · Rule updates — 56 tasks

```text
Registration and foundations
├─ T001 ✓ plan registration, baseline
│  └─ depends: ⟶ 002, 005, 006, 007 interface survey
├─ T002 ○ inspect 002/005/006/007 interfaces
│  └─ depends: ⟵ T001; ⟶ 002, 005, 006, 007
├─ T003 ✓ [P] clocks, signed archives, digests
│  └─ depends: ⟵ T001 †
└─ T004 ✓ [P] isolated deployment harness
   └─ depends: ⟵ T001 †

S1 Discover a compatible release (RED→GREEN)
├─ RULE-01 Provider models  T005 ✓ RED → T006 ○ GREEN
│  └─ depends: T005 ⟵ T002–T004; T006 ⟵ T005
├─ RULE-02 Selection        T007 ✓ RED → T008 ○ GREEN
│  └─ depends: T007 ⟵ T006; T008 ⟵ T007; ⟶ 005 selection
├─ RULE-03 Timer (15 min)   T009 ✓ RED → T010 ○ GREEN
│  └─ depends: T009 ⟵ T008; T010 ⟵ T009; ⟶ 005 timers
└─ T011 ○ verify SC-008-01
   └─ depends: ⟵ T006, T008, T010

S2 Verify and stage (RED→GREEN)
├─ RULE-04 Signature        T012 ✓ RED → T013 ○ GREEN
│  └─ depends: T012 ⟵ T011; T013 ⟵ T012; ⟶ 002
├─ RULE-05 Staging          T014 ✓ RED → T015 ○ GREEN
│  └─ depends: T014 ⟵ T013; T015 ⟵ T014; ⟶ 002, 005
├─ RULE-06 Compose rules    T016 ✓ RED → T017 ○ GREEN
│  └─ depends: T016 ⟵ T015; T017 ⟵ T016; ⟶ 002, 005
├─ RULE-07 005 approval     T018 ○ RED → T019 ○ GREEN
│  └─ depends: T018 ⟵ T017; T019 ⟵ T018; ⟶ 005 signed manifest
└─ RULE-08 go-ftw/replica   T020 ✓ RED → T021 ○ GREEN
   └─ depends: T020 ⟵ T019; T021 ⟵ T020; ⟶ 002
└─ T022 ○ verify SC-008-02
   └─ depends: ⟵ T013, T015, T017, T019, T021

S3 Activate and recover (RED→GREEN)
├─ RULE-09 005 activation   T023 ✓ RED → T024 ○ GREEN
│  └─ depends: T023 ⟵ T022; T024 ⟵ T023; ⟶ 005 activation + 003 grants
├─ RULE-10 Crash recovery   T025 ○ RED → T026 ○ GREEN
│  └─ depends: T025 ⟵ T024; T026 ⟵ T025; ⟶ 005
└─ RULE-11 Retention        T027 ○ RED → T028 ○ GREEN
   └─ depends: T027 ⟵ T026; T028 ⟵ T027
└─ T029 ○ verify SC-008-03
   └─ depends: ⟵ T024, T026, T028

S4 Operate every distribution
├─ RULE-12 Private service  T030 ○ RED → T031 ○ GREEN
│  └─ depends: T030 ⟵ T029; T031 ⟵ T030; ⟶ 003, 006
├─ RULE-12 006 boundary     T032 ○ RED → T033 ○ GREEN
│  └─ depends: T032 ⟵ T031; T033 ⟵ T032; ⟶ 006
└─ RULE-13 View            T034 ○ RED → T035 ○ GREEN → T036 ○ GREEN → T037 ○ themes/widths
   └─ depends: T034 ⟵ T033; T035 ⟵ T034; T036 ⟵ T035; T037 ⟵ T036; ⟶ 004 (T037)
└─ RULE-14 All variants     T038 ○ RED → T039 ○ GREEN
   └─ depends: T038 ⟵ T037; T039 ⟵ T038; ⟶ 001, 007
└─ RULE-15 Audit           T040 ○ RED → T041 ○ GREEN
   └─ depends: T040 ⟵ T039; T041 ⟵ T040; ⟶ 004
└─ T042 ○ verify SC-008-04
   └─ depends: ⟵ T031, T033, T036, T037, T039, T041

S5 Release and site assurance
├─ RULE-16 Evidence/clock   T043 ○ RED → T044 ○ GREEN
│  └─ depends: T043 ⟵ T042; T044 ⟵ T043; ⟶ 005
└─ T045 ○ verify SC-008-05
   └─ depends: ⟵ T044

Cross-feature and site acceptance
├─ T046 ○ all 16 RULE cases + WAF-05, UPD, MAINT, OPS
│  └─ depends: ⟵ T011, T022, T029, T042, T045
├─ T047 ○ reconcile control-matrix both profiles
│  └─ depends: ⟵ T046
└─ T048 ○ update offline docs
   └─ depends: ⟵ T046

Final candidate security gates
├─ T049 ○ SEC-01  └─ depends: ⟵ T048
├─ T050 ○ SEC-02  └─ depends: ⟵ T049
├─ T051 ○ SEC-03  └─ depends: ⟵ T049
├─ T052 ○ SEC-04  └─ depends: ⟵ T050, T051
├─ T053 ○ SEC-05  └─ depends: ⟵ T052
├─ T054 ○ SEC-06  └─ depends: ⟵ T053
├─ T055 ○ fix all findings, repeat SEC-01..06
│  └─ depends: ⟵ T054
└─ T056 ○ constitution review + checklist + handoff
   └─ depends: ⟵ T055
```

## 009 · Consolidation — 62 tasks

```text
Registration and baseline
├─ T001 ✓ registration, reconcile 006–008
│  └─ depends: ⟶ 006, 008
├─ T002 ✓ preflight articles I–X, CON-12/CON-14 decisions
│  └─ depends: ⟵ T001
├─ T003 ○ [P] independent baseline inventories
│  └─ depends: ⟵ T001 †
└─ T004 ✓ [P] isolated control fixtures
   └─ depends: ⟵ T001 †

S1 Runtime-only releases (RED→GREEN pairs)
├─ CON-01 Inventory fixtures T005 ✓ RED → T006 ○ GREEN
│  └─ depends: T005 ⟵ T002–T004; T006 ⟵ T005
├─ CON-02 Assembly recipes  T007 ✓ RED → T008 ○ GREEN
│  └─ depends: T007 ⟵ T006; T008 ⟵ T007
├─ CON-03 Role assembly     T009 ✓ RED → T010 ○ GREEN
│  └─ depends: T009 ⟵ T008; T010 ⟵ T009; ⟶ 005
└─ CON-04 Approved exports  T011 ✓ RED → T012 ○ GREEN → T013 ○ clean rebuild
   └─ depends: T011 ⟵ T010; T012 ⟵ T011; T013 ⟵ T012; ⟶ 005 release gates
└─ T014 ○ verify SC-009-01
   └─ depends: ⟵ T006, T008, T010, T012, T013

S2 Public gateway on Alpine (RED→GREEN pairs)
├─ CON-05 Alpine candidate  T015 ✓ RED → T016 ✓ GREEN
│  └─ depends: T015 ⟵ T014; T016 ⟵ T015; ⟶ 002, 007 release manifest
├─ CON-06 002 renderer adapt T017 ✓ RED → T018 ✓ GREEN
│  └─ depends: T017 ⟵ T016; T018 ⟵ T017; ⟶ 002, 008
└─ CON-07 Equivalence        T019 ✓ RED → T020 ✓ GREEN
   └─ depends: T019 ⟵ T018; T020 ⟵ T019; ⟶ 002 validation, 008 updates
└─ T021 ○ verify SC-009-02
   └─ depends: ⟵ T016, T018, T020

S3 One implementation, CLI and API
├─ CON-08 Shared fixtures    T022 ○ RED → T023 ○ GREEN
│  └─ depends: T022 ⟵ T021; T023 ⟵ T022; ⟶ 005
├─ CON-09 Services           T024 ✓ RED → T025 ○ GREEN → T026 ○ behaviour assertions
│  └─ depends: T024 ⟵ T023; T025 ⟵ T024; T026 ⟵ T025
└─ CON-10 CLI + API         T027 ○ RED → T028 ○ GREEN CLI → T029 ○ RED API → T030 ○ GREEN
   └─ depends: T027 ⟵ T026; T028 ⟵ T027; T029 ⟵ T028; T030 ⟵ T029; ⟶ 005, 008
└─ CON-11 Host scheduling    T031 ✓ RED → T032 ○ GREEN
   └─ depends: T031 ⟵ T030; T032 ⟵ T031; ⟶ 005 scheduling, 008 jobs
└─ T033 ○ verify SC-009-03
   └─ depends: ⟵ T023, T025, T030, T032

S4 Reduce duplication
├─ CON-12 Management/CLI    T034 ○ RED → T035 ○ RED → T036 ○ GREEN → T037 ○ connected scenarios
│  └─ depends: T034 ⟵ T033; T035 ⟵ T034; T036 ⟵ T035; T037 ⟵ T036; ⟶ 006, 008, 004
└─ CON-13 Telemetry          T038 ✓ RED → T039 ○ RED → T040 ○ GREEN
   └─ depends: T038 ⟵ T037; T039 ⟵ T038; T040 ⟵ T039; ⟶ 003, 004
└─ CON-14 Dashboards         T041 ○ RED → T042 ○ GREEN
   └─ depends: T041 ⟵ T040; T042 ⟵ T041; ⟶ 003 routes, 004 dashboards
└─ T043 ○ verify SC-009-04
   └─ depends: ⟵ T036, T040, T042

S5 Migrate and maintain all variants
├─ CON-15 Variant migration  T044 ✓ RED → T045 ○ GREEN → T046 ○ eight installations
│  └─ depends: T044 ⟵ T043; T045 ⟵ T044; T046 ⟵ T045; ⟶ 001, 007, 008, 005
└─ CON-16 Checkpoints        T047 ○ RED → T048 ○ GREEN
   └─ depends: T047 ⟵ T046; T048 ⟵ T047; ⟶ 005 recovery
└─ CON-17 Evidence           T049 ✓ RED → T050 ○ GREEN
   └─ depends: T049 ⟵ T048; T050 ⟵ T049; ⟶ 005 release checks
└─ T051 ○ verify SC-009-05
   └─ depends: ⟵ T045, T048, T050

Cross-feature acceptance
├─ T052 ○ re-run P0/P1 shared families
│  └─ depends: ⟵ T014, T021, T033, T043, T051
├─ T053 ○ reconcile eight strategies, control-matrix
│  └─ depends: ⟵ T052
└─ T054 ○ update offline docs
   └─ depends: ⟵ T052

Final release checks (after last change)
├─ T055 ○ SEC-01  └─ depends: ⟵ T054
├─ T056 ○ SEC-02  └─ depends: ⟵ T055
├─ T057 ○ SEC-03  └─ depends: ⟵ T055
├─ T058 ○ SEC-04  └─ depends: ⟵ T056, T057
├─ T059 ○ SEC-05  └─ depends: ⟵ T058
├─ T060 ○ SEC-06  └─ depends: ⟵ T059
├─ T061 ○ repair every fixable finding, repeat SEC-01..06
│  └─ depends: ⟵ T060
└─ T062 ○ constitution review + checklist + handoff
   └─ depends: ⟵ T061
```

---

**Notes on what the files do *not* say:** most `tasks.md` files state no per-task
dependencies at all — the order is implicit in section sequence (fixtures → RED
tests → implementation → SC check; product → owner → TEST; SEC-01→06). Where a
dependency is marked `†`, it is that structural reading, not a stated one. The
only explicit `Depends on …` lines are the control-group headers (INV-10,
IAM-10, END-10, LOG-12, VUL-10, BAK-10, VUL-11, VUL-12, OS-10, APP-10) and the
006–008 registration links.
