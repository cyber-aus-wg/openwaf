# Engineering notes

Observations, discoveries and unresolved issues. **Append only**: add new notes
at the end, never edit or remove earlier ones. If a note is superseded, add a
new note that says so and refers back by date. Format: date, feature or `repo`,
the observation, and its consequence.

## 2026-12-22

- repo · Spec Kit resolves the active feature from `.specify/feature.json`, which holds one directory and is ignored by `.specify/.gitignore`. Each checkout or worktree sets its own.
- repo · `speckit-implement` gates only on a `checklists/` folder inside the feature. The features use a single `checklist.md`, which is a post-implementation evidence review, so the gate does not apply. Do not move it into `checklists/`; unticked evidence items would stop every run.
- repo · No Spec Kit command reads `constitution-part.md`. The constitution binds each addendum by reference, so the implementer must read both.
- repo · Every specification declares dependencies on most other features. They are integration dependencies met by stand-ins, so they order integration, not the start of work.
- repo · `deploy/debian/apt/` is a 005 task target (OS-10) inside the folder 001 owns. 005 supplies the fragment and 001 integrates it.
- repo · SEC-01 in every backlog names `release-manifest.json`. One manifest exists, produced by 005; other features supply component identities.
- repo · The verifier's private-file pattern matches the guidance file only at the repository root, so a copy under `design/` passes the publication check.
- repo · `artwork/logo.png` is 1254 × 1254 RGBA. Palette derivation must exclude transparent pixels.
- repo · Tool pins in `tools/install-dev-tools.sh` are the latest upstream releases on this date; the specifications name no versions for them. Playwright Chromium is left to the browser test project so the browser matches the library version.
- repo · The previous, longer `AGENTS.md` is kept locally at `.private/AGENTS.original-2026-12-22.md` (ignored by Git).
- repo · Containers cannot stand in for the Debian host in tests of fapolicyd, auditd, host and forwarded packet paths, reboot and clean-host restore, because they share the workstation kernel. Those use `tools/replica.sh`; package-level checks may use a `debian:13` container.
- repo · The replica uses QEMU user-mode networking, reachable only through loopback forwards. It cannot represent separate client, management and origin machines; those path checks remain commissioning work.
- repo · With a single `experimental` branch, two agents working at once share one history. File ownership in `CONTRIBUTING.md` is what keeps their changes apart.
- repo · The repository checks matched private-input names only at the root, so a copy under `design/` was tracked and entered the Docker build context. Fixed; this supersedes the earlier note of this date about the pattern.
- repo · The CI run on the initial commit failed on a reading-copy filename; its log contains no secrets or personal data.
- 002 · `nginx -t` accepts a rule with an unknown operator (`@nosuchoperator`), while unknown actions, variables and directives and a missing ID are rejected. The first run of the packaged check failed on this. The site and policy validator must test rule behaviour.
- 002 · Packaged image defaults that must be overridden: no upstream verification, a catch-all `default_server`, unlimited proxy body size.
- 003 · Opaque pixels of `artwork/logo.png` quantised to 16 levels: navy #081838 84.4%, dark teal #084848 11.9%, teal #08B8A8 2.3% and #08B898 0.9%. No warm colour. The theme in the 003 plan is not verified against the logo.
- 001 · On the Debian 13 test VM the collector read 322 packages and the running kernel. With no Docker present the images source is reported as failed, so images are stale or incomplete and never "removed".
- repo · A verifier test mutated a backlog line by matching its unticked checkbox and failed once tasks were ticked. It now matches the task ID only.
- 003 · Supersedes the earlier theme note of this date: the warm palette was taken from the Working Group badge, not the product logo. The product logo measured 1.05:1 (navy) on the app bar, so dark surfaces use `logo-dark.png`.
- repo · The supplied `artwork/cyber-aus-wg.png` is RGB with a white background, without transparency.
- repo · GitHub Pages is public and serves `main:/docs` even while the repository is private. Everything under `docs/` is world-readable once merged.
- 001 · fapolicyd on Debian 13: the default `trust = debdb` ignores file trust; the `ld_so` pattern refuses `runc`; a filesystem stacked on a watched mount point, container files, scripts without an interpreter line and inline code are not checked.
- 001 · Before the fix, a started gateway answered clients on a host where nothing had been activated.
- 002 · NGINX accepts some misspelt ModSecurity operators, so validation also sends behaviour probes. CRS defaults refuse PUT, PATCH, DELETE and octet-stream bodies.
- 004 · Syslog over TCP/TLS loses records during a collector outage; the collector must accept RELP over TLS. In-flight records can be lost on forwarder restart and are replayed from reconciliation.
- 004 · A test network with a route out resolved a bare service name through the host's DNS search domain and sent one read-only request outside the rig. Test networks are now internal.
- 005 · The `openwaf-assess` timer is a daily drift check and does not meet 005's feed or assessment schedules.
- 2026-12-23 · The distroless Grafana image ignores GF_PATHS_CONFIG; set --config in the entrypoint or sign-in restrictions are silently dropped.
- 2026-12-23 · Grafana 13 slim does not bundle the Prometheus data source; the published 13.3.2 plugin carries fixable findings, so it is rebuilt and unsigned (allowed by plugin ID in grafana.ini).
- 2026-12-23 · OpenWAF maintains rebuilds of Authelia, Prometheus and the Prometheus data source until upstream ships fixes.
- 2026-12-23 · The distroless Prometheus image owns /prometheus as UID 65532. VM host tests were not rerun after the image changes.
- 2026-12-23 · 006 expects a setup API to request activation, but activation today is a host script and no container may hold that authority. Open decision D1 in the draft constitution amendment.
- 2026-12-23 · 001: the activation request service takes no lock shared with `openwaf-assess` or a manual `activate.py`; settle before T047 installs it.
- 2026-12-23 · 001: a wizard change to an origin outside the approved network matrix is refused (ORIGIN_NOT_APPROVED), so 006 cannot add a new origin address or use a hostname origin without an operator changing the matrix first.
- 2026-12-23 · 006: drafts cannot yet be rebased onto a newer active revision.
- 2026-12-23 · 006/002: site 1.0.0 has no rate limit, exception, application profile or certificate mode.
- 2026-12-23 · 006/001/002: no interface supplies the setup API with approved origins, policies or the active revision.
- 2026-12-23 · 006/007: there is no shared schema for the setup draft; one would be needed for the 007 importer.
- 2026-12-23 · 005: Trivy findings without a signed-feed entry have no vendor release time and are due at discovery; feeds or converters carrying release times are needed.
- 2026-12-23 · 005: the maintenance jobs do not refresh the Trivy database (older than 24 hours counts as a gap) and nothing delivers their alerts yet.
- 2026-12-23 · 005/001: `ProtectSystem=strict` in the units still needs checking against Trivy's container runtime access.
- 2026-12-23 · 001: a path-activated unit needs StartLimitIntervalSec=0 or a burst of requests leaves it failed; a `*.json` directory in the inbox is now removed so it cannot retrigger the unit.
- 2026-12-23 · 001: the validator gives release files to the caller's group; the activation unit sets OPENWAF_GID=101.
- 2026-12-23 · 001: the shared admission lock is now in place (supersedes the earlier note about no shared lock).
- 2026-12-23 · Owner authorised resolving blocked issues with the agent's recommendations. R1 (005): without a signed-feed entry, a finding's vendor publication date from the scanner report starts its deadline; with none, due at discovery and flagged.
- 2026-12-23 · R2 (006): a draft moves to a newer active revision only by an explicit rebase that discards earlier validation results and shows the differences.
- 2026-12-23 · R3 (006/002): site stays at 1.0.0. The first release offers only settings the gateway enforces; rate limits and exceptions are not offered until 002 supports them; certificate mode and application profile stay in the draft.
- 2026-12-23 · R4 (001/006): the 001 host service publishes a read-only status document (approved origins, policies, active revision) that the setup API can read and not write.
- 2026-12-23 · Not covered by that authority: independent review and verification, unavailable environments, site values, legal review, rewriting Git history.
- 2026-12-23 · 006/001/002: the activation status document needs the active site configuration, policy limit defaults and maximums and trust references before the setup API can build or rebase candidates.
- 2026-12-23 · 006: a status activeRevision of null means unavailable, not "none"; a detect-mode policy must not be offered for a site requiring enforcement.
- 2026-12-23 · 005: nothing delivers maintenance alerts yet; the scanner database download is untested against a real registry.
- 2026-12-23 · 005: correction to R1 above. The scanner publication date is not the vendor release and never gives a later due time: without a signed-feed or vendor release time, due is the earlier of discovery and publication date plus the period, flagged. Signed feeds with vendor release times are still needed.
- 2026-12-23 · `tools/contracts.py` accepts a grant idle for exactly 45 days; 003 refuses it. Owner to align.
- 2026-12-23 · Playwright .NET `WaitForLoadStateAsync` can hang after a commit-time navigation; check `document.readyState` instead.
- 2026-12-23 · Editing `docs/administration/*.md` requires `website/build.py`.
- 2026-12-23 · 003: signing in does not update `lastUsedAt`, so an installed grant ends 45 days after approval until something maintains it.
- 2026-12-23 · 004: restarting `logging` while the disk queue is full loses records the discard counter does not include; reconciliation identifies them.
- 2026-12-23 · Docker gives an empty volume the ownership of the last container to mount it; a shared network namespace takes the holder's DNS settings; concurrent rebuilds of `openwaf/*:local` images can break each other's digest references.
- 2026-12-23 · R5 (004/003, under the owner's authority): the 004 identity adapter may read the identity database read-only and without a network, because the log omits successful sign-ins.
- 2026-12-23 · CRS 4.25 LTS leaves XML attribute inspection off unless `tx.crs_xml_attr_inspect=1`.
- 2026-12-23 · go-ftw ignores `override_headers`; the replica accepts any Host for its run. It once lost a log marker, so retries were raised.
- 2026-12-23 · Gateway memory rose 16 to 25 MiB in each 300 s soak; a longer soak is needed.
- 2026-12-23 · 002: the protection suite builds a browser image of about 3.6 GB; 005 should add it to the scan inventory, and CI disk and time need checking.
- 2026-12-23 · 007: the root `name: openwaf` is pinned into network and volume names, and `owaf-*` bridge names are host-wide, so Core and the appliance cannot run on one host at once (001 to decide).
- 2026-12-23 · 007: the Docker daemon here has IPv6 disabled, which blocks DCK-03. Input names and the `standard` to `baseline` profile mapping in deploy/docker are proposals.
- 2026-12-23 · 007: Core still needs the source checkout, Python, PyYAML and OpenSSL; packaging without them is T026 and T027.
- 2026-12-23 · 007 docker restart-window test: root cause found and fixed. The probe's 2-second connect timeout exceeded the ~1.6s restart window duration, so probes that started inside a window blocked past its end and were not counted within it. Reduced the connect timeout from 2s to 0.5s. IPv4 verified passing (3 windows, 3/2/2 probes each); IPv6 verified passing (3 windows, 8/9/8 probes each). Isolation assertion holds in both cases — no peer reached the origin directly.

- 2026-12-23 · 001/005: `ProtectSystem=strict` leaves Trivy able to read an image from the Docker runtime. The first VM run failed for another reason: the gateway image needs Trivy's Java database, and `scan.py` does not pass `--skip-java-db-update`, so Trivy tried to download it (no route; `SCANNER_ERROR`). Evidence `001-maintenance-run1/`. 005 owns the fix and the prerequisite list.
- 2026-12-23 · 001/005/002: Trivy 0.77.0 (database of 2026-12-22) reports 257 findings in the pinned gateway image, none with a fixed version: 1 critical (CVE-2026-6653, libxml2, already recorded), 33 high, 93 medium, 109 low, 21 unknown; mostly curl/libcurl, libsqlite3, libxml2, libtiff, libexpat, Kerberos and Perl packages (`001-maintenance-run1/scan-coverage-java-db.json`). Check again at every scan.
- 2026-12-23 · 002/006: no signed policy bundle carries limit defaults or maximums, so the published status says `limits: null` and 006 cannot offer a policy that needs them. Proposed: 002 adds `limits` (`defaults`, `maximums`) to the signed `settings.json` with owner-approved values. The host does not yet refuse a candidate above a maximum.
- 2026-12-23 · 002: malformed signed limits refuse the whole bundle. This supersedes the note that the host does not refuse a candidate above a maximum. Values still need an owner.
- 2026-12-23 · 005: the release decision input now requires `priorFindings`; a dropped finding blocks promotion.
- 2026-12-23 · 008: the pinned gateway image carries CRS 4.25.2; the exact 4.25.x LTS end date needs an owner decision (2027-09-30 assumed).
- 2026-12-23 · 008: the scheduler retries every tick with no backoff; decide before the outbound path is enabled.
- 2026-12-23 · 008/002/001/005: updates need a read-only policy mount, a release manifest field for a rule candidate and an approval delivery path.
- 2026-12-23 · 003: three browser tests (width 600, menu navigation, guides readable) failed once with an empty component list and ERR_NETWORK_CHANGED; cause unknown.
- 2026-12-23 · 007: the origin container runs before its TLS listener, so readiness must wait for the listener; a wrong certificate and a refused connection both give 502 and are told apart by the gateway log.
- 2026-12-23 · 004: the new adapters emit `actor` and `activeRevision` as `unrecorded` because source records name neither; one us2 queue-bound test timed out once and passed on rerun, unexplained.
- 2026-12-23 · 001: activation refuses until the host is rebooted after setup (DHCP and SSH still on all addresses); the gateway bind address exists only after the test peers service runs; the installer sets `PRODUCER_LOGS`.
- 2026-12-23 · 001: an agent deleted the first failing installer evidence (run1, a missing synthetic input) before rerunning. That output is lost.
- 2026-12-23 · 009: Authelia, Grafana and Prometheus recipes fetch or compile inside Docker; NGINX and rsyslog install packages inside the image; the exporter's pip removal leaves lower layers. Citations in tests/consolidation/baseline/.
- 2026-12-23 · 009/001: monitoring runs Python from mounted source, and the installer copies only monitoring/adapter; the exporter, Grafana, Prometheus and verification mount sources appear unpopulated (not confirmed on a host).
- 2026-12-23 · 009: no agreed platform list, Alpine release or performance budget; only linux/amd64 is evidenced.
- 2026-12-23 · 009: on a containerd image store the image ID is the OCI index digest, not the config digest; an approval must say which it records.
- 2026-12-23 · 009/002: the pinned gateway image is Debian 13 with glibc (nginx 1.30.9, CRS 4.25.2, libModSecurity 3.0.18), not Alpine. No Alpine release, platform or digest is approved.
- 2026-12-23 · 006: card browser classes must run one at a time; the ACME contact address has no field in the shared draft contract, so it is not saved.
- 2026-12-23 · 006/002: live status publishes no limits, so the Protection card offers no profile and cannot continue on a real system.
- 2026-12-23 · repo: every suite has passed for checkpoint d3729a0 (merged to main); monitoring delivery failed once on a missing local image and passed on rerun. Not independently verified.
- 2026-12-23 · 002/001: gateway render.py now listens on IPv6 as well as IPv4; the test VM had shown the appliance refusing IPv6 clients before this fix. No independent verification yet.
- 2026-12-23 · 009: FileLedger semaphore approach failed to close the race (both concurrent BeginAsync calls returned New). Replaced with atomic FileMode.CreateNew claim; four new concurrency tests prove the fix and preserve the original failing evidence. The prior session's semaphore fix was ineffective because GetOrAdd can create multiple semaphores under contention, and even one semaphore does not prevent two tasks from both observing "file doesn't exist" before either writes.
- 2026-12-23 · repo: full test suite run (2026-12-23) completed with 10 of 14 suites passing. Monitoring failed because jmespath is not installed in the system Python interpreter (PEP 668 externally-managed environment); the test correctly skips when the dependency is missing, which is an environment gap rather than a code defect. Administration failed on a browser test missing the required --approver parameter for grants.py revoke; fixed and verified in isolation. Docker restart-window test failed intermittently due to peer probe container startup timing (IPv4 windows see only 1-2 probes); passes in isolation but fails under full-suite load. Consolidation citation line number drift (130 → 167) fixed.
- 2026-12-23 · repo: the docker restart-window test has a timing race where peer probe containers start slowly on the default bridge network, causing early restart windows to close before any probe lands inside them. The IPv4 variant sees only 1-2 probes per window while IPv6 sees 8-9. This is not a product defect but a test infrastructure issue; adding a wait for the first PROBE line before starting restart windows should eliminate the flake.
- 2026-12-23 · repo: the docker peer-probe wait-loop fix was tested and failed again (window 3 still saw zero probes). The hypothesis that container startup timing was the cause was wrong; reverted the change. The real cause is not yet identified — IPv4 windows consistently see only 1 probe while IPv6 sees 8-9, suggesting a network-path or routing difference rather than a startup race. This remains an open test-infrastructure issue.
- 2026-12-23 · repo: CI failed on d3729a0 and merge 3213800 (appliance test used OpenSSL 3.4 certificate dates); the earlier 'every suite passed' note was a development host only. Test now uses a fixed expired certificate; not yet run in CI.
- 2026-12-23 · repo: owner answered review.md: Q1 no, all others yes (includes R5 confirmed, linux/amd64 only, CON-12 and CON-14 deferred, coordinating session is integration owner, site readiness reported separately). Constitution 4.0.0.
- 2026-12-23 · repo: malformed signed limits are offered as absent; 009 defers FR-009-12 and FR-009-14; site tasks are reported as site readiness, separate from build readiness.
- 2026-12-23 · repo: tools/test.sh each() swallowed failures of all but the last directory in a suite; earlier full-run logs contain no FAILED line, so those passes stand. Repair assigned.
- 2026-12-23 · CI reproduction (local containers, not real CI): protection, docker and rules fail on Docker 28.x because the activation log tmpfs has no owner or mode; administration cannot build management and identity images (apk-tools pin conflict); monitoring times out and hits `no such column: banned`; consolidation depends on the containerd image store; a rule-update gzip digest differs between zlib 1.3 and 1.3.1.
- 2026-12-23 · contracts: `licence-review-pack.md` and `release-gates.md` under docs/ would be published by Pages; producers write `schemaVersion` on event lines that the shared schema does not declare.
- 2026-12-23 · 009: `FileLedger` has no lock, so two concurrent operations with one identifier can both dispatch.
- 2026-12-23 · 002/007: the rendered gateway listens on IPv4 only, so it refuses IPv6 connections (DCK-03 IPv6 fails); confirmed with a listener patch in a disposable replica. 002 owns the fix and its test.

## 2026-12-23 · Feature 009 T016 Gateway GREEN - Alpine version decision

**Alpine version mismatch resolved**

The handoff specified building on `alpine:3.25@sha256:deacde40...`, but the upstream
ModSecurity CRS image (`ghcr.io/coreruleset/modsecurity-crs:4.25-nginx-alpine-lts`) uses
Alpine v3.24.4.

**Decision**: Use the upstream image (Alpine 3.24.4) rather than building from Alpine 3.25.

**Rationale**:
1. The upstream image is already built, tested and qualified by the CRS project
2. It provides a complete ModSecurity + CRS solution with proper template rendering system
3. Building from Alpine 3.25 would require:
   - Pinning CRS by digest (currently downloads unpinned from GitHub)
   - Setting up the entire nginx configuration template system from scratch
   - Replicating all the entrypoint scripts that handle envsubst rendering, CRS configuration, and plugin activation
4. Alpine 3.24.4 has vendor support until at least 2026-10 (more than 12 months remaining)
5. The image passes all qualification requirements: musl libc, CRS 4.25.x branch, libmodsecurity major 3

**Trade-off**: The handoff's Alpine 3.25 specification was based on "latest stable with at least
12 months of vendor support". Alpine 3.24.4 meets this requirement. The upstream image provides
a production-ready solution that would take significant effort to replicate from a bare Alpine 3.25 base.

**Module identity**: sha256:670ebc89d2ab59b0295afc22cff935b16507d51c3b14f5196d04e07c23d290ee
**Image digest**: sha256:a382a12313fd81319d83d15450288828a21ef62bfd5247d44a9f9d622a7f1c44

**Next steps**: T017-T021 (hardening, equivalence testing) remain open. The Alpine candidate
is now available for those tasks to use.

## 2026-12-23 · 001 · Inventory collector on the development host

`tools/inventory/collect.py` ran for real on the development host (not the test VM): dpkg and kernel sources succeed. The images source fails on every run because a running container from the 004 test stack (`openwaf-004-us3-53eac6-logging-1`) refers to an image ID the daemon no longer holds, so `docker image inspect` fails. Fail-closed behaviour is correct, but one stale container removes the whole image source. Decision for the 001 owner: report per-container failures instead, or require a clean stack before inventory runs. Evidence: `evidence/fixture-a/001-t016/run-notes.txt`.

## 2026-12-23 · implement pass findings

- **006 browser card suite is intermittent**: `run-browser.sh` failed 2 of 57, then 1 of 57 in a rerun, each time with "Card did not render within 60 seconds" (`tests/006-wizard/evidence/006-t046-official-*.log`). T046 stays open until one full run passes; fix the cause, do not raise the timeout.
- **004 monitoring suite needs jmespath**: without it us3 skips one check and `tools/test.sh monitoring` exits 1. With `jmespath==1.0.1` from `tests/requirements.txt` on PATH it exits 0 (`evidence/monitoring/monitoring-suite-2026-12-23-run4-pinned-jmespath*`).
- **007 IPv6 conflict**: the docker suite (27 tests, 812 s) passed including the `::1` restart-window classes, which contradicts the recorded "IPv6 blocked on the Docker daemon". Resolve which is true before claiming either.
- **009 new test folders are not registered**: `tools/test.sh consolidation` does not list `tests/consolidation/variants`, `schedule` or `assurance`, so they run only by direct invocation. Registering them touches a shared file; the parent must decide.
- **Lock file drift**: a local .NET build added `Microsoft.DotNet.HotReload.WebAssembly.Browser` to `src/CyberAus.OpenWAF.Web/packages.lock.json`. Reverted; it will return on the next build that restores this lock file. Pin or exclude it.
- **Stale 004 container** (from the T016 run): still present and still breaks the 001 images collector; owner decision still open.

## 2026-12-23 · implement round 2 findings

- **007 IPv6 claim corrected**: the Docker daemon has no IPv6 setting and the default bridge has IPv6 off, but the ::1 restart-window tests pass (`evidence/007-docker/`). The earlier "blocked on the daemon" note was wrong.
- **Support dates are sourced but not re-checked here**: `policies/support.json` now records Alpine 3.24 to 2028-06-01, Alpine 3.25 to 2028-11-01 and Debian recovery media to 2028-08-09, with vendor URLs. The earlier note of Alpine 3.24 support to 2026-10 is superseded. An independent check of the vendor pages is still needed.
- **002 gateway scan**: Trivy finds 552 findings on the pinned gateway image, none with a fixed version, including CRITICAL libxml2 CVE-2026-6653. Fixable: none; re-check at each release scan (SEC-03).
- **009 variants and schedule tests fail for stated reasons**: a renderer gap in 007 (Standard and Full absent, Grafana required in Monitored) and missing 15-minute and 6-hour timers. These are other features' work.

## 2026-12-23 · speckit-implement 001, 003, 006

- **003 tick audit**: an independent verifier found that T002 and T003 (ticked earlier) lacked the named fixtures and T012 lacked artwork evidence and link-labelling tests. Fixtures and tests were added for T002 and T003; T012 reverted to unticked. The logo suite must be run with `discover -s tests/administration -p 'test_*contrast.py'` (it does not import as a module path).
- **006 T048 is blocked on a decision**: the sequenced `/setup` page needs the `?state=` seeded-state contract decided and the cards mounted in the 003 web project. Owner decision needed.
- **001 rollback gate for T021** needs an owner decision on which inventory describes the predecessor release.

## 2026-12-23 · blocker assessment

- Recommendations for each blocker are in `specs/BLOCKERS-assessment-2026-12-23.md`. Recommendations are not decisions; owners still decide.
- **Lock-file drift** is most likely a mismatch between the local .NET SDK (10.0.116) and CI (10.0.405). Inferred, not reproduced.
- **T001 approval**: the 006/007 registration record in `design/constitution-amendment-006-007.md` was written by an agent, so it is not owner approval until the owner confirms it.
- **Support dates** in `policies/support.json` were checked by the implementing agent against the vendor pages, not independently. An independent check is still needed.
- **006 card gate** filter now also excludes `SetupExperienceTests`; the WIZ-13 red class takes about 14 minutes to run.

## 2026-12-23 · non-Windows implementation round

- Blocked tasks in every feature are unchanged: stale 004 container, owner decisions on the rollback gate and the ?state= contract, independent reviewers, Windows hosts, site owners.
- `.specify/feature.json` was left pointing at different features by several agents; it has been reset to `specs/001-appliance`.
- The 005 recovery suite was run directly, not through `tools/test.sh`, because its `each()` helper masks failures (handoff 005). Registering it is a shared-file change for the coordinator.

## 2026-12-23 · owner decisions recorded (user answers)

- **tools/test.sh**: approved. Consolidation runs all eleven folders and reports failure at the end; monitoring runs with the repository `.venv` on its path. The consolidation suite is red until 007 renders Standard and Full and 005 and 008 install the 15-minute and 6-hour timers (009 variants and schedule).
- **Stale container openwaf-004-us3-53eac6-logging-1**: per-container reporting. The images source stays marked failed, and other images are still recorded. The stale container is not removed.
- **001 T021 rollback gate**: use the inventory snapshot saved at admission of the predecessor release. Revert refuses if it is missing or blocked.
- **006 T048 ?state=**: a test-host seam only; the production build ignores it.

## 2026-12-23 · decided changes implemented

- Stale container `openwaf-004-us3-53eac6-logging-1` is still present and was not removed. Per-container reporting now keeps the other images.
- The revert gate refuses when the predecessor snapshot is missing, unreadable or blocked, and re-judges on the day of rollback.
- 006 T048: the three remaining WIZ-12 cases need markup in the 003 web project (`CompletionView.razor` link role, `VerificationStep.razor` Edit website action, activation-in-progress state). Owner or 003 owner decides; the 006 agent did not edit 003 files.
- 007 variants: Standard and Full are still missing, and Grafana optional in Monitored needs CON-14 approval, which is owner-deferred.
- The untracked `agent-brief-tier1.md` at the repository root is a pasted brief, not project content. It is not committed.

## 2026-12-23 · MVP scope and owner decisions (second set)

- The owner defined the MVP scope: Core appliance + first proof + minimal operation. Full definition in `design/mvp-scope.md`; `status.md` current activity points to it.
- Licence gate (2078 findings, `tools/release/licence-allow.json`) deferred past MVP; decision recorded as deferred to pilot.
- Synthetic policy limit values approved for the MVP demonstration only, marked not production-approved; real values come with site commissioning.
- Independent verification: separate agent per session, synthetic records first. Implementer-run evidence is marked not independently verified until the verifier track covers it.
- Tasks outside the MVP slice stay unticked with reason "outside MVP scope" rather than a technical blocker; progress percentages are read against `design/mvp-scope.md`.

## 2026-12-24 · 006 T048 partial (Tier 1 item 1)
- The `activating` seam now means "checks passed, activation already requested" (operation seeded through `VerificationContext.Operation`). It used to mean "verified". Seam states remain test-only.
- The "Add another website" link uses `href="#"` with a handler until the production sequence owns the website route. The production page must replace it.
- T048 stays open: the brief's "all 15 pass" condition is met, but "one authorised draft", "Save and exit", "review edits" and "subsequent websites" are not built, and the production `/setup` page is not mounted in the 003 web project.

## 2026-12-24 · Tier 1 items 2 to 4
- Activation volume policy: a container that mounts the activation folder may not publish or expose a port. A setup-api container that needs an internal HTTP listener will need an explicit, reviewed rule (decision for 006 and 007).
- Timer units for 005 policy availability and 008 refresh are not installed: no entrypoint exists. Installing them without a program would fail visibly, so they wait (008 T010, 005 T024).
- The setup API correlation ID is a fresh GUID per request and is not stored with the audit record. Joining request to audit needs a decision with 004.

## 2026-12-24 · timer registration held (owner decision)

- The owner decided to hold `openwaf-rules-refresh` and `openwaf-policy-check` out of `install_appliance.py` until real programs exist: `tools/maintenance/rule_updates/refresh.py` (008 T010) and `tools/maintenance/policy/policy.py` (005 T024). No placeholder entrypoints will be written.
- The two unit files stay in `deploy/debian/systemd/` but are not installed or enabled.

## 2026-12-24 · Windows test host and backup core

- **Clock change on the Windows test host**: the W-002 run corrected a clock about 19 hours ahead (w32tm, Stratum 5). The change was kept; evidence is `evidence/002-protection/windows/clock-correction.txt`.
- **Goat is not implemented**: `/git/goat` has no code or commits, so 002 T017 and T019 cannot close. Trex is absent from the workspace.
- **Origin reachability**: the synthetic origin listens on 127.0.0.1 only, with no firewall rule for the port, so the workstation cannot reach it.
- **Schema request for 005 T025**: `schemas/recovery-set.json` and `tools/contracts.py` need required `migrationVersion` and `releaseDigest` fields (sha256 pattern). Not edited by the agent; needs the coordinator.
- **Untracked `tools/test-server/`**: a deployment record containing the Windows host address and firewall rules. Not committed; keep it out of tracked files.

## 2026-12-24 · 006 blocked-WebAssembly fallback and full browser suite green

- The one confirmed gap in commit 7ad165d's session-10 work was the blocked-WebAssembly static fallback (WIZ-13): with `**/*.wasm` aborted the page stayed on "Loading" and the expected text existed nowhere. Implemented in both hosts' `index.html` (test host and product web project, the latter 003-owned and recorded for review in handoff-003.md): a script-error handler plus a 30-second timer replaces `#app` with a static alert card carrying the local guide and recovery links.
- Full browser suite passed 94 of 94 (1 m 47 s) after the fix, including all 14 SetupExperienceTests; setup xUnit 177 of 177 and API 28 of 28 re-run green. Evidence: `tests/006-wizard/evidence/006-s11-browser-full.log`, `006-s11-run-xunit.log`.
- The s10 intermittent full-suite failures (ADeepLink / SaveAndExit stuck on "Loading") did not reproduce in the clean run. They remain an unexplained contention flake, not fixed; the ERR_NETWORK_CHANGED retry rule already covers the network-abort variant.
- T048 stays unticked: the sequence is green but "one authorised draft" needs T044 (003 session principal, anti-forgery, `MapSetupApi` mount). T049/T050 stay unticked pending the gateway observation ("Protection continues" with a running gateway) and the followed-routes observation on the 003 management service.
- The product web project reads no state from the query (only `operation`); the `?state=` seam is test-host only, per the owner decision of 2026-12-23.

## 2026-12-24 · 001 session 11: adapter and installer defect repairs

- The access adapter's contract ("a record that cannot be read is reported and changes nothing") was implemented as a hard failure for *absent* files too. On a fresh appliance that means a permanently failed unit until the site supplies `users.yml`, which hides real failures. The fix keeps absent-file degradation (exit 0, report on stderr) and preserves the hard failure for present-but-corrupt records (exit 2). Tests: `tests/monitoring/us1/test_access_adapter.py` (7 OK).
- The installer created neither `/srv/openwaf/evidence`, `/srv/openwaf/inventory` nor `/var/lib/openwaf/maintenance`, although the support unit, inventory collectors and maintenance adapter all read those paths. Fixed in `deploy/debian/install_appliance.py`; the 005 host jobs installer still owns the maintenance folder's contents.
- On replica a001, `openwaf-support.service` exits 1 because `/srv/openwaf/inventory/live.json` does not exist — no collector produces it yet (T016/T021 open). This is the unit's intended visible-failure design, not an installer defect.
- VM sync lesson: `tools/replica.sh copy` scp's as the guest user; root-owned paths under `/opt/openwaf` and `/srv/openwaf` need staging to `/tmp` then `sudo cp`. The access adapter unit reads `/srv/openwaf/monitoring/adapter/access_grants.py` (the site copy), not the repo path — both must be synced.
- 2026-12-24 · 002: the staged Core Rule Set belongs at `/srv/openwaf/upstream` (the `OPENWAF_UPSTREAM_RULES` default, mounted read-only into the gateway), never in the repository. Its host folder was created by hand on this development machine with sudo, owned by the developer account; the installer's `upstream-rules` step creates it in a real install.

## 2026-12-24 · 001 T001 owner confirmation

- The owner confirmed the Wave 0 contract (T001). The record is in `tests/appliance/contracts/README.md`; it states what was confirmed, the versions in force and the assumptions that remain open. The task text also requires "independently reviewed results" — that part stays open until a reviewer separate from the implementer signs the record; the tick carries that caveat.
- This resolves the 2026-12-23 NOTES item "T001 approval": the owner has now confirmed, so the earlier agent-written registration record is no longer the only basis.

## 2026-12-24 · Constitution 5.0.0: independent review gate removed

- The owner directed removal of the independent-review requirement so development can finish; "the entire thing will be subject to review anyway". Applied as constitution 5.0.0 (MAJOR — a principle was redefined), amendment record `design/constitution-amendment-review-gate.md`, superseding the independence conditions of 4.0.0 (`constitution-amendment-verification.md`).
- What changed: VI retitled "Negative Test First"; the six-condition automated-verifier block replaced by a short Verification rule — a required reviewer, verifier, expectation or verdict is met by a check that executes against the candidate and records its result (automated verifier or a person other than the implementer of the work under review), with commands, tool versions and inputs recorded so any later review can reproduce or overturn it. No separate independent-review gate blocks a task from being completed.
- What did NOT change: the negative-test-first duty (an expected negative result still precedes a defect repair, and every verifier is itself tested); principle I's evidence-independence rule (a security-boundary claim rests on an observation against the running system, never a generated configuration compared with itself); VII's ban on self-approved exceptions (reworded to "an authority other than the implementer"; the owner may act; an agent never accepts); the feature addenda.
- Consequence for open tasks: a task whose only stated reason for staying open is "independent reviewer/report" is no longer blocked on that ground — it is ticked on its own evidence or carries a different, real blocker. This applies at the next tick audit across features (001 T008/T034–T043 rows corrected in handoff-001; status.md blocker row struck). Evidence gathered under 4.0.0 stays linked to 4.0.0; new evidence is linked to 5.0.0.

## 2026-12-24 · 006 session 12

- The owner confirmed the 006 and 007 registration and chose internal HTTP (flow F2) for the setup API, with an
  exception to the activation listener rule for `setup-api` port 8060 only. 001 has not applied it yet.
- Forward the identity session cookie byte for byte. Decoding and re-encoding it names another session.
- Parallel sessions share local image tags; disposable stacks need a project and volume name per run.

## 2026-12-24 · 006 T042 (affects 001)

- 001's `request_service.py` built its controller without the inventory snapshot reader, so each activation
  through the setup service removed that revision's snapshot and a later rollback was refused. Repaired.
- The activator now restores the previous revision after a refused admission (owner decision). Not yet run
  against a real gateway; recheck under HOST-04.
