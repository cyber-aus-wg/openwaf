# 101 · Shared operations and durable drafts

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

## Problem and scope

Administrators need one consistent outcome when a draft is saved, resumed, rebased or submitted from different clients. Persist intent before an irreversible effect. Validate caller scope at the destination. A timeout or an old status snapshot cannot prove a failed switch.

**Information exchanged** · SetupDraft, SetupInputs, SetupSummary, validation reference, operation identity, phase, expected revision, observed revision, scoped grant.

**Limit** · Do not require a completed gateway, identity or API. A recording host cannot certify deployment.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Save and resume a scoped draft · P1

**OW-101-01** · An authorised operator resumes the last eligible step, sees the current draft version and can explicitly rebase a stale edit.

**Adverse case** · A different owner, stale version, unsupported setting or interrupted replace leaves the active site and previous draft intact.

**Independent acceptance** · Start a new process after each write and check owner, revision, saved fields and file permissions. Competing writes have one winner. Save alone never rebases.

**Inherited obligations** · FR-006-02.

### US2 · Dispatch exactly once · P2

**OW-101-02** · A caller can retrieve an operation after an interrupted response without issuing the same change twice.

**Adverse case** · Reject expired authority, mismatched revision or digest, absent recovery or unavailable audit before publication. A repeated key with changed content conflicts.

**Independent acceptance** · Reopen the journal, replay identical and conflicting requests and verify exactly one submission, no protected calls on refusal, terminal-state stability and a correlated redacted audit record. Use contract doubles here and the real channel at 106–109.

**Inherited obligations** · FR-006-10, FR-009-09.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-006-02 | Separate saved drafts from active state. Record safe fields, owner, site, version, expected revision, content identity and last valid step. Authorise every read or write. | WIZ-02 |
| FR-006-10 | Use a server-side orchestration service to authorise, validate the full candidate through 002, preserve recovery state and request controlled activation through 001. | WIZ-10 |
| FR-009-09 | Implement configuration, validation, rule operations, certificate renewal, backup, restore, diagnostics and status through shared service methods. Delegate to existing authorities. | CON-09 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| WIZ-02 | Simulate two editors, stale writes, a late save response, wrong owner and a restart during save. | Preserve the newest authorised draft. Report conflicts, deny another owner and never mutate active settings through autosave. |
| WIZ-10 | Record invocations for a valid change, validation failure, revision conflict under lock, interruption and post-switch failure. | No state mutation on refusal. Valid activation occurs once. Recover to an eligible version or isolate and audit the outcome. |
| CON-09 | Record calls on success, stale revision, expired grant, missing recovery evidence, cancellation and repeated operation. | Validate scope before privileged action, preserve exact call order and return safe correlated outcomes. No duplicate activation or direct bypass of 005. |

## Success criteria

**SC-101-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-101-02** · Hand over the following reproducible output to the next consumer. Draft provider contract, operation call traces and restart evidence.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
