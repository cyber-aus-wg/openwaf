# 004 · Monitoring and incident response · Handoff

**Last updated**: 2026-12-22 · **Branch**: experimental · **Revision**: uncommitted

## Stopping point

The component slice works against a synthetic collector and notification sink.
The gateway now feeds it through `deploy/monitoring/adapter/` (checked against
the real gateway image on Docker). Other producers are stand-ins, and it has not
run on the appliance.

## Next action

Adapters for identity, maintenance, management and host records; then the case
observations (T008, T012) on an appliance.

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| T002, T003 | `tests/monitoring/fixtures/`. Invalid peer and missing source are rig parameters, not files | us1, us2, us3 |
| T007 | Allow-list projection, restricted reject log | us1: 9 delivered, 6 rejected, canaries absent from exports, input rotation |
| T010, T018 | RELP over TLS, client certificate, peer name check, bounded disk-assisted queue | us2 |
| T014 | Exporter and private Prometheus | us3 |
| T016 | `docs/monitoring/` | Review; contacts and times are site values |
| T030 | `runbooks/incident-response.md`, `tests/incident-tabletop/template.md` | Not exercised |

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T001 | open | Independent review of the contract |
| T004 | open | Suites to be added to `tools/test.sh` |
| T005, T009, T013 | assertions exist, not ticked | They were written after the implementation, so no expected-failure-first record exists |
| T006 | partial | Current and incompatible fixture per real producer; adapters other than the gateway |
| T008, T012, T017 | open | All case observations, real gateway traffic, site targets |
| T011 | partial | Outbound destination capture |
| T015 | partial | Role mapping against Authelia (003); Grafana sign-in untested |
| T019, T022, T025, T028, T031 | site duties | Customer custodian and coordinator |
| T020 | open | Collector-side tamper protection; `collector-reconciliation.json` |
| T021, T023 | open | Identity events from 003, including failures at the provider |
| T024, T026 | not started | Host audit mechanism and a test machine |
| T027, T029, T032 | partial or open | Automatic escalation, case routing, an exercise |
| T033 to T042 | open | 003, 005 and the final candidate |

## Interfaces and dependencies

| Interface | Direction | Contract version | Real or stand-in |
| --- | --- | --- | --- |
| Gateway dispatch and audit files, `gateway-logs` volume | consumes 002 | 1.0.0 draft events | real producer, component test |
| Event records in `producer-logs` volume | consumes 003, 005, host | 1.0.0 draft | stand-in fixtures |
| Observer results in `monitoring/verification/` | consumes | `verdict` field only | stand-in |
| Customer collector | provides | RELP over TLS | synthetic rsyslog peer |
| Grafana OIDC | consumes 003 | Authelia endpoints | not connected |
| Compose fragment | provides 001 | `deploy/monitoring/compose.yaml` | not yet assembled |

001 must supply `OPENWAF_RSYSLOG_IMAGE` (built from `deploy/monitoring/rsyslog/`),
the site files and values in [operations](../../docs/monitoring/operations.md),
and a route from Grafana to the management service and to the identity service.

## Decisions

| Date | Decision | Reason | Affected requirement |
| --- | --- | --- | --- |
| 2026-12-22 | RELP over TLS instead of plain syslog over TLS. **The customer collector must accept RELP** | With syslog over TCP, 50 records sent during a collector outage were counted as sent and lost | FR-004-03, FR-004-04 |
| 2026-12-22 | Exporter verifies the collector handshake itself | 9 records during an outage sat unacknowledged with a queue of 0 | FR-004-04, FR-004-05 |
| 2026-12-22 | Event schema 1.0.0 draft gains `asset` and `reason`, required for authentication and privilege | LOG-10 names them | FR-004-01 |
| 2026-12-22 | `ruleId` is no longer required on every decision; a denial needs `ruleId` or `reason` | No rule decides an allowed request or an NGINX limit refusal | FR-004-01 |
| 2026-12-22 | Gateway files go to bounded in-memory volumes, converted by a network-less adapter | Protection must not depend on monitoring or on unbounded disk | FR-004-02, FR-004-04 |
| 2026-12-22 | Thresholds are exported as metrics | Grafana did not expand variables in rule queries | FR-004-06 |

## Configuration and usage

See [developer notes](../../docs/monitoring/developer.md) and
[operations](../../docs/monitoring/operations.md).

## Tests executed

| Date | Command or case | Result | Candidate | Evidence |
| --- | --- | --- | --- | --- |
| 2026-12-22 | `unittest discover -s tests/monitoring/us1` (5) | Passed | uncommitted | rerun after last change |
| 2026-12-22 | `unittest discover -s tests/monitoring/us2` (6) | Passed | uncommitted | 6 records lost in flight on restart, identified and replayed; saturation loss equalled discards |
| 2026-12-22 | `unittest discover -s tests/monitoring/us3` (5) | Passed | uncommitted | synthetic sink only |
| 2026-12-22 | `discover -s tests/monitoring/us1` (18, with adapter and real gateway); first run failed, module absent | Passed | uncommitted | console |
| 2026-12-22 | LOG-01, LOG-02, MON-01, MON-02, MON-03 | Inconclusive | uncommitted | component evidence only |

The us2 and us3 runs preceded a rename of the synthetic canary string, which only
us1 asserts on.

## Known issues and deviations

- Loss of in-flight records when `logging` restarts during an outage. Recoverable
  by replay from the local ledger.
- `accepted.jsonl`, `rejected.log` and `stats.json` are not rotated.
- Change and execution alerts count increases after the first scrape; records
  already present when Prometheus starts raise nothing.
- The first us3 run asked for `http://prometheus:9090/-/ready` from a test network
  with a route out. The name resolved through the host's DNS search domain to a
  real machine, which answered 200: one read-only request left the rig. All rig
  networks are now internal and the check uses the container address.
- No capture yet shows that Grafana makes no outbound requests.

## Migration and rollback

No existing installation. Removing the fragment leaves protection unaffected.
