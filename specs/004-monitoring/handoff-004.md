# 004 · Monitoring and incident response · Handoff

**Last updated**: 2026-12-23 · **Branch**: experimental · **Revision**: uncommitted

## Stopping point

The component rig works against a synthetic collector and notification sink.
Events now come from the real gateway and the real identity service, and from the
real activation request service (stand-in activator). Maintenance and host
records are still stand-ins. Nothing has run on the appliance.

## Next action

001 runs `adapter/activation.py` on the host; 005 and the host supply records;
then the case observations (T008, T012) on an appliance.

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| T002, T003 | `tests/monitoring/fixtures/`. Invalid peer and missing source are rig parameters, not files | us1, us2, us3 |
| T007 | Allow-list projection, restricted reject log | us1: 9 delivered, 6 rejected, canaries absent from exports, input rotation |
| T010, T018 | RELP over TLS, client certificate, peer name check, bounded disk-assisted queue | us2 |
| T014 | Exporter and private Prometheus | us3 |
| T016 | `docs/monitoring/` | Review; contacts and times are site values |
| T011 | `tests/monitoring/delivery/`: ledgers across saturation and restart, queue depth, missing IDs, per-service destination capture with a positive control | delivery (3), record in `evidence/monitoring/delivery/delivery.json` |
| T030 | `runbooks/incident-response.md`, `tests/incident-tabletop/template.md` | Not exercised |

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T001 | open | Independent review of the contract |
| T004 | open | `delivery` added to `tools/test.sh`; one CI run observed. `monitoring` itself is already listed there and in CI |
| T005, T009, T013 | assertions exist, not ticked | They were written after the implementation, so no expected-failure-first record exists |
| T006 | partial | Fixtures for gateway, identity and activation results. Maintenance and host produce no records yet; source-specific required fields in the shared schema not reviewed |
| T008, T012, T017 | open | All case observations, real gateway traffic, site targets |
| T015 | partial | Role mapping against Authelia (003); Grafana sign-in untested |
| T019, T022, T025, T028, T031 | site duties | Customer custodian and coordinator |
| T020 | open | Collector-side tamper protection; `collector-reconciliation.json` |
| T021, T023 | partial | Sign-in success, failure and ban are collected. Account, group and grant changes have no producer (003); `identity-event-receipts.json` needs the integrated path |
| T024, T026 | not started | Host audit mechanism and a test machine |
| T027, T029, T032 | partial or open | Automatic escalation, case routing, an exercise |
| T033 to T042 | open | 003, 005 and the final candidate |

## Interfaces and dependencies

| Interface | Direction | Contract version | Real or stand-in |
| --- | --- | --- | --- |
| Gateway dispatch and audit files, `gateway-logs` volume | consumes 002 | 1.0.0 draft events | real producer, component test |
| `authentication_logs` table, `identity-state` volume, and `identity/configuration.yml` | consumes 003, read-only | Authelia 4.39 schema, unversioned | real producer, component test. **003 has not agreed this** |
| Activation results folder | consumes 001 | activation-result 1.0.0 | real request service, stand-in activator. Not wired |
| Event records in `producer-logs` volume | consumes 005, host | 1.0.0 draft | stand-in fixtures |
| Observer results in `monitoring/verification/` | consumes | `verdict` field only | stand-in |
| Customer collector | provides | RELP over TLS | synthetic rsyslog peer |
| Grafana OIDC | consumes 003 | Authelia endpoints | not connected |
| Compose fragment | provides 001 | `deploy/monitoring/compose.yaml` | included by the root `compose.yaml`; composition test passes |

001 must supply `OPENWAF_RSYSLOG_IMAGE` (built from `deploy/monitoring/rsyslog/`),
the site files and values in [operations](../../docs/monitoring/operations.md)
(including the three files in `adapter/`), a route from Grafana to the management
and identity services, and a host job running `adapter/activation.py` with its
output in the `producer-logs` volume. An Authelia upgrade must rerun `us1`.

## Decisions

