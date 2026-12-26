# 105 · Backup and restore engine · Implementation plan

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

## Technical context

**Responsibility** · Recovery use cases and provider adapters.

**Reuse first** · tools/recovery/, tools/maintenance/, tests/maintenance/us2/, existing restic job and recovery set schema. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/maintenance/us2/ and the proposed tests/CyberAus.OpenWAF.IntegrationTests. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Keep restic as the storage engine. The compiled command handles decisions, invocation and reporting with separate identities and typed results. Store manifests durably. Protect keys by reference.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). Exercise a real disposable repository first. Independent site custody and time objectives are assessed at 111.

**Consumers** · [108 · Compiled installer and appliance assembly](../108-installer/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Capture a consistent state

Reuse restic and the established recovery format. Port the coordinator into Services with a scoped file and process provider. Freeze the manifest, take a consistent identity database snapshot and reconcile policy, configuration and references. Test contract behaviours first and then real disposable restic storage under independent credentials.

**Evidence** · Restore the marked record to the expected side of the cut. Confirm exact members, captured revision and a diagnostic naming any missing member. Keep earlier sets readable.

**Original scope** · 005-T009–T010.

### US2 · Recover without granting stale access

Implement the compiled restore command, staging, integrity checks, revocation merge and reversible handoff to the activation port. Document independent custody, key recovery, restore sequence, timestamps and rollback. Use isolated storage here, leaving installed clean-host proof to 109.

**Evidence** · Interrupt each boundary, reopen the same set and verify no partial publication. Capture measured times without asserting a site recovery objective that has not been supplied.

**Original scope** · 005-T011.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh maintenance
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | Backup, prune and restore authority remain separate. Recovery rechecks present eligibility before publishing any state. |
| IV · reuse | Keep restic as the storage engine. The compiled command handles decisions, invocation and reporting with separate identities and typed results. Store manifests durably. Protect keys by reference. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Compiled export and restore operations, isolated repository receipts and recovery instructions. Record the commands and observations in `handoff-105.md` when implementation starts.
