# 108 · Compiled installer and appliance assembly

**MVP · 25 December 2026 · Planned**

**Requires** · [104 · Local evidence and protected delivery](../104-events/spec.md), [105 · Backup and restore engine](../105-recovery/spec.md), [107 · Setup API and operator sequence](../107-setup/spec.md)

## Problem and scope

A second operator must reproduce the appliance using the installer without reconstructing a development rig by hand. Only this integrator edits root Compose and host bindings. The gateway-only Core distribution and the Debian demonstration with private services have distinct inventories.

**Information exchanged** · Deployment declaration, selected profile, runtime manifest, service fragment, unit, volume, binary digest, preflight result.

**Limit** · The renderer consumes fragments. It never waits for Standard, Monitored, Full or automatic updates. No released binary may depend on a developer checkout.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Publish once and admit only runtime inputs · P1

**OW-108-01** · A builder assembles the tested Linux binaries, images and static assets from a clean immutable export.

**Adverse case** · A missing Dockerfile fixture is a harness error. Reject missing publishes, mismatched platform or commit, unlisted inputs and disallowed content in earlier layers.

**Independent acceptance** · Assemble on an isolated builder with the approved export only, no checkout or build network. Compare binary digests after extraction from the image. Record third-party entrypoints separately and confirm no runtime source mounts.

**Inherited obligations** · FR-009-02, FR-009-03, FR-009-04.

### US2 · Render and install a declared profile · P2

**OW-108-02** · A fresh host can install the declared services and independently verify each required binding and readiness boundary.

**Adverse case** · Unsupported profile, missing image, missing secret reference or additional authority fails preflight before host changes.

**Independent acceptance** · Install through the published executable on disposable Debian 13. Verify actual Compose state, unit destinations, reboot health, minimum mounts, UID permissions, approved origin access and a repeat install without key loss. Where the activation service is absent the API returns unavailable.

**Inherited obligations** · FR-001-02, FR-007-01, FR-007-02, FR-007-03.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-009-02 | Compile and publish all OpenWAF executables, WASM assets and Hugo guides on a clean host or VM before Docker assembly. Keep build tools and test output outside exported products. | CON-02 |
| FR-009-03 | Generate a fresh allow-listed context per image. Admit only approved runtime files and minimal assembly metadata. No source checkout, build stage, remote fetch, shell installation or compiler execution in Docker. | CON-03 |
| FR-009-04 | Inspect all final and inherited OCI layers, metadata, nested payloads and runtime mounts for prohibited material. Preserve required notices and produce an SBOM per platform. | CON-04 |
| FR-001-02 | Assemble one project from digest-bound fragments. Remove defaults, restrict identities, mounts, capabilities, writable paths and resources. Isolate privileged host work. | HOST-01, NET-02 |
| FR-007-01 | Ship a Core bundle with exactly one steady-state public gateway. Supply a validated first-run configuration process without host build dependencies. | DCK-01 |
| FR-007-02 | Generate canonical site declarations using the same contract as 006. Support simple environment input or a YAML site list. Reject conflicting writers. | DCK-02 |
| FR-007-03 | Prove direct origin isolation, expected TLS identities, no uninspected forwarding and a bounded protected log path on every restart. | DCK-03 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| CON-02 | Withhold one publish result and offer a stale output from another commit or architecture. | Reject both before invoking Docker. The valid build can assemble with no checkout, SDK or build network available. |
| CON-03 | Inject an unlisted file, escaping link, extra context, remote ADD, hidden build stage or inherited ONBUILD trigger. | Fail before submitting the context. Capture the actual submitted inventory for the clean run and prove closure over approved inputs. |
| CON-04 | Seed inert source under an unrelated extension, an SDK in a deleted lower layer, source map, test key, debug symbol and opaque nested archive. | Detect each independently. Uninspectable content fails closed. A clean image starts without development dependencies or mounted source. |
| HOST-01 | Substitute an unexpected mount, default credential or runtime-socket exposure in an isolated candidate. | Reject each candidate. The clean deployment runs with distinct restricted identities and the declared writable paths. |
| NET-02 | Compare listeners, published container ports and approved paths before and after restart. | The public zone exposes only the declared frontend. Administration, metrics, fixture controls and runtime sockets remain restricted. |
| DCK-01 | Use a clean Docker host, an existing origin, one site declaration and mounted secret references. Repeat after removing an input. | Start only the gateway with expected image and policy. Missing trust, policy or hostname prevents exposure. |
| DCK-02 | Compare equivalent input from each source, then duplicate a hostname, mix sources and supply an unsupported option. | Equivalent effective settings and clear field errors. No silent merge, fallback or overwrite of existing operator changes. |
| DCK-03 | Use two independent peers and a healthy origin. Test allowed and denied paths, both address families and the restart window. | No forbidden origin access or transient bypass. Log gaps are reported. Missing site evidence blocks site acceptance. |

## Success criteria

**SC-108-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-108-02** · Hand over the following reproducible output to the next consumer. Published installer, tested runtime-only export, deterministic service manifests and fresh installation transcript.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
