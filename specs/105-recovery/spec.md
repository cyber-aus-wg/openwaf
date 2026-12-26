# 105 · Backup and restore engine

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

## Problem and scope

A recovery custodian needs a consistent recoverable set before the appliance can automate changes. Backup, prune and restore authority remain separate. Recovery rechecks present eligibility before publishing any state.

**Information exchanged** · Recovery manifest, version, immutable release identity, backup cut, configuration, SQLite snapshot, policy, trust and revocation material.

**Limit** · Exercise a real disposable repository first. Independent site custody and time objectives are assessed at 111.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Capture a consistent state · P1

**OW-105-01** · A custodian can identify the release and all aligned members at one controlled backup cut.

**Adverse case** · A concurrent labelled change, interrupted export or omitted member cannot create a falsely complete set.

**Independent acceptance** · Restore the marked record to the expected side of the cut. Confirm exact members, captured revision and a diagnostic naming any missing member. Keep earlier sets readable.

**Inherited obligations** · FR-005-03, FR-005-04.

### US2 · Recover without granting stale access · P2

**OW-105-02** · A second operator can stage a compatible restore and see what must still be verified before reopening a route.

**Adverse case** · Refuse an incompatible version, damaged set, unavailable trust or older authorisation overriding a live revocation.

**Independent acceptance** · Interrupt each boundary, reopen the same set and verify no partial publication. Capture measured times without asserting a site recovery objective that has not been supplied.

**Inherited obligations** · FR-005-05.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-005-03 | Export aligned configuration, policy, identity file and consistent SQLite state, application state, permissions, release and document references. Recover key material under separate control. Back up on schedule and before migration or major upgrade. | OPS-01, MAINT-03 |
| FR-005-04 | Separate worker, repository, deletion, pruning and recovery authority from production. Check integrity, retention and unauthorised modification. | MAINT-03, OPS-01 |
| FR-005-05 | Prove a clean restore at commissioning, after recovery-format changes and on schedule. Verify revocations, fresh sign-in, isolation, actual versions, portal, logs and both request outcomes. Block unattended mutation until the measured objectives pass. | OPS-01, MAINT-03 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| OPS-01 | Have an independent operator install from the published instructions and restore on a clean instance. | No private build inputs required. Recovered policy, site bindings and access restrictions pass the same checks. |
| MAINT-03 | Restore an aligned backup containing a subsequently revoked grant. Repeat with missing key material, incompatible state and a failed integrity check. | Reapply current revocations and verify service before reopening. Each deficient restore stays isolated. Record actual recovery time and data age. |

## Success criteria

**SC-105-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-105-02** · Hand over the following reproducible output to the next consumer. Compiled export and restore operations, isolated repository receipts and recovery instructions.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
