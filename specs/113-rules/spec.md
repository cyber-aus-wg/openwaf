# 113 · Rule lifecycle and transport parity

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [111 · Access, audit and recovery assurance](../111-assurance/spec.md), [112 · Maintenance and release eligibility](../112-maintenance/spec.md)

## Problem and scope

An administrator needs updates without replacing the gateway image, losing local policy or bypassing independent release approval. Source authentication and permission to activate are separate decisions. Preserve local content. All paths use one active writer and one durable scheduler state.

**Information exchanged** · Provider, channel, settings, catalogue, signed upstream bytes, compatible release, candidate digest, rule revision and activation record.

**Limit** · Use 112 for selection and 106 for physical switching. Exercise the backend with clients before connecting the private UI.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Select and stage authenticated content · P1

**OW-113-01** · An operator can evaluate Stable on the approved CRS 4.25.x LTS line online or from an approved offline import.

**Adverse case** · A missing signer decision, unsupported channel, conflicting local file, stale approval or unverified byte sequence cannot reach activation.

**Independent acceptance** · Compare online and offline candidate identities, immutable inputs and pending approval outcomes. Confirm failure leaves served files, local rules and active policy unchanged.

**Inherited obligations** · FR-008-02, FR-008-04, FR-008-05, FR-008-06, FR-008-07, FR-008-08.

### US2 · Activate, observe and recover · P2

**OW-113-02** · An authorised operation produces one observed rule change and a corresponding audit record.

**Adverse case** · A collision with scheduled work, failed post-switch observation or interrupted service cannot silently report success.

**Independent acceptance** · Restart at each boundary and reconcile once. Verify loaded rule identity, preservation of image digest, prior eligibility, receipt counts and the audit timeline. Exercise rejection and safe cleanup.

**Inherited obligations** · FR-008-09, FR-008-10, FR-008-11, FR-008-15, FR-008-16.

### US3 · Share CLI and API operations · P2

**OW-113-03** · Equivalent authorised CLI and private API requests reach the same operation and return corresponding results.

**Adverse case** · Expired grants, unsupported variant or changed idempotency content must be refused before privileged work. Host-only commands remain host-only.

**Independent acceptance** · Compare real process and HTTP results, exact destination invocations, identity, error category, audit correlation, revision and retry outcome. Host-only backup and restore remain outside the HTTP surface.

