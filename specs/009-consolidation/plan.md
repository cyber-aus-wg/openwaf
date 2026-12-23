# 009 · Consolidation · Implementation plan

[Requirements](spec.md) · [Principles](constitution-part.md) · [Tasks](tasks.md) · [Acceptance](checklist.md)

## Start here

Extract at the repository root. The five documents add one feature folder. Registration and implementation remain separate actions.

1. Read AGENTS.md and the current constitution, CONTRIBUTING.md, status.md and the active handoff. Reconcile registration of 006–008 before appending 009. Preserve the established order 001 → 002 → 004 → 003 → 005 → 006 → 007 → 008 → 009, completed work and prior decisions. Work on the authorised experimental branch. Do not reset current work.
2. Register 009 in the root feature list, implementation instructions, feature pointer workflow, project status, indexes and `tools/verify_repository.py`. Add tests for a missing case, task or registration. Run `python3 tools/verify_repository.py` before and after registration, preserving original baseline counts and control owners. Follow the repository template for handoff-009.md only when implementation starts.
3. Agree interface changes with 001 for integration, 002 for gateway policy, 003 for management, 004 for event delivery, 005 for release and recovery, 006 for wizard and API, 007 for variants and 008 for rule updates. 001 retains sole ownership of root Compose and bindings.
4. The current constitution specifies private NGINX and the observation stack. Obtain the recorded constitutional decision before replacing management NGINX or making Grafana optional. Include requirement IDs, affected owners, negative tests and migration evidence. Until then keep the approved topology. Decided 2026-12-23 (review.md Q8a): CON-12 and CON-14 are deferred, so FR-009-12 and FR-009-14 are not in the first release. Continue independent work on publication, the Alpine gateway and shared services.

## Build boundary

Proposed repository targets are `tools/consolidation/`, `tests/consolidation/` and the existing release and deployment tooling. Confirm real paths before editing. Use the existing .NET 10, MudBlazor and Hugo versions pinned in the checkout. Keep the SDK, compilers, package managers used to build, dependency restoration, browser tooling, source tree, test fixtures and intermediate output on a clean non-container build host or VM. Use supported, reviewed prebuilt runtime distributions for third-party components or compile them externally as needed.

| Phase | Inputs and work | Acceptance evidence |
|---|---|---|
| Build | Resolve locked dependencies. Compile native components for target architecture and libc. Publish .NET apps in Release, Blazor static output and Hugo site. Run native and .NET tests. | Source revision, tool versions, dependency locks, test results and signed or approved provenance |
| Export | Construct empty per-image directories under `artifacts/runtime/<platform>/<role>/` by explicit allow-list. Reject dirty prior output. | Canonical path, type, mode, owner, size, digest, purpose and upstream licence per file |
| Assemble | With approved bases preloaded, pass only the selected export and a minimal recipe to Docker. Use a single digest-pinned runtime FROM or scratch, explicit COPY and runtime metadata. | Actual context inventory, parsed recipe and base identities. Assembly succeeds with the checkout absent and build network unavailable |
| Inspect | Export every platform image as OCI, inspect each distinct layer before applying deletions, then inspect the merged filesystem, configuration, history, mounts and runtime command. | Layer and path findings, SBOM, version support, source and secret checks, signed approval of exact digests |
| Verify and release | Test the built images on disposable hosts. Reuse identical digests for approval, promotion and observed deployment. | Independent functional, security and recovery evidence. No rebuild or retag after approval |

Prohibit repository-root builds, broad copy from the checkout, hidden intermediate stages, ADD, RUN, undeclared external contexts, remote fetches, build mounts, inherited build triggers and compilation during container startup. No package install or restore in Docker. A .dockerignore file is supplemental. Check submitted bytes before Docker sees them. Control links, devices, path escapes, duplicates, unknown archives and platform mismatches. Scan image layers even where a later whiteout hides the file. Keep exported symbols for engineering in separate protected storage if needed.

**Runtime admission.** Admit linked binaries, required runtime libraries, certificates for public trust, approved configuration templates, CRS data, notices and generated web assets. Treat HTML, CSS, WebAssembly and required published browser JavaScript as runtime assets. Permit only the reviewed publish output. Reject raw C#, Razor, Python, TypeScript, native source and shell source, development scripts, original Hugo content, maps including embedded sources, PDBs, SDKs, compiler packages, headers, build trees, package caches, tests, private prompts, development keys and repository metadata. Detect content as well as extensions. Keep necessary secret references external. No source bind mount, init extraction or startup download may evade the policy.

