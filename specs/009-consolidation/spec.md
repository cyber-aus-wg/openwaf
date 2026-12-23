# 009 · Consolidation

CyberAus OpenWAF · Accepted, not implemented · Root feature `specs/009-consolidation/` · Original work MIT

## Problem and intent

Separate toolchains, repeated operational logic and source-mounted runtime programs increase packaging and maintenance work. An operator should receive one tested protection engine, a consistent management experience and only the runtime files needed for the chosen deployment.

## Scope

Adopt Alpine for the common gateway. Publish first and assemble runtime-only images. Share CLI and API services, consolidate management where approved and reuse a compiled telemetry binary across isolated roles. Preserve the 006 wizard, 007 variants and 008 update contract. This feature does not replace the Debian host, merge public and private workloads, change identity providers, create a new cloud dependency or weaken recovery custody.

## User stories

### US1 · P1 · Assemble runtime-only releases

A release engineer can reproduce and inspect each runtime without granting Docker access to the checkout.

**Independent test** — Provide only a clean export and an approved local runtime base to an isolated assembler. Repeat with a forbidden file in a lower layer.

**Given** the approved baseline and isolated fixtures, **when** the operator completes that test, **then** the following must hold. Every supported image and platform has a matching manifest and layer report. All seeded prohibited contents block the build or release.

### US2 · P1 · Run the public gateway on Alpine

An operator can change the gateway base without changing the sites, WAF decisions or host distribution.

**Independent test** — Replay the same controlled business traffic against the previous digest and the Alpine candidate. Roll back to an eligible baseline.

**Given** the approved baseline and isolated fixtures, **when** the operator completes that test, **then** the following must hold. Every required workflow and enforcement test passes on the actual Alpine digest under existing runtime restrictions, with no unapproved performance regression.

### US3 · P1 · Use one implementation from CLI and API

Headless and browser operators can request the same authorised operation and obtain consistent decisions.

**Independent test** — Run equivalent requests through both real entry points with a recording destination and compare canonical results and side effects.

**Given** the approved baseline and isolated fixtures, **when** the operator completes that test, **then** the following must hold. Every overlapping command has parity evidence. Denied requests cause zero privileged effects. Repeated accepted requests have one effective mutation.

### US4 · P2 · Reduce management and telemetry duplication

Operators get a smaller service inventory without exposing private functions or raw logs.

**Independent test** — Run browser, routing and delivery tests against each proposed role. Remove the management service and disconnect the collector separately.

**Given** the approved baseline and isolated fixtures, **when** the operator completes that test, **then** the following must hold. No unexpected public listener, privilege, writable mount or raw-log network path. Required management and monitoring capabilities remain demonstrable.

### US5 · P2 · Migrate and maintain all variants

An installer can upgrade and restore a deployment with the same trust and ownership boundaries.

**Independent test** — Exercise each supported variant on both host profiles, interrupt a change and restore from independent custody.

**Given** the approved baseline and isolated fixtures, **when** the operator completes that test, **then** the following must hold. All eight variant and profile combinations have clean install, migration, restart and recovery evidence per advertised platform. Every release gate uses the same final digests.

## Functional requirements

