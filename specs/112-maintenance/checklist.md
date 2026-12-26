# 112 · Maintenance and release eligibility · Review

Record a command or evidence reference alongside every satisfied item. Record a scoped reason for a genuinely inapplicable check. Leave failed, missing and deferred obligations visible.

- [ ] CHK001 The [scope](spec.md) and actual project references agree with the [plan](plan.md). No downstream service or future acceptance result is needed to build this feature.
- [ ] CHK002 Coverage follows the observed running version. A download, mitigation rule or scheduled reboot cannot close a finding. An approved rollback must still be eligible today.
- [ ] CHK003 All changes have reproducible negative controls and positive outcomes. Existing successes have been reproduced or explicitly superseded.
- [ ] CHK004 US1 · OW-112-01 · T003–T015. Use a controlled clock for 48-hour, 14-day and calendar-month boundaries, leap days and stale inputs. Compare results to independently calculated dates. Retain prior unresolved findings.
- [ ] CHK005 US2 · OW-112-02 · T016–T027. Inject interruption at each transition with isolated signed fixtures. Compare kernel, loaded release, image, configuration, site decisions, granted access and rollback state after a restart. Verify customer-host only imports owner evidence.
- [ ] CHK006 US3 · OW-112-03 · T028–T030. Run matching positive and negative manifest fixtures through both entry points. Detect missing independent evidence even where the presented manifest is internally consistent.
- [ ] CHK007 Each relevant contract has executed annotation checks, JSON round trips and protocol tests. Names, keys and existing wire identities remain compatible.
- [ ] CHK008 Provider tests cover supported operations against real storage. Claims, destination checks, logging, spans, counters and cache loss are covered where applicable.
- [ ] CHK009 No mutable product script, extra privilege or unapproved infrastructure has been introduced. Published binaries and runtime configuration have separate identities.
- [ ] CHK010 Every assigned source task has an explicit outcome. Any outstanding live evidence has a named downstream owner. Trigger rollback on parity failure.
- [ ] CHK011 SC-112-01 and SC-112-02 have reproducible, sanitised evidence. The handoff and status agree.
