# CyberAus OpenWAF Constitution

OpenWAF is an on-premises, open-source reverse proxy and web application firewall appliance. This
constitution binds every specification, plan, task and implementation in this repository. Details
live in `design/`, `specs/acceptance.md`, `specs/control-matrix.json` and each feature folder; this
file states the rules those details must never break.

## Core Principles

### I. Evidence Decides (NON-NEGOTIABLE)

- Desired, rendered, effective and independently observed behaviour are four separate facts. A
  claim about a security boundary MUST rest on an independent observation, never on a generated
  configuration compared with itself.
- A gateway decision, an upstream dispatch and an origin receipt are three separate records. A
  denial is proven only when the enforcing rule is identified, no dispatch occurred and a healthy
  origin shows no receipt or state change. A status code, timeout or health response proves nothing.
- Results MUST be recorded as `Passed`, `Failed`, `Error`, `Inconclusive`, `Skipped`, `Expired` or
  `NotApplicable`. Only a current `Passed` on the exact candidate satisfies a mandatory case.
  Missing or incomplete observations are `Inconclusive`; a forbidden origin receipt is `Failed`
  even when another observer is missing.
- A planned, skipped or unexecuted test MUST NOT be reported as passing. A missing tool is a
  blocked result, not a skipped success. Original failing evidence MUST be preserved.

Rationale: the product exists to show that a denied request really stopped. Any shortcut here
invalidates everything built on top of it.

### II. Fail Closed

- A protected route MUST stay closed until its enforcing policy is verified as effective. No route
  may fall back to uninspected origin traffic during failure, restart, update or recovery.
- Hostname, origin identity, TLS settings and policy change together as one reviewed unit. Unknown
  hosts are rejected; no host inherits another site's route or policy.
- A site that requires enforcement MUST NOT be commissioned in detection-only mode. Detection-only
  runs belong on a replica. Exceptions are scoped to site, route and rule, and expire.
- An invalid, stale or unapproved candidate MUST leave the active revision and its decisions
  unchanged. Required access checks never silently become permit.

### III. Isolation and Least Privilege

- Only declared paths exist. Listeners bind to approved addresses; management is never published
  on every interface or on the public listener. Host input and forwarded container traffic are
  verified separately, on each configured IP family, before and after restart.
- No application container may mount the host root or the container runtime socket, hold restart
  authority, administer the host or choose a release. Privileged host work stays on the host.
- One Docker Compose project with separate public, management and supporting services. 001 alone
  integrates `compose.yaml`; other features supply fragments.
- The private setup functions (`/setup` and `/api/setup`) are reachable only on the management
  listener. The setup service holds no host, container runtime, restart, signing or release
  authority. It requests activation of a site revision from a host service that 001 owns, which
  accepts one typed request (draft digest, expected revision and operation ID) from a dedicated
  volume. Where that service is absent, the wizard cannot activate.
- A site revision made by the wizard is not signed. It is bound to the operator's authorised
  operation record. Policy bundles remain signed off the appliance.
- Rule updates fetch only from approved official release sources over a declared outbound path,
  or from imported offline media. An upstream signature never grants release authority, and the
  updater holds no signing key and no control over the gateway, the host or Docker.
- Installation variants are rendered from the single service definition that 001 owns. A variant
  that omits a service needs a verified equivalent control, or the deployment is blocked. A variant
  never weakens inspection, identity or origin isolation.
- Portal outage MUST leave protection working. Gateway outage MUST leave recovery guides readable.
  Collector, dashboard and identity outages MUST leave protection and local audit operating.

### IV. Configure Before Code

- Selected components are configured before any application code is introduced. Code is added only
  for behaviour that configuration cannot deliver, and plans MUST justify it.
- The appliance runs on premises with open-source, self-hostable components. Protection, management
  and local logging MUST NOT require cloud registration or community reporting.
- The component selection in the design is settled. An incompatibility is recorded against the
  owning feature and reviewed before any product is substituted.
- Provider access and community reporting stay deferred, unnumbered and out of every
  installation variant and its exposed ports.

### V. Authority at the Destination

- A visible link or menu entry confers no permission. Every privileged action and every native
  interface MUST check the current role and grant at its own enforcement point, including direct
  access.
- Privileged grants expire and can be revoked; affected sessions end. Current revocations override
  older releases, restored backups and regenerated menus. Identity-service failure closes protected
  pages.
- Phishing-resistant sign-in (password plus WebAuthn with user verification required) guards
  management. No weaker fallback factor may be configured.
