# 002 · Web application protection · Review checklist

OpenWAF · 21 December 2026 · Gateway engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

Review [requirements](spec.md), [implementation plan](plan.md) and [tasks](tasks.md) against the actual candidate. Record the reviewer, revision, result and evidence reference for each item. An unchecked item is pending.


## Design and contracts

- [ ] CHK001 The scope matches design feature 002 and its implementation wave. Every in-scope behaviour is stated and deferred extensions remain outside this release.
- [ ] CHK002 The [local principles](constitution-part.md) and repository rules hold. Keep site and policy validation under one owner. Use the packaged module and image. The independent verifier owns expectations and final adjudication.
- [ ] CHK003 Proposed paths have been checked against the actual checkout, ownership and build. No unresolved template content or conflicting defaults remain.
- [ ] CHK004 Naming uses domain nouns and verb phrases. Where .NET is used, the namespace, assembly names, reference direction, serialisation and actual server access checks agree.
- [ ] CHK005 Profile duties are separate. All commissioning values have an owner, verification step and consequence if absent.
- [ ] CHK006 Changes cover configuration validation, observed activation, interruption, expiry, reversal and invalid input where applicable.

## Stories and operational evidence

- [ ] CHK007 US1 · Publish a site without changing its behaviour has working evidence for SC-002-01, FR-002-01 through FR-002-04 and `NET-03`, `NET-04`, `WEB-02`, `TLS-01`, `API-01`, `API-02`, `WEB-01`, `WEB-03`, `API-03`, `RES-02`.
- [ ] CHK008 US2 · Enforce and change a policy safely has working evidence for SC-002-02, FR-002-05 through FR-002-08 and `WAF-03`, `SITE-01`, `WAF-01`, `WAF-02`, `RES-01`, `WAF-04`, `WAF-06`, `WAF-07`.
- [ ] CHK009 US3 · Obtain an independent verdict has working evidence for SC-002-03, FR-002-09 through FR-002-12 and `RIG-01`, `RIG-02`, `WAF-01`, `RIG-03`, `RIG-04`, `WAF-05`, `API-04`, `PERF-01`, `PERF-02`.
- [X] CHK010 Both authorised writes have exactly one origin receipt and one mutation each. The marked denial has neither.
- [X] CHK011 Two sites, an unknown hostname and an expired exception retain their separate policies.
- [ ] CHK012 Synthetic case results, legitimate traffic and shipped-rule performance are reported independently.

## Coverage and handoff

- [ ] CHK013 The independent verifier tested defective fixtures and reported current shipped-policy behaviour separately from the inert demonstration rule.
- [ ] CHK014 Every applicable control, asset, variant and domain maps to a requirement, current test, evidence, reviewer and next review. No missing evidence has been interpreted as an exclusion.
- [ ] CHK015 All six portal orders are traceable. PORT-01 through PORT-07 have the required observations for this milestone. The shipped local and recovery instructions match the running revision.
- [ ] CHK016 SEC-01 through SEC-06 were run on the final candidate. Each correction has an original record, regression, rebuilt identity and rescan. No automatic approval relies on a waiver.
- [ ] CHK017 Release, commissioning and assessment decisions are recorded independently. The implementation handoff includes reproducible checks, outstanding operator work, measured outcomes and rollback.

## Recorded results

| Item | Reviewer | Revision | Result | Evidence |
| --- | --- | --- | --- | --- |
| CHK010 | Implementing agent (not independent) | uncommitted on 6971572, 2026-12-22 | Passed against the synthetic origin only | `tests/protection/us2/test_policy.py`, eight-step case |
| CHK011 | Implementing agent (not independent) | uncommitted on 6971572, 2026-12-22 | Passed with synthetic sites | us1 host cases; us2 exception scope and expiry case |
