# 004 · Monitoring and incident response · Specification

OpenWAF · 21 December 2026 · Security operations engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

## Outcome and scope

Let the duty officer establish what happened to a request and what evidence is missing, even during a delivery outage.

Own event contracts, local protection of records, customer delivery, private metrics, dashboards, alerts and the incident timeline. Site staff own the independent collector, retention and real notifications. Community reporting is deferred.

The source is the 21 December 2026 OpenWAF design, sections “Feature Decomposition”, “Functional requirements” (004), “Runtime requirements” and “Test requirements”. [Local principles](constitution-part.md) apply. Story priorities order development within this feature. They do not waive any release gate.

## User stories

### US1 · Explain a request and protect its record · P1

An operator needs to distinguish a deliberate denial from application failure before changing policy.

**Independent test** — Replay a known set of allow, deny, authentication, process, update and origin events with a synthetic secret in each prohibited field.


| Given | When | Then |
| --- | --- | --- |
| A denial and a separate failed upstream call | the operator filters by request ID | the actor or controlled pseudonym, route, policy, outcome and independent observations distinguish the two |
| An event is malformed or the clock drifts outside tolerance | the join runs | the result shows an evidence gap and the invalid input cannot fabricate a successful transaction |


**SC-004-01** — Attribute each fixture event to the correct source and outcome. No synthetic secret may appear in exported fields. The result requires every applicable expected observation for `LOG-01`, `MON-01`, `MON-02`.

### US2 · Keep customer audit delivery accountable · P2

The customer needs a record outside appliance administration and a visible gap when the destination is down.

**Independent test** — Use an isolated TLS collector with its own receipt store and a bounded replica queue. Capture allowed destinations.


| Given | When | Then |
| --- | --- | --- |
| The collector is down | requests continue and the queue fills | enforcement continues, the queue stays within budget and pressure or loss is visible locally |
| The trusted peer returns | delivery resumes | unique receipts reconcile to inputs or each gap is identified |


**SC-004-02** — Remain inside the queue limit, account for all missing and duplicate events, and deliver zero community reports. The result requires every applicable expected observation for `LOG-02`, `MON-02`.

### US3 · Detect failures and rehearse response · P3

The security lead needs an actionable incident with an owner and timeline when observations become stale or suspicious.

**Independent test** — Feed synthetic failures to provisioned dashboards and an isolated notification sink. Use real private authorisation in integration.


| Given | When | Then |
| --- | --- | --- |
| Service health is green but the last enforcement result is stale | the alert evaluator runs | the two observations remain separate and an assigned alert is raised |
| An incident is acknowledged | staff contain, recover and close the exercise | a restricted timeline links the evidence, decisions, communications and recovery checks |


**SC-004-03** — Obtain the correct alert and acknowledgement within each agreed budget and retain the exercise timeline without external notification. The result requires every applicable expected observation for `MON-01`, `MON-03`, `LOG-02`, `LOG-01`.

## Functional requirements

Each row is mandatory in its applicable profile. The work items have independent operator and verification tasks in [the backlog](tasks.md).

| Requirement | Story | Required behaviour | Cases | Control work |
| --- | --- | --- | --- | --- |
| FR-004-01 | US1 | Version the event format. Include unique event ID, correlation and transaction IDs as applicable, UTC time and source, actor or client, target, action, result and active revision. Include site, mode, rule, policy digest and dispatch for decisions. Preserve contradictory records. | LOG-01, MON-01 | LOG-12 |
| FR-004-02 | US1 | Collect allowed and failed authentication, privilege changes, process launches, execution decisions, configuration and release changes. Reconcile expected sources against 001. Restrict raw diagnostics. Exclude credentials, full URLs, cookies, bodies and rule match values from ordinary records and reports. | LOG-01, MON-02 | LOG-10, LOG-11 |
| FR-004-03 | US2 | Use authenticated TCP with TLS and trusted peer name validation. Keep community output disabled. Reject untrusted destinations. Isolate retention and deletion rights from appliance administrators. | LOG-02, MON-02 | — |
| FR-004-04 | US2 | Persist the bounded queue and report pressure, loss, absent sources and last successful delivery. Reconcile after restart and outage by event ID, including duplicate and out-of-order delivery. | LOG-02, MON-02 | — |
| FR-004-05 | US3 | Keep metrics and dashboards private. Provision Grafana roles, data source and alerts. Hide secrets and customer identifiers in labels. Test independent monitoring and notification loss. | MON-01, MON-03, LOG-02 | — |
| FR-004-06 | US3 | Detect repeated failed authentication, unexpected privilege and execution, stale policy or advisory coverage, missing records and delivery failure. Record severity, owner, escalation and acknowledgement. | MON-01, LOG-01 | IR-10 |
| FR-004-07 | US3 | Exercise triage, containment, evidence preservation, recovery, escalation and closure. Direct simulated communications to the test sink only. | MON-01, LOG-02 | IR-11 |


