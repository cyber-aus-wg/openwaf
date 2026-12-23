# 001 · Appliance installation and isolation · Implementation plan

OpenWAF · 21 December 2026 · Platform engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

## First result

Install a stand-in gateway and private management service. Compare observed ports and routes to the approved matrix, restart and reconcile again.

## Design and interfaces

Compose the other teams’ service fragments. Apply Debian input rules and Docker forwarding controls at their actual enforcement points. Reconcile after boot, install, change, update and rollback. Provide a single host operation for the revision requested by 005. Keep traffic isolated while checking it.

**Proposed repository targets** — `compose.yaml` and `deploy/appliance/` for assembly, `deploy/debian/` for supplied host policy, `tools/inventory/` and `schemas/asset.schema.json` for observed state, `tests/appliance/` for network and restart tests.

**Inputs** — 005 supplies expected platform identity and release revision. 002 supplies policy readiness and public routes. 003 supplies the private binding. 004 supplies the event contract. Use stand-ins until each consumer is ready.

**Outputs** — Provide installed component snapshots to 003, asset IDs to the other owners, network and execution observations to 004, and staged, active or reverted state to 005.

**State and migration** — Observe packages, kernel, image digests, support dates and approved configuration. Store inventory snapshots against release and observation time. Keep site addresses, credential references and raw network evidence private.

## Selected components

| Component | Settings and responsibility |
| --- | --- |
| Debian 13, APT, unattended-upgrades and systemd | Use the managed host schedule above, signed origins, coordinated persistent timers, bounded lock retries and controlled reboots. Keep host maintenance outside application containers. |
| Docker Engine and the Docker Compose plugin | Use a single project, explicitly bound addresses and separate bridge networks for public and management services. Drop unnecessary privileges. Give application services no runtime socket. Assemble from pinned images. |
| Debian iptables-nft and ip6tables-nft with Docker's iptables backend | Use the nftables kernel facilities through the iptables compatibility tools. Filter host listeners on the input path and forwarded container traffic in the Docker-managed forwarding path using DOCKER-USER. Keep Docker's own filtering enabled. Verify actual packet paths, including published ports, both address families and restart. |
| fapolicyd and auditd | Use a file trust list generated from approved artefacts and SHA-256 integrity checks. Observe first on a replica, then enforce default-deny execution after host, interpreter, bind-mount and overlay tests. Collect execution and denial events with auditd. Record any uncovered path as a gap. |


## Configuration lifecycle

Use the versioned declaration and approved manifest as inputs. Keep site secrets behind protected references. Validate types, ranges, relationships and schema versions before staging. Reject conflicting or unsupported settings. Store observed state separately. A site change must preserve mandatory controls and pass the same validation as installation.

| Group | Input, default and restriction | Activation, migration and recovery |
| --- | --- | --- |
| Profile and release | Explicit managed Debian or container-only profile. Supply approved release and host evidence. | Validate before host work. A profile change needs a fresh inventory and commissioning. |
| Bindings and networks | Default deny. Require explicit service and private addresses, origin permissions, trusted peers and address families. | Recreate affected services while isolated. Reconcile after Docker and host restart. |
| Execution and storage | Only approved identities, mounts, file trust and resource ceilings. No permissive production fallback. | Refresh trust with packages, validate on replica and compare after activation. Revert together. |


## Implementation sequence

| Story | Requirement range | Build in this order | Verification |
| --- | --- | --- | --- |
| US1 | FR-001-01 to FR-001-03 | Implement the two installation profiles, independent expected inventory and host evidence boundary. Publish the component projection only after reconciliation. Assemble reviewed service fragments. Set explicit networks, validated bindings and least privileges. Compare the fully rendered output to policy before deployment. | SC-001-01 |
| US2 | FR-001-04 to FR-001-06 | Render the approved matrix for both packet paths. Enforce origin, device, DNS, update, log and management restrictions. Isolate the temporary comparison path from deployment configuration. Implement stage, validate, activate, inspect and eligible revert with the expected active revision. Tie readiness to the running policy, effective bindings and health checks. | SC-001-02 |
| US2 | FR-001-09 | Agree the request contract, observe the refusals fail, then add one host service that revalidates each request and activates through the existing staged path (T044 to T048). | HOST-04 |
| US3 | FR-001-07 to FR-001-08 | Connect the reviewed execution fixtures to the runtime and 004 collector. Preserve allowed and denied results for each location and record unsupported coverage separately. | SC-001-03 |


## Platform admission

On the managed profile, 001 owns the host operation and network rules. Let 005 select and authorise the release. On a customer host, inspect exported host, device and upstream firewall evidence. Never grant host privileges to the stack to fill a gap. Inspect effective mandatory access controls, read-only mounts, temporary writes and resource limits by service, plus the actual IPv4 and IPv6 input and forwarding paths. Confirm a disallowed flow at a healthy target with an independent peer.

Move from isolated to staged, then verified, then admitted. Record the expected predecessor, release, resolved configuration, actual listeners, service identity, policy digest and observed allow and denial. Repeat after recreation, reboot and rollback. If admission fails, keep affected routes closed and give 005 the failed observations. Verify direct management and origin denial during transitions as well as afterwards.

Use the directed paths in the shared acceptance document as the minimum test matrix. Include negative tests for drift, an address family accidentally restored, unexpected host management exposure, absent device evidence and a service accidentally published on all addresses.

## Integration and verification

Use pytest, Goss, Docker Compose, systemctl, journalctl, ss, dig, curl, OpenSSL, fapolicyd and auditd. Exercise both installation profiles with a deployment, an independent path policy, two inventory revisions and a customer report. Include a missing observation, an unexpected binding, a stale host record and an unapproved binary. Observe host sockets and effective forwarding from separate client, management and origin peers. Compare a fresh inventory and a customer evidence import after restart.

Apply the approved path matrix and compare actual installed identity, restart and execution results. Obtain the customer host and physical device evidence.

Record time, platform, actual revisions and result references against [each case](spec.md). Re-run affected checks after every correction. Apply the [shared evidence rules](../acceptance.md) and the [control assignments](../control-matrix.json).

## Constitution review

Assign one maintainer to root composition. 005 may request a new revision through the host interface. Only 001 may change the root bindings. The design is consistent with the supplied project conventions and [feature principles](constitution-part.md). Recheck against the checkout before implementation and after integration. A planned test provides no evidence of execution.

## Commissioning inputs

**NEEDS CLARIFICATION** — The site network administrator supplies addresses, address families, interfaces, resolver, time service, jump path and approved egress. The platform owner identifies supported platforms and execution-policy coverage. Block affected bindings or claims until proved.

Use synthetic values in isolated fixtures. Record actual decisions under site custody. Never copy a fixture address or trust relationship into an installation.
