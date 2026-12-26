# 109 · Installed appliance proof · Implementation plan

**MVP · 25 December 2026 · Planned**

**Requires** · [108 · Compiled installer and appliance assembly](../108-installer/spec.md)

## Technical context

**Responsibility** · Installed proof and independent evidence.

**Reuse first** · tests/appliance/host/, tests/verification/, tests/006-wizard/live/, tests/maintenance/us2/, docs/test-vm.md. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/CyberAus.OpenWAF.IntegrationTests and the disposable Debian rig. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Use compiled xUnit orchestration and a controlled reference origin separate from the product. Preserve original observations and record the correlation key used for each join.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). The disposable demonstration exercises the private management slice. It does not require a full commissioning or production-site decision.

**Consumers** · [110 · Inventory and execution trust](../110-inventory/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Prove the installed transaction path

Build the xUnit verdict fixtures before the installed run. Use the published 108 installer on a fresh VM. Confirm private sign-in and current grant, resume a draft, compare request, rule, dispatch, origin state and protected local event for each transaction. Exercise refused activation, interruption, previous revision restoration and absent service.

**Evidence** · Require independent receipt deltas 1, 0, 1 with the intended state changes, a named enforcing rule and zero middle dispatch. Repeat after restart and verify local access revocation. Record the actual installed identities and command transcript.

**Original scope** · 001-T048, 006-T045.

### US2 · Recover on a second host

Take a labelled backup through the installed job. With separate custody, restore to a reset VM. Recheck the actual version, current authorisations, origin restrictions, delivery and timer state. Keep automation disabled until recovery is proven. Classify the run as MVP evidence only.

**Evidence** · Repeat the full three-transaction proof after restoration and reconnect the private sign-in. Record recovery duration, age of restored state, remaining gaps and exact evidence references. No pilot, platform-wide or maturity verdict follows from this result.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh appliance verification
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | A fixture-only pass cannot certify an installed appliance. An unobserved denial stays inconclusive. A forbidden origin receipt is a failure even with missing evidence. |
| IV · reuse | Use compiled xUnit orchestration and a controlled reference origin separate from the product. Preserve original observations and record the correlation key used for each join. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Reproducible MVP evidence tied to one installed candidate and a second clean host. Record the commands and observations in `handoff-109.md` when implementation starts.