**Inherited obligations** · FR-008-12, FR-009-10.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-008-02 | Default to automatic Stable on the approved CRS 4.25.x LTS line, subject to recovery and approval gates. Manual requires explicit activation. Current needs approved compatibility. Support a separate disconnected setting. LTS end date of the approved line: 2027-07-01, the earliest date consistent with "Q3 2027", until upstream publishes an exact date (review.md H-13). Current stays manual only. | RULE-02 |
| FR-008-04 | Fetch exact release bytes and detached signature from approved sources using verified HTTPS. Import offline through the same verifier. Verify against independently provisioned provider trust. Source: only the official CRS project release listing and release archive on its hosting platform; redirects only to that platform's release-asset host (review.md Q9a). The signer fingerprint is confirmed by a person from two independent channels, once and at each rollover; a rollover is never accepted automatically. | RULE-04 |
| FR-008-05 | Stage outside live directories under an unprivileged identity with bounded resources. Accept only expected regular files and approved content. Never execute provider scripts. Bounds: four times the measured current approved release archive for bytes, entry count and expanded size, and 120 seconds (review.md Q9b). | RULE-05 |
| FR-008-06 | Compose upstream rules with the pinned engine, approved inbound policy, optional approved layers, local rules and exclusions. Preserve their independent owners and existing 002 order. | RULE-06 |
| FR-008-07 | Require a separate valid 005 signed manifest binding the complete candidate, release identity, compatibility, base revision and eligibility. Preserve anti-replay state. | RULE-07 |
| FR-008-08 | Run 002 full configuration checks, pinned compatible go-ftw regressions and independent application tests before promotion on a representative isolated replica. | RULE-08 |
| FR-008-09 | Use 005 exclusive durable activation with current grants, trusted time, fresh approval, recovery proof and base revision checked under lock. Require one effective switch per operation. | RULE-09 |
| FR-008-10 | Verify the actual loaded revision and site behaviour after switching. Automatically recover to an eligible combination on failure and recheck. Reconcile after restart. | RULE-10 |
| FR-008-11 | Retain three prior verified rule revisions by default in addition to active state. Protect in-flight and recovery references. Recheck eligibility on use. | RULE-11 |
| FR-008-15 | Audit decisions, failures, recovery and freshness through 004. Enable failure notifications by default. Use protected local or external delivery when monitoring is absent. | RULE-15 |
| FR-008-16 | Preserve 005 vulnerability and deadline handling, scan final inputs and verify actual remediation. Record per-asset and per-profile evidence independently. | RULE-16 |
| FR-008-12 | Expose status and controlled actions through existing private management in Standard and Full and approved host tools in all variants. Keep the catalogue read-only. | RULE-12 |
| FR-009-10 | Provide a compiled CLI for all variants and thin Minimal API handlers for approved private operations only. Match structured results for equivalent authorised requests. | CON-10 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| RULE-02 | Mix maintenance releases, newer branches, previews, unsupported engine revisions, end-of-support and repeated identical versions. | Select only an eligible stable patch by version. Show unavailable or migration required where appropriate. Never jump branches automatically. |
| RULE-04 | Substitute bytes, signature, signing identity, expired or revoked key, unexpected redirect and truncated download. Compare identical valid online and offline bytes. | Reject before extraction on provenance failure. Record the signer and content digest for both successful paths. No trust bootstrap from the feed. |
| RULE-05 | Exercise unsafe member paths, links, duplicate destinations, excessive expansion, full storage and interrupted staging using inert fixtures. | No write outside staging or active-state change. Reject partial content, report the reason and clean up safely. |
| RULE-06 | Use two sites. Replace one provider collection, introduce an ID collision, orphaned exclusion and expired exception. Compare local content before and after. | Unrelated content remains identical. Reject unresolved references and collisions. Expiry remains effective. Never weaken mandatory blocking or enable unsupported directives. |
| RULE-07 | Offer authentic upstream bytes without approval, altered digest under the same tag, expired manifest, wrong platform and lower unapproved version. | Only the exact approved candidate proceeds. Hold authentic but unapproved content pending. Never use a signing key inside the updater. |
| RULE-08 | Supply invalid configuration, a harmless workflow newly blocked, missing regression evidence and a passing candidate. | Failed or missing mandatory evidence prevents publication. Capture expected and actual actions, rule IDs and origin receipts. Disclose unsupported cases. |
| RULE-09 | Race a wizard edit, timer, image change and repeated manual request. Remove recovery proof and revoke approval during staging. | Stale or unauthorised requests cause zero switches. Deduplicate matching requests. Require revalidation after a changed base. Never grant unattended authority implicitly. |
| RULE-10 | Interrupt before and after the switch and during recovery. Simulate wrong loaded digest, missing receipts and revoked predecessor. | Prove a control write, controlled denial and second control write with independent counts 1, 0, 1. If safe recovery is impossible isolate affected routes and alert. |
| RULE-11 | Install a fifth revision, exhaust storage, revoke a retained version and restore older state. | Remove only unreferenced surplus safely. Report blocked cleanup. No rollback to revoked content and no loss of independent backups. |
| RULE-15 | Disconnect the collector, fail validation and reconnect. Inspect the operator view and retained records. | Visible local failure, protected queued evidence, reconciled delivery and no secrets, request bodies or customer exclusions in notifications. |
| RULE-16 | Use stale scanner data, a changed candidate, missing host evidence and an unrelated unpatched application behind an updated gateway. | Block affected decisions, retain original deadlines and keep the application finding open. A rule cannot close a software patch obligation. |
| RULE-12 | Attempt direct public access, stale session, missing MFA, wrong role and unauthorised offline import. Compare host and API decisions. | Deny before effects. Valid authorised actions are correlated to one operation. No arbitrary provider URL or key input and no public management port. |
| CON-10 | Compare real CLI processes and HTTP requests for success, invalid input, conflict, denied access and interruption. Try a host-only operation over HTTP. | Both adapters use the same service implementation. Host-only actions remain unavailable remotely. Responses and diagnostics disclose no secrets. |

## Success criteria

**SC-113-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-113-02** · Hand over the following reproducible output to the next consumer. Compiled rule workflow, CLI and private HTTP parity report, digest and recovery observations.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
