# 005 · Updates, backup and recovery · Implementation plan

OpenWAF · 21 December 2026 · Release engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

## First result

Reject a signed release that breaks a normal transaction. Interrupt activation, recover a coherent eligible release and restore a saved site on a clean replica.

## Design and interfaces

Start with two disposable manifests. Exercise the same selector, validator and recoverable activation sequence as deployment. Coordinate Debian timers with 001. Take consistent exports for the independent restic worker and prove clean-host recovery before scheduling unattended installs.

**Proposed repository targets** — `schemas/release-manifest.schema.json`, `tools/maintenance/`, `deploy/maintenance/`, `tools/recovery/`, `tests/maintenance/`, `tests/release/` and `docs/maintenance/`.

**Inputs** — Consume 001 inventory and host operations, 002 site validator and proof, 003 identity state, guide and portal hashes, 004 source and restore observations. Use site trust roots and a separately administered recovery worker.

**Outputs** — Return candidate identity, replacement or refusal, running-state reconciliation, scan and remediation records, restore measurements and separate release and installation decisions.

**State and migration** — Keep signed release manifests, dependency locks, advisory observations, last approved revision, activation progress and findings in protected durable storage. Persist due times across retries and restart. Migrate from a verified export, retain the prior compatible schema and isolate if current authorisation or version eligibility cannot be restored.

## Selected components

| Component | Settings and responsibility |
| --- | --- |
| restic | Back up consistent exports from a separately administered worker. Keep repository credentials, pruning authority and recovery secrets off the production gateway. Verify repository integrity and restore to a clean host. |


## Configuration lifecycle

Use the versioned declaration and approved manifest as inputs. Keep site secrets behind protected references. Validate types, ranges, relationships and schema versions before staging. Reject conflicting or unsupported settings. Store observed state separately. A site change must preserve mandatory controls and pass the same validation as installation.

| Group | Input, default and restriction | Activation, migration and recovery |
| --- | --- | --- |
| Trust and activation | Require approved release channels, signer identities, platform, expiry, revocations and digest. Automation starts disabled. | Revalidate eligibility under the activation lock. Interrupted or incompatible migration requires recovery before admission. |
| Timers and deadlines | Use the maintenance schedule below. Site windows cannot extend an applicable deadline. | Coordinate persistent host timers with 001. Do not schedule an unapproved reboot. Reconcile missed work after restart. |
| Recovery | Explicit backup and restore schedules, independent custodians and approved recovery objectives required. | Check exports before migration. Retest after recovery-format changes and restore only a coherent eligible set. |


## Implementation sequence

| Story | Requirement range | Build in this order | Verification |
| --- | --- | --- | --- |
| US1 | FR-005-01 to FR-005-02 | Implement advisory ingestion, coverage reconciliation, deadline calculation and owner escalation with a controlled clock. Coordinate refresh and assessment jobs with 001 host timers. Record skipped runs, locks, retry limits and last success. | SC-005-01 |
| US2 | FR-005-03 to FR-005-05 | Produce a versioned export manifest and consistent state set. Validate integrity and eligibility before importing to an isolated host. Document the independent restic worker, custody, restore order, revocation reconciliation, elapsed time and recovered data-age measurement. | SC-005-02 |
| US3 | FR-005-06 to FR-005-08 | Validate signed manifests, platform and immutable identities. Reuse site validation and reject an outdated base revision. Persist and resume each phase, coordinate 001 operations, compare actual state and preserve current revocations. Gate unattended operation on completed restore proof. Interrupt before and after each durable change. Include rollback across schema changes, a prohibited downgrade and a failed functional check. | SC-005-03 |
| US4 | FR-005-09 to FR-005-11 | Bind commit, dependency locks, supported platforms, component identities, configuration, rules, portal, recovery assets, licence review and evidence digests. Implement the shared decision function and mutation fixtures. Verify scan coverage, correction lineage, installed identities and independence of exception approval. | SC-005-04 |


## Maintenance schedule

The following schedules are project settings. Site operators supply maintenance windows, recovery objectives, retention and queue budgets.

