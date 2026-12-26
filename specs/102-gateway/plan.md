# 102 · Gateway and site validation · Implementation plan

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

## Technical context

**Responsibility** · Gateway fragments and portable site validation.

**Reuse first** · deploy/gateway/, policies/gateway/, deploy/gateway/validation/activate.py, tests/protection/, tools/consolidation/hardening.py. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/protection/ and tests/consolidation/hardening/. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Keep enforcement native. C# owns decisions around candidate rendering and invokes the installed validator without a command shell. Preserve signed limits and approved host bindings.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). Use disposable gateway fixtures and an independent origin. The full reference application and changed rule corpus belong to 116.

**Consumers** · [106 · Host isolation and activation](../106-host/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Bind a site and preserve normal traffic

Keep the NGINX and CRS definitions. Port site parsing, canonicalisation, TLS checks and deterministic rendering to the root models and a bounded service adapter. Reuse the existing site fixtures, compare generated configuration semantically and validate both TLS legs with a controlled origin. Cover tenant separation and trusted forwarding fields.

**Evidence** · Compare a direct fixture and the gateway against the same isolated application state. Observe write counts and browser state, including a lost response and origin outage.

**Original scope** · 002-T005–T008, 002-T020.

### US2 · Validate and reject policy changes

Keep signed upstream staging separate from local edits. Port the decision logic to C# and delegate syntax checks to the installed components. Validate limits against signed defaults and maximums, refuse unsupported settings and retain local exclusions. Return a typed validation outcome to the host port. Keep detection-only operation on the replica.

**Evidence** · Compare allow, rejection and follow-up control receipts on a disposable gateway. Distinguish synthetic marker evidence from shipped policy measurements. Confirm no hidden release or Docker authority.

**Original scope** · 002-T010–T013, 002-T022.

### US3 · Qualify the runtime image

Select a digest-bound supported linux/amd64 image under the recorded support window. Reuse direct unprivileged NGINX startup, read-only mounts, dropped capabilities, bounded writable paths and the existing probe. Replace the structural-only checks with executable xUnit integration cases. Restore each isolated fault before the next case.

**Evidence** · Record real health transitions, effective identity and permissions, loaded module and rules, listener state and independent request observations before and after restart.

**Original scope** · 009-T015–T018.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh gateway protection
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | No uninspected fallback. Origin dispatch and business receipt are separate observations. Only the host may publish a validated change. |
| IV · reuse | Keep enforcement native. C# owns decisions around candidate rendering and invokes the installed validator without a command shell. Preserve signed limits and approved host bindings. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Reusable C# site validator, known gateway digest, approved fixture and independent decision records. Record the commands and observations in `handoff-102.md` when implementation starts.
