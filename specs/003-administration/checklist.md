# 003 · Secure administration and documentation · Review checklist

OpenWAF · 21 December 2026 · Management and identity engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

Review [requirements](spec.md), [implementation plan](plan.md) and [tasks](tasks.md) against the actual candidate. Record the reviewer, revision, result and evidence reference for each item. An unchecked item is pending.


## Design and contracts

- [ ] CHK001 The scope matches design feature 003 and its implementation wave. Every in-scope behaviour is stated and deferred extensions remain outside this release.
- [ ] CHK002 The [local principles](constitution-part.md) and repository rules hold. Use the read-only WebAssembly client with the root shared assembly and local guides. Private NGINX, Authelia and each native interface enforce access. No custom API is required.
- [ ] CHK003 Proposed paths have been checked against the actual checkout, ownership and build. No unresolved template content or conflicting defaults remain.
- [ ] CHK004 Naming uses domain nouns and verb phrases. Where .NET is used, the namespace, assembly names, reference direction, serialisation and actual server access checks agree.
- [ ] CHK005 Profile duties are separate. All commissioning values have an owner, verification step and consequence if absent.
- [ ] CHK006 Changes cover configuration validation, observed activation, interruption, expiry, reversal and invalid input where applicable.

## Stories and operational evidence

- [ ] CHK007 US1 · Sign in and lose access when permission ends has working evidence for SC-003-01, FR-003-01 through FR-003-03 and `PORT-03`, `PORT-04`, `IDENTITY-01`.
- [ ] CHK008 US2 · Discover installed software and its procedures has working evidence for SC-003-02, FR-003-04 through FR-003-06 and `PORT-01`, `PORT-06`, `PORT-02`, `UI-01`.
- [ ] CHK009 US3 · Commission and recover using published material has working evidence for SC-003-03, FR-003-07 through FR-003-09 and `PORT-02`, `PORT-05`, `PORT-07`, `ENDPOINT-01`.
- [ ] CHK010 There is exactly one card per installed managed component, with all five authorised destinations.
- [ ] CHK011 A revoked operator cannot reach a native destination via an old link or restored session.
- [ ] CHK012 A fresh operator can reverse a site change without private notes.

## Coverage and handoff

- [ ] CHK013 Each work order has completed dependencies, engineering evidence, site responsibility and a verified or explicitly outstanding operator result. Check `IAM-10`, `END-10`, `IAM-11`, `IAM-12`, `ADM-10`, `ADM-11`, `ADM-12`, `MAC-10`, `USR-10`, `USR-11`.
- [ ] CHK014 Every applicable control, asset, variant and domain maps to a requirement, current test, evidence, reviewer and next review. No missing evidence has been interpreted as an exclusion.
- [ ] CHK015 All six portal orders are traceable. PORT-01 through PORT-07 have the required observations for this milestone. The shipped local and recovery instructions match the running revision.
- [ ] CHK016 SEC-01 through SEC-06 were run on the final candidate. Each correction has an original record, regression, rebuilt identity and rescan. No automatic approval relies on a waiver.
- [ ] CHK017 Release, commissioning and assessment decisions are recorded independently. The implementation handoff includes reproducible checks, outstanding operator work, measured outcomes and rollback.