| Activity | Timing and decision |
| --- | --- |
| Inventory | Reconcile on installation or change and daily. Track missing or unsupported assets separately. |
| Advisory feeds and assessments | Refresh feeds every six hours. Report failures immediately. Mark coverage incomplete after 24 hours without a successful refresh or earlier if the feed expires or newer information is unprocessed. Assess every 12 hours, on change and after remediation. |
| Debian packages | Refresh APT indexes every six hours. Schedule approved security installs daily within the maintenance window, with an expedited path for urgent deadlines. Coordinate timers and reboots. Verify the running kernel and services. |
| Patch deadlines | Count from vendor release. For online services and internet-facing server or device operating systems, use 48 hours for critical issues or those with a working exploit and 14 days for other confirmed cases. Apply the earliest relevant deadline across classifications. |
| Application and policy releases | Check for policy updates every 15 minutes. Verify provenance, signatures and immutable identities. Stage and exercise the candidate before activation. Record policy, image and configuration revisions separately. |
| Backup and recovery | Use the approved schedule and back up before migration or major upgrade. Exercise a clean restore at commissioning, after recovery format changes and on the agreed schedule. |

For managed Debian, the appliance maintains the supplied host. For container-only deployment, the customer administrator changes the host OS, firmware and network policy. Supply checks and a record of outstanding site obligations. A container assessment covers only the components it can observe.

### Patch timing


| Class | Minimum assessment | Maximum from vendor release |
| --- | --- | --- |
| Online service or exposed server or network-device OS | Daily | 48 hours for vendor-critical or working exploit. 14 days for confirmed non-critical with no working exploit. |
| Browser, extension, office suite, mail client, PDF or security product | Weekly | 14 days |
| Other applications | Fortnightly | One calendar month |
| Workstation, internal server or internal network-device OS | Fortnightly | One calendar month |


Run OpenWAF assessments every 12 hours and after relevant changes or remediation. Keep the earliest applicable deadline. Add a calendar month in UTC, clamping to the destination month’s last day. Verify before, at and after the deadline. Record vendor release, discovery, installation, restart, effective and verified times separately. Recalculate from original release if the classification changes. Escalate uncertainty and infeasible windows immediately, keep overdue items visible and retain a patch ticket after any mitigation. Require applicable vendor evidence before crediting a mitigation.

### Activation and recovery order

1. Validate trust, key rotation, expiry, revocation, platform, schema and immutable inputs. Acquire the expected revision and stage without affecting service.
2. Confirm the required recovery proof and export. Exercise 002 validation, legitimate transactions, denial and service readiness on the disposable candidate. Keep the first installation isolated for these checks.
3. Under one change lock, confirm the expected revision still matches and the release remains eligible. Persist progress before each irreversible transition. Use 001 host operations. Distinguish container replacement, a service restart and a host reboot.
4. Compare active policy, image, configuration, grants, guides, effective kernel, audit and independent observations. Recover an eligible set after failure or remain isolated. Test an interruption at each transition and resumes after a second interruption.
5. Reassess, record the selected release and verify the observed installation. Require fresh evidence after correction. Never enable unattended activation from a scheduler success alone.

## Candidate security and remediation

Assign SEC-01 through SEC-06 to the implementing agent for every release candidate. Generate actual implementation tasks, tests and CI jobs. Run them after the last code, policy, packaging or configuration change and before promotion. Keep this release check separate from periodic vulnerability management. Reuse inventory, advisory and activation evidence where it covers the same build. A report alone does not complete the work.

