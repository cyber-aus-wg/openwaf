# 004 · Monitoring and incident response · Review checklist

OpenWAF · 21 December 2026 · Security operations engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

Review [requirements](spec.md), [implementation plan](plan.md) and [tasks](tasks.md) against the actual candidate. Record the reviewer, revision, result and evidence reference for each item. An unchecked item is pending.


## Design and contracts

- [ ] CHK001 The scope matches design feature 004 and its implementation wave. Every in-scope behaviour is stated and deferred extensions remain outside this release.
- [ ] CHK002 The [local principles](constitution-part.md) and repository rules hold. Keep the customer collector separate from the dashboard and the public request path. Publish a projection for other features without giving those features write access to the evidence.
- [ ] CHK003 Proposed paths have been checked against the actual checkout, ownership and build. No unresolved template content or conflicting defaults remain.
- [ ] CHK004 Naming uses domain nouns and verb phrases. Where .NET is used, the namespace, assembly names, reference direction, serialisation and actual server access checks agree.
- [ ] CHK005 Profile duties are separate. All commissioning values have an owner, verification step and consequence if absent.
- [ ] CHK006 Changes cover configuration validation, observed activation, interruption, expiry, reversal and invalid input where applicable.

## Stories and operational evidence

- [ ] CHK007 US1 · Explain a request and protect its record has working evidence for SC-004-01, FR-004-01 through FR-004-02 and `LOG-01`, `MON-01`, `MON-02`.
- [ ] CHK008 US2 · Keep customer audit delivery accountable has working evidence for SC-004-02, FR-004-03 through FR-004-04 and `LOG-02`, `MON-02`.
- [ ] CHK009 US3 · Detect failures and rehearse response has working evidence for SC-004-03, FR-004-05 through FR-004-07 and `MON-01`, `MON-03`, `LOG-02`, `LOG-01`.
- [ ] CHK010 A single trace explains a denial, an upstream error and missing observations without exposing customer data.
- [X] CHK011 Queue saturation and recovery have measured limits, explicit gaps and receipt reconciliation. Component rig only, 2026-12-22, uncommitted: 128 KiB budget gave a 148 KiB spool; missing receipts equalled counted discards; see [handoff](handoff-004.md).
- [ ] CHK012 On-call staff receive a test alert and rehearse escalation without transmitting a real report.

## Coverage and handoff

- [ ] CHK013 Each work order has completed dependencies, engineering evidence, site responsibility and a verified or explicitly outstanding operator result. Check `LOG-12`, `LOG-10`, `LOG-11`, `IR-10`, `IR-11`.
- [ ] CHK014 Every applicable control, asset, variant and domain maps to a requirement, current test, evidence, reviewer and next review. No missing evidence has been interpreted as an exclusion.
- [ ] CHK015 All six portal orders are traceable. PORT-01 through PORT-07 have the required observations for this milestone. The shipped local and recovery instructions match the running revision.
- [ ] CHK016 SEC-01 through SEC-06 were run on the final candidate. Each correction has an original record, regression, rebuilt identity and rescan. No automatic approval relies on a waiver.
- [ ] CHK017 Release, commissioning and assessment decisions are recorded independently. The implementation handoff includes reproducible checks, outstanding operator work, measured outcomes and rollback.
