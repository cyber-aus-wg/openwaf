# 001 · Appliance installation and isolation · Review checklist

OpenWAF · 21 December 2026 · Platform engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

Review [requirements](spec.md), [implementation plan](plan.md) and [tasks](tasks.md) against the actual candidate. Record the reviewer, revision, result and evidence reference for each item. An unchecked item is pending.


## Design and contracts

- [ ] CHK001 The scope matches design feature 001 and its implementation wave. Every in-scope behaviour is stated and deferred extensions remain outside this release.
- [ ] CHK002 The [local principles](constitution-part.md) and repository rules hold. Assign one maintainer to root composition. 005 may request a new revision through the host interface. Only 001 may change the root bindings.
- [ ] CHK003 Proposed paths have been checked against the actual checkout, ownership and build. No unresolved template content or conflicting defaults remain.
- [ ] CHK004 Naming uses domain nouns and verb phrases. Where .NET is used, the namespace, assembly names, reference direction, serialisation and actual server access checks agree.
- [ ] CHK005 Profile duties are separate. All commissioning values have an owner, verification step and consequence if absent.
- [ ] CHK006 Changes cover configuration validation, observed activation, interruption, expiry, reversal and invalid input where applicable.

## Stories and operational evidence

- [ ] CHK007 US1 · Install and reconcile a deployment has working evidence for SC-001-01, FR-001-01 through FR-001-03 and `HOST-02`, `HOST-01`, `NET-02`.
- [ ] CHK008 US2 · Restrict traffic and preserve enforcement through restart has working evidence for SC-001-02, FR-001-04 through FR-001-06 and `NET-01`, `NET-02`, `RES-03`, `NET-05`, `HOST-03`.
- [ ] CHK009 US3 · Prove and maintain execution policy has working evidence for SC-001-03, FR-001-07 through FR-001-08 and `HOST-01`, `HOST-03`.
- [ ] CHK010 The matrix covers approved, denied and comparison-only paths on each family.
- [ ] CHK011 Restart traces show no uninspected interval or transient public management binding.
- [ ] CHK012 Execution evidence covers profiles, mounts and overlay paths. Unsupported cases stay visible.
- [ ] CHK018 Activation requests have working evidence for FR-001-09 and `HOST-04`. No container gained host or runtime authority.

## Coverage and handoff

- [ ] CHK013 Each work order has completed dependencies, engineering evidence, site responsibility and a verified or explicitly outstanding operator result. Check `INV-10`, `INV-11`, `EXE-10`, `EXE-12`, `EXE-11`, `EXE-13`.
- [ ] CHK014 Every applicable control, asset, variant and domain maps to a requirement, current test, evidence, reviewer and next review. No missing evidence has been interpreted as an exclusion.
- [ ] CHK015 All six portal orders are traceable. PORT-01 through PORT-07 have the required observations for this milestone. The shipped local and recovery instructions match the running revision.
- [ ] CHK016 SEC-01 through SEC-06 were run on the final candidate. Each correction has an original record, regression, rebuilt identity and rescan. No automatic approval relies on a waiver.
- [ ] CHK017 Release, commissioning and assessment decisions are recorded independently. The implementation handoff includes reproducible checks, outstanding operator work, measured outcomes and rollback.
