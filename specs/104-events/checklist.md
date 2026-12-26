# 104 · Local evidence and protected delivery · Review

Record a command or evidence reference alongside every satisfied item. Record a scoped reason for a genuinely inapplicable check. Leave failed, missing and deferred obligations visible.

- [ ] CHK001 The [scope](spec.md) and actual project references agree with the [plan](plan.md). No downstream service or future acceptance result is needed to build this feature.
- [ ] CHK002 Raw access is confined to the offline adapter. A networked exporter has no raw log access. Never infer an origin receipt from a gateway log.
- [ ] CHK003 All changes have reproducible negative controls and positive outcomes. Existing successes have been reproduced or explicitly superseded.
- [ ] CHK004 US1 · OW-104-01 · T003–T006. Start each role in its actual confinement. Demonstrate adapter network absence, exporter raw-volume absence and matching allow-listed records. Missing or conflicting role selection fails startup.
- [ ] CHK005 US2 · OW-104-02 · T007–T009. Reconcile sender and receiver identities, counts, lost events, freshness and queue state on a disposable receiver. Customer endpoint evidence belongs to the later control exercise.
- [ ] CHK006 Each relevant contract has executed annotation checks, JSON round trips and protocol tests. Names, keys and existing wire identities remain compatible.
- [ ] CHK007 Provider tests cover supported operations against real storage. Claims, destination checks, logging, spans, counters and cache loss are covered where applicable.
- [ ] CHK008 No mutable product script, extra privilege or unapproved infrastructure has been introduced. Published binaries and runtime configuration have separate identities.
- [ ] CHK009 Every assigned source task has an explicit outcome. Any outstanding live evidence has a named downstream owner. Trigger rollback on parity failure.
- [ ] CHK010 SC-104-01 and SC-104-02 have reproducible, sanitised evidence. The handoff and status agree.
