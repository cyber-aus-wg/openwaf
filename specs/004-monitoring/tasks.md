# 004 · Monitoring and incident response · Implementation tasks

OpenWAF · 21 December 2026 · Security operations engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

Use the [specification](spec.md) and [plan](plan.md). Paths are proposed targets relative to the repository root. Track tasks by feature and local task number. Only tasks marked `[P]` may proceed together within a phase once their inputs exist. Each story can start against the shared examples. Use real producer output before signing off.

## 1. Interfaces and test data

- [ ] T001 Confirm the Wave 0 contract with the supplying teams. Record versions, assumptions and independently reviewed results in `tests/monitoring/contracts/`. Keep the customer collector separate from the dashboard and the public request path. Publish a projection for other features without giving those features write access to the evidence.
- [ ] T002 [P] Create the positive fixtures in `tests/monitoring/fixtures/valid/` using correlated producer records, timestamps, collector receipts and a notification sink.
- [ ] T003 [P] Create separate negative fixtures in `tests/monitoring/fixtures/invalid/` covering a secret canary, clock skew, collector loss, an invalid peer and a missing source.
- [ ] T004 Connect the fixture suites to the shared local and CI commands. Show that incorrect inputs fail for the expected reason. Observe producer, independently administered collector, monitoring status and the separate test recipient. Check recovery and reconcile unique event IDs.

## 2. Build by story

Phase 3 work can start as soon as its listed dependencies exist. Complete the relevant work orders before closing each story. The story check here covers the functional slice.

### US1 · Explain a request and protect its record

- [ ] T005 [US1] Write failing assertions under `tests/monitoring/us1/` for `FR-004-01`, `FR-004-02`. Cover `LOG-01`, `MON-01`, `MON-02`. Replay a known set of allow, deny, authentication, process, update and origin events with a synthetic secret in each prohibited field.
- [ ] T006 [US1] `schemas/event.schema.json` — Define source-specific required fields and allow-listed projections. Validate one current and one incompatible fixture per producer.
- [ ] T007 [US1] `deploy/monitoring/rsyslog/` — Collect protected records. Test rejection, redaction and log rotation with synthetic canaries and independently recorded counts.
- [ ] T008 [US1] Check SC-004-01. Search the exported evidence and labels for every canary. Reconcile all expected sources, outcomes, times and IDs. Preserve ambiguity as incomplete evidence. Store the redacted run and failure history under the feature evidence reference.

### US2 · Keep customer audit delivery accountable

- [ ] T009 [US2] Write failing assertions under `tests/monitoring/us2/` for `FR-004-03`, `FR-004-04`. Cover `LOG-02`, `MON-02`. Use an isolated TLS collector with its own receipt store and a bounded replica queue. Capture allowed destinations.
- [ ] T010 [US2] `deploy/monitoring/rsyslog/` — Pin peer trust and queue bounds. Record delivery progress independently of the dashboard and reject insecure fallback.
- [ ] T011 [US2] `tests/monitoring/delivery/` — Compare emitter and customer ledgers across restart and saturation. Record queue depth, discarded IDs where known and outbound destinations.
- [ ] T012 [US2] Check SC-004-02. Measure maximum queue use, count missing and duplicate receipts and verify the application remains protected. Drain the queue, restore the collector and confirm no unexplained differences. Store the redacted run and failure history under the feature evidence reference.

### US3 · Detect failures and rehearse response

- [ ] T013 [US3] Write failing assertions under `tests/monitoring/us3/` for `FR-004-05`, `FR-004-06`, `FR-004-07`. Cover `MON-01`, `MON-03`, `LOG-02`, `LOG-01`. Feed synthetic failures to provisioned dashboards and an isolated notification sink. Use real private authorisation in integration.
- [ ] T014 [US3] `deploy/monitoring/prometheus/` — Restrict scraping and queries. Export distinct service, last independent verification, source freshness and queue observations.
- [ ] T015 [US3] `deploy/monitoring/grafana/` — Provision the approved data source, private role mapping, dashboard, alert routing and loss-of-signal rules. Confirm actual recipient receipt.
- [ ] T016 [US3] `docs/monitoring/` — Write an operator incident exercise and redacted diagnostic export procedure. Document the escalation owner and alternate observation path.
- [ ] T017 [US3] Check SC-004-03. Compare alert and acknowledgement times with the agreed site targets. Revoke exercise accounts, restore sources and show alerts clear only after the underlying observation recovers. Store the redacted run and failure history under the feature evidence reference.

