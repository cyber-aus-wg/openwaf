# 106 · Host isolation and activation · Implementation plan

**MVP · 25 December 2026 · Planned**

**Requires** · [101 · Shared operations and durable drafts](../101-services/spec.md), [102 · Gateway and site validation](../102-gateway/spec.md)

## Technical context

**Responsibility** · Host Worker, privileged adapters and systemd definitions.

**Reuse first** · deploy/appliance/activation/, request_service.py, appliance_activator.py, deploy/debian/systemd/, proposed src/CyberAus.OpenWAF.Host/. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/appliance/us1/, tests/appliance/us2/ and tests/CyberAus.OpenWAF.IntegrationTests. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Keep the worker outside Docker. Separate durable submission from observation. Use a single mailbox writer and a single host activator. Port to a compatible status format or version it through 100 with a dual-reader transition.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). Observe host state rather than inferring it from file existence. 108 owns installer hooks. A timer check cannot activate an unapproved release.

**Consumers** · [107 · Setup API and operator sequence](../107-setup/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Admit only a verified route

Use a .NET Worker Service under systemd and host-only Infrastructure adapters. Port the current host admission decisions and retain Debian network configuration. Evaluate host input and forwarded paths separately with the agreed network matrix, enforce named interfaces and surface drift. Let 108 integrate the service fragment.

**Evidence** · Use independent peers on an isolated Debian host. Verify positive and negative controls on both families or prove disablement. Observe no premature admission across restart.

**Original scope** · 001-T005–T006, 001-T009–T011.

### US2 · Publish one coherent activation outcome

Port the host mailbox, exclusive lock, validation and reconciliation through the existing request, result and status formats. Bind observations to the operation and expected revision. Persist intent first. Write the candidate before atomically renaming the request. Restrict request creation to API identity 8060, with results read-only to the API. Refresh status on boot and after admission changes. Treat a missing or malformed signed limit as unavailable and verify the signed bounds again at the host. Validate the real candidate with 102. Preserve the previous release and inventory, restore only a currently eligible revision and actually verify recovery or isolation.

**Evidence** · Pause between result and status publication. Poll with the 101 service, restart either participant and confirm final convergence, zero duplicate effects and truthful RESTORED or isolated reporting. No fall-through from a missing observation.

**Original scope** · 001-T045–T046.

### US3 · Register safe scheduled commands

Replace interpreter entry points with published CLI commands for the 15-minute policy check and six-hour catalogue refresh. Reuse the existing systemd units, approved source configuration and durable operation state. Supply real read-only availability and local refresh checks now. Keep selection and unattended changes disabled until the later eligibility gates. Provide installation metadata to 108.

**Evidence** · Exercise the actual commands with a controlled feed, failure, restart and simulated clock. Missing input yields an unavailable result. Verify no duplicate scheduler, hidden privileged container or dependency on the future automatic updater.

**Original scope** · 005-T007, 008-T009–T010, 009-T031–T032.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh appliance
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | One host writer alone can switch or isolate a route. No application container receives Docker, restart or release authority. Delay in publishing status is not evidence of isolation. |
| IV · reuse | Keep the worker outside Docker. Separate durable submission from observation. Use a single mailbox writer and a single host activator. Port to a compatible status format or version it through 100 with a dual-reader transition. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Compiled host worker, activation mailbox contract, coherent status and unit definitions. Record the commands and observations in `handoff-106.md` when implementation starts.
