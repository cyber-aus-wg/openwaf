# 106 · Host isolation and activation

**MVP · 25 December 2026 · Planned**

**Requires** · [101 · Shared operations and durable drafts](../101-services/spec.md), [102 · Gateway and site validation](../102-gateway/spec.md)

## Problem and scope

The host must apply an authorised site revision once, then report what the gateway actually serves even after a restart. One host writer alone can switch or isolate a route. No application container receives Docker, restart or release authority. Delay in publishing status is not evidence of isolation.

**Information exchanged** · Network matrix, expected revision, activation request, result, live status, durable journal, existing host timer.

**Limit** · Observe host state rather than inferring it from file existence. 108 owns installer hooks. A timer check cannot activate an unapproved release.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Admit only a verified route · P1

**OW-106-01** · A host operator can reconcile approved bindings with observed input and forwarding paths at boot and after a change.

**Adverse case** · A missing identity, unexpected listener, wrong family or gateway readiness failure leaves the route closed.

**Independent acceptance** · Use independent peers on an isolated Debian host. Verify positive and negative controls on both families or prove disablement. Observe no premature admission across restart.

**Inherited obligations** · FR-001-04, FR-001-05, FR-001-06.

### US2 · Publish one coherent activation outcome · P1

**OW-106-02** · An authorised request produces one durable operation outcome and a verified served revision.

**Adverse case** · Replay, interruption, conflicting payload and stale observations must not cause duplicate switching or false isolation.

**Independent acceptance** · Pause between result and status publication. Poll with the 101 service, restart either participant and confirm final convergence, zero duplicate effects and truthful RESTORED or isolated reporting. No fall-through from a missing observation.

**Inherited obligations** · FR-001-09.

### US3 · Register safe scheduled commands · P1

**OW-106-03** · An operator can inspect distinct policy and rule check cadences and tell whether the last job completed.

**Adverse case** · A manual operation overlapping a timer or a host restart must never produce two effective changes.

**Independent acceptance** · Exercise the actual commands with a controlled feed, failure, restart and simulated clock. Missing input yields an unavailable result. Verify no duplicate scheduler, hidden privileged container or dependency on the future automatic updater.

**Inherited obligations** · FR-009-11, FR-008-03.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-001-04 | Bind service TCP 443 to the approved public IP and internal TLS 8443. Permit TCP 80 only for explicit redirect. Bind management 443 separately or to loopback behind the approved tunnel. | NET-01, NET-02, RES-03 |
| FR-001-05 | Use Docker’s iptables backend and Debian iptables-nft and ip6tables-nft. Apply host input and DOCKER-USER forwarding restrictions. Verify actual paths, trusted sources and family disablement where applicable. Apply a mandatory access control profile to the Debian host with per-service confinement, and verify the effective confinement before enforcement. | NET-01, NET-02 |
| FR-001-06 | Reconcile effective configuration with the approved revision after restart and change. Admit traffic only after 002 readiness. Keep local management, protection and logging available without external connectivity. Report stale advisories. | RES-03, NET-05, HOST-03 |
| FR-001-09 | Accept setup activation requests through one host service. Take only a typed request (draft digest, expected revision, operation ID) and the candidate it names from a dedicated volume. Revalidate, activate at most once through the existing staged path and report the outcome. Grant no container host or runtime authority. | HOST-04 |
| FR-009-11 | Run scheduled maintenance using the compiled CLI through existing trusted host scheduling or approved transient jobs. Retain a single scheduler per responsibility. | CON-11 |
| FR-008-03 | Preserve 005 policy availability checks every 15 minutes online. Refresh the full source catalogue every six hours by default. Process a newly eligible release immediately through the gates. Retry: exponential backoff with jitter from one minute, capped at the six-hour check interval; honour a Retry-After reply. A failing source is never contacted more often than the cap allows (review.md H-13). | RULE-03 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| NET-01 | Run step 8 from the normal client and a separate authorised management location. Confirm the network policy decision. | Only declared paths work. A dead origin never counts as a successful restriction. |
| NET-02 | Compare listeners, published container ports and approved paths before and after restart. | The public zone exposes only the declared frontend. Administration, metrics, fixture controls and runtime sockets remain restricted. |
| RES-03 | Restart host and containers during ordinary traffic. | No public management exposure or startup interval with unprotected routing. Readiness follows active policy verification. |
| NET-05 | On a clean deployment disable outbound internet connectivity and voluntary sharing. | Approved local service, management and logging remain functional. No mandatory cloud registration. Stale update intelligence is reported. |
| HOST-03 | Compare the running baseline after an approved change, then simulate drift and a missed assessment using a controlled clock. | Schedule the change check, block unexplained drift and report stale evidence to the independent observer. |
| HOST-04 | Submit one valid request, then stale, altered, replayed, malformed, oversized and linked-path requests, interrupt the service mid-activation and remove it. | The valid request activates once. Every other request is refused with the active revision unchanged. Interruption ends admitted on a verified revision or isolated. Without the service nothing activates. |
| CON-11 | Overlap scheduled rule refresh with a manual action, terminate the job and restart the host. | Reconcile durable state before retry. One effective update, preserved cadence and no extra resident scheduler container, host socket or public port. |
| RULE-03 | Advance a controlled UTC clock across both intervals, missed checks, unchanged replies, rate limiting, timeout and restart. | No duplicate effect. Failure never advances last success or resets due times. Disconnected installations make no external calls and expose evidence age. |

## Success criteria

**SC-106-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-106-02** · Hand over the following reproducible output to the next consumer. Compiled host worker, activation mailbox contract, coherent status and unit definitions.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
