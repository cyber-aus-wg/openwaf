# 113 · Rule lifecycle and transport parity · Implementation plan

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [111 · Access, audit and recovery assurance](../111-assurance/spec.md), [112 · Maintenance and release eligibility](../112-maintenance/spec.md)

## Technical context

**Responsibility** · Rule provider, release coordinator, private API and CLI.

**Reuse first** · tools/maintenance/rule_updates/, deploy/gateway/upstream/, src/CyberAus.OpenWAF.Services/, src/CyberAus.OpenWAF.Cli/, src/CyberAus.OpenWAF.Api/. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/maintenance/rule_updates/, tests/administration/CyberAus.OpenWAF.Tests/ and tests/consolidation/schedule/. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Use typed HTTP clients, official verification tools and independent signing authority. Keep the rule tree isolated from writable local policy. No update provider holds a signing key.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). Use 112 for selection and 106 for physical switching. Exercise the backend with clients before connecting the private UI.

**Consumers** · [114 · Operator portal, guides and dashboards](../114-portal/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Select and stage authenticated content

Port discovery and controlled staging to C# with HttpClientFactory, bounded work and cancellation. Use the official release catalogue and established signature verifier with the approved full fingerprint. Current remains manual. Preserve the six-hour refresh and 15-minute policy check. Bound the official archive to four times the current archive and the request to 120 seconds. Back off up to six hours. Observe the approved LTS end date of 2027-07-01. Apply approved limits, local exclusions, version compatibility and a second signed release decision. Run pinned regression fixtures before eligibility.

**Evidence** · Compare online and offline candidate identities, immutable inputs and pending approval outcomes. Confirm failure leaves served files, local rules and active policy unchanged.

**Original scope** · 008-T002, 008-T004, 008-T007–T008, 008-T012–T021.

### US2 · Activate, observe and recover

Call the 112 coordinator under the shared lock. Recheck freshness and grants, observe the active digest, verify the same gateway image, restore an eligible combination or isolate. Retain three prior verified revisions by default and protect referenced recovery assets. Report failures through the existing delivery path. Keep underlying patch obligations open.

**Evidence** · Restart at each boundary and reconcile once. Verify loaded rule identity, preservation of image digest, prior eligibility, receipt counts and the audit timeline. Exercise rejection and safe cleanup.

**Original scope** · 008-T023–T028, 008-T040–T041, 008-T043–T044.

### US3 · Share CLI and API operations

Test the compiled CLI first. Bind configure, validate, rule checks and updates, certificate renewal, backup, restore, diagnostics and status to the supported operation set. Test the permitted HTTP subset via the private host. Map both transports to typed outcomes, cancellation and current principal scope. Preserve 107 draft semantics.

**Evidence** · Compare real process and HTTP results, exact destination invocations, identity, error category, audit correlation, revision and retry outcome. Host-only backup and restore remain outside the HTTP surface.

**Original scope** · 008-T030–T033, 009-T027–T030.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh rules maintenance
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | Source authentication and permission to activate are separate decisions. Preserve local content. All paths use one active writer and one durable scheduler state. |
| IV · reuse | Use typed HTTP clients, official verification tools and independent signing authority. Keep the rule tree isolated from writable local policy. No update provider holds a signing key. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Compiled rule workflow, CLI and private HTTP parity report, digest and recovery observations. Record the commands and observations in `handoff-113.md` when implementation starts.
