# 111 · Access, audit and recovery assurance · Implementation plan

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [110 · Inventory and execution trust](../110-inventory/spec.md)

## Technical context

**Responsibility** · Access, recovery and incident work orders.

**Reuse first** · specs/control-matrix.json, deploy/identity/, deploy/monitoring/, tests/maintenance/us2/, tools/recovery/. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/administration/, tests/monitoring/ and tests/maintenance/. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Use capability-specific readers for existing issuer, collector and custody evidence. Reconcile current timestamps and reviewed identities. Retain the control owner, recheck rule and failure outcome.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). Only use 110 evidence and local procedures here. Later visualisation and automated updates consume the evidence.

**Consumers** · [113 · Rule lifecycle and transport parity](../113-rules/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Reconcile identities and endpoints

Exercise IAM-10 and END-10 before dependent MFA, restricted administration and client controls. Implement scoped evidence readers in C#, retaining external administration boundaries. Preserve per-asset support gaps and explicit responsibility for browser, PDF, macro and Office controls.

**Evidence** · Mutate one account, grant and endpoint record at a time. Check the affected work order, timestamp and remediation owner. Report real site inputs separately from fixture results.

**Original scope** · 003-T019–T048.

### US2 · Exercise audit and response ownership

Follow LOG-12, LOG-10 and LOG-11 before IR-10 and IR-11. Use the compiled event pipeline and an isolated receiver. Exercise escalation with controlled destinations. Keep notification and containment authority separate from the producer.

**Evidence** · Compare independently observed receipt and loss counts. Record response roles, incident timeline, preservation, recovery and recheck evidence. Defer dashboard presentation to 114.

**Original scope** · 004-T018–T032.

### US3 · Prove independent custody

Apply BAK-10, then BAK-11, then BAK-12 to 105 and 109 outputs. Rehearse a separately administered target and worker. Verify separate delete and prune custody, declared retention, approved RPO and RTO, clean restore and current privileges. Leave missing site values open.

**Evidence** · Compare measured data age and restore interval against approved values for each applicable site. Demonstrate that absent values prevent a site verdict without invalidating a genuine engineering observation.

**Original scope** · 005-T025–T027, 005-T031–T033, 005-T037–T039.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh monitoring administration maintenance
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | Site decisions remain with named custodians. No test-run identity, fixture or application result can establish estate-wide compliance. |
| IV · reuse | Use capability-specific readers for existing issuer, collector and custody evidence. Reconcile current timestamps and reviewed identities. Retain the control owner, recheck rule and failure outcome. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Evidence collection contracts, operating procedures, recovery exercise and per-site gap list. Record the commands and observations in `handoff-111.md` when implementation starts.
