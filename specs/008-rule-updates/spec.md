# 008 · Rule updates

**Feature** `specs/008-rule-updates/` · CyberAus OpenWAF · Accepted, not implemented · MIT for original work

Operators need fresh rules without rebuilding the gateway, losing local tuning or risking an untested production change. Obtain free upstream OWASP Core Rule Set releases, verify their provenance, and submit complete candidates through existing protection and maintenance controls.

## Scope and assumptions

Use the 002 NGINX, ModSecurity-nginx and libModSecurity 3 baseline, existing inbound policy and approved 4.25.x LTS compatibility. Separate policy content updates from engine and OS upgrades. Preserve upstream licences and notices. The provider interface admits future independently trusted sources. Publishing CyberAus rules, distributing plugins, community reporting and automatic exception generation are outside this release. Do not depend on a new CyberAus cloud service.

## User stories and independent acceptance

Priority indicates sequencing. Every story is required for release.

### US1 · P1 · Discover a compatible release

An operator wants automatic protection without a gateway rebuild or paid feed.

**Independent test** — Use a fake clock and recorded release listings to select a supported patch among other branches, a preview and an older release.

**Given** a disposable deployment with the story prerequisites, **when** the following exercise runs — Round-trip supported fixtures. Submit unknown versions, missing trust references, invalid channel combinations and a second provider claiming CRS. **Then** Reject ambiguity before network or disk effects. A separately scoped fake provider works in tests only.

### US2 · P2 · Verify and stage one complete candidate

A maintainer must establish provenance and retain each site's intended behaviour.

**Independent test** — Use a test signer, offline media and two sites with distinct exclusions. Evaluate the candidate on a disposable replica without changing production.

**Given** a disposable deployment with the story prerequisites, **when** the following exercise runs — Substitute bytes, signature, signing identity, expired or revoked key, unexpected redirect and truncated download. Compare identical valid online and offline bytes. **Then** Reject before extraction on provenance failure. Record the signer and content digest for both successful paths. No trust bootstrap from the feed.

### US3 · P3 · Activate and recover safely

An installer needs unattended changes to survive failure and restart.

**Independent test** — Inject a failed health check and terminate the worker at each durable transition. Observe the recovered revision and real request receipts.

**Given** a disposable deployment with the story prerequisites, **when** the following exercise runs — Race a wizard edit, timer, image change and repeated manual request. Remove recovery proof and revoke approval during staging. **Then** Stale or unauthorised requests cause zero switches. Deduplicate matching requests. Require revalidation after a changed base. Never grant unattended authority implicitly.

### US4 · P3 · Operate every distribution

A customer needs usable controls and a reliable answer to which rules are active.

**Independent test** — Complete a check, failed update, retry and recovery from a browser or headless interface with the gateway still enforcing.

**Given** a disposable deployment with the story prerequisites, **when** the following exercise runs — Attempt direct public access, stale session, missing MFA, wrong role and unauthorised offline import. Compare host and API decisions. **Then** Deny before effects. Valid authorised actions are correlated to one operation. No arbitrary provider URL or key input and no public management port.

### US5 · P3 · Demonstrate release and site assurance

A release engineer must distinguish verified rules from outstanding host or site obligations.

**Independent test** — Remove a required report and replay stale evidence against another asset. Verify promotion and site assurance decisions independently.

**Given** a disposable deployment with the story prerequisites, **when** the following exercise runs — Use stale scanner data, a changed candidate, missing host evidence and an unrelated unpatched application behind an updated gateway. **Then** Block affected decisions, retain original deadlines and keep the application finding open. A rule cannot close a software patch obligation.

## Functional requirements