## 3. Control implementation and operator verification

Use the order IDs for cross-feature dependencies. Each order binds a product or integration deliverable, customer work and an independently checkable result. For an external control, implement the evidence intake and verify the site outcome separately. A fixture alone cannot satisfy the site obligation. Store evidence under the protected deployment and run prefix. A filename below is the evidence leaf.

### LOG-12 · Protect and forward events independently of telemetry

FR-004-01 · Platform engineer · Depends on `INV-10`.

**Statement references** — `E8-ML2-MFA-13`, `E8-ML2-MFA-14`, `E8-ML2-ADM-13`, `E8-ML2-ADM-14`, `E8-ML2-ADM-15`, `E8-ML2-EXE-08`, `E8-ML2-EXE-09`, `E8-ML2-USR-15`, `E8-ML2-USR-16`, `E8-ML2-USR-17`

- [ ] T018 [US1] LOG-12 · `deploy/monitoring/rsyslog/`, `tests/monitoring/delivery/` — Provide authenticated encrypted forwarding to the customer collector, using rsyslog with a verified TLS peer and a bounded disk-assisted queue. Set an explicit disk budget from expected rate and outage duration. Emit queue pressure, loss and last-delivery health. Keep community sharing off by default. Start with a synthetic event so the collector can be commissioned before individual sources.
- [ ] T019 [US1] LOG-12 · Customer collector custodian — Use a separate protected collector with restricted read access, separate retention authority and encrypted storage. Prevent appliance operators from changing or erasing received records. Assign independent delivery monitoring.
- [ ] T020 [US1] TEST-LOG-12 · Use rsyslog and isolated TLS collector. With sharing disabled, interrupt the test collector, enqueue labelled events, restore it and reconcile unique IDs. Check refusal of an untrusted peer. A synthetic gateway administrator cannot modify received records. Exercise queue saturation on a replica and require a visible loss alarm. Save `collector-reconciliation.json`. On commissioning, collector changes and recovery. Check delivery continuously.

**Failure response** — Keep local protection active, preserve the event sequence, raise an independent delivery alarm and reconcile received events after service returns.

### LOG-10 · Emit identity and privilege audit records

FR-004-02 · Application engineer · Depends on `IAM-10`, `LOG-12`.

**Statement references** — `E8-ML2-MFA-13`, `E8-ML2-ADM-13`, `E8-ML2-ADM-14`

- [ ] T021 [US1] LOG-10 · `schemas/event.schema.json`, `tests/monitoring/audit/` — Record event ID, correlation ID, UTC timestamp, asset, actor reference, target, action, outcome, reason and policy version. Emit administrative grant, use, revocation, account and group changes. Connect upstream identity-provider events so denied MFA attempts that never reach the app are included.
- [ ] T022 [US1] LOG-10 · Customer collector custodian — Route identity, directory, jump host, application and support grant events to the operator collector. Keep raw credentials, tokens and cookies out of event fields.
- [ ] T023 [US1] TEST-LOG-10 · Use Test IdP, API client and collector reader. Perform one successful and one rejected fixture sign-in and a privilege change. Match each source event to the correct off-host record. Include failure at the IdP before redirect. No test secret may occur. Save `identity-event-receipts.json`. On integration, at commissioning and after identity changes.

**Failure response** — Keep local protection active, preserve the event sequence, raise an independent delivery alarm and reconcile received events after service returns.

### LOG-11 · Capture process and execution decisions

FR-004-02 · Platform engineer · Depends on `INV-10`, `LOG-12`.

