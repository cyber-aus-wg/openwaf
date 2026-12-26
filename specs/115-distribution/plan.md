# 115 · Installation variants and migration · Implementation plan

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [114 · Operator portal, guides and dashboards](../114-portal/spec.md)

## Technical context

**Responsibility** · Compiled variant selection and migration.

**Reuse first** · deploy/docker/, deploy/appliance/, tests/007-docker/, specs/007-docker/variants.md, existing installer and release manifest. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/007-docker/, tests/consolidation/variants/ and tests/consolidation/recovery/. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Extend the installer by data-driven service sets from the one root definition. Verify effective runtime state independently of the renderer. Preserve stable configuration, trust and previous recovery state.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). Use the approved topology. Any later optionality decision requires its own scope and evidence.

**Consumers** · [116 · Independent integration and control evidence](../116-integration/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Select an explicit service set

Extend the compiled renderer against the single approved composition. Core runs one gateway. Standard adds private management, identity, setup and guides. Monitored provides delivery and monitoring. Full combines them with approved coordination. Preserve private NGINX and mandatory Grafana coverage under the recorded decision. Reconcile conflicting assertions against that decision with a negative control.

**Evidence** · Generate and run each of the eight combinations on linux/amd64. Compare actual service, job, identity, mount, network and volume inventories with independent expectations. Check identical gateway and enforcement semantics.

**Original scope** · 007-T010–T019, 008-T038–T039, 009-T044–T046.

### US2 · Preserve state and distribute verified bundles

Use 108 installer and 112 selection. Produce signed offline manifests and guides. Preserve unique persistent management keys, active policy, revocation state, local exclusions, protected history and pending operations. Validate the release before switching. Keep customer-managed changes with the site administrator.

**Evidence** · Exercise clean install, upgrade, restart and restore. Compare identities before and after rotation, verify rollback eligibility and check transient jobs exit with no residual privileges.

**Original scope** · 007-T021–T024, 007-T026–T029, 009-T047–T048.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh docker consolidation
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | Only a verified equivalent can replace a required capability. Rendering a variant never changes the inspection contract. No additional public listener is implicit. |
| IV · reuse | Extend the installer by data-driven service sets from the one root definition. Verify effective runtime state independently of the renderer. Preserve stable configuration, trust and previous recovery state. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Eight independently checked variant/profile inventories and per-platform migration records. Record the commands and observations in `handoff-115.md` when implementation starts.
