# 109 · Installed appliance proof

**MVP · 25 December 2026 · Planned**

**Requires** · [108 · Compiled installer and appliance assembly](../108-installer/spec.md)

## Problem and scope

The operator needs one repeatable fresh-install demonstration of protection, management, local logging and recovery. A fixture-only pass cannot certify an installed appliance. An unobserved denial stays inconclusive. A forbidden origin receipt is a failure even with missing evidence.

**Information exchanged** · Candidate digest, operation ID, transaction ID, dispatch record, origin receipt, audit event and restored revision.

**Limit** · The disposable demonstration exercises the private management slice. It does not require a full commissioning or production-site decision.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Prove the installed transaction path · P1

**OW-109-01** · An independent observer reconciles an ordinary authorised write, a designated denied write and a successful control on the same healthy synthetic origin.

**Adverse case** · The adjudicator rejects a missing observer, duplicate receipt, wrong revision, 200/200/200 false positive or a dead positive control.

**Independent acceptance** · Require independent receipt deltas 1, 0, 1 with the intended state changes, a named enforcing rule and zero middle dispatch. Repeat after restart and verify local access revocation. Record the actual installed identities and command transcript.

**Inherited obligations** · FR-002-10.

### US2 · Recover on a second host · P1

**OW-109-02** · A different operator restores the same protected service on a clean disposable host from its documented backup.

**Adverse case** · Reject damaged members, a revoked grant and a release that no longer meets eligibility. Do not use a manual repair to claim installer success.

**Independent acceptance** · Repeat the full three-transaction proof after restoration and reconnect the private sign-in. Record recovery duration, age of restored state, remaining gaps and exact evidence references. No pilot, platform-wide or maturity verdict follows from this result.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-002-10 | Distinguish actual denial, backend error, incomplete evidence and fixture error. Preserve original decisions, deadlines and late corrections. | RIG-03, RIG-04 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| RIG-03 | Withhold an origin record, delay a receipt and introduce a collection gap. | No false pass. Late affirmative evidence reopens the run and preserves the original decision. |
| RIG-04 | Supply a synthetic backend denial with the expected HTTP status and a separate case with an unavailable backend. | The verifier attributes the response to the correct component or declares the evidence incomplete. Neither counts as a WAF block. |

## Success criteria

**SC-109-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-109-02** · Hand over the following reproducible output to the next consumer. Reproducible MVP evidence tied to one installed candidate and a second clean host.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
