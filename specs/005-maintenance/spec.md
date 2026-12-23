# 005 · Updates, backup and recovery · Specification

OpenWAF · 21 December 2026 · Release engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

## Outcome and scope

Let an operator move to a verified release, prove the installed state and recover a working, authorised appliance.

Own maintenance schedules, candidate selection, security verification, backup and recovery. Invoke 001 host operations and 002 validation. Customer host changes and backup custody remain with the site.

The source is the 21 December 2026 OpenWAF design, sections “Feature Decomposition”, “Functional requirements” (005), “Runtime requirements” and “Test requirements”. [Local principles](constitution-part.md) apply. Story priorities order development within this feature. They do not waive any release gate.

## User stories

### US1 · Find exposed components and assign deadlines · P1

An operator needs to know which deployed assets require action and when.

**Independent test** — Use controlled-clock inventories for both profiles, one outdated running kernel, an offline feed and overlapping asset classifications.


| Given | When | Then |
| --- | --- | --- |
| An online service has a critical vendor fix | the advisory is imported late | the deadline is calculated from vendor release and escalated if already missed |
| The last successful scan predates a material change | the status is read | coverage remains incomplete until a fresh assessment covers the changed assets |


**SC-005-01** — Match every expected UTC deadline and report all stale or missing coverage. The result requires every applicable expected observation for `MAINT-01`, `SEC-03`, `MAINT-04`.

### US2 · Restore before automating changes · P2

The recovery custodian must be able to rebuild without relying on the damaged gateway.

**Independent test** — Use an independent restic worker, protected recovery material and a clean isolated deployment.


| Given | When | Then |
| --- | --- | --- |
| A complete export exists | an independent operator restores to a clean host | state, permissions and eligible versions match and elapsed recovery and data age meet the agreed limits |
| A credential or approval was revoked after backup | the recovered site is checked | current revocations take effect before access or protected traffic resumes |


**SC-005-02** — Meet both recovery objectives and restore zero revoked privileges. The result requires every applicable expected observation for `OPS-01`, `MAINT-03`.

### US3 · Activate an eligible update and recover interruptions · P3

The site needs approved changes without losing local edits, reviving prohibited releases or serving an uninspected route.

**Independent test** — Exercise staged candidates on a disposable site with controllable process termination and independently observed traffic.


| Given | When | Then |
| --- | --- | --- |
| An approved candidate was validated against revision a | the operator commits B before activation | activation stops, preserves B and requires fresh validation |
| Activation is interrupted or a signed candidate regresses | the operation resumes | the site serves one verified combination or remains isolated with an actionable record |


**SC-005-03** — Recover one eligible combination or maintain isolation after every interruption. Preserve all newer operator revisions. The result requires every applicable expected observation for `UPD-01`, `MAINT-02`, `MAINT-01`, `MAINT-04`, `UPD-02`.

### US4 · Release the exact candidate that passed · P4

The maintainer must show a corrected build is the one approved and installed.

**Independent test** — Use a controlled candidate with seeded faulty reports. Run identical local and CI decision logic, repair fixtures and compare the final installation.


| Given | When | Then |
| --- | --- | --- |
| Coverage is missing or stale, a finding remains open or an image digest changes | promotion is evaluated | automatic promotion is refused with specific reasons |
| A correction changes an input | the candidate is rebuilt | a new manifest, SBOM, regression result and retest replace eligibility for the old candidate while retaining its history |


**SC-005-04** — Block every defective release fixture and obtain identical local and CI decisions for the complete corrected candidate. The result requires every applicable expected observation for `SEC-01`, `SEC-02`, `SEC-03`, `SEC-04`, `SEC-05`, `SEC-06`, `OPS-01`.

## Functional requirements

Each row is mandatory in its applicable profile. The work items have independent operator and verification tasks in [the backlog](tasks.md).