| Date | Decision | Reason | Affected requirement |
| --- | --- | --- | --- |
| 2026-12-22 | RELP over TLS instead of plain syslog over TLS. **The customer collector must accept RELP** | With syslog over TCP, 50 records sent during a collector outage were counted as sent and lost | FR-004-03, FR-004-04 |
| 2026-12-22 | Exporter verifies the collector handshake itself | 9 records during an outage sat unacknowledged with a queue of 0 | FR-004-04, FR-004-05 |
| 2026-12-22 | Event schema 1.0.0 draft gains `asset` and `reason`, required for authentication and privilege | LOG-10 names them | FR-004-01 |
| 2026-12-22 | `ruleId` is no longer required on every decision; a denial needs `ruleId` or `reason` | No rule decides an allowed request or an NGINX limit refusal | FR-004-01 |
| 2026-12-22 | Gateway files go to bounded in-memory volumes, converted by a network-less adapter | Protection must not depend on monitoring or on unbounded disk | FR-004-02, FR-004-04 |
| 2026-12-22 | Thresholds are exported as metrics | Grafana did not expand variables in rule queries | FR-004-06 |
| 2026-12-23 | Identity events come from the `authentication_logs` table, read-only, not from the log | At the shipped log level no successful sign-in is logged; the log file is 0600 and would need a 003 change. The reader can see the whole database (secrets are encrypted with a key it does not have); it has no network. 003 to confirm | FR-004-02, LOG-10 |
| 2026-12-23 | Identity `activeRevision` is a digest of the configuration file | No revision is published; no value is invented. It does not prove the file is loaded | FR-004-01 |
| 2026-12-23 | Usernames that are not plain lower-case names are exported as digests; unknown users as the client address | People type passwords into the username field | FR-004-02, 004.2 |
| 2026-12-23 | Activation results are converted by a host command, not a container | The 001 composition policy keeps other containers off the activation volume; not weakening it | FR-004-02, constitution III |
| 2026-12-23 | Keep the disk-assisted queue although a restart while saturated loses uncounted records | Every gap is identified against the local ledger and replayed; a pure disk queue is untested and would change `QUEUE_MESSAGES`. Revisit if the loss counter must be complete | FR-004-04, SC-004-02 |
| 2026-12-23 | The delivery test bounds loss by discards + memory queue + in-flight | The first bound (discards + 10) failed at 928 missing against 837 discards; the memory queue cannot be saved when the disk is full | FR-004-04 |
| 2026-12-23 | `dns_search: "."` on `logging`, `exporter`, `grafana`; collector and recipient named in full | A failed lookup was retried under the host's search domain, the cause of the earlier escaped request | FR-004-05, MON-03 |
| 2026-12-23 | `public_key_retrieval_disabled` in Grafana | It fetched keys from grafana.com at start-up | FR-004-05, MON-03 |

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
| 2026-12-23 | identity and activation adapter suites before the modules existed | Failed, as expected | uncommitted | console |
| 2026-12-23 | `delivery`, first runs | Failed: grafana.com and search-domain lookups; replay overflow; saturation bound | uncommitted | `evidence/monitoring/delivery/red-*` |
| 2026-12-23 | real identity case with `logging` created after the adapter, before `nocopy` | Failed: root-owned `identity-events`, adapter could not write | uncommitted | `evidence/monitoring/identity-red-ownership.log` |
| 2026-12-23 | `tools/test.sh monitoring` (27 + 6 + 5) | Passed (two earlier runs failed: the ownership defect, and a concurrent 001 interface change) | uncommitted | `evidence/monitoring/monitoring-suite*.log` |
| 2026-12-23 | `discover -s tests/monitoring/delivery` (3): 1000 of 1000 reconciled after replay; no undeclared destination | Passed | uncommitted | `evidence/monitoring/delivery/` |
| 2026-12-23 | 001 composition (4), contracts, repository suite and `verify_repository.py` | Passed | uncommitted | console |
| 2026-12-23 | LOG-01, LOG-02, MON-01, MON-02, MON-03 | Inconclusive | uncommitted | component evidence only |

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
- A restart while the disk queue is full loses up to `QUEUE_MESSAGES` records
  that the discard counter does not include.
- The destination capture covers start-up, scraping, rule evaluation and alert
  delivery, not a signed-in analyst viewing dashboards.
- The identity adapter takes a shared lock on the identity database for each
  read. No failed write was seen; it has not been tested under sign-in load.
- Account and group changes produce no events.
- Guide Markdown changed; the `.html` pages need regenerating by `website/build.py`.

## Migration and rollback

No existing installation. Removing the fragment leaves protection unaffected.
