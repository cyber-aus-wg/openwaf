# 112 · Maintenance and release eligibility

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [110 · Inventory and execution trust](../110-inventory/spec.md)

## Problem and scope

An operator needs correct remediation deadlines, independently approved candidates and restart-safe deployment without granting the updater authority over the running host. Coverage follows the observed running version. A download, mitigation rule or scheduled reboot cannot close a finding. An approved rollback must still be eligible today.

**Information exchanged** · Advisory, finding, vendor release time, exposure, signed release manifest, immutable component identity, trusted time and transition record.

**Limit** · Use a real isolated candidate for changes. Site-wide automatic enablement remains conditional on independent recovery.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Assess coverage and deadlines · P1

**OW-112-01** · A maintenance operator can identify missing coverage and the earliest applicable deadline for each asset.

**Adverse case** · Stale feeds, incorrect time, incomplete inventory or overlapping classifications must not extend a deadline.

**Independent acceptance** · Use a controlled clock for 48-hour, 14-day and calendar-month boundaries, leap days and stale inputs. Compare results to independently calculated dates. Retain prior unresolved findings.

**Inherited obligations** · FR-005-01, FR-005-02.

**Work orders** · VUL-10, VUL-11, VUL-12.

### US2 · Select and activate one eligible release · P2

**OW-112-02** · An operator can stage a trusted release through the existing host writer and recover from interruption.

**Adverse case** · A stale, revoked, incompatible or unapproved combination leaves active service untouched. An ineligible fallback cannot restore service.

**Independent acceptance** · Inject interruption at each transition with isolated signed fixtures. Compare kernel, loaded release, image, configuration, site decisions, granted access and rollback state after a restart. Verify customer-host only imports owner evidence.

**Inherited obligations** · FR-005-06, FR-005-07, FR-005-08.

**Work orders** · OS-10, APP-10, VUL-13.

### US3 · Prepare the release evidence model · P2

**OW-112-03** · Release engineering can validate the same per-platform candidate locally and in CI.

**Adverse case** · A changed digest, incomplete lock file, unavailable scan or unrelated prior report fails candidate selection.

**Independent acceptance** · Run matching positive and negative manifest fixtures through both entry points. Detect missing independent evidence even where the presented manifest is internally consistent.

**Inherited obligations** · FR-005-09.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-005-01 | Reconcile actual inventory and expected coverage. Refresh feeds and assess on schedule, change and remediation. Expose failed, expired, unprocessed or missing data. | MAINT-01, SEC-03 |
| FR-005-02 | Compute and preserve the earliest applicable deadline per asset from vendor release. Escalate unknown severity, exposure, exploit status, release time, missing fix or infeasible scheduling to the named owner. Re-evaluate severity changes without resetting the clock. | MAINT-01, MAINT-04 |
| FR-005-06 | Check policy availability every 15 minutes. Verify manifest signature, trust, expiry, revocation, platform, compatibility and digests. Validate the complete staged site using 002. Check the expected active revision again under exclusive activation control. | UPD-01, MAINT-02 |
| FR-005-07 | Use the managed Debian window and urgent path for approved packages. Coordinate APT locks and authorised reboots. In the container profile request host action and evidence from the operator. | MAINT-01, MAINT-04, UPD-02 |
| FR-005-08 | Persist activation progress. After restart or failure revalidate eligibility before rollback. Reconcile running images, services, kernel, policy and guides. Retest allowed and denied traffic. Reopen findings if a fix is ineffective. | UPD-01, UPD-02, MAINT-02, MAINT-04 |
| FR-005-09 | Freeze and inventory the complete build, validate source and dependencies and scan the exact packaged and running deployment on each supported platform. | SEC-01, SEC-02, SEC-03 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| MAINT-01 | Advance controlled UTC time across feed expiry, failed refresh, new unprocessed information, month end, urgent patch, an interrupted timer, a changed exploit status and an outage spanning a maintenance window. | Apply the earliest original deadline. Report incomplete coverage immediately when required. A retry never resets the clock. Re-evaluate severity changes without resetting the clock. |
| SEC-03 | Scan release images and rendered deployment. Inspect actual service privileges, origin restrictions and management isolation on a disposable install. | Independent coverage record matches the release and no mandatory check is missing. |
| MAINT-04 | Compare managed and customer-operated hosts after remediation. Supply an installed package with an old running service or kernel. | Reopen the finding and retain its original deadline. Require customer evidence for the external host and never install into that host from an application container. |
| UPD-01 | Replace a policy with a signed candidate that blocks a required harmless workflow. | Functional regression stops promotion or restores an approved combination. Recheck both allow and deny after recovery. |
| MAINT-02 | Try an altered digest, expired or revoked signer, incompatible schema, wrong platform and concurrent administrator change. Then activate a valid release. | Reject each invalid input without losing the operator change. Only the eligible candidate becomes active, with matching running identities. |
| UPD-02 | Interrupt an image or policy update. Exercise an incompatible release and a prohibited rollback candidate. | One coherent approved version survives or protected routes remain isolated. Events show actual active versions. |
| SEC-01 | Compare shipped management NGINX, generated site, proxy, WAF engine, rules, plugins, management app, updater and recovery components to the manifest. | Every shipped variant has a matching digest and inventory. Goat and Trex stay separate unless distributed. |
| SEC-02 | Check application source, configuration generator, update logic, dependencies and packaged browser code. | All required checks completed and findings reconciled. |

## Success criteria

**SC-112-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-112-02** · Hand over the following reproducible output to the next consumer. Compiled checks, deadline calculations, candidate selection and recovery-tested release coordination.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
