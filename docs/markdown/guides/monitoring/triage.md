# Triage and escalation

The alert names the severity and owner. Times are agreed with each site before
commissioning; none is assumed here.

| Alert | Severity | First check |
| --- | --- | --- |
| Monitoring source is not being scraped | high | Is `exporter` running? Use the independent observer meanwhile |
| Audit records were discarded | high | Collector reachability and disk budget; reconcile and replay |
| Collector cannot be reached or verified | high | Network, collector certificate and name |
| Delivery to the collector has stalled | high | Collector, certificate and name |
| Enforcement has not been independently verified | high | Run the observer. A healthy service is not evidence |
| Execution was refused | high | Which program, which actor, was it expected |
| Expected log source is silent | medium | Source service and its log path |
| Repeated failed authentication | medium | Account, source, lockout |
| Privilege change recorded | medium | Match it to an approval |
| Producer records were rejected | low | `rejected.log` (restricted); fix the producer |

| Role | Site value |
| --- | --- |
| Primary duty person | _to be named_ |
| Alternate | _to be named_ |
| Review time per severity | _to be agreed_ |
| Escalate after | _to be agreed_ |
| Alternate observation path if Grafana is down | independent observer, `openwaf_*` metrics, collector custodian |

Automatic escalation to the alternate on missing acknowledgement is not provisioned.

## Redacted diagnostic export

Share the alert name, times, event IDs, the projected records from
`accepted.jsonl` and the reconciliation result. Never share `rejected.log`, raw
gateway audit logs, certificates or keys.
