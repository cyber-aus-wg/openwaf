# Monitoring

004 provides four services (`deploy/monitoring/compose.yaml`): `logging` (rsyslog),
`exporter`, `prometheus` and `grafana`. None publishes a port; Grafana is reached
only through the management service. Upstream documentation:
<https://www.rsyslog.com/doc/>, <https://prometheus.io/docs/>,
<https://grafana.com/docs/grafana/latest/>.

- [Operations](https://cyber-aus-wg.github.io/openwaf/monitoring/operations.html) · [How to](https://cyber-aus-wg.github.io/openwaf/monitoring/how-to.html) · [Developer](https://cyber-aus-wg.github.io/openwaf/monitoring/developer.html)
- [Triage and escalation](https://cyber-aus-wg.github.io/openwaf/monitoring/triage.html) · [Incident runbook](https://github.com/cyber-aus-wg/openwaf/blob/main/runbooks/incident-response.md)

## Licence note

Grafana OSS is AGPLv3. Include its source offer and notices in the release licence review (005).
