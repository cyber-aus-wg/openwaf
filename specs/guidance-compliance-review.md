# Compliance review: new specs vs network-appliance common guidance

**Date** · 26 December 2026
**Audited** · Active specs 100–117, `.specify/memory/constitution.md` (6.1.0), `design/OpenWAF-v2.md`,
`specs/acceptance.md`, `specs/control-matrix.json`, `specs/control-owners.csv`, `specs/case-map.csv`,
`AGENTS.md`.
**Guidance input** · `.private/network-appliance-common-guidance.md` v0.6.0 (21 December 2026).
The guidance is a private, git-ignored engineering input. This report references it by section and
line only; do not copy its content into tracked files, and do not quote it in public artefacts.
**Method** · Two independent passes (implementer and a background reviewer) over the guidance and
all 18 active `spec.md` files, plus the delegated public artefacts named above. Claims in this
report were spot-checked against the files cited.

## Verdict

The new spec set is compliant in substance: every mandatory gate, threshold, work order and
portal deliverable in the guidance has an owner, a requirement and a test in the active specs or
their referenced public artefacts. One conflict is already resolved by a ratified constitution
rule and needs only a recorded deviation note. Seven gaps remain (two moderate, five low); each
is fixable by one requirement and one test in its owning feature.

## Conflicts

| ID | Guidance | Spec position | Resolution |
| --- | --- | --- | --- |
| X1 | §1.9 / §8: every appliance ships a private management portal, even a single service | Core variant is gateway-only (`specs/108-installer/spec.md` FR-007-01; `specs/115-distribution/spec.md` FR-007-04/05). Constitution X (`constitution.md:178-179`) permits a variant without bundled management if it ships guides and a recovery copy, with portal cases `NotApplicable` only on evidence no portal is installed. | **Constitution wins** (ratified project rule; guidance is private generation input and §8 itself allows an equivalent isolated service for other deployment models). Action: record this as an explicit scoped deviation against guidance §8, and verify Core first-access documentation names the management path. No spec change required. |
| X2 | L28: single `CyberAus.<Product>.Tests` project | Tests live in a `tests/` tree with several projects (constitution Layout; `design/OpenWAF-v2.md:49`). | **Constitution wins**; guidance L19 permits projects for a concrete build, deployment or reuse need. No action. |
| X3 | L133: OIDC provider "such as Keycloak" | Authelia is used (`specs/103-identity/spec.md` FR-003-02; IAM-11 work order in `control-matrix.json` resolves it explicitly). | Not a conflict: "such as" is illustrative and Authelia is self-hosted OIDC. No action. |

## Gaps

Severity: **moderate** = a guidance MUST with no requirement or test anywhere in the active set;
**low** = a detail that should be one line in the owning spec. Status is updated as fixes land.

| ID | Sev | Guidance | Finding (evidence) | Owning feature | Status |
| --- | --- | --- | --- | --- | --- |
| G1a | Moderate | §4 LOG: test encrypted delivery **and storage** | Encrypted delivery is required (`specs/104-events/spec.md` FR-004-03); encryption of local audit storage at rest is not a named requirement or test anywhere. | 104 | Fixed (spec + task, unexecuted) |
| G1b | Moderate | §4 CFG: mandatory access controls appropriate to the role | No host MAC (e.g. AppArmor) is named for the Debian host; the stack names iptables-nft, fapolicyd, auditd only (`constitution.md:196-197`). fapolicyd is execution control, not MAC. | 106 | Fixed (spec + task, unexecuted) |
| G2 | Moderate | §6.6: check test counts and required IDs **independently of runner exit status** | No rule that a runner exit code alone cannot establish completion, nor that expected case counts and required IDs are reconciled separately. Partially implied by `specs/acceptance.md:131` and 117 GATE checks, but the rule itself is absent. | 117 (with 116) | Fixed (spec + task, unexecuted) |
| G3 | Low | §8: display installed versions **and inventory generation time**; manifest stores inventory timestamp and release ID | 114 displays versions (`specs/114-portal/spec.md` FR-003-04) and 110 keeps a versioned register, but generation time and manifest timestamp/release-ID fields are not stated in 114 or 110 `spec.md`. | 114 (with 110) | Fixed (spec + task, unexecuted) |
| G4 | Low | §8 component destinations: five per component, including **Upstream documentation** linked to the installed version | Constitution X requires a "labelled upstream reference", but 114 PORT-02 checks only "three local guides per component" (`specs/114-portal/spec.md:73`); no PORT test asserts the upstream reference. Internal inconsistency between constitution X and the 114 test. | 114 | Fixed (spec + task, unexecuted) |
| G5 | Low | §4 GOV: record control ownership, resourcing, **training, supplier reviews**… | `acceptance.md` capability inventory covers leadership, suppliers and decisions, but **training** and a **supplier-review cadence** have no requirement, owner or evidence request. | 111 | Fixed (spec + task, unexecuted) |
| G6 | Low | §3.2: **monitor emergency paths** | ADM-12 covers emergency custodians, rotation after use and revocation; 111 FR-004-06 detects unexpected privilege changes, but monitoring/alerting on emergency-path use is not explicit. | 111 (with 104) | Fixed (spec + task, unexecuted) |
| G7 | Low | §3.1: deadline tests include changed exploit status and an outage spanning a maintenance window; VUL-12: re-evaluate severity changes without resetting the clock | 112 MAINT-01 (`specs/112-maintenance/spec.md`) enumerates feed expiry, failed refresh, new unprocessed information, month end, urgent patch, interrupted timer — but not changed exploit status or outage-spanning-window, and severity reassessment without clock reset is not stated in `spec.md`. | 112 | Fixed (spec + task, unexecuted) |

## Compliant areas (summary)

Evidence discipline (four observations, seven-state results); ML2 control governance
(`control-matrix.json`: 107 statements, 58 Enterprise IT actions, 19 selected ISM controls,
30 work orders); patch deadlines and 12-hour assessments; phishing-resistant identity with
destination enforcement; network isolation on both IP families; the 1/0/1 WAF proof;
go-ftw regressions; logging/delivery; backup/recovery with operator RPO/RTO; SEC-01–06;
portal work orders and PORT-01–07; inventory/execution trust; licensing and privacy;
.NET conventions. The specs exceed the guidance in several places (30-path communications
register, explicit performance budgets, GATE-01–06 evidence-integrity mutation suite).

## Instructions for the reviewing AI

1. Verify each gap claim against the cited file and line before acting; do not trust this
   report over the source files.
2. Constitution precedence: the constitution supersedes guidance, plans and design documents
   except where a principle expressly delegates. The guidance is generation input, not a
   governing document — resolve conflicts in favour of the ratified constitution and record
   deviations, as done for X1.
3. Keep `.private/` content out of tracked files, build context and images. Reference the
   guidance by section/line only.
4. Fixes land in the owning feature's `spec.md` (requirement row) and `tasks.md` (task with the
   next sequential ID), with `specs/features.json` task counts updated in the same change so
   `bash tools/test.sh repository` still passes. Do not renumber existing tasks.
5. A missing measurement is never a pass. Do not tick a task or claim a gap closed without its
   evidence; record unexecuted checks as open.
