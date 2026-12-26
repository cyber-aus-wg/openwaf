# MVP scope definition

**Decided by the repository owner 2026-12-23.** This defines the minimum viable
product for the current implementation push. It narrows, but does not cancel,
the per-feature specifications: tasks outside this scope stay open and unticked
with the reason "outside MVP scope", and resume at pilot or supported release.

## MVP definition

An installable Core appliance on a disposable Debian 13 host that demonstrates
the first proof end to end: an authorised write reaches a healthy origin exactly
once, a specifically denied test write reaches it zero times, and another
successful control write follows. Minimal operation around it: private
sign-in, basic event collection, and backup with restore.

## In scope

Use the [new schedule](../specs/README.md) through 109. 100 establishes the foundation and packaged check. 101–105 supply the shared services, gateway, identity, bounded local events and restore primitives. 106–108 integrate host operations, the private sequence and compiled installer. 109 proves the installed result on fresh Debian 13, including recovery on a second clean host. The single-gateway Core Docker variant has a separate service inventory.

## Deferred work

Keep full catalogue and guide acceptance, dashboards and response tooling, extended site evidence, automatic release and rule workflows, non-Core variants, broad platform qualification and final candidate gates outside the MVP. Timer wiring and read-only checks are in scope. Automatic changes require real recovery proof. The licence and SBOM decision remains due at pilot. Synthetic limits remain labelled and confined to disposable demonstrations.

## Evidence

Private sign-in, protected local events, installed request flow, actual activation and a clean restore are required. Keep gateway decisions, dispatch and origin observations distinct. Use the current constitution for review. Keep site and release readiness separate from this milestone. See [109 proof](../specs/109-mvp-proof/spec.md).

## Owner decisions supporting this scope (2026-12-23)

1. **Licence gate deferred past MVP.** The 2078-finding allow-list decision
   (`tools/release/licence-allow.json`) and SBOM-quality call are recorded as
   deferred to pilot; the deferral is noted in `status.md` blockers.
2. **Synthetic policy limits for MVP.** Clearly-marked synthetic limit values
   are used for the MVP demonstration only, recorded as not
   production-approved. Real values arrive with site commissioning. 107 may
   offer a policy built from them; activation still requires the upstream rule
   stage under 102.
3. **Independent verification runs as a separate agent per session**, synthetic
   records first, live rig later. Implementer-run evidence is marked as not
   independently verified until the verifier track covers it.
