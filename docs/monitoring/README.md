# Monitoring

004 provides four services (`deploy/monitoring/compose.yaml`): `logging` (rsyslog),
`exporter`, `prometheus` and `grafana`. None publishes a port; Grafana is reached
only through the management service. Upstream documentation:
<https://www.rsyslog.com/doc/>, <https://prometheus.io/docs/>,
<https://grafana.com/docs/grafana/latest/>.

- [Operations](operations.md) · [How to](how-to.md) · [Developer](developer.md)
- [Triage and escalation](triage.md) · [Incident runbook](../../runbooks/incident-response.md)

## Licence note

Grafana OSS is AGPLv3. Include its source offer and notices in the release licence review (005).