| ID | Story | Required behaviour | Case | Supporting obligations |
| --- | --- | --- | --- | --- |
| FR-009-01 | US1 | Inventory every shipped image, inherited base, downloaded executable and mounted runtime payload. Record origin, licence, version, support, platform, digest, purpose and owner. | CON-01 | [Inherited](plan.md#essential-eight) |
| FR-009-02 | US1 | Compile and publish all OpenWAF executables, WASM assets and Hugo guides on a clean host or VM before Docker assembly. Keep build tools and test output outside exported products. | CON-02 | [Inherited](plan.md#essential-eight) |
| FR-009-03 | US1 | Generate a fresh allow-listed context per image. Admit only approved runtime files and minimal assembly metadata. No source checkout, build stage, remote fetch, shell installation or compiler execution in Docker. | CON-03 | [Inherited](plan.md#essential-eight) |
| FR-009-04 | US1 | Inspect all final and inherited OCI layers, metadata, nested payloads and runtime mounts for prohibited material. Preserve required notices and produce an SBOM per platform. | CON-04 | [Inherited](plan.md#essential-eight) |
| FR-009-05 | US2 | Use a supported Alpine-based NGINX, ModSecurity-nginx, libModSecurity 3 and approved CRS 4.25.x LTS gateway pinned by digest per platform across all variants. Retain Debian 13 host responsibilities. First release: linux/amd64 only (review.md Q8b). The Alpine release is the newest stable release with at least 12 months of vendor support remaining on the build day, pinned by digest and recorded in the release manifest; a release with under six months remaining fails the check (review.md Q8c). | CON-05 | [Inherited](plan.md#essential-eight) |
| FR-009-06 | US2 | Preserve direct NGINX startup, unprivileged execution, read-only root, bounded writable paths, dropped capabilities, no new privileges, approved bindings, TLS and readiness. | CON-06 | [Inherited](plan.md#essential-eight) |
| FR-009-07 | US2 | Prove behaviour, rule updates and resource use against the approved baseline on matched workloads. Keep 008 content updates independent of the image. | CON-07 | [Inherited](plan.md#essential-eight) |
| FR-009-08 | US3 | Place typed data and portable validation in CyberAus.OpenWAF. Put reusable operational decisions in CyberAus.OpenWAF.Services. Keep transport, policy and host authority separate. | CON-08 | [Inherited](plan.md#essential-eight) |
| FR-009-09 | US3 | Implement configuration, validation, rule operations, certificate renewal, backup, restore, diagnostics and status through shared service methods. Delegate to existing authorities. | CON-09 | [Inherited](plan.md#essential-eight) |
| FR-009-10 | US3 | Provide a compiled CLI for all variants and thin Minimal API handlers for approved private operations only. Match structured results for equivalent authorised requests. | CON-10 | [Inherited](plan.md#essential-eight) |
| FR-009-11 | US3 | Run scheduled maintenance using the compiled CLI through existing trusted host scheduling or approved transient jobs. Retain a single scheduler per responsibility. | CON-11 | [Inherited](plan.md#essential-eight) |
| FR-009-12 | US4 | Deferred (review.md Q8a, 2026-12-23; not in the first release). Offer one private management runtime serving prepublished Blazor WASM, generated guides, setup and the Minimal API through Kestrel only after the required architecture decision and parity proof. | CON-12 | [Inherited](plan.md#essential-eight) |
| FR-009-13 | US4 | Deliver one compiled telemetry executable and one approved image with separate adapter and exporter invocations. Preserve independent service identities, mounts and network access. | CON-13 | [Inherited](plan.md#essential-eight) |
| FR-009-14 | US4 | Deferred (review.md Q8a, 2026-12-23; not in the first release). Keep rsyslog and Prometheus where required. Make Grafana optional only with approved coverage of required dashboard workflows and private access. | CON-14 | [Inherited](plan.md#essential-eight) |
| FR-009-15 | US5 | Render Core, Standard, Monitored and Full against managed-debian and customer-host with separate service and image counts, digest locks and capabilities. | CON-15 | [Inherited](plan.md#essential-eight) |
| FR-009-16 | US5 | Migrate with protected state, local exclusions, trust, revocations and audit continuity intact. Recover only an eligible combination and remeasure effective protection. | CON-16 | [Inherited](plan.md#essential-eight) |
| FR-009-17 | US5 | Require matching local and CI evidence for the final release and separate customer-site assessments. Remediate and rescan after changes. | CON-17 | [Inherited](plan.md#essential-eight) |

## Edge cases and acceptance

Each exercise is a required supplemental check. Verify failures separately before the passing control.

| Case | Gate | Exercise | Expected evidence | Requirement |
| --- | --- | --- | --- | --- |
| CON-01 | Feature check | Omit a third-party layer or replace a mounted binary after approval. | Detect every omission and mismatch before release or startup. Report precisely which inventory entry changed. | FR-009-01 |
| CON-02 | Feature check | Withhold one publish result and offer a stale output from another commit or architecture. | Reject both before invoking Docker. The valid build can assemble with no checkout, SDK or build network available. | FR-009-02 |
| CON-03 | Feature check | Inject an unlisted file, escaping link, extra context, remote ADD, hidden build stage or inherited ONBUILD trigger. | Fail before submitting the context. Capture the actual submitted inventory for the clean run and prove closure over approved inputs. | FR-009-03 |
| CON-04 | Feature check | Seed inert source under an unrelated extension, an SDK in a deleted lower layer, source map, test key, debug symbol and opaque nested archive. | Detect each independently. Uninspectable content fails closed. A clean image starts without development dependencies or mounted source. | FR-009-04 |
| CON-05 | Feature check | Select an unsupported Alpine release, wrong platform, missing module and incompatible CRS release in turn. | Reject every incompatible combination. Record observed version and module identity for the valid running candidate. | FR-009-05 |
| CON-06 | Feature check | Run under the current restrictions. Remove the readiness client, deny a required directory and break a test certificate separately. | Readiness fails truthfully without loosening privileges. No default route or uninspected forwarding during restart or failure. | FR-009-06 |
| CON-07 | Feature check | Run pinned 002 regression cases, an eligible rules-only update, a rejected candidate and a restart. Measure footprint and matched load. | Allow, deny, allow yields independent origin counts 1, 0, 1. The active rule digest changes only on success. The gateway image digest stays fixed during rule changes. | FR-009-07 |
| CON-08 | Feature check | Round-trip the same valid and invalid inputs through both adapters and inspect project references and published WASM. | Equivalent inputs produce identical typed validation. Browser output contains no operational assembly or privileged implementation. No dependency cycle. | FR-009-08 |
| CON-09 | Feature check | Record calls on success, stale revision, expired grant, missing recovery evidence, cancellation and repeated operation. | Validate scope before privileged action, preserve exact call order and return safe correlated outcomes. No duplicate activation or direct bypass of 005. | FR-009-09 |
| CON-10 | Feature check | Compare real CLI processes and HTTP requests for success, invalid input, conflict, denied access and interruption. Try a host-only operation over HTTP. | Both adapters use the same service implementation. Host-only actions remain unavailable remotely. Responses and diagnostics disclose no secrets. | FR-009-10 |
| CON-11 | Feature check | Overlap scheduled rule refresh with a manual action, terminate the job and restart the host. | Reconcile durable state before retry. One effective update, preserved cadence and no extra resident scheduler container, host socket or public port. | FR-009-11 |
| CON-12 | Feature check | Deferred (FR-009-12). Test management routing, identity checks, trusted headers, claims, CSRF, TLS, certificate renewal, static fallback and outage behaviour before and after cutover. | No public administration route. API and docs errors cannot fall through to the SPA. The catalogue remains read-only. Preserve independent recovery instructions. | FR-009-12 |
| CON-13 | Feature check | Replay identical fixtures with missing records, collector outage, role mismatch and forbidden mount or network access. | The adapter cannot use a network. The exporter cannot read raw gateway logs. Required sanitised events and metrics match their independent expectations. | FR-009-13 |
| CON-14 | Feature check | Deferred (FR-009-14). Enable and omit Grafana on eligible stacks. Test unavailable identity, stale metrics and direct access without a grant. | No public or anonymous dashboard. Missing observability remains explicit. Required alerting and evidence persist with the optional UI absent. | FR-009-14 |
| CON-15 | Feature check | Compare exact runtime inventory against independent manifests for clean installs and upgrades. Inject an orphan container, stale route and unexpected published port. | Reject all extra authority. Each supported combination runs with only its approved services. Transient jobs exit and leave no extra access. | FR-009-15 |
| CON-16 | Feature check | Interrupt each transition, revoke a prior grant, expire a recovery candidate and rebuild on a clean host. | Resume or restore safely. No restored privilege or policy downgrade. Isolate affected routes if no eligible recovery exists. | FR-009-16 |
| CON-17 | Feature check | Remove an endpoint report, change a digest, substitute stale scan data and leave an underlying application unpatched. | Block each affected decision and preserve owner, evidence gap and original deadline. An Alpine image or rule change cannot close an unrelated patch finding. | FR-009-17 |

## Key entities and assumptions

- A runtime artefact has a source revision, target platform, path, role, digest, provenance and licence. The release manifest binds every staged output to its verified image and platform.
- A deployment records variant, host profile, service identities, image digests, mounts, bindings, active configuration and recovery reference.
- A command carries typed inputs, expected revision and operation identity. Trusted adapters derive the actor and scope independently. An operation result carries a safe outcome, observed revision and correlation identifier.
- A migration checkpoint links the previous eligible state to candidate evidence and observed cutover status.

006–008 may still be in progress. Confirm actual interfaces and use fixtures for unfinished dependencies. Report integration as pending until exercised. Proposed reductions in service count depend on explicit approval and proven equivalence.

## Success criteria

- SC-009-01 — Every supported image and platform has a matching manifest and layer report. All seeded prohibited contents block the build or release.
- SC-009-02 — Every required workflow and enforcement test passes on the actual Alpine digest under existing runtime restrictions, with no unapproved performance regression. Budget rule (review.md Q8d): a frozen baseline; no measure worse by more than 10 per cent; resident memory growth under 5 per cent over a six-hour soak.
- SC-009-03 — Every overlapping command has parity evidence. Denied requests cause zero privileged effects. Repeated accepted requests have one effective mutation.
- SC-009-04 — No unexpected public listener, privilege, writable mount or raw-log network path. Required management and monitoring capabilities remain demonstrable.
- SC-009-05 — All eight variant and profile combinations have clean install, migration, restart and recovery evidence per advertised platform. Every release gate uses the same final digests.

[Principles](constitution-part.md) · [Plan](plan.md) · [Implementation tasks](tasks.md) · [Review](checklist.md)
