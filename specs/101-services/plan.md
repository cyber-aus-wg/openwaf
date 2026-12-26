# 101 · Shared operations and durable drafts · Implementation plan

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

## Technical context

**Responsibility** · Services, scoped draft store and activation client.

**Reuse first** · src/CyberAus.OpenWAF/Setup/, src/CyberAus.OpenWAF.Services/, SetupActivation.cs, FileActivationHost.cs. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/administration/CyberAus.OpenWAF.Tests/Setup. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Keep models in the root. Place testable decisions in Services, adapters in Infrastructure or the narrowest existing provider. Use a real disposable directory and process lock for restart and racing saves.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). Do not require a completed gateway, identity or API. A recording host cannot certify deployment.

**Consumers** · [106 · Host isolation and activation](../106-host/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Save and resume a scoped draft

Keep draft projections portable. Move service decisions from Setup to Services and file IO to the infrastructure boundary without changing stored field names. Exercise create, find, list as supported, conditional save, discard, explicit rebase and reopen against the same repository contract and real protected temporary storage. Reject rate, burst and exception settings with NOT_OFFERED on save and projection. Mask references in change summaries. Rebase increments the version and invalidates earlier validation.

**Evidence** · Start a new process after each write and check owner, revision, saved fields and file permissions. Competing writes have one winner. Save alone never rebases.

**Original scope** · 006-T005–T007.

### US2 · Dispatch exactly once

Test the existing activation state machine with a controlled clock and recording ports. Check grants, lock, re-read, compare, deduplicate, validate, journal, submit, observe, audit and unlock in order. Reuse one service for API and CLI. Separate business decisions from physical restoration. Preserve Pending or Indeterminate until host facts are coherent. Inject cancellation after each durable write.

**Evidence** · Reopen the journal, replay identical and conflicting requests and verify exactly one submission, no protected calls on refusal, terminal-state stability and a correlated redacted audit record. Use contract doubles here and the real channel at 106–109.

**Original scope** · 006-T041–T042, 009-T024–T026.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh contracts wizard
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | Persist intent before an irreversible effect. Validate caller scope at the destination. A timeout or an old status snapshot cannot prove a failed switch. |
| IV · reuse | Keep models in the root. Place testable decisions in Services, adapters in Infrastructure or the narrowest existing provider. Use a real disposable directory and process lock for restart and racing saves. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Draft provider contract, operation call traces and restart evidence. Record the commands and observations in `handoff-101.md` when implementation starts.
