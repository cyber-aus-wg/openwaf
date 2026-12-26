# 112 · Maintenance and release eligibility · Implementation plan

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [110 · Inventory and execution trust](../110-inventory/spec.md)

## Technical context

**Responsibility** · Maintenance operations, release selection and host integration.

**Reuse first** · tools/maintenance/, deploy/maintenance/, tests/maintenance/activation/, tests/release/. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/maintenance/ and tests/release/. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Use controlled UTC time in unit tests. Install compiled one-shot operations through the existing timer owner. Reconcile interrupted state with the host and re-read what booted.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). Use a real isolated candidate for changes. Site-wide automatic enablement remains conditional on independent recovery.

**Consumers** · [113 · Rule lifecycle and transport parity](../113-rules/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Assess coverage and deadlines

Port advisory and assessment logic to the compiled operations. Feed real 110 inventory into VUL-10 then VUL-11 and VUL-12. Refresh advisories every six hours, mark coverage incomplete at 24 hours or sooner on invalidity, assess every 12 hours and on change or remediation. Anchor deadlines to vendor release in UTC.

**Evidence** · Use a controlled clock for 48-hour, 14-day and calendar-month boundaries, leap days and stale inputs. Compare results to independently calculated dates. Retain prior unresolved findings.

**Original scope** · 005-T005–T006, 005-T022–T024, 005-T028–T030, 005-T034–T036.

### US2 · Select and activate one eligible release

Implement selection and activation in compiled Services. Use 106 for privileged actions, 105 for restoration and the tested policy validator. Preserve 15-minute checks, six-hour APT metadata refresh, scheduled security windows and urgent remediation. Apply OS-10 and APP-10 before VUL-13. Persist phases and reconcile before retry. Keep unattended changes conditional on actual custody and restore proof.

**Evidence** · Inject interruption at each transition with isolated signed fixtures. Compare kernel, loaded release, image, configuration, site decisions, granted access and rollback state after a restart. Verify customer-host only imports owner evidence.

**Original scope** · 005-T013–T016, 005-T040–T048.

### US3 · Prepare the release evidence model

Reuse the release schema and inventory. Bind commit, supported platform, packages, image and policy digests, configuration, guides, recovery assets, dependency locks, provenance and licence evidence. Use fixture approval records for the preparation tests. Leave actual final approval to 117.

**Evidence** · Run matching positive and negative manifest fixtures through both entry points. Detect missing independent evidence even where the presented manifest is internally consistent.

**Original scope** · 005-T018–T020.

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
| II, III and V · authority | Coverage follows the observed running version. A download, mitigation rule or scheduled reboot cannot close a finding. An approved rollback must still be eligible today. |
| IV · reuse | Use controlled UTC time in unit tests. Install compiled one-shot operations through the existing timer owner. Reconcile interrupted state with the host and re-read what booted. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Compiled checks, deadline calculations, candidate selection and recovery-tested release coordination. Record the commands and observations in `handoff-112.md` when implementation starts.