- First-run enrolment is possible only through a local, single-use, expiring mechanism on the
  private path. It ends when the first administrator is enrolled and grants no configuration access
  by itself.

### VI. Negative Test First, Independent Expectation

- A defect repair MUST be preceded by an independently expected negative result that fails for the
  stated reason. Every verifier is itself tested: a good fixture passes, a bad fixture fails, a
  missing dependency yields `Error` or `Inconclusive`.
- At least one expectation per security boundary comes from an independently reviewed policy or
  fixture. A negative result counts only when positive controls show the agent, route and target
  were live.
- State changes, interruption, fault, load and restore cases run only on disposable replicas.
  Installed systems get bounded read-only checks with synthetic identities. Tests never contact
  real notification endpoints.
- Test tools are pinned. Local and CI entry points MUST return the same decision for the same
  inputs. Thresholds are agreed before measurement, never chosen after seeing results.
- The synthetic marker rule proves the enforcement path only; shipped rules are measured
  separately and the marker never counts toward policy effectiveness.

**Independent verification.** Where this constitution, a specification or a task requires an
independent reviewer, verifier, expectation or verdict, it is met by a person who did not
implement the work, or by an automated verifier that meets every condition below.

1. It runs in a separate session on a different model from every model that implemented or edited
   the work, and holds no part of the implementer's conversation.
2. Its brief contains the requirement text, the candidate identified by commit and image digests,
   and the paths of the inputs. It contains no handoff, no checklist verdict and no conclusion
   written by the implementer.
3. It writes its expected results, including the negative results and the positive controls, to a
   file whose digest is recorded before it executes anything or reads any recorded output.
4. It executes the checks itself against the candidate. It never rules on recorded output alone.
5. It records its model identity, brief digest, commands, tool versions and verdict. The
   implementer cannot edit that record; a later change to it invalidates the verdict.
6. A disagreement with the implementer's result, a missing tool, an incomplete observation or a
   failure of any condition above is `Inconclusive` and blocks.

An automated verifier never accepts an exception, never approves an amendment, never supplies a
site value, a legal judgement or a physical observation, and never substitutes for the assessment
in principle IX. Where a deterministic check can decide a result, the check decides and no
verifier's opinion is needed.

### VII. Release Integrity and Recovery First

- A release is identified by immutable inputs and per-platform digests. A moving tag never
  identifies an approved build. Nothing is rebuilt or retagged after approval; deployed digests
  are compared with approved ones.
- Effectiveness is measured from running components, the booted kernel and site behaviour. A
  completed job, a downloaded package or a pending reboot closes nothing.
- Backup and clean-host restore MUST be proven before unattended changes are enabled. Recovery
  reverts only to an eligible, coherent release; if none exists, affected routes are isolated.
- SEC-01 through SEC-06 run after the last change to every candidate. Every confirmed finding is
  repaired at its source, given a regression assertion, rebuilt and rescanned. Stale data, failed
  or missing checks, changed digests and unresolved findings stop promotion.
- The implementing agent MUST NOT approve its own exception. Only an independent authority accepts
  a scoped, expiring exception, and the original finding stays visible. The repository owner may
  act as that authority, provided the owner did not implement the affected change. An agent never
  accepts an exception.

### VIII. Public, Self-Contained and Private-Safe

- A clean checkout MUST build and pass the public suite using published instructions and
  open-source dependencies, with no private inputs.
- `.private/`, generation inputs, credentials, raw records, site addresses and customer evidence
  MUST NOT enter tracked files, history, build context, images or release archives. Use synthetic
  examples and secret references. Check before staging.
- CyberAus-authored code and documentation are MIT (`LICENSE`, SPDX `MIT`). Names and marks
  under `artwork/` are not licensed by it. Third-party licences, notices and
  distribution obligations are preserved for every shipped dependency, layer and extension;
  Grafana OSS AGPLv3 distribution is verified separately. Windows Server, IIS and the Goat test
  application stay outside the distributed appliance.
- Exported and displayed data is allow-listed. Matched data, identifiers, URL parameters and
  diagnostics are treated as sensitive; secrets and raw configuration never appear in pages,
  search indexes, bundles or logs.

### IX. Honest Control Claims

- Essential Eight Maturity Level Two is the engineering target for both deployment profiles. The
  target MUST NOT be lowered to match an implementation, and an unsupported platform feature is a
  gap, not an exclusion.
