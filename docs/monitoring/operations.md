# Monitoring operations

## Site values

There are no defaults. A missing value stops the service.

| Value | Meaning |
| --- | --- |
| `COLLECTOR_HOST`, `COLLECTOR_PORT` | Customer collector, named in full: the host's DNS search domain is not applied. It must accept **RELP over TLS** (rsyslog `imrelp`) |
| `COLLECTOR_NAME` | Name the collector certificate must carry |
| `QUEUE_MESSAGES`, `QUEUE_BYTES` | Memory queue length and disk budget. Size the disk from peak bytes per second × outage to survive |
| `EXPECTED_SOURCES` | Comma-separated producer names from the inventory |
| `SOURCE_STALE_SECONDS` | Silence after which a source is missing |
| `VERIFICATION_STALE_SECONDS` | Age after which enforcement counts as unverified |
| `AUTH_FAILURE_THRESHOLD` | Failed sign-ins in five minutes that raise an alert |
| `ALERT_WEBHOOK_URL`, `ALERT_OWNER` | Recipient and named owner |
| `GRAFANA_OIDC_ENABLED`, `OIDC_ISSUER` | Identity service. With it disabled nobody can sign in |

Files under `/srv/openwaf/monitoring/`: `tls/{ca.crt,client.crt,client.key}`
(readable by UID 10514), `exporter/`, `prometheus/`, `grafana/` (copies of
`deploy/monitoring/`, plus `grafana/oidc-client-secret`) and `verification/`
(observer results; a JSON file with `"verdict": "Passed"` counts from its
modification time).

## What leaves the appliance

Only the fields of `schemas/event.schema.json`. A record that fails the checks is
kept in `rejected.log` in the `logging-records` volume and is not forwarded.
That file and `accepted.jsonl` are restricted evidence.

## Delivery and its limits

A record leaves the queue when the collector acknowledges it. During an outage
records queue in memory, then on disk, and protection is unaffected. When the
disk budget is full further records are discarded and counted
(`openwaf_queue_discarded_total`); they remain in the local ledger.

A handful of records can sit unacknowledged in the connection before the queue
shows any backlog, so the exporter separately checks that the collector answers
with a verifiable certificate. If the `logging` service stops while the collector is unreachable, a few records
already handed to the connection can be lost (6 observed in testing). Reconcile
after every outage and replay the gap.

If `logging` is restarted while the disk queue is full, the records held in
memory cannot be saved either. Up to `QUEUE_MESSAGES` records are then lost
**without appearing in the discard counter** (80 in one test with a limit of
100). Only reconciliation shows them. They remain in the local ledger.

Replay a large gap in batches smaller than `QUEUE_MESSAGES`, waiting for the
collector to receive each batch; a single large replay overflows the queue again.
Delivery is not proven by the appliance:
only the collector's receipts are.

## Gateway events

The gateway writes dispatch and audit files to the `gateway-logs` volume. The
`adapter` service, which has no network, reduces them to events holding request
ID, time, site, client address, method, result, rule ID or reason, revision and
policy digest. Both volumes are held in memory and bounded. Records not yet
converted or forwarded are lost when the services stop together, when a volume
fills, or if a line is written while a consumed file is being emptied. Protection
does not depend on either. Copy `deploy/monitoring/adapter/` to
`$OPENWAF_SITE/monitoring/adapter/`.

## Identity sign-ins

The `adapter-identity` service, which has no network, reads the identity
service's `authentication_logs` table read-only from the `identity-state` volume.
Each attempt becomes an event: user or client address, factor, outcome
(`accepted`, `refused` or `banned`) and time. A username that is not a plain
lower-case name is replaced by a digest, because people type passwords into that
field. `activeRevision` is a digest of `identity/configuration.yml` on disk; it
does not show that the service has loaded that file. Both the database and the
configuration must be readable by UID 8000. Add `identity` to
`EXPECTED_SOURCES`.

Changes to accounts and group membership are **not** recorded.

## Setup activations

`adapter/activation.py RESULTS_DIR OUTPUT_DIR` turns the activation service's
results into `configuration` events from source `management`. It runs on the
host, because no container other than the setup API may mount the activation
volume. **The installer does not run it yet.** A result does not name the
operator, so the actor is `setup-api`.

## Outbound connections

`logging` and the exporter's check connect only to the collector, Prometheus only
to the exporter, and Grafana only to Prometheus and the alert recipient (and the
identity service once sign-in is enabled). Grafana's retrieval of plugin signing
keys from grafana.com is switched off.

## Not yet provided

- Rotation of `accepted.jsonl`, `rejected.log` and `stats.json`. They grow without
  bound; watch the volume.
- Adapters for maintenance and host records. `logging` reads records already
  in the event format from `*.log` files in the `producer-logs` volume.
- Host process auditing (LOG-11).
