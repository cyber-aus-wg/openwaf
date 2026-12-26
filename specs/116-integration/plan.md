# 116 · Independent integration and control evidence · Implementation plan

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [115 · Installation variants and migration](../115-distribution/spec.md)

## Technical context

**Responsibility** · Independent verification, load comparisons and control reconciliation.

**Reuse first** · tests/verification/, tests/protection/, tests/006-wizard/live/, tests/consolidation/, specs/acceptance.md and specs/control-matrix.json. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/CyberAus.OpenWAF.IntegrationTests and existing independent rigs. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Run compiled observers outside shipped images, with pinned comparison tools. A collector never generates its own reference expectations. Record positive, adverse and incomplete fixtures.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). The tested input is a candidate, not a promoted release. 117 uses these results if digests still match.

**Consumers** · [117 · Final candidate and promotion](../117-release/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Verify application equivalence with independent evidence

Replace the old equivalence verdict with compiled tests over known good, bad and incomplete observations. Use one controlled IIS reference, the approved independent observer, legitimate corpus, pinned go-ftw suite and matched k6 workload. Observe actual loaded digests through eligible and rejected rule changes and restart. Keep the reference and test tools outside the appliance.

**Evidence** · Record operation-specific outcomes, false positives, p50/p95/p99, throughput, errors, CPU, memory and six-hour soak. Compare against the frozen baseline in the adverse direction for each metric. No measure may be more than 10 per cent worse and memory growth must be under 5 per cent during the six-hour soak. Require a genuine 1, 0, 1 control proof. List unsupported cases.

**Original scope** · 002-T009, 002-T014–T019, 002-T021, 002-T024, 009-T019–T021.

### US2 · Join all operating paths

For every 116 row in specs/case-map.csv, name the platform, profile, observer, fixture, exact build and controlling requirement. Run each assigned scenario with live producers and consumers on its intended boundary. Include the live wizard, restore, reconcile and variant suites. Prove CLI, private HTTP and UI parity, supported failure behaviour, reboot, independent custody and direct-origin isolation. Publish actual steps for the supported profiles. Capture operator results separately.

**Evidence** · Reconcile every applicable case against the same candidate and recorded environment. Require real commissioned observations for site claims. Retain failed and inconclusive results with owners and next checks.

**Original scope** · 001-T008, 001-T012, 001-T015, 001-T035, 003-T009, 003-T014, 003-T018, 003-T050, 004-T008, 004-T012, 004-T017, 004-T034, 005-T008, 005-T012, 005-T017, 005-T021, 005-T050, 006-T053–T054, 007-T009, 007-T020, 007-T025, 007-T030–T031, 008-T011, 008-T022, 008-T029, 008-T042, 008-T045–T046, 009-T014, 009-T033, 009-T043, 009-T051–T052, 009-T054.

### US3 · Reconcile controls without overclaiming

Consume all 30 work orders and the inherited control crosswalks. Reconcile the 107 baseline statements for each profile and asset. Bind actual identity, collection time, operator, trigger and exception to the result. Prove equivalent local and CI decisions. Supply evidence to 117 without waiting for its release decision.

**Evidence** · Mutate each evidence category independently. Preserve ownership, original deadlines and failures. Leave unsupported and unverified site claims visible. No deployment-wide maturity claim is inferred from the build.

**Original scope** · 001-T036, 002-T025, 003-T051, 004-T035, 005-T052, 006-T055, 007-T032, 008-T047–T048, 009-T049–T050, 009-T053.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh verification protection consolidation
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | No observer can grade itself. A missing mandatory observation prevents a passing verdict. Keep synthetic proof separate from real-policy measurements and customer evidence. |
| IV · reuse | Run compiled observers outside shipped images, with pinned comparison tools. A collector never generates its own reference expectations. Record positive, adverse and incomplete fixtures. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Cross-profile comparison, performance results, evidence completeness matrix and open site obligations. Record the commands and observations in `handoff-116.md` when implementation starts.