- Every applicable control maps to a requirement, an owner, a reproducible test and current
  evidence for the exact build. Exclusions need evidence of absence for that asset and a
  re-evaluation trigger.
- Build readiness, site readiness and assessment are three separate decisions. Results are
  reported per strategy and never averaged. No product test implies organisational maturity.
- Product, shared and site obligations stay distinct. Missing site evidence, disproven claims,
  expired approvals and incomplete observations remain visible.

### X. Operable by Someone Else

- Every managed component supplies identity, version, purpose, dependencies, administration
  method, local developer, operations and how-to guides and a labelled upstream reference.
- Essential procedures work offline. Guides remain readable without WebAssembly, and a separate
  recovery copy works with the whole appliance offline.
- The portal catalogue is read-only, derived from verified inventory, and shows each managed
  component exactly once. Removed routes are revoked even when regeneration fails. Configuration
  changes are made only through the separate private setup and rule-update functions. Rule updates
  are also available through approved host tools.
- A variant without bundled management ships its guides and recovery copy with the bundle. Its
  portal cases are `NotApplicable` only with evidence that no portal is installed.
- Incomplete documentation blocks release. TASK-PORT-01 through TASK-PORT-06 and PORT-01 through
  PORT-07 are part of done.

## Technical Constraints and Fixed Thresholds

**Stack.** OWASP CRS NGINX image with ModSecurity-nginx, libModSecurity 3 and CRS 4.25.x LTS for
the gateway; a separate unprivileged NGINX with Authelia for management; standalone Blazor
WebAssembly with MudBlazor 9.16.0 in `src/CyberAus.OpenWAF.Web/`; Hugo static guides at `/docs/`;
rsyslog, Prometheus and Grafana OSS for observation; restic for backup; Debian 13 with
iptables-nft, fapolicyd and auditd on the managed host. No portal database and no custom backend
for the menu. Authelia owns identity state. 006 adds a private ASP.NET Core Minimal API and a
protected server-side draft store; the store holds no secrets or keys and is not active
configuration. The Core and Standard variants may omit the 004 observation services only where the
site supplies verified equivalents. Local security logs and protected delivery are required in
every variant.

**Layout.** `src/` application code, `deploy/` deployment, `docs/` guides, `tests/` verification,
`artwork/logo.png` logo. Paths in plans are targets; confirm the actual checkout first. Real build
and test commands are recorded in the README.

**.NET.** Shared models and portable validation live directly in `CyberAus.OpenWAF` (root assembly
and namespace); no `.Shared` or `.Contracts` namespace. `CyberAus.OpenWAF.Api` is created only when
server-side HTTP behaviour is required, uses ASP.NET Core Minimal APIs and enforces validation,
role and current grant on the server. `CyberAus.OpenWAF.Tests` holds xUnit tests. Secrets,
privileged operations and host-specific dependencies stay out of shared code and the client.
Code is organised by feature; a project is added only for a concrete build, deployment or reuse
need.

**Naming.** PascalCase; classes are nouns or noun phrases, methods are verb phrases, task-returning
methods keep the `Async` suffix (`AccessGrant`, `HasExpired`, `CheckForUpdatesAsync`). Reviews
verify namespace, assembly, reference direction, cross-boundary serialisation, the actual HTTP
contract and denied access.

**Thresholds that MUST NOT be weakened.** Tool choices and schedules may be adapted with a
recorded decision; these minimums may not.

| Subject | Minimum |
| --- | --- |
| Patch deadline, internet-facing services and OS | 48 hours for critical or working-exploit issues; 14 days otherwise. Count from UTC vendor release; apply the earliest applicable deadline; unknown data triggers urgent triage, never a longer deadline. |
| Patch deadline, other classes | 14 days for browsers, office, mail, PDF and security products; one calendar month for the rest. |
| Advisory data | Refresh every 6 hours; coverage is incomplete after 24 hours without success. Assess every 12 hours, on change and after remediation. |
| Privileged access | Disable after 45 days idle; revalidate within 12 months; shorter grants win. |
| Gateway configuration | Verify after every change and at least every six months (ISM-1037). |
| Acceptance | Applicable P0 cases before pilot; P0 and P1 before supported release. |

## Feature Addenda

Each feature's `constitution-part.md` is part of this constitution within that feature and is
read with it. A feature addendum may tighten these rules; it MUST NOT relax them.