| Requirement | Story | Required behaviour | Cases | Control work |
| --- | --- | --- | --- | --- |
| FR-005-01 | US1 | Reconcile actual inventory and expected coverage. Refresh feeds and assess on schedule, change and remediation. Expose failed, expired, unprocessed or missing data. | MAINT-01, SEC-03 | VUL-10, VUL-11 |
| FR-005-02 | US1 | Compute and preserve the earliest applicable deadline per asset from vendor release. Escalate unknown severity, exposure, exploit status, release time, missing fix or infeasible scheduling to the named owner. | MAINT-01, MAINT-04 | VUL-12 |
| FR-005-03 | US2 | Export aligned configuration, policy, identity file and consistent SQLite state, application state, permissions, release and document references. Recover key material under separate control. Back up on schedule and before migration or major upgrade. | OPS-01, MAINT-03 | BAK-10 |
| FR-005-04 | US2 | Separate worker, repository, deletion, pruning and recovery authority from production. Check integrity, retention and unauthorised modification. | MAINT-03, OPS-01 | BAK-11 |
| FR-005-05 | US2 | Prove a clean restore at commissioning, after recovery-format changes and on schedule. Verify revocations, fresh sign-in, isolation, actual versions, portal, logs and both request outcomes. Block unattended mutation until the measured objectives pass. | OPS-01, MAINT-03 | BAK-12 |
| FR-005-06 | US3 | Check policy availability every 15 minutes. Verify manifest signature, trust, expiry, revocation, platform, compatibility and digests. Validate the complete staged site using 002. Check the expected active revision again under exclusive activation control. | UPD-01, MAINT-02 | APP-10 |
| FR-005-07 | US3 | Use the managed Debian window and urgent path for approved packages. Coordinate APT locks and authorised reboots. In the container profile request host action and evidence from the operator. | MAINT-01, MAINT-04, UPD-02 | OS-10 |
| FR-005-08 | US3 | Persist activation progress. After restart or failure revalidate eligibility before rollback. Reconcile running images, services, kernel, policy and guides. Retest allowed and denied traffic. Reopen findings if a fix is ineffective. | UPD-01, UPD-02, MAINT-02, MAINT-04 | VUL-13 |
| FR-005-09 | US4 | Freeze and inventory the complete build, validate source and dependencies and scan the exact packaged and running deployment on each supported platform. | SEC-01, SEC-02, SEC-03 | — |
| FR-005-10 | US4 | Assign and repair findings at source. Retain the failing record, add a regression and rebuild, rescan and retest the changed candidate. | SEC-04, SEC-05 | — |
| FR-005-11 | US4 | Require matching local and CI decisions and current complete evidence. Approve immutable identities only. Check actual installation and distinguish product, site and assessment outcomes. | SEC-06, OPS-01 | — |


## Information exchanged

| Concept | Required fields | Responsibility |
| --- | --- | --- |
| Inventory and installed component | Observation time, component ID, name, purpose, version, digest where applicable, source, support status and management metadata | 001 reconciles actual components with the release. 003 projects managed entries into the portal. |
| Release manifest | Commit, dependency locks, platform, software and image identities, configuration, policy and portal revisions | 005 identifies the candidate. 001 reports what is running. Verification compares the two. |
| Recovery set | Backup manifest, aligned application state, configuration, rules, release references and protected recovery material | 005 restores an eligible combination and verifies current authorisations before reopening the site. |
| Finding | Affected component and version, advisory or rule, exposure, severity, owner, fix and disposition | The owning feature corrects the source. 005 links the original finding to the rebuilt release and retest. |
| Verification result | Run, case and request IDs, observer, expected and actual decisions, receipts, state revisions, completeness, verdict and evidence references | The independent verifier joins observations for the same request and preserves contradictory or missing evidence. |


## Edge cases and acceptance

Include a stale feed, a wrong platform, a prohibited rollback, a concurrent edit and an incomplete recovery set. Verify a positive control before interpreting a negative response. Compare the approved release with host and container observations, a separately controlled repository, clean restore and fresh external probes. Independently reproduce local and CI outcomes. Follow the [test contract](../acceptance.md) for timing, evidence, cleanup and failure classification. Feature checks supplement the original P0 and P1 families. Record them against the associated requirement.

