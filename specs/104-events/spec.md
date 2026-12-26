# 104 · Local evidence and protected delivery

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

## Problem and scope

An operator must distinguish an actual denial from an origin failure or a missing observer while retaining local evidence through collector outages. Raw access is confined to the offline adapter. A networked exporter has no raw log access. Never infer an origin receipt from a gateway log.

**Information exchanged** · Security event, actor, decision, dispatch, event ID, receipt, source freshness, queue pressure, loss counter.

**Limit** · Consume versioned producer examples until the installed test. Do not require portal availability or introduce a new collector port.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Normalise and correlate events · P1

**OW-104-01** · Operators can join the intended decision, dispatch and outcome with a stable correlation identifier.

**Adverse case** · Malformed, missing, duplicate or late source records remain distinguishable. Raw payloads, secrets and sensitive parameters cannot appear in exports.

**Independent acceptance** · Start each role in its actual confinement. Demonstrate adapter network absence, exporter raw-volume absence and matching allow-listed records. Missing or conflicting role selection fails startup.

**Inherited obligations** · FR-004-01, FR-004-02, FR-009-13.

### US2 · Keep delivery truthful during outages · P2

**OW-104-02** · A custodian observes protected local delivery, pressure and recovery after the receiving collector returns.

**Adverse case** · A wrong peer identity, full queue or missing receipt must never be reported as successful delivery.

**Independent acceptance** · Reconcile sender and receiver identities, counts, lost events, freshness and queue state on a disposable receiver. Customer endpoint evidence belongs to the later control exercise.

**Inherited obligations** · FR-004-03, FR-004-04.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-004-01 | Version the event format. Include unique event ID, correlation and transaction IDs as applicable, UTC time and source, actor or client, target, action, result and active revision. Include site, mode, rule, policy digest and dispatch for decisions. Preserve contradictory records. | LOG-01, MON-01 |
| FR-004-02 | Collect allowed and failed authentication, privilege changes, process launches, execution decisions, configuration and release changes. Reconcile expected sources against 001. Restrict raw diagnostics. Exclude credentials, full URLs, cookies, bodies and rule match values from ordinary records and reports. | LOG-01, MON-02 |
| FR-009-13 | Deliver one compiled telemetry executable and one approved image with separate adapter and exporter invocations. Preserve independent service identities, mounts and network access. | CON-13 |
| FR-004-03 | Use authenticated TCP with TLS and trusted peer name validation. Keep community output disabled. Reject untrusted destinations. Isolate retention and deletion rights from appliance administrators. Encrypt local audit storage at rest with keys held under separate custody from appliance administrators; decryption requires the audit role. | LOG-02, MON-02 |
| FR-004-04 | Persist the bounded queue and report pressure, loss, absent sources and last successful delivery. Reconcile after restart and outage by event ID, including duplicate and out-of-order delivery. | LOG-02, MON-02 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| LOG-01 | Correlate an allow, denial, authentication failure, backend failure and configuration change across local and customer records. | Source, decision, actor, policy, time, target and outcome agree. Synthetic secrets stay out of ordinary logs and exported reports. |
| MON-01 | Stop metrics collection and then the notification channel independently. Keep a healthy service response while withholding the enforcement observation. | Show three distinct failures. Never report a fresh enforcement test or acknowledged incident based on service health. |
| MON-02 | Try a wrong collector identity and a synthetic duplicate, missing, late and out-of-order receipt. Exceed the agreed queue budget on the replica. | Reject the peer, preserve bounded storage, count unique receipts once, expose loss and reconcile recoverable records. No plaintext fallback. |
| CON-13 | Replay identical fixtures with missing records, collector outage, role mismatch and forbidden mount or network access. | The adapter cannot use a network. The exporter cannot read raw gateway logs. Required sanitised events and metrics match their independent expectations. |
| LOG-02 | Interrupt the customer collector with community sharing off. Exercise a bounded queue on a replica. | Enforcement continues, delivery failure is visible, recovered records reconcile, and no community events leave the system. |

## Success criteria

**SC-104-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-104-02** · Hand over the following reproducible output to the next consumer. Compiled telemetry roles, service fragment, sanitised event examples and independent delivery receipts.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
