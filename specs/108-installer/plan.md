# 108 · Compiled installer and appliance assembly · Implementation plan

**MVP · 25 December 2026 · Planned**

**Requires** · [104 · Local evidence and protected delivery](../104-events/spec.md), [105 · Backup and restore engine](../105-recovery/spec.md), [107 · Setup API and operator sequence](../107-setup/spec.md)

## Technical context

**Responsibility** · Installer executable, runtime assembly, root Compose and bindings.

**Reuse first** · compose.yaml, deploy/appliance/compose.bindings.yaml, deploy/setup/compose.yaml, deploy/debian/install_appliance.py, deploy/docker/openwaf_docker.py, tools/build-images.sh. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/appliance/composition/, tests/appliance/us2/, tests/007-docker/ and tests/consolidation/publish/. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Use compiled preflight and assembly commands. Assemble published outputs by digest. Inspect manifests, mount modes, network policy and units. Keep the host worker outside all service containers.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). The renderer consumes fragments. It never waits for Standard, Monitored, Full or automatic updates. No released binary may depend on a developer checkout.

**Consumers** · [109 · Installed appliance proof](../109-mvp-proof/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Publish once and admit only runtime inputs

Repair the isolated build fixture first. Use the .NET publish outputs for each role. Generate WASM and guides outside the runtime build. Bind input digests and provenance to the manifest. Inspect the actual submitted context and all inherited and deleted OCI layers, nested archives, runtime mounts and startup commands. Reject SDKs, mutable application scripts, source, test keys and unexpected payloads.

**Evidence** · Assemble on an isolated builder with the approved export only, no checkout or build network. Compare binary digests after extraction from the image. Record third-party entrypoints separately and confirm no runtime source mounts.

**Original scope** · 009-T007–T013.

### US2 · Render and install a declared profile

Port the installer and renderer to CyberAus.OpenWAF.Installer with host-only adapters. Validate public and management addresses, permissions, Docker capabilities and approved health paths. Core renders one running gateway with verified external equivalents. Separately assemble the private Debian demonstration with identity, setup image and dedicated mailbox, grant watcher, protected producers, backup and the policy and refresh timers. Ensure all scheduled commands resolve to compiled outputs.

**Evidence** · Install through the published executable on disposable Debian 13. Verify actual Compose state, unit destinations, reboot health, minimum mounts, UID permissions, approved origin access and a repeat install without key loss. Where the activation service is absent the API returns unavailable.

**Original scope** · 001-T007, 001-T047, 007-T003–T008.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh appliance docker consolidation
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | Only this integrator edits root Compose and host bindings. The gateway-only Core distribution and the Debian demonstration with private services have distinct inventories. |
| IV · reuse | Use compiled preflight and assembly commands. Assemble published outputs by digest. Inspect manifests, mount modes, network policy and units. Keep the host worker outside all service containers. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Published installer, tested runtime-only export, deterministic service manifests and fresh installation transcript. Record the commands and observations in `handoff-108.md` when implementation starts.