## Information exchanged

| Concept | Required fields | Responsibility |
| --- | --- | --- |
| Decision and audit event | Event and correlation identifiers, time, client or actor, site or target, active revision, action and outcome. Include rule, mode, policy digest and dispatch result for inspection decisions. | 004 correlates events from the gateway, administrator and updater with customer collector receipts. |
| Verification result | Run, case and request IDs, observer, expected and actual decisions, receipts, state revisions, completeness, verdict and evidence references | The independent verifier joins observations for the same request and preserves contradictory or missing evidence. |


## Edge cases and acceptance

Include a secret canary, clock skew, collector loss, an invalid peer and a missing source. Verify a positive control before interpreting a negative response. Observe producer, independently administered collector, monitoring status and the separate test recipient. Check recovery and reconcile unique event IDs. Follow the [test contract](../acceptance.md) for timing, evidence, cleanup and failure classification. Feature checks supplement the original P0 and P1 families. Record them against the associated requirement.

| Case | Gate | Exercise | Required result | Requirements |
| --- | --- | --- | --- | --- |
| LOG-01 | P0 | Correlate an allow, denial, authentication failure, backend failure and configuration change across local and customer records. | Source, decision, actor, policy, time, target and outcome agree. Synthetic secrets stay out of ordinary logs and exported reports. | FR-004-01, FR-004-02, FR-004-06 |
| LOG-02 | P1 | Interrupt the customer collector with community sharing off. Exercise a bounded queue on a replica. | Enforcement continues, delivery failure is visible, recovered records reconcile, and no community events leave the system. | FR-004-03, FR-004-04, FR-004-05, FR-004-07 |
| MON-01 | Feature check | Stop metrics collection and then the notification channel independently. Keep a healthy service response while withholding the enforcement observation. | Show three distinct failures. Never report a fresh enforcement test or acknowledged incident based on service health. | FR-004-01, FR-004-05, FR-004-06, FR-004-07 |
| MON-02 | Feature check | Try a wrong collector identity and a synthetic duplicate, missing, late and out-of-order receipt. Exceed the agreed queue budget on the replica. | Reject the peer, preserve bounded storage, count unique receipts once, expose loss and reconcile recoverable records. No plaintext fallback. | FR-004-02, FR-004-03, FR-004-04 |
| MON-03 | Feature check | Use an approved analyst, an unmapped user, a revoked account and an anonymous session. Observe egress during dashboard startup and refresh. | Only approved roles see permitted data. No direct public access, unsolicited reporting, external plugin fetches or privileged metrics operations. | FR-004-05 |


## Control acceptance links

Use the work-order test as well as each functional case. For external obligations, the product contribution is the site evidence check. The assessor verifies the actual site result.

| Requirement | Work order | Acceptance case | Evidence |
| --- | --- | --- | --- |
| FR-004-01 | LOG-12 | TEST-LOG-12 | collector-reconciliation.json |
| FR-004-02 | LOG-10 | TEST-LOG-10 | identity-event-receipts.json |
| FR-004-02 | LOG-11 | TEST-LOG-11 | process-event-receipts.json |
| FR-004-06 | IR-10 | TEST-IR-10 | triage-timeline.json |
| FR-004-07 | IR-11 | TEST-IR-11 | incident-exercise.json |


## Assumptions and dependencies

001 supplies inventory, execution and clock state. 002 supplies decisions. 003 supplies sign-in and privilege events and Grafana access policy. 005 supplies update, recovery and scan status. Import independent observer results read-only.

The site security lead must supply collector identity, trust, destination, queue and retention limits, clock tolerance, permitted fields, expected source cadence, severity thresholds, severity owners and notification targets before acceptance. Missing parameters leave delivery and response unverified.

The first independent result is a controlled development milestone. Product and site acceptance require the integrated observations in the [plan](plan.md), [backlog](tasks.md) and [review checklist](checklist.md).

**Registered features** — 006 is a new audit producer (FR-006-10, FR-006-11; WIZ-10, WIZ-11). 007 variants include or require delivery and observation (FR-007-06, DCK-06). These [006](../006-wizard/spec.md) and [007](../007-docker/spec.md) features are governed by the [006/007 amendment](../../design/constitution-amendment-006-007.md).
