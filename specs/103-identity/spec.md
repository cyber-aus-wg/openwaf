# 103 · Private sign-in and grants

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

## Problem and scope

An operator needs a private sign-in path whose access ends when the grant ends, even if a link or earlier session survives. The destination owns the final decision. Bootstrap grants enrolment only. Restored data can never revive revoked access.

**Information exchanged** · Principal, access grant, approved target, approver, session, use timestamp, revocation record.

**Limit** · Fixture destinations exercise identity before 107. Real access to the installed host is a separate 109 decision.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Enrol and authenticate privately · P1

**OW-103-01** · A local administrator completes single-use enrolment and signs in using the configured Authelia factors.

**Adverse case** · Refuse public access, password-only access, repeated bootstrap, missing user verification and identity outages.

**Independent acceptance** · Use disposable identities and fresh Chromium contexts. Confirm authorised access, failed direct navigation, expiry and a closed protected route when the provider stops.

**Inherited obligations** · FR-003-01, FR-003-02.

### US2 · End a grant deterministically · P2

**OW-103-02** · A custodian can approve, use, withdraw and audit a scoped grant without restarting the gateway.

**Adverse case** · A suspended watcher, unapproved target, stale session, revoked role or restored older grant cannot confer protected access.

**Independent acceptance** · Check the same grant before and after revocation at the destination and after reopening its store. Export synthetic identity and access events for the local delivery contract.

**Inherited obligations** · FR-003-03.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-003-01 | Restrict the separate management service to the approved private address or approved loopback tunnel. Preserve private sign-in while protecting all other pages. Reject unapproved destinations. | PORT-03, PORT-04 |
| FR-003-02 | Require Authelia password plus verified WebAuthn and the approved group. Reject alternative factors and fail closed on unavailable identity. Verify sensitive customer access separately at its application. | IDENTITY-01, PORT-04 |
| FR-003-03 | Validate initial approval, active role, target, expiry and revocation. Separate administrator identities and rotate protected service and recovery credentials. | IDENTITY-01 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| PORT-03 | Exercise the approved management path, ordinary client path and management hostname on the public listener. Check both configured address families before and after restart. | Public and ordinary paths cannot serve the portal or admin interfaces. Only the authorised management path succeeds. |
| PORT-04 | Follow each native UI link with permitted and unprivileged identities, then access the destination directly. | Destination enforces permissions independently. Redirects and cookies remain scoped. No secrets or unapproved links appear in the site or logs. |
| IDENTITY-01 | Exercise a permitted WebAuthn login, deny a disabled factor and wrong role, revoke a running grant and stop Authelia in the replica. | No forbidden session survives. No client receives a protected page during an identity outage. Sign-in remains reachable on the private path after recovery. |

## Success criteria

**SC-103-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-103-02** · Hand over the following reproducible output to the next consumer. Identity configuration, revocation watcher contract and private listener fragment.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