Apply the same tests to unmodified third-party images. A signed upstream image is a candidate. If an inherited layer includes prohibited scripts or tools, reject it. Use a clean compliant base and externally assembled runtime closure, including libraries, certificates, users, licence notices and supported update provenance. Requalify the new digest. Do not remove a lower-layer file and declare success. Fulfil source distribution obligations separately from the runtime images. Review each dependency and Grafana redistribution independently.

## Alpine qualification

Use the [upstream CRS image variants](https://github.com/coreruleset/modsecurity-crs-docker) as candidates. Resolve a supported Alpine build against the repository-approved CRS 4.25.x LTS patch, connector and libModSecurity 3. Never assume a floating tag selects the required branch or that upstream provides a pre-hardened read-only image. Use an approved alternate runtime assembly if necessary. Lock each platform digest in the release manifest. An unavailable safe candidate blocks that platform. Alpine rule, decided 2026-12-23 (review.md Q8c): the newest stable Alpine release with at least 12 months of vendor support remaining on the build day, pinned by digest; under six months of remaining support fails the check. First release platform: linux/amd64 only (review.md Q8b).

Start from `deploy/gateway/compose.yaml`. Retain direct NGINX execution with the 002 rendered `/etc/openwaf/current/nginx.conf`, verified UID 101 and configured group, read-only configuration and root, controlled temporary and log writes, all capabilities dropped and no new privileges. Check actual module ABI, musl dependencies, resolver, trust stores, filesystem ownership and readiness on loopback. Preserve public address binding 443 → 8443. The current probe uses curl against port 8081. Prove the chosen runtime probe works under the same restrictions. Do not re-enable permissive upstream startup scripts.

Run matched cold start, transferred bytes, unpacked size, steady and peak memory, CPU, throughput, error rate and latency measurements under the same limits, TLS, rules, concurrency, duration and corpus. Record the baseline before changing the digest. Use existing k6 budgets agreed before testing. No assumed size or speed improvement. Budget rule, decided 2026-12-23 (review.md Q8d): the baseline is the current multi-image appliance, measured on the test VM and frozen with its digests before any consolidated image is measured. No measure (cold start, image size, memory, CPU, throughput, error rate, latency) may be worse than the baseline by more than 10 per cent, and resident memory may grow by less than 5 per cent between hour one and hour six of a six-hour soak. Without a frozen baseline, a different host or an unknown support date, the result is Inconclusive. Exercise a real approved policy decision as well as the synthetic marker. Repeat after restart, 008 rule-only change and rollback. Keep approved site extensions and local exclusions intact. Debian host APT maintenance remains with 005. Patch Alpine by externally rebuilding or replacing the runtime and verifying the deployed digest.

## Shared implementation

| Project under src/ | Responsibilities and allowed dependencies |
|---|---|
| CyberAus.OpenWAF | Root namespace for data objects, enums, safe outcomes and portable validation. No operational or transport dependency |
| CyberAus.OpenWAF.Services | Reusable decision logic, service interfaces and workflows. References the root project. No HTTP, browser, CLI parsing or direct host privilege |
| CyberAus.OpenWAF.Cli | Parse commands, establish an approved operator or machine identity, invoke shared services, translate output and exit status |
| CyberAus.OpenWAF.Api | Private Minimal API and, upon approval, Kestrel host for published content. Validate role, grant, origin and CSRF, then invoke shared services |
| CyberAus.OpenWAF.Web | Blazor WASM and MudBlazor using the root project and API only. No server service assembly or authority in browser payloads |
| CyberAus.OpenWAF.Telemetry | One compiled binary with two explicit, separately confined modes. Reuse event contracts without importing control-plane authority |

Use PascalCase noun types and verb-phrase methods with Async for task-returning methods. CLI and API each reference Services and the root contracts. Neither invokes the other as a process. Inject trusted adapters to existing destinations through narrow interfaces. Keep the actor, active grant and current state server-derived. Validate scope at the destination on every call. Never allow an API request to choose a shell command, filesystem path, signing key or actor. Keep host execution and backup credentials outside the API. Use the existing restricted activation channel. If unavailable, leave the operation pending or unavailable.

| Proposed CLI command | Shared action | Private API scope |
|---|---|---|
| `openwaf configure` | Validate and persist a scoped draft | Reuse 006 draft and reviewed activation operations |
| `openwaf validate` | Validate the full candidate through 002 | Return safe field and candidate results |
| `openwaf rules check` | Discover approved updates | 008 check and status |
| `openwaf rules update` | Submit eligible candidate to 005 | 008 scoped request with existing approval gates |
| `openwaf certificates renew` | Coordinate renewal with existing trust provider | Only approved certificate operations, never key export |
| `openwaf backup` and `openwaf restore` | Invoke approved 005 workflows under independent custody | Keep host-only by default. Existing explicitly authorised status may be read |
| `openwaf diagnostics` and `openwaf status` | Produce scoped, redacted observations | Safe management views only |

Freeze the actual 006 and 008 HTTP contracts before migration. For each shared operation compare normalised output, error category, observed revision, audit correlation and destination calls with equivalent scope. Test invalid, refused, stale, pending, interrupted, retried and successful requests. Preserve idempotency across transports. Avoid a second scheduler. Preserve 005 policy availability every 15 minutes and the 008 six-hour catalogue refresh. Carry forward CLI scripts only as external engineering tests or host migration aids until replaced. No runtime source mounts.

## Consolidated deployment targets

| Steady-state services | Core | Standard | Monitored | Full |
|---|---|---|---|---|
| Alpine public gateway | Yes | Yes | Yes | Yes |
| Private Kestrel management and separate Authelia | — | Both | — | Both |
| rsyslog, telemetry adapter, metrics exporter and Prometheus | — | — | All four | All four |
| Target count with approved Grafana omission | 1 | 3 | 5 | 7 |
| With optional approved Grafana | — | — | 6 | 8 |

Counts are conditional targets. Baseline handling remains mandatory if an amendment is pending. Count distinct images separately from running services. The adapter and exporter use one image and two containers. Scheduled maintenance runs on demand. Require verified equivalent logging, monitoring, identity and recovery where components are external. Keep Monitored dashboards unreachable without approved external private MFA access. No new public listeners.

**Management parity.** Inventory `deploy/management/compose.yaml` and the actual routing configuration. Map TLS termination, Authelia checks, trusted proxy handling, role enforcement at each destination, private application links, status, routing, response headers, cache rules, content types, static files and readiness individually. Test redirect handling and revoked sessions. Limit SPA fallback to permitted app routes. Keep `/` inventory-based and read-only. Verify `/setup`, `/api/setup`, `/docs/` and approved 008 actions independently. Serve published Hugo assets separately from the public GitHub Pages tree. Keep offline recovery guidance accessible if Kestrel fails. Stop the management service and verify gateway operation. Stop the public gateway and verify access to guidance. Do not expose Prometheus or Grafana directly.

**Telemetry parity.** In `deploy/monitoring/compose.yaml` replace Python and source volumes with the verified compiled role entry points. Preserve network_mode none on the raw adapter. Keep the exporter on approved monitoring and collector paths with no raw log mount. Keep distinct UIDs, narrow file permissions, bounded queues and restricted egress. Fail on missing or contradictory role selection. Verify delivery, schema, redaction, duplicate handling, outage recovery, error counts and source freshness against independent fixtures. Prove dashboard equivalents before retiring any required view.

## TDD order and cutover

1. Freeze independent baseline observations. Write negative contract, inventory, recipe and layer tests before tooling. Record failure reason and exact command. A broken harness does not count as red.
2. Publish a clean runtime fixture. After fixture contracts pass, Alpine qualification, shared models and isolated telemetry fixtures can proceed in separate paths. Coordinate shared release files with 001. No shared writes in parallel.
3. Test .NET models, JSON round trips and validation with xUnit first. Then test services with spies for destinations and order. Implement CLI, then HTTP handlers with integration tests. Use Playwright Chromium for isolated management states, then connected 006/008 workflows. Re-run earlier checks after each refactor.
4. Rehearse incremental cutover on disposable installations. Freeze writers, capture effective state and backup references, verify independent restore and next candidate, switch under 005, then verify active behaviour and actual privileges. Retire previous processes and source mounts only after parity. Do not leave a second writer or scheduler active.
5. On interruption reconcile observed state before retry. Retain prior eligible runtime-only digests and current revocations. A legacy image containing prohibited content is not an eligible fallback. Where necessary prepare a clean recovery build preserving prior behaviour before cutover. Isolate the affected surface when no safe state is available.

## Essential Eight

Target the repository’s [ASD Essential Eight Maturity Level Two baseline](https://www.cyber.gov.au/publication/essential-eight-maturity-model). Apply `specs/control-matrix.json` and `specs/acceptance.md`, including all inherited statements and operator actions. Check the edition and assignment changes at implementation. Keep engineering, release and customer results separate.

| Strategy | Practical acceptance |
|---|---|
| Patch applications | Include SDKs and build tools in build-input inventory, separate from runtime SBOMs. Record vendor release UTC. Observe the deployed fix. Preserve earliest deadlines and known-exploitation urgency. |
| Patch operating systems | Track Alpine base, host OS and running kernel independently. Verify image replacement, Debian updates and required reboots. Obtain customer-host evidence separately. |
| Multi-factor authentication | Verify Authelia and current destination grants. Exercise password-only refusal, WebAuthn, expired sessions, host operator MFA evidence and separately scoped machine identity. |
| Restrict administrative privileges | Separate publisher, approver, operator, scheduler, exporter and recovery roles. Test inactivity at 45 days, revalidation within 12 months, shorter grants and immediate revocation. |
| Application control | Verify permitted runtime artefacts, executable identities and enforcement on actual platforms. Attempt benign unapproved fixtures. Test host controls and customer endpoints separately. |
| Restrict Microsoft Office macros | Require inherited operator endpoint policy and negative enforcement evidence. No installer or report should require enabling macros. |
| User application hardening | Verify browser hardening evidence, CSP and other required headers, safe static asset handling and managed endpoint policy. |
| Regular backups | Back up a consistent deployment to independent custody. Restore on a clean host, preserve revocations and verify measured recovery objectives before unattended migration. |

Test UTC boundaries immediately before, at and after expiry. Apply 48 hours for critical or working-exploit internet-facing service and OS fixes, 14 days otherwise for those assets. Apply 14 days to browsers, Office, mail, PDF and security products and one calendar month for remaining classes. Earliest deadline wins. Triage unknowns urgently. Refresh advisory data every six hours, flag incomplete coverage after 24 hours without success and assess every 12 hours, on change and after remediation. Verify gateway configuration on change and at least every six months under ISM-1037.

The following links supplement the existing owners. Retain all 30 work orders and 107 baseline statement IDs. Reconcile exact assignments per profile and asset, including inherited endpoint and customer evidence. Reject missing, stale, duplicated or substituted evidence. Keep owner, source, UTC time, version, expiry, observed result, remediation, evidence reference and review due date.

| Requirement | Case | Inherited work orders |
| --- | --- | --- |
| FR-009-01 | CON-01 | INV-10 INV-11 |
| FR-009-02 | CON-02 | APP-10 EXE-10 |
| FR-009-03 | CON-03 | EXE-10 ADM-11 |
| FR-009-04 | CON-04 | EXE-11 VUL-11 APP-10 |
| FR-009-05 | CON-05 | OS-10 APP-10 INV-10 |
| FR-009-06 | CON-06 | ADM-11 EXE-10 |
| FR-009-07 | CON-07 | APP-10 VUL-13 BAK-12 |
| FR-009-08 | CON-08 | EXE-10 ADM-11 |
| FR-009-09 | CON-09 | ADM-10 BAK-12 LOG-10 |
| FR-009-10 | CON-10 | IAM-10 IAM-11 ADM-11 |
| FR-009-11 | CON-11 | VUL-10 APP-10 ADM-12 |
| FR-009-12 | CON-12 | IAM-11 ADM-11 USR-10 |
| FR-009-13 | CON-13 | LOG-12 IR-10 ADM-11 |
| FR-009-14 | CON-14 | IAM-12 LOG-12 IR-11 |
| FR-009-15 | CON-15 | INV-10 INV-11 ADM-11 |
| FR-009-16 | CON-16 | BAK-10 BAK-11 BAK-12 VUL-13 |
| FR-009-17 | CON-17 | VUL-10 VUL-11 VUL-12 VUL-13 |

## Constitution checks and complexity tracking

Record preflight decisions and post-implementation evidence separately. All are pending at specification time.

| Article | Evidence or review |
|---|---|
| I | Actual digests, matched workflows and origin receipts |
| II | Failure injection, restart, isolation and recovery without uninspected traffic |
| III | Effective permissions, real mounts, role separation and network observations |
| IV | Document why existing deployment settings alone cannot share compiled operations or remove source dependencies |
| V | Direct CLI, API and destination tests with missing and revoked authority |
| VI | Independent negative fixtures and red/green evidence by case |
| VII | Whole-image provenance, final digest, recovery eligibility and rollback results |
| VIII | Public-safe examples, runtime inventory and separate licence obligations |
| IX | Evidence and owner for each applicable maturity control and profile |
| X | An independent operator completes installation, validation and restoration using local guides |

Services is justified by two real callers. Telemetry has one binary and two authority domains. Keep management NGINX and required Grafana coverage until the corresponding change is approved and measured. No exception is implied.

**Open at release qualification** — the exact Alpine release digest and the frozen performance baseline with its measurements. Decided 2026-12-23 (review.md Q8a to Q8d): linux/amd64 only; the Alpine and budget rules above; CON-12 and CON-14 deferred. Use actual verified checkout contracts. Keep affected cutovers pending where inputs are missing. Continue unaffected work.

## References

[Docker build contexts](https://docs.docker.com/build/concepts/context/) · [CRS upstream packaging](https://github.com/coreruleset/modsecurity-crs-docker) · [ASD assessment process](https://www.cyber.gov.au/publication/essential-eight-assessment-process-guide)
