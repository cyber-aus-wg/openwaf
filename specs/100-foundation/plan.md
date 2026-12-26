# 100 · Compiled foundation · Implementation plan

**MVP · 25 December 2026 · Planned**

**Requires** · None

## Technical context

**Responsibility** · Root models, service ports, CLI composition and repository tests.

**Reuse first** · CyberAus.OpenWAF.slnx, src/Directory.Build.props, src/CyberAus.OpenWAF, schemas/, tests/fixtures/, tests/contracts/. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/administration/CyberAus.OpenWAF.Tests. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Preserve the six existing source projects. Add an explicit portable target only after mapping current .NET 10 dependencies. Isolate host-only code before retargeting. Keep CLI, xUnit, API and browser hosts on .NET 10.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). The project reference report, typed fixture results, restart and actual image observations replace a registration-only baseline.

**Consumers** · [101 · Shared operations and durable drafts](../101-services/spec.md), [102 · Gateway and site validation](../102-gateway/spec.md), [103 · Private sign-in and grants](../103-identity/spec.md), [104 · Local evidence and protected delivery](../104-events/spec.md), [105 · Backup and restore engine](../105-recovery/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Retire the old execution queues

Start in the existing xUnit project. Load specs/features.json, the migration CSVs and the solution. Verify all 18 folders, 458 source keys, 107 product requirements, 121 cases and the 30 work orders. Test graph reachability, release order and a project cycle. Keep the existing repository gates in place while porting planning checks to C#. Compare every archived line and historical checkbox with the source revision. Reconcile local progress, record the superseded queues in NOTES.md and CHANGELOG.md and reject stale feature pointers. Keep existing links valid until all fixture and control consumers have migrated.

**Evidence** · Run the checks on a clean extraction and a disposable copy per mutation. A source tick never closes the new task.

**Original scope** · 006-T001, 007-T001, 008-T001, 009-T001–T002.

### US2 · Freeze the public contracts

Reconcile the schema catalogue and three activation documents with real serializers. Put portable records, enums and validation in CyberAus.OpenWAF. Freeze JSON field names, absent versus null semantics and independent positive and negative examples. Apply portable Data Annotations and execute them recursively. Preserve opaque string IDs and stable digests. Follow the accepted setup contract for site 1.0.0. Distinguish activeRevision null (unavailable), "none" (no site) and a revision without the matching activeSite (unavailable). Keep certificate choices and application profile out of site. Check every message, event and handler input with System.Text.Json round trips.

**Evidence** · Compare parsed documents and error locations in the portable reader and current importers. Publish expected outcomes independently. Defer real host joins to 109 and full CLI/API parity to 113.

**Original scope** · 001-T001–T003, 001-T044, 002-T001–T003, 003-T001–T003, 004-T001–T003, 005-T001–T003, 006-T002–T004, 007-T002, 008-T003, 008-T005–T006, 009-T022–T023.

### US3 · Prove the service and storage boundaries

Declare the consumer interfaces for time, identity, grants, state, host operations, recovery and evidence. Define supported lookup, save, concurrency and delete capabilities. Test a small settings store through its contract and a real disposable file provider. Keep production draft ownership and operation persistence with 101. Prove services resolve via registration extensions and validate typed Options at startup.

**Evidence** · Repeat contract tests against the file provider after closing the process. Confirm unsupported capabilities return an explicit result and no secret material appears in the saved document.

### US4 · Publish a working CLI and reproducible baseline

Keep the CLI executable name openwaf. Wire Generic Host, DI, structured logging, cancellation, tracing, metrics, CommandLineParser and Spectre.Console. Preserve machine output on stdout and errors on stderr. Restore locked inputs, build once, test and publish the same configuration. Reproduce the pinned gateway image startup, TLS, policy failure and listener checks using its existing isolated fixture. Verify no server implementation reaches WASM.

**Evidence** · Run the published CLI in a separate process and inspect exit codes and redaction. Record solution and package versions, published digests and the packaged gateway evidence. No later application assembly is required to implement a future operation.

**Original scope** · 001-T004, 002-T004, 003-T004, 004-T004, 005-T004, 009-T004.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh repository contracts gateway
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | Only contract-level approval is possible here. A signed policy, an operator-approved site edit and observed state have distinct identities. No executable may treat a contract fixture as proof of a running service. |
| IV · reuse | Preserve the six existing source projects. Add an explicit portable target only after mapping current .NET 10 dependencies. Isolate host-only code before retargeting. Keep CLI, xUnit, API and browser hosts on .NET 10. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Versioned example corpus, dependency report, CLI startup transcript, digest inventory and packaged-image observations. Record the commands and observations in `handoff-100.md` when implementation starts.
