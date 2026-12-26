# 100 · Compiled foundation

**MVP · 25 December 2026 · Planned**

**Requires** · None

## Problem and scope

An implementer needs a single portable contract and a reproducible build before any host, UI or service can evolve independently. Only contract-level approval is possible here. A signed policy, an operator-approved site edit and observed state have distinct identities. No executable may treat a contract fixture as proof of a running service.

**Information exchanged** · Deployment, asset, network matrix, site, policy, validation result, grant, portal entry, security event, release manifest, recovery set, setup draft, activation request, status and result.

**Limit** · The project reference report, typed fixture results, restart and actual image observations replace a registration-only baseline.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Retire the old execution queues · P1

**OW-100-01** · The repository maintainer resolves a source task to exactly one current task and selects only eligible active folders.

**Adverse case** · A missing task, duplicated owner, backwards project reference, missing feature document or stale completion must fail independently.

**Independent acceptance** · Run the checks on a clean extraction and a disposable copy per mutation. A source tick never closes the new task.

### US2 · Freeze the public contracts · P1

**OW-100-02** · An importer can read and re-emit a valid document without losing fields or changing its identity.

**Adverse case** · Reject an unsupported version, invalid nested field, undeclared member, missing required field and ambiguous site identity with an attributable diagnostic.

**Independent acceptance** · Compare parsed documents and error locations in the portable reader and current importers. Publish expected outcomes independently. Defer real host joins to 109 and full CLI/API parity to 113.

**Inherited obligations** · FR-006-01, FR-009-08, FR-008-01.

### US3 · Prove the service and storage boundaries · P1

**OW-100-03** · A developer can bind the minimum configuration, invoke a shared interface and reopen the same valid settings after a process restart.

**Adverse case** · A rejected replacement, cancellation or write failure preserves the prior valid value. An unsupported operation never reports success.

**Independent acceptance** · Repeat contract tests against the file provider after closing the process. Confirm unsupported capabilities return an explicit result and no secret material appears in the saved document.

### US4 · Publish a working CLI and reproducible baseline · P1

**OW-100-04** · A clean checkout builds the existing solution and the published CLI reports its version, usage and unavailable operations truthfully.

**Adverse case** · Reject malformed arguments, bad configuration and missing registrations without partial execution. A failed packaged-image check blocks gateway integration.

**Independent acceptance** · Run the published CLI in a separate process and inspect exit codes and redaction. Record solution and package versions, published digests and the packaged gateway evidence. No later application assembly is required to implement a future operation.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-006-01 | Reuse typed site, origin, trust, policy and revision contracts. Version wizard draft and result projections in the root assembly. | WIZ-01 |
| FR-009-08 | Place typed data and portable validation in CyberAus.OpenWAF. Put reusable operational decisions in CyberAus.OpenWAF.Services. Keep transport, policy and host authority separate. | CON-08 |
| FR-008-01 | Version typed provider, settings, release, compatibility, candidate and operation records. Share portable validation with all callers. Enable only official OWASP CRS initially. | RULE-01 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| WIZ-01 | Round-trip known JSON in both directions. Omit a required field, add an unknown key, duplicate a site, use invalid ports and an unsupported schema. | The valid projection preserves IDs and revisions. Reject invalid inputs consistently on client and server. No secret survives projection. |
| CON-08 | Round-trip the same valid and invalid inputs through both adapters and inspect project references and published WASM. | Equivalent inputs produce identical typed validation. Browser output contains no operational assembly or privileged implementation. No dependency cycle. |
| RULE-01 | Round-trip supported fixtures. Submit unknown versions, missing trust references, invalid channel combinations and a second provider claiming CRS. | Reject ambiguity before network or disk effects. A separately scoped fake provider works in tests only. |

## Success criteria

**SC-100-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-100-02** · Hand over the following reproducible output to the next consumer. Versioned example corpus, dependency report, CLI startup transcript, digest inventory and packaged-image observations.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
