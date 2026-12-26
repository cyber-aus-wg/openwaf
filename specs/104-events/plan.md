# 104 · Local evidence and protected delivery · Implementation plan

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

## Technical context

**Responsibility** · Telemetry executable and delivery fragments.

**Reuse first** · src/CyberAus.OpenWAF.Telemetry/, deploy/monitoring/, tests/monitoring/, schemas/event.schema.json. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/monitoring/ and tests/administration/CyberAus.OpenWAF.Tests. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Use isolated Generic Host compositions per mode. Bind typed queue limits, structured logs and counters. Reuse one digest with distinct service accounts. Validate the real receiver certificate.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). Consume versioned producer examples until the installed test. Do not require portal availability or introduce a new collector port.

**Consumers** · [108 · Compiled installer and appliance assembly](../108-installer/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Normalise and correlate events

Reuse the compiled Telemetry project. Define explicit adapter and exporter modes with mutually exclusive privileges. Port remaining Python parsing to typed C# readers with bounded processing. Replay existing gateway, access, identity, execution and maintenance samples. Record unsupported schema versions and source freshness.

**Evidence** · Start each role in its actual confinement. Demonstrate adapter network absence, exporter raw-volume absence and matching allow-listed records. Missing or conflicting role selection fails startup.

**Original scope** · 004-T005–T007, 009-T038–T040.

### US2 · Keep delivery truthful during outages

Keep rsyslog and authenticated TLS. Use isolated receiver fixtures, bounded durable queues, health and separate loss metrics. Exercise failure, restart, recovery and delivery-order rules while local collection continues. Publish producer installation requirements for the installer.

**Evidence** · Reconcile sender and receiver identities, counts, lost events, freshness and queue state on a disposable receiver. Customer endpoint evidence belongs to the later control exercise.

**Original scope** · 004-T009–T011.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh monitoring
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | Raw access is confined to the offline adapter. A networked exporter has no raw log access. Never infer an origin receipt from a gateway log. |
| IV · reuse | Use isolated Generic Host compositions per mode. Bind typed queue limits, structured logs and counters. Reuse one digest with distinct service accounts. Validate the real receiver certificate. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Compiled telemetry roles, service fragment, sanitised event examples and independent delivery receipts. Record the commands and observations in `handoff-104.md` when implementation starts.