| Feature | Binding addendum principles | Sole owner of |
| --- | --- | --- |
| 001 Appliance | Permitted paths; host custody; observed readiness; execution evidence | Root `compose.yaml`, bindings, installer, inventory, host operations |
| 002 Protection | Site integrity; enforcement; transaction integrity; independent proof | Complete site and policy candidate and its validation |
| 003 Administration | Destination authorisation; revocation; content integrity; independent recovery | Management routes, navigation, documentation assembly |
| 004 Monitoring | Independent evidence; data minimisation; continuity | Event compatibility and protected delivery |
| 005 Maintenance | Release integrity; effective state; recovery first; independent approval | Release selection, promotion and recovery |
| 006 Setup wizard | Private mutation; drafts convey no authority; secret exclusion; contracts first | Setup views, setup API, saved drafts |
| 007 Docker distribution | No weakening by variant; approved bindings; consistent release state; same evidence duties | Variant templates, bundles and distribution |
| 008 Rule updates | Two trust decisions; ownership survives replacement; effective behaviour decides; one activation owner; recovery precedes automation | Release discovery, acquisition, staging and update orchestration |
| 009 Consolidation | Publish before assembly; prove the entire image; share decisions across interfaces; preserve isolation; migrate by evidence | Runtime assembly, shared services and CLI, telemetry binary and consolidation migration |

Verification (Trex, Goat, adjudication) is independent of the features it judges and is
coordinated with 002. Contract and fixture changes are agreed with their consumers.

## Workflow and Quality Gates

1. **Before work.** Read this constitution, the feature's `constitution-part.md`, `spec.md`,
   `plan.md`, `tasks.md` and `checklist.md`, plus `specs/acceptance.md`. Report a material conflict
   with the affected requirement and a proposed resolution before changing behaviour.
2. **Constitution Check (plans).** A plan passes only if it answers yes to each: evidence is
   independent (I, VI); no uninspected or fail-open path (II); no new listener, privilege, mount
   or socket outside the approved matrix (III); configuration was exhausted before code (IV);
   authorisation is enforced at the destination (V); recovery and release identity are preserved
   (VII); nothing private or unlicensed ships (VIII); control mappings and guides are updated
   (IX, X). A "no" is recorded in Complexity Tracking and needs an independent reviewer's approval.
3. **During implementation.** Work happens on `experimental`. `main` receives only a commit for
   which every suite in `tools/test.sh` and `tools/verify_repository.py` passed in CI on that exact
   commit; branch protection enforces this, and an administrator bypass is recorded in NOTES.md as
   a failed gate. Verified for `main` is not acceptance, pilot or release readiness. Changes stay within the
   assigned feature. Tests are written and seen to fail before the implementation they cover. A
   task is marked `[X]` only when its evidence exists. Stop and report rather than proceed when a
   task would break a MUST in this document.
4. **Order.** Shared contracts and the packaged-image check come first. Gateway integration is
   gated on the packaged check. Integration answers, in order: does protection work, can the team
   reproduce it, can someone else operate it, can it maintain and recover itself, is the exact
   candidate ready.
5. **Done.** Each requirement maps to an implementation, controls where applicable, a
   reproducible test and current evidence; local and CI decisions agree; SEC-01 through SEC-06
   are complete after the final change; the checklist is updated against evidence; and
   the numbered `handoff-NNN.md` in the feature folder records exact changes, commands, results, omissions,
   evidence references, migration and rollback, active revisions, remaining risks and next owner.
   A mandatory omission, stale result, inconclusive verdict or test error leaves the decision
   blocked.

## Governance

- This constitution supersedes conflicting guidance in plans, tasks, templates and `AGENTS.md`.
  Where documents disagree, the stricter rule applies until the conflict is resolved by amendment.
- An amendment requires a recorded design decision, the corresponding requirement and negative
  test, review by each affected interface owner and an update to this file. Feature addenda are
  amended the same way and rechecked against their plan and acceptance criteria.
- Versioning is semantic: MAJOR for removing or redefining a principle, MINOR for a new principle
  or materially expanded rule, PATCH for clarification. Evidence stays linked to the version under
  which it was gathered.
- Compliance is reviewed at every plan (Constitution Check), every analysis, every review and
  every release decision. A violation of a MUST is critical and is fixed in the artefact, not by
  reinterpreting the rule.
- Pinned external references (ASD Essential Eight, Enterprise IT, ISM, component support windows)
  are reviewed monthly and before each baseline release. `AGENTS.md` carries day-to-day working
  instructions and MUST stay consistent with this file.

**Version**: 4.0.0 | **Ratified**: 2026-12-22 | **Last Amended**: 2026-12-23