**Statement references** — `E8-ML2-EXE-08`, `E8-ML2-USR-15`, `E8-ML2-USR-16`

- [ ] T024 [US1] LOG-11 · `deploy/audit/`, `commissioning/process-logs.yaml` — On Debian configure the auditd or equivalent supported audit mechanism for process execution and command-line context. Route approved and denied execution-policy decisions to a restricted log stream. Separate sensitive process evidence from public reports. Prevent applications passing secrets on command lines.
- [ ] T025 [US1] LOG-11 · Customer collector custodian — For Windows configure process creation auditing with command lines, PowerShell module and script-block logging and protected transcription collection. Route event channels and transcript files through appropriate separate inputs. Limit access to sensitive records.
- [ ] T026 [US1] TEST-LOG-11 · Use auditd, endpoint event forwarding and collector reader. Run a harmless labelled process and a benign PowerShell fixture where applicable. Match the command, actor and timestamp centrally, link transcript and event references, and verify one allowed and denied application-control record. A missing channel leaves that asset incomplete. Save `process-event-receipts.json`. At enrolment, on policy change and daily health check.

**Failure response** — Keep local protection active, preserve the event sequence, raise an independent delivery alarm and reconcile received events after service returns.

### IR-10 · Route and triage security events

FR-004-06 · Security operations lead · Depends on `LOG-12`, `LOG-10`, `LOG-11`.

**Statement references** — `E8-ML2-MFA-15`, `E8-ML2-MFA-16`, `E8-ML2-ADM-16`, `E8-ML2-ADM-17`, `E8-ML2-EXE-10`, `E8-ML2-EXE-11`, `E8-ML2-USR-18`, `E8-ML2-USR-19`

- [ ] T027 [US3] IR-10 · `deploy/monitoring/grafana/`, `docs/monitoring/triage.md` — Create rules for absent log sources, unexpected privilege changes, repeated failed authentication and unexpected software decisions. Route a case with asset, evidence IDs, first-seen time, owner and severity. Start response timers from event receipt. Escalate if a severity target expires.
- [ ] T028 [US3] IR-10 · Incident coordinator — Assign primary and alternate duty roles. Define severity-specific review and escalation times before commissioning. Review gateway and other exposed server coverage and record the incident decision for each exercised event family.
- [ ] T029 [US3] TEST-IR-10 · Use Replay fixtures and simulated ticket destination. Replay a labelled fixture per family at the test collector. Verify timely case creation, delivery, triage and incident decision. Withhold acknowledgement to demonstrate alternate routing. Missing targets block site acceptance. Save `triage-timeline.json`. Continuously for alerts and following changes to log routing or rules.

**Failure response** — Keep local protection active, preserve the event sequence, raise an independent delivery alarm and reconcile received events after service returns.

### IR-11 · Exercise escalation and the incident plan

FR-004-07 · Incident coordinator · Depends on `IR-10`.

**Statement references** — `E8-ML2-MFA-17`, `E8-ML2-MFA-18`, `E8-ML2-MFA-19`, `E8-ML2-ADM-18`, `E8-ML2-ADM-19`, `E8-ML2-ADM-20`, `E8-ML2-EXE-12`, `E8-ML2-EXE-13`, `E8-ML2-EXE-14`, `E8-ML2-USR-20`, `E8-ML2-USR-21`, `E8-ML2-USR-22`

- [ ] T030 [US3] IR-11 · `runbooks/incident-response.md`, `tests/incident-tabletop` — Ship a tabletop template with separate decisions for evidence preservation, containment, CISO or delegate escalation, ASD notification and recovery. Include a simulation-only outbound destination and internal record of the timeline. Never use real notification endpoints in tests.
- [ ] T031 [US3] IR-11 · Incident coordinator — Confirm the actual plan, responsible contacts and reporting procedure. On incident identification activate the plan and arrange prompt internal and ASD reporting. Retain private evidence and designate a follow-up owner.
- [ ] T032 [US3] TEST-IR-11 · Use Tabletop exercise and isolated test inbox. Exercise each event family through a simulated incident decision. Check plan activation, both notification records, fallback contact, acknowledgement and re-test date. An absent notification record remains a gap. Save `incident-exercise.json`. At commissioning, after plan changes and at the operator’s exercise interval.

