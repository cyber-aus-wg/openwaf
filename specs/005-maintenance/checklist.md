# 005 · Updates, backup and recovery · Review checklist

OpenWAF · 21 December 2026 · Release engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

Review [requirements](spec.md), [implementation plan](plan.md) and [tasks](tasks.md) against the actual candidate. Record the reviewer, revision, result and evidence reference for each item. An unchecked item is pending.


## Design and contracts

- [ ] CHK001 The scope matches design feature 005 and its implementation wave. Every in-scope behaviour is stated and deferred extensions remain outside this release.
- [ ] CHK002 The [local principles](constitution-part.md) and repository rules hold. Use the 001 installation operation, 002 validator, 003 identity and content state and 004 audit format. The recovery custodian and approval reviewer operate independently.
- [ ] CHK003 Proposed paths have been checked against the actual checkout, ownership and build. No unresolved template content or conflicting defaults remain.
- [ ] CHK004 Naming uses domain nouns and verb phrases. Where .NET is used, the namespace, assembly names, reference direction, serialisation and actual server access checks agree.
- [ ] CHK005 Profile duties are separate. All commissioning values have an owner, verification step and consequence if absent.
- [ ] CHK006 Changes cover configuration validation, observed activation, interruption, expiry, reversal and invalid input where applicable.

## Stories and operational evidence

- [ ] CHK007 US1 · Find exposed components and assign deadlines has working evidence for SC-005-01, FR-005-01 through FR-005-02 and `MAINT-01`, `SEC-03`, `MAINT-04`.
- [ ] CHK008 US2 · Restore before automating changes has working evidence for SC-005-02, FR-005-03 through FR-005-05 and `OPS-01`, `MAINT-03`.
- [ ] CHK009 US3 · Activate an eligible update and recover interruptions has working evidence for SC-005-03, FR-005-06 through FR-005-08 and `UPD-01`, `MAINT-02`, `MAINT-01`, `MAINT-04`, `UPD-02`.
- [ ] CHK010 US4 · Release the exact candidate that passed has working evidence for SC-005-04, FR-005-09 through FR-005-11 and `SEC-01`, `SEC-02`, `SEC-03`, `SEC-04`, `SEC-05`, `SEC-06`, `OPS-01`.
- [ ] CHK011 Deadlines and stale coverage survive restarts and include every affected asset.
- [ ] CHK012 Recovery evidence precedes activation of unattended changes. A restored grant cannot revive revoked access.
- [ ] CHK013 Release, installation and observed digests match, the local and CI decisions agree and each correction has a rebuilt regression result.

## Coverage and handoff

- [ ] CHK014 Each work order has completed dependencies, engineering evidence, site responsibility and a verified or explicitly outstanding operator result. Check `VUL-10`, `BAK-10`, `VUL-11`, `BAK-11`, `VUL-12`, `BAK-12`, `OS-10`, `APP-10`, `VUL-13`.
- [ ] CHK015 Every applicable control, asset, variant and domain maps to a requirement, current test, evidence, reviewer and next review. No missing evidence has been interpreted as an exclusion.
- [ ] CHK016 All six portal orders are traceable. PORT-01 through PORT-07 have the required observations for this milestone. The shipped local and recovery instructions match the running revision.
- [ ] CHK017 SEC-01 through SEC-06 were run on the final candidate. Each correction has an original record, regression, rebuilt identity and rescan. No automatic approval relies on a waiver.
- [ ] CHK018 Release, commissioning and assessment decisions are recorded independently. The implementation handoff includes reproducible checks, outstanding operator work, measured outcomes and rollback.