| Requirement | Story | Required behaviour | Case | Supporting work |
| --- | --- | --- | --- | --- |
| FR-008-01 | US1 | Version typed provider, settings, release, compatibility, candidate and operation records. Share portable validation with all callers. Enable only official OWASP CRS initially. | RULE-01 | [Inherited](plan.md#essential-eight) |
| FR-008-02 | US1 | Default to automatic Stable on the approved CRS 4.25.x LTS line, subject to recovery and approval gates. Manual requires explicit activation. Current needs approved compatibility. Support a separate disconnected setting. LTS end date of the approved line: 2027-07-01, the earliest date consistent with "Q3 2027", until upstream publishes an exact date (review.md H-13). Current stays manual only. | RULE-02 | [Inherited](plan.md#essential-eight) |
| FR-008-03 | US1 | Preserve 005 policy availability checks every 15 minutes online. Refresh the full source catalogue every six hours by default. Process a newly eligible release immediately through the gates. Retry: exponential backoff with jitter from one minute, capped at the six-hour check interval; honour a Retry-After reply. A failing source is never contacted more often than the cap allows (review.md H-13). | RULE-03 | [Inherited](plan.md#essential-eight) |
| FR-008-04 | US2 | Fetch exact release bytes and detached signature from approved sources using verified HTTPS. Import offline through the same verifier. Verify against independently provisioned provider trust. Source: only the official CRS project release listing and release archive on its hosting platform; redirects only to that platform's release-asset host (review.md Q9a). The signer fingerprint is confirmed by a person from two independent channels, once and at each rollover; a rollover is never accepted automatically. | RULE-04 | [Inherited](plan.md#essential-eight) |
| FR-008-05 | US2 | Stage outside live directories under an unprivileged identity with bounded resources. Accept only expected regular files and approved content. Never execute provider scripts. Bounds: four times the measured current approved release archive for bytes, entry count and expanded size, and 120 seconds (review.md Q9b). | RULE-05 | [Inherited](plan.md#essential-eight) |
| FR-008-06 | US2 | Compose upstream rules with the pinned engine, approved inbound policy, optional approved layers, local rules and exclusions. Preserve their independent owners and existing 002 order. | RULE-06 | [Inherited](plan.md#essential-eight) |
| FR-008-07 | US2 | Require a separate valid 005 signed manifest binding the complete candidate, release identity, compatibility, base revision and eligibility. Preserve anti-replay state. | RULE-07 | [Inherited](plan.md#essential-eight) |
| FR-008-08 | US2 | Run 002 full configuration checks, pinned compatible go-ftw regressions and independent application tests before promotion on a representative isolated replica. | RULE-08 | [Inherited](plan.md#essential-eight) |
| FR-008-09 | US3 | Use 005 exclusive durable activation with current grants, trusted time, fresh approval, recovery proof and base revision checked under lock. Require one effective switch per operation. | RULE-09 | [Inherited](plan.md#essential-eight) |
| FR-008-10 | US3 | Verify the actual loaded revision and site behaviour after switching. Automatically recover to an eligible combination on failure and recheck. Reconcile after restart. | RULE-10 | [Inherited](plan.md#essential-eight) |
| FR-008-11 | US3 | Retain three prior verified rule revisions by default in addition to active state. Protect in-flight and recovery references. Recheck eligibility on use. | RULE-11 | [Inherited](plan.md#essential-eight) |
| FR-008-12 | US4 | Expose status and controlled actions through existing private management in Standard and Full and approved host tools in all variants. Keep the catalogue read-only. | RULE-12 | [Inherited](plan.md#essential-eight) |
| FR-008-13 | US4 | Show settings, check now, review, import, apply, retry and eligible recovery. Show installed, available and pending versions separately with last check, last success and next action. | RULE-13 | [Inherited](plan.md#essential-eight) |
| FR-008-14 | US4 | Run 008 in Core, Standard, Monitored and Full on both host profiles. Keep Core to one steady gateway and use transient maintenance work. Keep the gateway image unchanged for compatible content updates. | RULE-14 | [Inherited](plan.md#essential-eight) |
| FR-008-15 | US4 | Audit decisions, failures, recovery and freshness through 004. Enable failure notifications by default. Use protected local or external delivery when monitoring is absent. | RULE-15 | [Inherited](plan.md#essential-eight) |
| FR-008-16 | US5 | Preserve 005 vulnerability and deadline handling, scan final inputs and verify actual remediation. Record per-asset and per-profile evidence independently. | RULE-16 | [Inherited](plan.md#essential-eight) |

## Edge cases and acceptance

Mandatory supplemental checks. Preserve existing shared gates.

| Case | Gate | Exercise | Expected observation | Requirement |
| --- | --- | --- | --- | --- |
| RULE-01 | Feature check | Round-trip supported fixtures. Submit unknown versions, missing trust references, invalid channel combinations and a second provider claiming CRS. | Reject ambiguity before network or disk effects. A separately scoped fake provider works in tests only. | FR-008-01 |
| RULE-02 | Feature check | Mix maintenance releases, newer branches, previews, unsupported engine revisions, end-of-support and repeated identical versions. | Select only an eligible stable patch by version. Show unavailable or migration required where appropriate. Never jump branches automatically. | FR-008-02 |
| RULE-03 | Feature check | Advance a controlled UTC clock across both intervals, missed checks, unchanged replies, rate limiting, timeout and restart. | No duplicate effect. Failure never advances last success or resets due times. Disconnected installations make no external calls and expose evidence age. | FR-008-03 |
| RULE-04 | Feature check | Substitute bytes, signature, signing identity, expired or revoked key, unexpected redirect and truncated download. Compare identical valid online and offline bytes. | Reject before extraction on provenance failure. Record the signer and content digest for both successful paths. No trust bootstrap from the feed. | FR-008-04 |
| RULE-05 | Feature check | Exercise unsafe member paths, links, duplicate destinations, excessive expansion, full storage and interrupted staging using inert fixtures. | No write outside staging or active-state change. Reject partial content, report the reason and clean up safely. | FR-008-05 |
| RULE-06 | Feature check | Use two sites. Replace one provider collection, introduce an ID collision, orphaned exclusion and expired exception. Compare local content before and after. | Unrelated content remains identical. Reject unresolved references and collisions. Expiry remains effective. Never weaken mandatory blocking or enable unsupported directives. | FR-008-06 |
| RULE-07 | Feature check | Offer authentic upstream bytes without approval, altered digest under the same tag, expired manifest, wrong platform and lower unapproved version. | Only the exact approved candidate proceeds. Hold authentic but unapproved content pending. Never use a signing key inside the updater. | FR-008-07 |
| RULE-08 | Feature check | Supply invalid configuration, a harmless workflow newly blocked, missing regression evidence and a passing candidate. | Failed or missing mandatory evidence prevents publication. Capture expected and actual actions, rule IDs and origin receipts. Disclose unsupported cases. | FR-008-08 |
| RULE-09 | Feature check | Race a wizard edit, timer, image change and repeated manual request. Remove recovery proof and revoke approval during staging. | Stale or unauthorised requests cause zero switches. Deduplicate matching requests. Require revalidation after a changed base. Never grant unattended authority implicitly. | FR-008-09 |
| RULE-10 | Feature check | Interrupt before and after the switch and during recovery. Simulate wrong loaded digest, missing receipts and revoked predecessor. | Prove a control write, controlled denial and second control write with independent counts 1, 0, 1. If safe recovery is impossible isolate affected routes and alert. | FR-008-10 |
| RULE-11 | Feature check | Install a fifth revision, exhaust storage, revoke a retained version and restore older state. | Remove only unreferenced surplus safely. Report blocked cleanup. No rollback to revoked content and no loss of independent backups. | FR-008-11 |
| RULE-12 | Feature check | Attempt direct public access, stale session, missing MFA, wrong role and unauthorised offline import. Compare host and API decisions. | Deny before effects. Valid authorised actions are correlated to one operation. No arbitrary provider URL or key input and no public management port. | FR-008-12 |
| RULE-13 | Feature check | Use Chromium with keyboard and phone layout. Reload mid-update, lose a response, retry and view an unavailable Current option. | Recover status by operation identity. Explain restrictions and next steps. Never report a downloaded or pending revision as active. | FR-008-13 |
| RULE-14 | Feature check | Inspect effective listeners, mounts, image identities and privileges. Stop the updater and management components independently. | Identical policy decisions across eight combinations, no added public listener or Docker socket. No interruption to eligible protection on update-source outage. | FR-008-14 |
| RULE-15 | Feature check | Disconnect the collector, fail validation and reconnect. Inspect the operator view and retained records. | Visible local failure, protected queued evidence, reconciled delivery and no secrets, request bodies or customer exclusions in notifications. | FR-008-15 |
| RULE-16 | Feature check | Use stale scanner data, a changed candidate, missing host evidence and an unrelated unpatched application behind an updated gateway. | Block affected decisions, retain original deadlines and keep the application finding open. A rule cannot close a software patch obligation. | FR-008-16 |

## Key entities

A provider has a scoped identity and independently managed trust references. Settings select channel, connection mode, cadence, notification and retention. A release identifies exact bytes and signer. A candidate binds release, local layers, engine, base revision and evidence. An operation records the durable decision and observed revision. Retained revisions are recovery inputs subject to current eligibility.

## Success criteria

- SC-008-01 — Discovery selects the eligible version in every positive fixture. Invalid inputs cause zero unauthorised downloads or mutations.
- SC-008-02 — Online and offline inputs with identical bytes and authority yield identical eligibility. No rejected fixture alters active state or local content.
- SC-008-03 — Each authorised change switches at most once. Every injected interruption converges to a proven effective revision or explicit isolation with evidence.
- SC-008-04 — All four variants on both profiles pass their applicable browser or headless tests. No compatible rule-only change requires an image rebuild.
- SC-008-05 — Every requirement traces to a failing test, passing result, task and review item. Expired, missing or mismatched mandatory evidence blocks the affected assurance decision.

[Principles](constitution-part.md) · [Plan](plan.md) · [Tasks](tasks.md) · [Checklist](checklist.md)
