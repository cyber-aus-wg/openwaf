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

| Feature | MVP slice |
| --- | --- |
| 001 Appliance | Installation, root composition, network isolation, activation request service (T047) and host timer registration. The installable Core path. |
| 002 Protection | Gateway with validated policy: site contract, TLS, CRS + local rules, candidate validation, the first-proof demonstration on a synthetic origin. |
| 003 Administration | Private management sign-in only (Authelia, identity, grants). The portal, WASM catalogue and guide assembly are deferred. |
| 004 Monitoring | Basic event collection: rsyslog producers, protected local delivery, event schema. Dashboards, alerts and incident tooling are deferred. |
| 005 Maintenance | Backup job and clean-host restore (BAK-10/BAK-11 core). Release selection, promotion and the full update pipeline are deferred. |

## Out of scope for MVP (deferred, not cancelled)

- 006 beyond the setup API service needed by 001 T047 and the sequence page; US3/US4 completion cards, SEC gates.
- 007 entirely beyond the already-proven Core slice; Standard, Monitored and Full variants.
- 008 rule updates in full; the refresh timer units are registered but the update pipeline is deferred.
- 009 consolidation beyond what the Core assembly needs.
- All SEC-01 through SEC-06 release-gate families (they require a frozen candidate).
- All independent-verification SC-xxx runs as MVP gates. Verification runs as a standing parallel track on whatever implementers produce, with results recorded but not blocking MVP.

## Owner decisions supporting this scope (2026-12-23)

1. **Licence gate deferred past MVP.** The 2078-finding allow-list decision
   (`tools/release/licence-allow.json`) and SBOM-quality call are recorded as
   deferred to pilot; the deferral is noted in `status.md` blockers.
2. **Synthetic policy limits for MVP.** Clearly-marked synthetic limit values
   are used for the MVP demonstration only, recorded as not
   production-approved. Real values arrive with site commissioning. 006 may
   offer a policy built from them; activation still requires the upstream rule
   stage per 002's handoff.
3. **Independent verification runs as a separate agent per session**, synthetic
   records first, live rig later. Implementer-run evidence is marked as not
   independently verified until the verifier track covers it.

## Effect on task tracking

- Tasks inside the MVP slice are worked in the integration-chain order below.
- Tasks outside it stay unticked; handoffs record "outside MVP scope" rather
  than a technical blocker, so progress percentages are read against this file.
- The MVP is complete when the first proof runs on a fresh install from the
  installer (not a hand-built VM), with sign-in, event collection and backup
  restore demonstrated, and evidence recorded per AGENTS.md.

## Integration-chain order

1. 006 T048 GREEN (sequence page) → 001 T047 (setup API service and volume).
2. 001 timer registration (`openwaf-rules-refresh`, `openwaf-policy-check`) in `install_appliance.py`.
3. 006 T044 GREEN (private API handlers) → Core bundle installable from the installer.
4. 003 sign-in slice mounted on the management listener; 004 producers installed by 001.
5. 005 backup job and restore exercised on the disposable host.
6. First proof re-run on the fresh install; evidence recorded; MVP declared.