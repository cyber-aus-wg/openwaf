# 110 · Inventory and execution trust

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [109 · Installed appliance proof](../109-mvp-proof/spec.md)

## Problem and scope

An operator needs an observed asset register and effective execution controls before relying on later site claims. Keep declared and observed inventories independent. A missing asset never inherits a passing image result.

**Information exchanged** · Asset ID, source, package, booted kernel, image and mount digests, component owner, exposure, support lifetime, execution record.

**Limit** · Use the installed proof as the baseline. Site evidence cannot substitute for missing component identity.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Reconcile observed assets · P1

**OW-110-01** · A maintainer detects unsupported, stale, missing and unexpected assets independently of the release manifest.

**Adverse case** · An absent runtime image or unobserved booted kernel remains a gap even if every declared package is listed.

**Independent acceptance** · Introduce one omitted image and one additional asset. Check attribution and corrected rerun. Record platform, budgets, collection time, freshness, responsibility and support exclusions separately for each profile.

**Inherited obligations** · FR-001-01, FR-001-03, FR-009-01.

**Work orders** · INV-10, INV-11.

### US2 · Enforce trusted execution · P2

**OW-110-02** · A platform owner can verify each eligible executable and explain the observed decision at the collector.

**Adverse case** · A changed file with a trusted pathname or lapsed review cannot remain approved.

**Independent acceptance** · Reboot the test host and compare real allow and refusal records across applicable paths. Report any missing file, interpreter or endpoint observation without inventing site approval.

**Inherited obligations** · FR-001-07, FR-001-08.

**Work orders** · EXE-10, EXE-12, EXE-11, EXE-13.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-001-01 | Enumerate package and runtime identities, owner, source, observation time, exposure and support status on install, change and daily. Track missing and unexpected assets independently. Store the inventory timestamp and release ID on the enclosing manifest. | HOST-02 |
| FR-001-03 | On a customer host, import effective state and surface missing, mismatched, expired or unsupported evidence. Retire unsupported deployments and prevent their reinstatement. | HOST-02 |
| FR-009-01 | Inventory every shipped image, inherited base, downloaded executable and mounted runtime payload. Record origin, licence, version, support, platform, digest, purpose and owner. | CON-01 |
| FR-001-07 | Generate a signed execution manifest. Stage explicit file trust and SHA-256 integrity with package changes. Verify fapolicyd and auditd on each applicable host, interpreter and filesystem before enforcing. | HOST-01 |
| FR-001-08 | Import external workstation and Windows execution evidence separately. Verify allow and deny observations at the collector, after changes and at least annually. | HOST-03 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| HOST-02 | Import a valid customer-host report, then omit the boot observation and change its asset ID in independent copies. | Accept the first fixture only. Do not infer host state from the image or perform a host change. |
| CON-01 | Omit a third-party layer or replace a mounted binary after approval. | Detect every omission and mismatch before release or startup. Report precisely which inventory entry changed. |
| HOST-01 | Substitute an unexpected mount, default credential or runtime-socket exposure in an isolated candidate. | Reject each candidate. The clean deployment runs with distinct restricted identities and the declared writable paths. |
| HOST-03 | Compare the running baseline after an approved change, then simulate drift and a missed assessment using a controlled clock. | Schedule the change check, block unexplained drift and report stale evidence to the independent observer. |

## Success criteria

**SC-110-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-110-02** · Hand over the following reproducible output to the next consumer. Versioned asset register, measured candidate baseline and execution evidence.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