1. **SEC-01 · Freeze the candidate.** Produce `release-manifest.json` from a clean build. Include commit, lockfile hashes, build configuration, deployment profile, platform, final OCI and layer identities, runtime and extension versions, rendered configuration and rule digests. Generate an SBOM per platform with Syft. Include every shipped binary, browser bundle, installer and update or recovery package. Account for any unmanaged native components separately.
2. **SEC-02 · Inspect source and dependencies.** Run maintained open-source static security checks for each implementation language, secret detection with redacted output and direct and transitive dependency auditing. For .NET, enable security analysers and NuGet audit with `NuGetAuditMode=all` during restore. Check client-side dependencies separately where present. Review authorisation, untrusted input handling, privileged operations, error paths and log redaction against the project design. Record uncovered areas and review outcomes.
3. **SEC-03 · Inspect what will ship.** Scan each final image by immutable platform digest using Trivy with current advisory data. Include known vulnerabilities with no published fix. Check packaged files, deployment manifests, Dockerfiles and rendered configuration using the appropriate vulnerability, secrets and misconfiguration checks. Compare the SBOM with supported scanner coverage. Check actual listener bindings, privileges, mounts, policy enforcement and logging on a clean isolated installation. Inspect the Debian host when shipped. Obtain separate site evidence for customer-managed hosts. Reject missing components, scanner errors, stale feeds, unreviewed coverage gaps and unexpected empty reports.
4. **SEC-04 · Identify and repair.** Create one tracked finding per affected component and issue. Include advisory or rule ID, affected version or file, exposure, severity, affected variants, evidence, fix availability, responsible role and disposition. Check distribution backports against vendor records. Prioritise urgent exposure first and address every confirmed finding regardless of severity. Change the responsible source, package pin, base image, build recipe, rule or default configuration. Remove unused affected dependencies. For exposed credentials remove the source and coordinate revocation and rotation with the owner. Do not print secret values. A proposed fix, suppression or patched running container cannot close the task.
5. **SEC-05 · Rebuild and prove closure.** Add a safe regression assertion per defect or shared root cause. Demonstrate failure on a controlled defective fixture and success on the corrected build. Rebuild from versioned inputs, regenerate the inventory, repeat all candidate checks and rerun functional, security, upgrade and rollback tests. Reconcile original and new findings, including changed component IDs and transitive dependencies. Keep the original report, fix reference, test ID, new digest and confirming evidence. Repeat until the release criteria are met.
6. **SEC-06 · Enforce promotion.** Implement a repository-local verification command and a required CI job with identical decisions. Require complete current coverage, no untriaged or unresolved confirmed vulnerabilities, and all mandatory tests passing on the exact candidate. Never rebuild or swap a tag after approval. Compare the deployed digest with the approved digest. Preserve restricted raw evidence and publish only sanitised results. Reopen the issue on recurrence.

**If a fix is unavailable.** Try a supported replacement, removal or disabling the affected functionality, then recheck the outcome. If residual risk remains, keep the finding open and block automatic promotion. Record the exposure, interim treatment, owner and next review. Only an explicitly authorised release decision outside the automatic gate can accept residual risk. An implementing agent cannot approve its own exception. Distinguish evidenced false positives from accepted risks. Re-evaluate either when scope, version or evidence changes.

**Required output.** Produce a sanitised `security-findings.json`, `scan-coverage.json`, per-platform SBOM, test results and `release-decision.json` bound to the same candidate. Include tool versions, rules and advisory timestamps, expected and assessed targets, excluded scope with rationale, counts by disposition and references to before and after evidence. Keep private raw reports outside public artefacts.

**Test the gate.** Use synthetic scanner reports for a known issue, a finding without a fix, a stale feed, an omitted platform, a failed scanner, a changed digest and a suppressed finding. Each case must independently stop automatic promotion. A fully covered corrected fixture passes. Removing the original finding by shrinking coverage must fail.

Tool references — [Trivy image scanning](https://trivy.dev/docs/latest/target/container_image/) and [NuGet auditing](https://learn.microsoft.com/en-us/nuget/concepts/auditing-packages).

## Integration and verification

Use pytest, systemctl, journalctl, Goss, APT, restic, Syft, Trivy and NuGet audit where .NET is shipped. Exercise both installation profiles with two release manifests, advisory snapshots, a restore set and current revocations. Include a stale feed, a wrong platform, a prohibited rollback, a concurrent edit and an incomplete recovery set. Compare the approved release with host and container observations, a separately controlled repository, clean restore and fresh external probes. Independently reproduce local and CI outcomes.

Reconcile installed identities and prove an independent clean restore against the approved recovery targets before enabling automation.

Record time, platform, actual revisions and result references against [each case](spec.md). Re-run affected checks after every correction. Apply the [shared evidence rules](../acceptance.md) and the [control assignments](../control-matrix.json).

## Constitution review

Use the 001 installation operation, 002 validator, 003 identity and content state and 004 audit format. The recovery custodian and approval reviewer operate independently. The design is consistent with the supplied project conventions and [feature principles](constitution-part.md). Recheck against the checkout before implementation and after integration. A planned test provides no evidence of execution.

## Commissioning inputs

**NEEDS CLARIFICATION** — The release owner must verify signing authorities, expiry and revocation sources, exact supported builds and platforms before promotion. The customer approves maintenance and reboot windows, backup schedule, custody, retention, recovery time and data-age objectives before any unattended changes.

Use synthetic values in isolated fixtures. Record actual decisions under site custody. Never copy a fixture address or trust relationship into an installation.