| Case | Gate | Exercise | Required result | Requirements |
| --- | --- | --- | --- | --- |
| UPD-01 | P0 | Replace a policy with a signed candidate that blocks a required harmless workflow. | Functional regression stops promotion or restores an approved combination. Recheck both allow and deny after recovery. | FR-005-06, FR-005-08 |
| UPD-02 | P1 | Interrupt an image or policy update. Exercise an incompatible release and a prohibited rollback candidate. | One coherent approved version survives or protected routes remain isolated. Events show actual active versions. | FR-005-07, FR-005-08 |
| OPS-01 | P1 | Have an independent operator install from the published instructions and restore on a clean instance. | No private build inputs required. Recovered policy, site bindings and access restrictions pass the same checks. | FR-005-03, FR-005-04, FR-005-05, FR-005-11 |
| SEC-01 | P0 | Compare shipped management NGINX, generated site, proxy, WAF engine, rules, plugins, management app, updater and recovery components to the manifest. | Every shipped variant has a matching digest and inventory. Goat and Trex stay separate unless distributed. | FR-005-09 |
| SEC-02 | P0 | Check application source, configuration generator, update logic, dependencies and packaged browser code. | All required checks completed and findings reconciled. | FR-005-09 |
| SEC-03 | P0 | Scan release images and rendered deployment. Inspect actual service privileges, origin restrictions and management isolation on a disposable install. | Independent coverage record matches the release and no mandatory check is missing. | FR-005-01, FR-005-09 |
| SEC-04 | P0 | Trace each confirmed finding through its source correction, including base images and third-party components. | Each correction persists through a clean build. Any remaining exposure blocks automatic release. | FR-005-10 |
| SEC-05 | P0 | Rescan and repeat the Goat allow/deny pair, false-positive corpus, origin isolation, startup and recovery tests. | All corrected findings have closure evidence. No mandatory regression or new unresolved issue remains. | FR-005-10 |
| SEC-06 | P0 | Exercise the negative gate fixtures and promote only the verified candidate. | Every defective fixture stops promotion. The passing deployment matches the approved image, configuration and rules. | FR-005-11 |
| MAINT-01 | Feature check | Advance controlled UTC time across feed expiry, failed refresh, new unprocessed information, month end, urgent patch and an interrupted timer. | Apply the earliest original deadline. Report incomplete coverage immediately when required. A retry never resets the clock. | FR-005-01, FR-005-02, FR-005-07 |
| MAINT-02 | Feature check | Try an altered digest, expired or revoked signer, incompatible schema, wrong platform and concurrent administrator change. Then activate a valid release. | Reject each invalid input without losing the operator change. Only the eligible candidate becomes active, with matching running identities. | FR-005-06, FR-005-08 |
| MAINT-03 | Feature check | Restore an aligned backup containing a subsequently revoked grant. Repeat with missing key material, incompatible state and a failed integrity check. | Reapply current revocations and verify service before reopening. Each deficient restore stays isolated. Record actual recovery time and data age. | FR-005-03, FR-005-04, FR-005-05 |
| MAINT-04 | Feature check | Compare managed and customer-operated hosts after remediation. Supply an installed package with an old running service or kernel. | Reopen the finding and retain its original deadline. Require customer evidence for the external host and never install into that host from an application container. | FR-005-02, FR-005-07, FR-005-08 |


## Control acceptance links

Use the work-order test as well as each functional case. For external obligations, the product contribution is the site evidence check. The assessor verifies the actual site result.

| Requirement | Work order | Acceptance case | Evidence |
| --- | --- | --- | --- |
| FR-005-01 | VUL-10 | TEST-VUL-10 | feed-health.json |
| FR-005-03 | BAK-10 | TEST-BAK-10 | backup-manifest.json |
| FR-005-01 | VUL-11 | TEST-VUL-11 | scan-coverage.json |
| FR-005-04 | BAK-11 | TEST-BAK-11 | backup-access-matrix.json |
| FR-005-02 | VUL-12 | TEST-VUL-12 | patch-deadlines.json |
| FR-005-05 | BAK-12 | TEST-BAK-12 | disaster-recovery-report.json |
| FR-005-07 | OS-10 | TEST-OS-10 | apt-transactions.json |
| FR-005-06 | APP-10 | TEST-APP-10 | release-transition.json |
| FR-005-08 | VUL-13 | TEST-VUL-13 | activation-report.json |


## Assumptions and dependencies

Consume 001 inventory and host operations, 002 site validator and proof, 003 identity state, guide and portal hashes, 004 source and restore observations. Use site trust roots and a separately administered recovery worker.

The release owner must verify signing authorities, expiry and revocation sources, exact supported builds and platforms before promotion. The customer approves maintenance and reboot windows, backup schedule, custody, retention, recovery time and data-age objectives before any unattended changes.

The first independent result is a controlled development milestone. Product and site acceptance require the integrated observations in the [plan](plan.md), [backlog](tasks.md) and [review checklist](checklist.md).

**Registered features** — 006 activation preserves recovery state (FR-006-10, WIZ-10). 007 uses this feature for persistence, updates, packaging and restore (FR-007-09 to FR-007-12; DCK-09 to DCK-12). These [006](../006-wizard/spec.md) and [007](../007-docker/spec.md) features are governed by the [006/007 amendment](../../design/constitution-amendment-006-007.md).