**Failure response** — Keep local protection active, preserve the event sequence, raise an independent delivery alarm and reconcile received events after service returns.

## 4. Integration, portal and operations

003 coordinates the following work. Supply the records for 004 to the same build. The portal cases are defined in [003](../003-administration/spec.md).

| Order | 003 responsibility | Acceptance |
| --- | --- | --- |
| TASK-PORT-01 | Validate the installation inventory and create one sanitised entry per managed component. Reject duplicate IDs, missing versions, unsafe links and secret-bearing input. | PORT-01, PORT-06 |
| TASK-PORT-02 | Build the responsive MudBlazor menu and Hugo guides. Bundle local assets and apply the same approved colours. | PORT-02, PORT-07 |
| TASK-PORT-03 | Package the unprivileged management NGINX service, private routes and Compose fragment. | PORT-03, PORT-04, PORT-05 |
| TASK-PORT-04 | Regenerate on installation, upgrade, removal, reconfiguration, documentation change and rollback. Check local links, destinations and revisions before switching the portal and routes together. | PORT-01, PORT-06 |
| TASK-PORT-05 | Ship pre-installation instructions and a separate recovery bundle covering portal, certificate, identity and configuration failures. | PORT-02, PORT-05, PORT-07 |
| TASK-PORT-06 | Automate browser, protocol, isolation and release checks. Include generated content, dependencies, routes and the final image in security verification. | PORT-01 through PORT-07 |


- [ ] T033 Complete the 004 contribution to TASK-PORT-01 through TASK-PORT-06. Supply version, purpose, dependencies, native or headless administration, local developer, operations and how-to guides plus the upstream destination in `docs/monitoring/`. Check PORT-01 through PORT-07 with 003.
- [ ] T034 Replace stand-ins with versioned producer output. Obtain protected collector receipts, check retention and separation, and verify that the nominated response owner receives a test alert. Capture effective settings and expiry separately for managed and customer-hosted deployments.
- [ ] T035 Review all applicable [matrix rows](../control-matrix.json) with the designated owners. Implement and verify the product duties. Register operator evidence, unsupported paths, treatment, recheck and any time-limited exceptions separately.

## 5. Final candidate and handoff

005 coordinates one decision for the candidate. Each implementing agent must complete the following work on its contribution after the final change, repair findings and provide evidence to 005.

- [ ] T036 SEC-01 · Freeze the candidate from a clean build. Produce `release-manifest.json` and a per-platform SBOM covering images, rules, extensions, portal, generated guides, installer, updater and recovery assets.
- [ ] T037 SEC-02 · Check source, configuration generation, secrets and direct and transitive dependencies. Include packaged browser code and the authorisation, error and redaction paths.
- [ ] T038 SEC-03 · Scan the exact shipped images and rendered deployment. Check host coverage, actual privileges, mounts, listeners, origin restrictions, logging and enforcement on an isolated installation.
- [ ] T039 SEC-04 · Track every confirmed finding to the affected component and owner. Repair the source, dependency, image, rule or configuration. Remove or replace affected functionality where appropriate. Preserve evidence of the original problem.
- [ ] T040 SEC-05 · Add a regression assertion, rebuild from versioned inputs, regenerate the inventory and rescan. Repeat functional, security, update, isolation and recovery checks. Match each correction to evidence on the new candidate.
- [ ] T041 SEC-06 · Require matching local and CI decisions. Prove that stale data, failed or missing checks, changed digests and unresolved findings stop automatic promotion. Promote only the verified candidate and compare deployed digests with approved ones.
- [ ] T042 Complete [the review](checklist.md). Maintain `specs/004-monitoring/handoff-004.md` throughout and finalise it after implementation with actual revisions, commands, observations, residual gaps, site actions and rollback steps. Leave unexecuted checks open.
