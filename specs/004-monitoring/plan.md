# 004 · Monitoring and incident response · Implementation plan

OpenWAF · 21 December 2026 · Security operations engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

## First result

Reconcile a permitted request, a denial and an origin error from fixtures. Disconnect and recover a test collector without enabling community sharing.

## Design and interfaces

Join immutable event IDs and request identifiers in UTC. Deliver the allowed projection via rsyslog to independent custody. Use private Prometheus metrics and Grafana OSS for visibility and notification. Test failures in collection and notification separately.

**Proposed repository targets** — `schemas/event.schema.json`, `deploy/monitoring/rsyslog/`, `deploy/monitoring/prometheus/`, `deploy/monitoring/grafana/`, `tests/monitoring/` and `docs/monitoring/`.

**Inputs** — 001 supplies inventory, execution and clock state. 002 supplies decisions. 003 supplies sign-in and privilege events and Grafana access policy. 005 supplies update, recovery and scan status. Import independent observer results read-only.

**Outputs** — Publish the event schema, source health and delivery records, alert tests, customer reconciliation, response timeline and protected diagnostics. Give 003 private navigation metadata and 005 recovery and licence inputs.

**State and migration** — Protect local logs and disk queues from application identities. Store receipts, retention records and restricted incident evidence under separate customer control. Keep dashboards and rules in version control. Reload validated rules as a set, preserve delivery offsets and roll back configuration without replaying alerts as new incidents.

## Selected components

| Component | Settings and responsibility |
| --- | --- |
| rsyslog | Forward approved security events over TCP with TLS, peer name validation and a bounded disk-assisted queue. Protect local records, alarm on delivery loss and reconcile at the independently administered customer collector. |
| Prometheus and Grafana OSS | Collect metrics privately with Prometheus. Use Grafana OSS for dashboards and Grafana-managed alert rules and notifications. Keep both outside the application request path. Restrict direct Prometheus access and expose Grafana only through approved management access. |


## Configuration lifecycle

Use the versioned declaration and approved manifest as inputs. Keep site secrets behind protected references. Validate types, ranges, relationships and schema versions before staging. Reject conflicting or unsupported settings. Store observed state separately. A site change must preserve mandatory controls and pass the same validation as installation.

| Group | Input, default and restriction | Activation, migration and recovery |
| --- | --- | --- |
| Delivery | Approved peer, authenticated TLS, agreed rate, protected disk budget, outage allowance and retention. No community output. | Check trust before reload, retain queued IDs during rotation and reconcile with customer receipts. |
| Metrics and alerts | Explicit scrape permissions, bounded labels, missing-source intervals, severity, owner and destination. | Validate provisioned configuration, verify sample and notification receipt after reload and restore the last working set on failure. |
| Audit schema | Only approved fields leave restricted storage. Reject unsupported versions or flag incomplete projections. | Upgrade readers before producers. Preserve previous event identity and reconcile duplicates after migration. |


## Implementation sequence

| Story | Requirement range | Build in this order | Verification |
| --- | --- | --- | --- |
| US1 | FR-004-01 to FR-004-02 | Define source-specific required fields and allow-listed projections. Validate one current and one incompatible fixture per producer. Collect protected records. Test rejection, redaction and log rotation with synthetic canaries and independently recorded counts. | SC-004-01 |
| US2 | FR-004-03 to FR-004-04 | Pin peer trust and queue bounds. Record delivery progress independently of the dashboard and reject insecure fallback. Compare emitter and customer ledgers across restart and saturation. Record queue depth, discarded IDs where known and outbound destinations. | SC-004-02 |
| US3 | FR-004-05 to FR-004-07 | Restrict scraping and queries. Export distinct service, last independent verification, source freshness and queue observations. Provision the approved data source, private role mapping, dashboard, alert routing and loss-of-signal rules. Confirm actual recipient receipt. Write an operator incident exercise and redacted diagnostic export procedure. Document the escalation owner and alternate observation path. | SC-004-03 |


## Management integration

- Scope the identity session to the dedicated private sign-in and portal hostname. Use separate application sessions for native consoles. Use Authelia's OIDC integration with the authorisation code flow, PKCE, exact redirects, required MFA and explicit role mapping for Grafana. Deny anonymous access, unapproved role mappings and alternate password sign-in. Check the current grant at each privileged enforcement point. A login session alone cannot enforce a lease or terminate an active connection.
- Keep Prometheus private, disable its administrative and lifecycle HTTP operations and exclude secrets and customer identifiers from labels. In Grafana disable usage reporting, product and plugin update checks and automatic third-party plugin installation. Use the packaged Prometheus data source, provision approved alerts and test the customer's notification route. Feature 005 owns security update checks. Verify no unsolicited outbound traffic.
- Keep rsyslog and the customer collector independent of dashboards. Dashboard or identity outages must leave protection and local audit collection working. Test loss of metrics and alert delivery independently.

## Reconciliation and loss

Start with one synthetic event. Verify the collector actually received and retained it under separate custody. Size the queue from measured peak bytes per second, expected outage duration and approved disk headroom. Confirm protected storage, restricted readers and independent deletion rights. Track an input total and the distinct sets received, pending, lost and unexplained. Keep duplicates separate. A write to a transport socket cannot establish collector storage.

Exercise one outage at a time, including stopped dashboards, expired peer trust, missing scrape, message loss and notification failure. Use the independent observer to report stale monitoring even when the dashboard is down. Reconcile after restart and restoration. Retain redacted records of permitted and attempted flows, intrusion alerts and actions. Include the Grafana OSS AGPLv3 distribution obligations in the licence review.

## Integration and verification

Use pytest, rsyslog, OpenSSL, curl, Prometheus, Grafana OSS, Playwright Chromium and a controlled notification sink. Exercise both installation profiles with correlated producer records, timestamps, collector receipts and a notification sink. Include a secret canary, clock skew, collector loss, an invalid peer and a missing source. Observe producer, independently administered collector, monitoring status and the separate test recipient. Check recovery and reconcile unique event IDs.

Obtain protected collector receipts, check retention and separation, and verify that the nominated response owner receives a test alert.

Record time, platform, actual revisions and result references against [each case](spec.md). Re-run affected checks after every correction. Apply the [shared evidence rules](../acceptance.md) and the [control assignments](../control-matrix.json).

## Constitution review

Keep the customer collector separate from the dashboard and the public request path. Publish a projection for other features without giving those features write access to the evidence. The design is consistent with the supplied project conventions and [feature principles](constitution-part.md). Recheck against the checkout before implementation and after integration. A planned test provides no evidence of execution.

## Commissioning inputs

**NEEDS CLARIFICATION** — The site security lead must supply collector identity, trust, destination, queue and retention limits, clock tolerance, permitted fields, expected source cadence, severity thresholds, severity owners and notification targets before acceptance. Missing parameters leave delivery and response unverified.

Use synthetic values in isolated fixtures. Record actual decisions under site custody. Never copy a fixture address or trust relationship into an installation.
