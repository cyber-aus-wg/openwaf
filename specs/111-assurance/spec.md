# 111 · Access, audit and recovery assurance

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [110 · Inventory and execution trust](../110-inventory/spec.md)

## Problem and scope

A site custodian needs evidence of the controls shared between appliance, identity, endpoints and recovery operators. Site decisions remain with named custodians. No test-run identity, fixture or application result can establish estate-wide compliance.

**Information exchanged** · Work order, resource, principal, custodian, review time, control evidence, collection scope and recheck trigger.

**Limit** · Only use 110 evidence and local procedures here. Later visualisation and automated updates consume the evidence.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Reconcile identities and endpoints · P1

**OW-111-01** · The site owner can see which accounts, workstation classes and privileged destinations have current evidence.

**Adverse case** · A missing device class, revoked operator or privilege without timely reassessment cannot inherit compliance.

**Independent acceptance** · Mutate one account, grant and endpoint record at a time. Check the affected work order, timestamp and remediation owner. Report real site inputs separately from fixture results.

**Inherited obligations** · FR-003-09.

**Work orders** · IAM-10, END-10, IAM-11, IAM-12, ADM-10, ADM-11, ADM-12, MAC-10, USR-10, USR-11.

### US2 · Exercise audit and response ownership · P2

**OW-111-02** · An incident responder can trace a synthetic event through delivery, triage and documented closure.

**Adverse case** · Collector absence, missing process evidence or a stale signal remains visible during an incident.

**Independent acceptance** · Compare independently observed receipt and loss counts. Record response roles, incident timeline, preservation, recovery and recheck evidence. Defer dashboard presentation to 114.

**Governance obligation** · Record operator training and supplier-review cadence with owner, evidence request and review date. Reopen the obligation when training lapses or a supplier review is overdue. Carried as prose until a case ID is assigned; no new FR identifier is introduced.

**Inherited obligations** · FR-004-06, FR-004-07.

**Work orders** · LOG-12, LOG-10, LOG-11, IR-10, IR-11.

### US3 · Prove independent custody · P2

**OW-111-03** · A recovery custodian can verify consistent backups and clean-host restoration against supplied objectives.

**Adverse case** · A production identity with deletion authority or an absent member must prevent acceptance.

**Independent acceptance** · Compare measured data age and restore interval against approved values for each applicable site. Demonstrate that absent values prevent a site verdict without invalidating a genuine engineering observation.

**Work orders** · BAK-10, BAK-11, BAK-12.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-003-09 | Request per-asset application hardening evidence. Keep Office, PDF and browser policies separate from Chromium workflow tests. | ENDPOINT-01 |
| FR-004-06 | Detect repeated failed authentication, unexpected privilege and execution, stale policy or advisory coverage, missing records, delivery failure and use of an emergency access path. Record severity, owner, escalation and acknowledgement. | MON-01, LOG-01 |
| FR-004-07 | Exercise triage, containment, evidence preservation, recovery, escalation and closure. Direct simulated communications to the test sink only. | MON-01, LOG-02 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| ENDPOINT-01 | Import a managed workstation, an Office-free appliance and a workstation with missing browser policy. Repeat after adding an application to the appliance fixture. | Require current endpoint evidence for each applicable capability. Record the missing browser policy as a gap and invalidate the affected absence claim after installation. |
| MON-01 | Stop metrics collection and then the notification channel independently. Keep a healthy service response while withholding the enforcement observation. | Show three distinct failures. Never report a fresh enforcement test or acknowledged incident based on service health. |
| LOG-01 | Correlate an allow, denial, authentication failure, backend failure and configuration change across local and customer records. | Source, decision, actor, policy, time, target and outcome agree. Synthetic secrets stay out of ordinary logs and exported reports. |
| LOG-02 | Interrupt the customer collector with community sharing off. Exercise a bounded queue on a replica. | Enforcement continues, delivery failure is visible, recovered records reconcile, and no community events leave the system. |

## Success criteria

**SC-111-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-111-02** · Hand over the following reproducible output to the next consumer. Evidence collection contracts, operating procedures, recovery exercise and per-site gap list.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
