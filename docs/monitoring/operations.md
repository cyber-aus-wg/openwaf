# Monitoring operations

## Site values

There are no defaults. A missing value stops the service.

| Value | Meaning |
| --- | --- |
| `COLLECTOR_HOST`, `COLLECTOR_PORT` | Customer collector. It must accept **RELP over TLS** (rsyslog `imrelp`) |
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
after every outage and replay the gap. Delivery is not proven by the appliance:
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

## Not yet provided

- Rotation of `accepted.jsonl`, `rejected.log` and `stats.json`. They grow without
  bound; watch the volume.
- Adapters for producers other than the gateway. `logging` reads records already
  in the event format from `*.log` files in the `producer-logs` volume.
- Host process auditing (LOG-11).
