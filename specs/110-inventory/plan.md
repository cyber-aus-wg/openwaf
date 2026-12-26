# 110 · Inventory and execution trust · Implementation plan

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [109 · Installed appliance proof](../109-mvp-proof/spec.md)

## Technical context

**Responsibility** · Inventory adapters and execution controls.

**Reuse first** · tools/inventory/, tools/consolidation/, deploy/appliance/, tests/appliance/evidence/, specs/control-matrix.json. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/consolidation/inventory/ and tests/appliance/host/. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Implement typed observation readers over dpkg-query, the active kernel, container metadata and Syft outputs. Publish a diff with explicit unknowns. External reports are data, never instructions.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). Use the installed proof as the baseline. Site evidence cannot substitute for missing component identity.

**Consumers** · [111 · Access, audit and recovery assurance](../111-assurance/spec.md), [112 · Maintenance and release eligibility](../112-maintenance/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Reconcile observed assets

Port inventory collection to compiled host providers. Compare real Debian data, loaded kernel, Syft inventories, layered content and externally supplied host reports at install, on change and daily. Keep customer authority separate. Apply INV-10 before INV-11. Freeze the baseline before equivalence measurement.

**Evidence** · Introduce one omitted image and one additional asset. Check attribution and corrected rerun. Record platform, budgets, collection time, freshness, responsibility and support exclusions separately for each profile.

**Original scope** · 001-T016–T021, 009-T003, 009-T005–T006.

### US2 · Enforce trusted execution

Generate signed runtime identities for approved files. Apply EXE-10 before EXE-11 and EXE-13. Keep endpoint evidence EXE-12 separate. Stage Debian fapolicyd and auditd controls with package changes, then verify observed behaviour on a disposable host. Keep external workstation observations attributable.

**Evidence** · Reboot the test host and compare real allow and refusal records across applicable paths. Report any missing file, interpreter or endpoint observation without inventing site approval.

**Original scope** · 001-T013–T014, 001-T022–T033.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh appliance consolidation
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | Keep declared and observed inventories independent. A missing asset never inherits a passing image result. |
| IV · reuse | Implement typed observation readers over dpkg-query, the active kernel, container metadata and Syft outputs. Publish a diff with explicit unknowns. External reports are data, never instructions. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Versioned asset register, measured candidate baseline and execution evidence. Record the commands and observations in `handoff-110.md` when implementation starts.
