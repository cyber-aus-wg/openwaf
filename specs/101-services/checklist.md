# 101 · Shared operations and durable drafts · Review

Record a command or evidence reference alongside every satisfied item. Record a scoped reason for a genuinely inapplicable check. Leave failed, missing and deferred obligations visible.

- [ ] CHK001 The [scope](spec.md) and actual project references agree with the [plan](plan.md). No downstream service or future acceptance result is needed to build this feature.
- [ ] CHK002 Persist intent before an irreversible effect. Validate caller scope at the destination. A timeout or an old status snapshot cannot prove a failed switch.
- [ ] CHK003 All changes have reproducible negative controls and positive outcomes. Existing successes have been reproduced or explicitly superseded.
- [ ] CHK004 US1 · OW-101-01 · T003–T007. Start a new process after each write and check owner, revision, saved fields and file permissions. Competing writes have one winner. Save alone never rebases.
- [ ] CHK005 US2 · OW-101-02 · T008–T010. Reopen the journal, replay identical and conflicting requests and verify exactly one submission, no protected calls on refusal, terminal-state stability and a correlated redacted audit record. Use contract doubles here and the real channel at 106–109.
- [ ] CHK006 Each relevant contract has executed annotation checks, JSON round trips and protocol tests. Names, keys and existing wire identities remain compatible.
- [ ] CHK007 Provider tests cover supported operations against real storage. Claims, destination checks, logging, spans, counters and cache loss are covered where applicable.
- [ ] CHK008 No mutable product script, extra privilege or unapproved infrastructure has been introduced. Published binaries and runtime configuration have separate identities.
- [ ] CHK009 Every assigned source task has an explicit outcome. Any outstanding live evidence has a named downstream owner. Trigger rollback on parity failure.
- [ ] CHK010 SC-101-01 and SC-101-02 have reproducible, sanitised evidence. The handoff and status agree.
