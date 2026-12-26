# 117 · Final candidate and promotion

**Release · 25 December 2026 · Planned**

**Requires** · [116 · Independent integration and control evidence](../116-integration/spec.md)

## Problem and scope

A release owner needs one final decision for the exact build, with separate pilot and supported-release gates. One immutable candidate per assessment. A changed digest invalidates related evidence. No implementer approves their own exception.

**Information exchanged** · Per-platform release manifest, test result, SBOM, signature, vulnerability, remediation, exception and promotion receipt.

**Limit** · Approval and distribution are separate authorised actions. No task grants signing authority or permits automatic publication.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Freeze and inspect the candidate · P1

**OW-117-01** · An independent decision can be bound to the published binaries, images, inventory and exact deployed configuration.

**Adverse case** · A changed digest, stale data, missing scanner, source-bearing layer or incomplete platform coverage prevents approval.

**Independent acceptance** · Match the observed candidate to the tested outputs. Verify no shipped OpenWAF Python or shell logic, runtime build tools, mutable code mounts or hidden build stages. Retain declared third-party component identities.

### US2 · Repair and repeat the decision · P1

**OW-117-02** · A release owner can reproduce the correction and determine whether the final candidate is eligible.

**Adverse case** · A fixable finding at any severity, changed artifact, skipped case or self-approved exception blocks the relevant promotion.

**Independent acceptance** · Compare local and CI decisions. Verify all applicable P0 gates for pilot and P0 plus P1 for supported release. Never rebuild or retag after acceptance. Match installed digests and decision evidence exactly.

**Inherited obligations** · FR-005-10, FR-005-11.

### US3 · Close the release record · P1

**OW-117-03** · A successor can identify scope, evidence, deferred changes, rollback and the next review without decoding the original development history.

**Adverse case** · A missing handoff, unresolved mandatory case, obsolete guide or unsigned decision leaves the affected release open.

**Independent acceptance** · Record the scoped decision and remaining site obligations. Exercise rollback instructions against the eligible prior release. Keep the archive immutable.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-005-10 | Assign and repair findings at source. Retain the failing record, add a regression and rebuild, rescan and retest the changed candidate. | SEC-04, SEC-05 |
| FR-005-11 | Require matching local and CI decisions and current complete evidence. Approve immutable identities only. Check actual installation and distinguish product, site and assessment outcomes. | SEC-06, OPS-01 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| SEC-01 | Compare shipped management NGINX, generated site, proxy, WAF engine, rules, plugins, management app, updater and recovery components to the manifest. | Every shipped variant has a matching digest and inventory. Goat and Trex stay separate unless distributed. |
| SEC-02 | Check application source, configuration generator, update logic, dependencies and packaged browser code. | All required checks completed and findings reconciled. |
| SEC-03 | Scan release images and rendered deployment. Inspect actual service privileges, origin restrictions and management isolation on a disposable install. | Independent coverage record matches the release and no mandatory check is missing. |
| SEC-04 | Trace each confirmed finding through its source correction, including base images and third-party components. | Each correction persists through a clean build. Any remaining exposure blocks automatic release. |
| SEC-05 | Rescan and repeat the Goat allow/deny pair, false-positive corpus, origin isolation, startup and recovery tests. | All corrected findings have closure evidence. No mandatory regression or new unresolved issue remains. |
| SEC-06 | Exercise the negative gate fixtures and promote only the verified candidate. Reconcile expected case counts and required IDs independently of runner exit status; an exit code alone never establishes completion. | Every defective fixture stops promotion. The passing deployment matches the approved image, configuration and rules. |
| OPS-01 | Have an independent operator install from the published instructions and restore on a clean instance. | No private build inputs required. Recovered policy, site bindings and access restrictions pass the same checks. |

## Evidence integrity tests

| Case | Mutation | Expected |
| --- | --- | --- |
| GATE-01 | Remove one expected statement and duplicate another. Also test an invented ID and a broken task link. | Reject exact-set and uniqueness failures even when row counts match. |
| GATE-02 | Remove a shared site record while keeping engineering results. | Preserve the product result and block deployment assurance. |
| GATE-03 | Substitute a different build, configuration, rule digest, test version or assessment scope. | Reject stale or mismatched evidence for that obligation. |
| GATE-04 | Expire a review or substitute a skipped, inconclusive or missing result for a mandatory failure. | Reopen the obligation and retain the original result. |
| GATE-05 | Establish Office absence on the gateway, retain a workstation with Office, then add Office to the gateway fixture. | Limit the exclusion to the original asset and invalidate it when installed. |
| GATE-06 | Supply an empty or failed scan, stale feed, omitted platform, unreviewed package, suppressed finding, no-fix finding or changed digest. | Stop automatic promotion in local and CI runs. Require equivalent positive outcomes on the corrected complete build. |

## Success criteria

**SC-117-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-117-02** · Hand over the following reproducible output to the next consumer. Final manifest, signed release decision, reproduction instructions and unresolved obligation register.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
