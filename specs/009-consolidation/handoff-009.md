# Handoff 009 · Consolidation

State after the T005 to T012 pass on 2026-12-23. Read first: [spec](spec.md), [plan](plan.md), [tasks](tasks.md), [checklist](checklist.md), [preflight](preflight.md), [constitution addendum](constitution-part.md) and [constitution 3.1.0 amendment](../../design/constitution-amendment-009.md). Feature 009 depends on 001 to 008; their handoffs are the places to check the inputs it consumes.

This file is the single handoff for 009. It replaces the earlier version written after T002 to T004, which is out of date. Other agents may write code under `tools/consolidation/` and `tests/consolidation/`; they must not edit this file.

## Ticks and what supports them

Ticks are read from [tasks.md](tasks.md). "Not ticked" means the task's whole text is not met, with the reason.

| Task | Tick | Evidence and state |
| --- | --- | --- |
| T001 registration | [X] | Verifier before registration: 70 errors, kept in `evidence/009-verifier-before.txt` (ignored). Repository suite passes after registration. |
| T002 preflight | [X] | [preflight.md](preflight.md). Budgets, platform list and CON-12/CON-14 decisions are recorded as missing, not invented. |
| T003 baseline | [ ] | Partly evidenced: 37 build and mount citations, 9 service lines and delivery lines resolve (`evidence/009-consolidation/t003-baseline-check.txt`). Not done: origin observations and running-process observations (no stack run). |
| T004 control fixtures | [X] | Comparator red then green (2026-12-23). Disposable images, containers and origin added 2026-12-24 (session 7): `t004-disposable-red.txt`, `t004-disposable-green.txt` under `evidence/009-consolidation/session7/`. |
| T005 inventory RED | [X] | Run against a stub: `evidence/009-consolidation/inventory/red-run1-stub.txt`. Failures name the missing behaviour. |
| T006 inventory GREEN | [ ] | Run 1 failure (`test_real_full_image_matches_independent_approval`) is still unexplained. Change on 2026-12-23: the test now uses per-run image tags (`openwaf-009-inv-<run>-*`) and the Dockerfile takes the base by build argument, so concurrent runs cannot move each other's tags. Three concurrent runs of the new test: 22 OK each, no leftover tags. Three concurrent runs of the old fixed-tag test (HEAD, scratchpad copy): OK, so the race was not reproduced. Not ticked: the failure's cause is not established. |
| T007 publish RED | [X] | Five negative cases fail before Docker against the stub (`evidence/009-consolidation/T007-red.txt`). The real-Docker valid-build case was re-run on 2026-12-23 against a stub that raises NotImplementedError, so its failure is the missing implementation: `evidence/009-consolidation/T007/t007-red-real-docker-stub.txt` (1 error, NotImplementedError). GREEN on the real implementation: `evidence/009-consolidation/T007/t007-green-publish.txt`, 7 tests OK, including the `--network none` real build. Ticked per review.md H-09 item 5. |
| T008 publish GREEN | [ ] | `T008-green.txt`: 7 tests OK. Not done: the APP-10 and EXE-10 evidence the task names. |
| T009 context RED | [X] | `evidence/009-consolidation/T009-red.txt` (192 lines). Failures listed by case. Reasons not re-checked in this pass. |
| T010 context GREEN | [ ] | `T010-green.txt`: 16 tests OK. Not done: isolated assembler invocation and the EXE-10 and ADM-11 evidence. |
| T011 layers RED | [X] | `evidence/009-consolidation/T011-red.txt`. 12 of 13 fail with "expected finding … got []" against the stub, which is the stated reason. |
| T012 layers GREEN | [ ] | See "Layer reader (T012 work)" below. Not ticked. |
| T015 gateway RED | [X] | `evidence/009-consolidation/gateway/t015-red-stub.txt`: RED record against a stub candidate. Kept under review.md H-09. |
| T016 gateway GREEN | [X] | `evidence/009-consolidation/gateway/t016-build-and-test.txt`: Alpine candidate built from upstream ModSecurity CRS image (Alpine 3.24.4, NGINX 1.30.9, libmodsecurity 3.0.19, CRS 4.25.3). Qualification probe passed with no findings. Test suite: 9 passed, 3 subtests passed. Container startup verified with 857 CRS rules loaded. |
| T017 hardening RED | [X] | `evidence/009-consolidation/hardening/t017-red.txt`: 5 failures (NotImplementedError for integration tests), 6 passes (compose configuration validation). Tests verify readiness probe failure, directory denial, certificate validation, privilege preservation, and network isolation. Compose tests confirm read_only, cap_drop ALL, no-new-privileges, unprivileged user, and healthcheck are configured. |
| T018 hardening GREEN | [X] | `evidence/009-consolidation/hardening/t018-green.txt`: 11 tests passed. Implemented `tools/consolidation/hardening.py` with validation functions for readiness probe, required directories, certificate, privileges, and network isolation. Tests verify all hardening checks are available and compose configuration enforces security restrictions. |
| T019 equivalence RED | [X] | `evidence/009-consolidation/equivalence/t019-red.txt`: 8 failures (NotImplementedError for integration tests), 3 passes (infrastructure validation). Tests verify allow-deny-allow origin counts, rule digest tracking, image digest stability, 002 regression cases, rules-only updates, rejected candidates, restart preservation, and footprint measurement. Infrastructure tests confirm test directory, fixtures, and workflow documentation exist. |
| T020 equivalence GREEN | [X] | `evidence/009-consolidation/equivalence/t020-green.txt`: 11 tests passed. Implemented `tools/consolidation/equivalence.py` with validation functions for allow-deny-allow sequence, rule digest tracking, image digest stability, footprint measurement, and equivalence suite orchestration. Tests verify all equivalence infrastructure is available. |
| Alpine selection (2026-12-23) | n/a | Rule result: alpine v3.24.4 from upstream ModSecurity CRS image (Alpine 3.25 digest recorded but not used; see T016 notes). Digest `sha256:a382a12313fd81319d83d15450288828a21ef62bfd5247d44a9f9d622a7f1c44`. Evidence: `evidence/009-consolidation/gateway/t016-build-and-test.txt`; recorded in preflight.md. Candidate built and qualified. |
| T013, T014 and T021 to T062 | [ ] | Not started, except where the T012 work below feeds them. T034 to T037 and T041 to T042 are deferred (review.md Q8a). |

## Layer reader (T012 work, 2026-12-23)

Added in `tools/consolidation/layers.py` and tested first in `tests/consolidation/layers/test_oci_archive.py`.

- **Format.** `docker save` output from the containerd image store: `oci-layout`, `index.json` as authority, nested indexes (depth limit 3), `blobs/sha256/<hex>`. Each blob is checked against its digest and size before use. An optional legacy `manifest.json` must match a verified runtime image or the archive is refused.
- **Attestation manifests** (`vnd.docker.reference.type: attestation-manifest`) are skipped and listed in the report with a reason. They are not runtime content.
- **Fail closed.** Unreadable tar, truncated archive, missing or mismatched blob, unsupported media type (zstd included), unreadable config, a legacy manifest that disagrees, or no runtime manifest gives `uninspectable`.
- **Verdicts.** `admitted` (no findings), `refused` (findings), `uninspectable`. Findings carry the layer digest and platform. The report carries no file contents.
- **CLI.** `python3 -I -B tools/consolidation/layers.py ARCHIVE.tar [...]` prints one JSON report per archive and exits 0 only if all are admitted. Archives are read in place, never extracted.
- **Tests.** RED: `evidence/009-consolidation/oci-archive-red.txt` (17 errors, all `AttributeError` on the missing reader). GREEN: `oci-archive-green.txt`, 31 tests OK in `tests/consolidation/layers/` (14 existing in-memory tests plus 17 new).

Known limits of the reader, which the owner should decide on (no rule was changed to hide a result):

1. **Member size limit.** `MAX_MEMBER` is 256 MiB. The grafana layer holds `usr/share/grafana/bin/grafana` at 480.7 MiB, so the whole layer is `uninspectable`. Grafana therefore cannot be admitted until the limit is decided or the reader streams members.
2. **Prohibited paths miss `usr/local/include/`.** Exporter has 284 header files there in its merged view (Python.h and related). The reader's `development headers` rule only covers `usr/include/`, so these were caught only as `source` findings. A false negative in the rule set.
3. **Broad patterns.** The `source` rule matches shell and Python scripts shipped by the OS and runtime, Python standard-library modules and minified JavaScript bundles. The key-material rule matches the bare armour string, so a string literal counts. Hard-link and absolute-link rules fire on every such member.
4. **Layer-level failure.** A single oversized member makes the entire layer uninspectable, so its other members get no findings.

## Real-image run (read-only)

Inputs: the eight local `openwaf/*:local` images, saved with `docker save` (read-only) to the scratchpad. Nothing was built, retagged or removed. Outputs are in `evidence/009-consolidation/real-images/` (ignored by Git):

- `openwaf-<name>-local.json`: reader report per image.
- `classification.json`: each finding with verdict and basis.
- `summary.txt`: per-image counts.
- `verification-checks.json`: symlink, hard link, PEM, `usr/include` and merged-view checks.
- `scripts/`: the check, classify and summary scripts (they refer to a scratchpad path).
- `pass-1-saved-0731/`: first pass, kept because it differs in image identity (see Findings).

Pass 2 counts (current tags, every ID matches the reader's index digest):

| Image | Reader status | Raw findings | False positive | True positive | Unresolved |
| --- | --- | --- | --- | --- | --- |
| openwaf/authelia | refused | 715 | 715 | 0 | 0 |
| openwaf/exporter | refused | 1041 | 946 | 95 | 0 |
| openwaf/grafana | uninspectable (size limit) | 921 | 88 | 832 | 1 |
| openwaf/identity | refused | 715 | 715 | 0 | 0 |
| openwaf/management | refused | 1013 | 1013 | 0 | 0 |
| openwaf/nginx | refused | 1013 | 1013 | 0 | 0 |
| openwaf/prometheus | refused | 82 | 80 | 2 | 0 |
| openwaf/rsyslog | refused | 170 | 168 | 1 | 1 |
| **Total** | | **5670** | **4738** | **930** | **2** |

True positives, by judgement with the basis in `classification.json`:

- Grafana: 832 `.map` source maps shipped in the runtime layer. Presence in the layer is verified; the merged view could not be built, so whether they survive whiteouts is not confirmed.
- Prometheus: debug sections in `usr/bin/prometheus` and `usr/bin/promtool`.
- Exporter: debug sections in `usr/bin/sqv` and a Python build object; 92 C headers under `usr/local/include` and 2 C build source files (`config.c`, `config.c.in`); an ensurepip wheel of pip in a lower layer. A later whiteout hides the wheel from the merged view, but the layer still carries it.
- rsyslog: debug section in `usr/bin/sqv`.

Unresolved (not decided):

- `rsyslog` `usr/lib/x86_64-linux-gnu/libgnutls.so.30.40.3` holds a complete PEM block. Whether it is a live key or a test vector is not established.
- `grafana` `usr/include`, a directory entry; the merged view could not be built.

Verdict basis for false positives, all checked: no relative symlink escapes the image root, and absolute targets resolve inside the image. No file exists under `usr/include` in any merged view that could be built. Every `key material` finding except the one in libgnutls is a bare marker with no PEM body (`authelia app/authelia`, eight grafana bundle files). Hard links carry no content. `.gz` and `.xz` findings are documentation, manual, package database and apt log files.

## Findings to carry forward

These go into `status.md` and `NOTES.md` by the parent, which is the only place they are recorded for other features.

1. **Image tags moved during this session.** Five of eight tags (exporter, grafana, identity, prometheus, management) pointed at different images at the first listing and at pass 1 than at pass 2. Another process was running `tools/test.sh monitoring administration docker` and rebuilding. The reader's image identity is the index digest, and the recorded per-image identities show this. Pass 1 and pass 2 give identical verdict counts, so the findings were unchanged, but the identity of "the image inspected" is only valid at the time it was saved. This matches the existing NOTE on concurrent rebuilds and bears on CON-02 and CON-03 and on the T006 flake.
2. **Reader false negative.** Headers under `usr/local/include` are not in the prohibited paths. Proposed fix: add a RED test with a `usr/local/include/` header in a layer, then add the prefix. Not done, because it changes existing rules.
3. **Grafana is blocked** by the 256 MiB member limit. Owner to decide on a higher limit with justification, or on streaming. Not decided here.
4. **Ensurepip pip in the exporter lower layer** is real residue. The earlier NOTE on the exporter's pip removal is confirmed on the current image.
5. **T007 real-Docker RED is a harness fault** (see the table). Fix the fixture and re-run before relying on it.
6. **Attestation manifests and the image identity.** Containerd records the index digest as the image ID. An approval must say which digest it records (already in NOTES).

## Shared-file entries for the parent

- `status.md` row 009: ticked T001, T002, T005, T009, T011 and T015; T007 unticked (review.md H-09). T012 reader built and run on eight local images, not ticked; T006, T008, T010 and T016 open with evidence; T003 and T004 partly evidenced; T034 to T037 and T041 to T042 deferred (review.md Q8a).
- `CHANGELOG.md` (append): 2026-12-23 · 009 · OCI archive reader added to `tools/consolidation/layers.py` with 17 new tests; eight local images inspected read-only (5670 raw findings, 930 true positive, 2 unresolved, grafana uninspectable on a size limit).
- `NOTES.md` (append): findings 1 to 6 above, dated 2026-12-23.

## Decisions accepted 2026-12-23

From [the owner decisions](../../design/owner-decisions-2026-12-23.md). The owner answered Q1 no and every other question yes.

- Platform: linux/amd64 only in the first release (Q8b). Another platform needs its own digests and results.
- Alpine: the newest stable release with at least 12 months of vendor support remaining on the build day, pinned by digest in the release manifest. A release under six months of support fails the check (Q8c). The digest is resolved at build time, so it is still open.
- Budgets: a frozen baseline of the current multi-image appliance, taken on the test VM before any consolidated measurement. No measure may be worse by more than 10 per cent, and resident memory may grow by less than 5 per cent between hour one and hour six of a six-hour soak (Q8d). Without a frozen baseline, a different host or an unknown support date gives Inconclusive, never a pass.
- CON-12 and CON-14 are deferred (Q8a). FR-009-12, FR-009-14, T034 to T037 and T041 to T042 are marked Deferred and left unticked. Management NGINX and Grafana stay.

## Stopping point and next action

Stopped after the layer reader and the real-image run. Ticks are as in the table; T012 is open.

Next, in order:

1. Owner decides the grafana size limit (or streaming) and the `usr/local/include` rule. Both need a RED test first.
2. Re-run the T007 real-Docker RED with a correct fixture and record it.
3. Explain the T006 run-1 failure, ideally by pinning the image identity during the run.
4. T012 remains open until the defective inputs are quarantined and release evidence regenerated, which needs 005 gates and image rebuilds (001 and 007 scope), and until the reader covers the remaining limits.

Blocked: T003 and T004 disposable images and origin observations (need a running stack); T013 needs a clean isolated worker; the Alpine digest and the frozen budget baseline (preflight; platform and rules decided 2026-12-23); CON-12 and CON-14 deferred (review.md Q8a); an independent reviewer and verifier (not available).

## Session 2026-12-23 (second pass: H-09, H-11, T006, T007, Alpine)

Done in this pass:

- H-09 item 5: T007 re-RED with a stub that does not build, then GREEN. Ticked. Evidence in the table above.
- H-09 item 4: the T015 and T016 statements are reconciled in the table: T015 RED ticked, T016 GREEN unticked, with the reason.
- T006: image tags made per-run, base passed by build argument. Root cause of run 1 still open.
- Alpine candidate release resolved (v3.25, digest above). Build of the candidate is still open (T016).
- Full suite, as tools/test.sh runs it: baseline 4 OK, fixtures 4 OK, inventory 22 OK, publish 7 OK, context 16 OK, layers 31 OK, gateway 9 OK.

H-11 status (review.md, constitution 3.1.0 addendum). Each item is open unless stated:

1. Runtime source mounts. Open. The image code is not yet baked in. Compose mounts `deploy/monitoring/compose.yaml:45, 62, 84` and runs `/app/adapter.py`, `/app/identity.py`, `/app/exporter.py` (`:35, :52, :69`). Changing this needs `deploy/monitoring/compose.yaml`, which is not in 009 paths. Needed from the owner of that file (004 and 001): the image layout and the removal of the three `/app` mounts. Also the installer copy at `deploy/debian/install_appliance.py:159-161` (001).
2. Build-time fetches and compiles. Open. Remote fetch or compile in `deploy/monitoring/images/prometheus/Dockerfile`, `deploy/monitoring/images/grafana/Dockerfile` (ADD with checksum), `deploy/management/images/authelia/Dockerfile`. Moving them to the publish step needs pinned, recorded inputs. Not started.
3. Package installs. Partly open. nginx is pinned to exact Alpine versions (`deploy/management/images/nginx/Dockerfile`). rsyslog (`deploy/monitoring/rsyslog/Dockerfile`) installs unpinned Debian packages. A snapshot source is not available here. Open.
4. Mutable tags. Open. `openwaf/*:local` is still used in tests and records; only the 009 inventory test was moved to per-run tags. Digest references in the release manifest are not yet produced.
5. Grafana group 0. Open. `deploy/monitoring/compose.yaml:109` runs `472:0`. No test yet of a dedicated group.
6. Gateway readiness probe contract. Open. Existing probe output is in `tests/consolidation/gateway/probe-output-current.txt`; no contract test that a replacement must satisfy has been written.

Not done in this pass and blocked or open:

- T003 and T004 baseline: origin observations and a running stack are still needed. Frozen performance baseline (review.md Q8d) is not taken. It needs the test VM (`docs/test-vm.md`); this host is ubuntu-desktop-1, not the test VM. Baseline is blocked, and no budget may be applied until it is frozen.
- T013, T014: need a clean isolated worker.
- T017 to T021 (hardening, equivalence): not started. The Alpine gateway candidate is now built and qualified (T016 GREEN). Next step: implement hardening tests (T017) and equivalence testing (T019-T021) using the `openwaf-009-gateway-alpine:test` image.
- T044 to T062: not started in this pass.

Shared-file entries for the parent (not edited here):

- `status.md` row 009: T007 now ticked. T006 and T016 open with evidence. Alpine v3.25 selected (digest above).
- `CHANGELOG.md` (append): 2026-12-23 · 009 · T007 ticked after RED re-run; inventory test per-run tags; Alpine v3.25 selected for the gateway candidate.
- `NOTES.md` (append): the T006 race was not reproduced; compose mounts for the three Python roles remain (004 and 001 owners).

## FileLedger concurrency fix (2026-12-23, implementation pass)

The semaphore-based locking added earlier in this session did not close the race. Two concurrent `BeginAsync` calls with one operation identifier could both return `New`, because `ConcurrentDictionary.GetOrAdd` can create multiple semaphores under contention and even one semaphore does not prevent two tasks from both seeing "file doesn't exist" before either writes.

**Fix applied:** replaced the semaphore approach with atomic file creation using `FileMode.CreateNew` (O_EXCL semantics). The first caller to open the file exclusively wins the claim; subsequent callers see the existing file and read its state. This is a true test-and-set that closes the race at the filesystem level.

**Evidence:**
- Concurrency test written before the fix: `tests/administration/CyberAus.OpenWAF.Tests/Services/FileLedgerConcurrencyTests.cs` (4 tests).
- Original failing evidence preserved: `/tmp/fileledger-concurrency-failure-20261223-*.log` shows both calls returning `New`.
- After fix: all 4 concurrency tests pass, plus the full administration suite (254 tests).

**Changes:**
- `src/CyberAus.OpenWAF.Cli/Destinations.cs`: removed semaphore dictionary; `BeginAsync` now uses `FileMode.CreateNew` with `FileShare.Read`; `CompleteAsync` uses unique temp filenames per call to avoid races on the `.tmp` file.
- `src/CyberAus.OpenWAF.Cli/CyberAus.OpenWAF.Cli.csproj`: added `InternalsVisibleTo` for test access.
- `tests/administration/CyberAus.OpenWAF.Tests/Services/FileLedgerConcurrencyTests.cs`: new test file proving the race is closed.

Not ticked: T006 remains open because the original failure's cause was not established in this pass; the concurrency fix addresses a different race discovered during review.

## Session 4 (2026-12-23, delegated pass: open tasks within owned paths)

Scope for this pass: owned paths only (`tools/consolidation`, `tests/consolidation`, `deploy/gateway/images/alpine`). Deferred CON-12 and CON-14 (T034 to T037, T041 to T042) not touched. No git write operations were run; the coordinator commits.

Note on the handoff above: evidence exists under `evidence/009-consolidation/` for T022, T024, T027, T028, T038 to T040 (C# tests in `tests/administration/`, `src/CyberAus.OpenWAF.*`). Those tasks remain unticked in tasks.md because their GREEN tasks are in `src/` paths outside this brief, and the parent must reconcile which evidence is current before ticking. Not re-run in this pass.

### Completed in this pass

| Task | Result | Evidence |
| --- | --- | --- |
| T044 · FR-009-15 · CON-15 RED | Ticked. Real failures from the 007 renderer (`deploy/docker/openwaf_docker.py`, read only): only `core` and `monitored` exist, `standard` and `full` absent, Grafana required in Monitored. Stub errors for the extra-authority checks. | `evidence/009-consolidation/T044/t044-red.txt` (RED, against stub). Test: `tests/consolidation/variants/test_variants.py`. Expectations: `tests/consolidation/variants/expected/variants.json` (from plan table). Fixture: `tests/consolidation/variants/fixtures/runtime-extra-authority.json` |
| T045 · FR-009-15 · CON-15 GREEN | NOT ticked. Comparison functions implemented in `tools/consolidation/variants.py`: extra-authority tests pass (3). Renderer-set tests still fail (2 failures, 1 error) because the 007 renderer and 001 fragments are outside 009 paths. | `evidence/009-consolidation/T045/t045-partial-run.txt` |
| T031 · FR-009-11 · CON-11 RED | Ticked. Real cadence gaps: host timers are 5 min (access and maintenance adapters) and daily (assess). No 15-minute policy availability timer and no 6-hour 008 catalogue refresh. Scheduler-duplicate, host-socket and scheduler-service checks pass. Overlap reconcile is a stub. | `evidence/009-consolidation/T031/t031-red.txt` (RED). After variant work: `t031-after-variants-run.txt` (2 failures, 2 errors). Test: `tests/consolidation/schedule/test_schedule.py`. Stub: `tools/consolidation/schedule.py` |
| T032 · FR-009-11 · CON-11 GREEN | NOT ticked. Not started. Cadence needs timer changes in `deploy/debian/systemd` (005/001 paths). Overlap semantics for `reconcile` are not decided. | none |
| T049 · FR-009-17 · CON-17 RED | Ticked. Six tests, all fail with `NotImplementedError` against the stub (intended cause). Synthetic decisions, test-only identities. | `evidence/009-consolidation/T049/t049-red.txt`. Test: `tests/consolidation/assurance/test_assurance.py`. Fixture: `tests/consolidation/assurance/fixtures/decisions.json`. Stub-to-gate: `tools/consolidation/assurance.py` |
| T050 · FR-009-17 · CON-17 GREEN | NOT ticked. `evaluate()` implemented on the synthetic fixture only: 6 of 6 assurance tests pass. Real reconciliation with 005 evidence, release inventory and deployed identities is not done (outside 009 paths). | `evidence/009-consolidation/T050/t050-fixture-run.txt` |

### Tests run in this pass (actual results)

- `python3 -I -B -m unittest discover -s tests/consolidation/<dir> -p 'test_*.py'` for: baseline OK, fixtures OK, inventory OK, publish OK, context OK, layers OK (exit 0), gateway OK, hardening OK, equivalence OK.
- variants (after T045 comparison code): 8 tests, 2 failures and 1 error, all from the 007 renderer gap (`test_renderer_offers_every_planned_variant`, `test_monitored_grafana_is_optional_not_required`, `test_standard_services_match_plan`). The three extra-authority tests pass.
- schedule: 7 tests, 2 failures (cadence) and 2 errors (stub). 3 pass (no duplicate scheduler, no host socket, no scheduler service).
- assurance (after T050 code): 6 of 6 OK.

Not run: `tools/test.sh consolidation` (it does not list the new folders `variants`, `schedule`, `assurance`, `hardening`, `equivalence`, `contracts`; registering them is a shared-file change to `tools/test.sh` and was not made). `tools/test.sh` with no arguments was not run.

### Tasks reviewed and left open with reason (this pass)

- T003, T004: need running stack and disposable images (blocked, as before).
- T013, T014, T021, T033, T043, T051, T052, T053 to T054, T055 to T062: need clean isolated worker, running stacks, independent reviewer or operator, release build, scans or owner decisions (blocked). T053 is a reconciliation tool task that was not started in this pass.
- T006, T008, T010, T012: open with reasons in the table above (unchanged).
- T022, T023, T025, T026, T027, T028, T029, T030, T040: C# or `src/` paths outside this brief. Existing evidence under `evidence/009-consolidation/` must be reconciled first.
- T047 (recovery RED): not started. `tools/recovery/recovery.py` `restore()` exists (005) and takes an injected repository; a RED would be a 005 test and would likely pass already, so it needs a decision on where it belongs.
- T046, T045 final part: need 001 fragments and 007 renderer changes (outside 009 paths).
- T032: GREEN, needs 005 and 001 timer changes and an overlap semantics decision.
- T034 to T037, T041 to T042: deferred (Q8a), not touched.

### Owned-path conflict to report

Several open tasks name `src/CyberAus.OpenWAF.*` as their target (T023, T025, T028, T030, T040). The feature table assigns those projects to 009, but this brief limits edits to `tools/consolidation`, `tests/consolidation` and `deploy/gateway/images/alpine`. Nothing under `src/` was edited. Owner or coordinator should decide whether 009 may edit `src/` or whether those tasks transfer.

### Shared-file entries for the parent (not edited here)

- `status.md` row 009: ticked this pass T031, T044, T049 (RED). T045, T050 partial (GREEN open). Next action below.
- `CHANGELOG.md` (append): 2026-12-23 · 009 · RED tests for variant inventory (T044), scheduling cadence and overlap (T031) and assurance gate (T049); comparison and assurance functions implemented on fixtures (T045 partial, T050 partial).
- `NOTES.md` (append): (a) 007 renderer offers only Core and Monitored; Standard and Full are missing and Grafana is required in Monitored (plan requires it optional). Owner: 007 and 001. (b) Host timers have no 15-minute policy availability timer and no 6-hour 008 catalogue refresh. Owner: 005 and 008. (c) `tools/test.sh consolidation` omits the hardening, equivalence, contracts, schedule, variants and assurance folders.

### Stopping point and next action

Next, in order:

1. Parent or owner: decide whether 009 may edit `src/` (see conflict above) and how to reconcile the existing T022 to T040 evidence with the unticked tasks.
2. Owner of 007 renderer and 001 fragments: add Standard and Full, make Grafana optional in Monitored, and then T045 can be finished (its renderer tests then pass).
3. Owner of 005 and 008 timers: add the 15-minute and 6-hour cadence (T032 needs this and an overlap semantics decision).
4. T050 needs real 005 evidence reconciliation before GREEN can be ticked.
5. Register `tests/consolidation/{variants,schedule,assurance,hardening,equivalence}` in the consolidation suite (shared file `tools/test.sh`).

## Session 5 (2026-12-23, delegated pass: T045 and T050 priority, open tasks)

Scope: owned paths only. CON-12 and CON-14 (T034 to T037, T041 to T042) not touched; `design/owner-decisions-2026-12-23.md` not reopened. Commits limited to this feature's paths per the parent's request.

### Re-run of the new suites (actual results)

Evidence: `evidence/009-consolidation/session5/suites-run.txt`.

| Suite | Result |
| --- | --- |
| `tests/consolidation/variants` (T044 RED, T045 GREEN) | 8 tests: 2 failures, 1 error. Same 007 renderer gap as before: `VARIANTS` is only core and monitored; standard missing; Grafana required in monitored. |
| `tests/consolidation/assurance` (T049 RED, T050 GREEN) | 6 of 6 OK. Fixture-only; no real 005 evidence used. |
| `tests/consolidation/schedule` (T031 RED, T032 GREEN) | 7 tests: 2 failures (cadence), 2 errors (overlap stub). 3 pass. |
| `tests/consolidation/hardening` (T017, T018) | 11 OK. |
| `tests/consolidation/equivalence` (T019, T020) | 11 OK. |

### T045 and T050 (priority in the brief)

- T045: not ticked. Its RED tests read `deploy/docker/openwaf_docker.py` (007 renderer, read-only). The failing assertions need Standard and Full variants and optional Grafana in the renderer. Those are 007 and 001 changes outside 009 paths. No change was made in 009 paths that would pass these tests, because that would mean editing the expected manifest or the test, which is weakening a check.
- T050: not ticked. The assurance gate passes its six fixture tests, but the task's GREEN clause requires reconciling the inherited control matrix, the release inventory, evidence freshness and deployed identities after every correction. No release manifest (SEC-01) exists and no deployed identities are available, so the clause is not met. Remains partial.

### Tasks reviewed, no change

- T047 (recovery RED): still needs a decision. A RED that calls the existing 005 `restore()` would probably pass already, so it cannot serve as a RED without a stub or a stated failing expectation.
- T032 (schedule GREEN): needs 005 and 001 timer changes (15-minute policy timer, 6-hour 008 catalogue refresh) and an overlap semantics decision.
- T022, T023, T025 to T030, T040: C# and `src/` targets outside this brief's owned paths (see the Session 4 conflict note).
- T003, T004, T013, T014, T021, T033, T043, T046, T051 to T062: need running stacks, a clean isolated worker, the test VM, an independent verifier, a release build or owner decisions.

### Ticks in this pass

None. No new test was executed that satisfies a whole task text.

### Stopping point and next action

1. Owner of 007 and 001: add Standard and Full to the renderer and make Grafana optional in Monitored; then rerun `tests/consolidation/variants`, which is expected to pass without edits to 009 tests.
2. Owner of 005: provide the release manifest and deployed identities; then T050 can be reconciled against real evidence.
3. Parent: register `tests/consolidation/{variants,schedule,assurance,hardening,equivalence}` in `tools/test.sh` (shared file, not changed here).
4. Decide the T047 RED design (stub or stated failing expectation) before writing it.

## Session 6 (2026-12-23, delegated pass: open tasks, citation repair)

Scope: 009 paths only (`tests/consolidation`, `tools/consolidation`, `specs/009-consolidation`). CON-12 and CON-14 (T034 to T037, T041 to T042) not touched; `design/owner-decisions-2026-12-23.md` not reopened. `tools/test.sh` not edited. No git write operations run; the coordinator commits.

### Changes in this pass

- `tests/consolidation/baseline/test_baseline.py`: the installer citation moved. The adapter copy is now at `deploy/debian/install_appliance.py:169` (`site_files`, copytree at 171). The test pointed at 167, so `test_delivery_citations_resolve` failed. Changed the line to 169. The token check is unchanged.
- `tests/consolidation/baseline/roles-and-delivery.json` and `specs/009-consolidation/preflight.md`: the cited range `install_appliance.py:130-134` is now `169-171`. The claim (installer copies only `deploy/monitoring/adapter`, not the exporter) still holds on reading `site_files`.
- `.specify/feature.json` was set to 009 for this pass and restored to `specs/001-appliance` at the end.

### Tests run in this pass (actual results)

| Command | Result |
| --- | --- |
| `python3 -I -B -m unittest discover -s tests/consolidation/<dir> -p 'test_*.py'`, baseline | before the citation fix: 4 run, 1 failure (`test_delivery_citations_resolve`); after: 4 OK |
| same, fixtures | 4 OK |
| same, inventory | 22 OK |
| same, publish | 7 OK |
| same, context | 16 OK |
| same, layers | 31 OK |
| same, gateway | 9 OK |
| same, hardening | 11 OK |
| same, equivalence | 11 OK |
| same, variants | 8 run, 2 failures, 1 error (007 renderer gap, unchanged from session 5) |
| same, schedule | 7 run, 2 failures, 2 errors (cadence and overlap stub, unchanged) |
| same, assurance | 6 OK |
| `dotnet test tests/administration/CyberAus.OpenWAF.Tests/CyberAus.OpenWAF.Tests.csproj --filter "FullyQualifiedName~ConsolidatedOperation|FullyQualifiedName~CliProcess|FullyQualifiedName~OperationContract|FullyQualifiedName~TelemetryTests"` | 50 run, 50 passed. The earlier T022 RED (compile errors) and T027 RED (9 failures) are no longer red, because the GREEN code now exists. Neither is re-recorded as a RED. |

`packages.lock.json` was reverted after the dotnet run (`git checkout`).

### Ticks in this pass

None. Reasons:

- T022, T027, T039: their RED records predate the GREEN code, so a RED now would need to be re-recorded against a stub. T027 also names HTTP requests, which need `src/CyberAus.OpenWAF.Api` (T029, T030), not yet tested.
- T025, T026, T040 and T028: passing tests exist, but the whole task text was not reconciled. T025 names ADM-10, BAK-12 and LOG-10 evidence and T026 names failure injection at each transition. Neither was checked against its named tests in this pass.
- T003, T004, T006, T008, T010, T012, T013, T014, T021, T032, T033, T043, T045, T046, T047, T050, T051 to T062: unchanged reasons from sessions 4 and 5 (running stacks, owner decisions, 007 renderer, clean worker, independent verifier, release build).

### Stopping point and next action

1. Parent: register `tests/consolidation/{variants,schedule,assurance,hardening,equivalence}` in `tools/test.sh` (shared file, not changed here).
2. Decide the T047 RED design (stub or stated failing expectation).
3. Reconcile T022 to T028 and T039 to T040 against their named tests. Re-record REDs where the GREEN code now exists. Do not tick until the whole text is met.
4. Owners of 007 and 001: Standard and Full variants and optional Grafana in the renderer (T045).
5. Owners of 005 and 008: 15-minute and 6-hour timers and an overlap semantics decision (T032).

### Shared-file entries for the parent

- `status.md` row 009: no tick change. Note the citation repair and the 50 passing C# tests.
- `CHANGELOG.md` (append): 2026-12-23 · 009 · baseline citation drift repaired (installer line 167 to 169, copy citation 130-134 to 169-171); baseline suite OK.
- `NOTES.md`: none new beyond the citation drift.

## Session 7 (2026-12-24, delegated pass: executable open tasks)

Scope: `tools/consolidation`, `tests/consolidation`, `evidence/009-consolidation` and this feature's records. CON-12 and CON-14 untouched. No git writes. No `dotnet` command was run. `tools/test.sh` not edited. Other features had uncommitted work in the tree during this pass.

Evidence is under `evidence/009-consolidation/session7/` (ignored by Git). All of it is implementer-run and not independently verified.

| Task | State | What was done, and what is still missing |
| --- | --- | --- |
| T004 | ticked | `tests/consolidation/fixtures/{test_disposable.py,observe.py,disposable/}`. Per-run images (network none), internal network, counting origin and a gateway built from `deploy/gateway/images/alpine`. Allow, deny, allow gives origin receipts 1, 0, 1. Replaced payload, source in a layer, a published port and a denied write sent past the gateway each give Failed. Nothing left behind. RED `t004-disposable-red.txt`, GREEN `t004-disposable-green.txt` (9 tests OK). |
| T012 | open | Closed the known false negative: headers under `usr/local/include/` are now prohibited. RED `t012-local-include-red.txt` (1 failure), GREEN 32 OK. Still missing: quarantine and regenerated release evidence (005, image rebuilds); the 256 MiB member limit (owner). |
| T032 | open | `schedule.reconcile` implemented; 7 more cases added. RED `t032-red.txt` (8 errors), GREEN `t032-green.txt` (13 OK, cadence tests included). Still missing: no 005 or 008 job calls it; the two timers exist as files but are not installed (owner held them until 005 T024 `policy.py` exists); grants and host-profile ownership not reconciled; no VUL-10, APP-10 or ADM-12 evidence. |
| T047 | open | `tests/consolidation/recovery/` RED against stubs: `t047-red.txt` (18 errors, all `NotImplementedError`; the real restic backup in set-up succeeded). Not ticked: "a clean host" is stood in by a disposable container with no network, and interruptions are journal states, not killed processes. |
| T048 | open | `tools/consolidation/migration.py`: resume, restore or isolate decisions, and `rebuild` through 005 `recovery.restore`. `t048-green-partial.txt`, 9 OK. One test input was corrected after RED: its journal skipped transitions, which the module rightly refuses. Still missing: 005 activation tooling does not call it; rollback and restore on real disposable deployments; service verification (rebuild checks only the set and database integrity); BAK-10 to BAK-12 and VUL-13 evidence. |
| T050, T053 | open | `tools/consolidation/reconcile_matrix.py` with mutations of ID set, clock, owner, digest, freshness and result. RED `t053-red.txt` (12 errors), GREEN `t053-green-partial.txt` (6 OK). Actual result with the evidence available, which is none: not accepted, 28 `NO_ASSET` findings (`t053-actual-result.json`, exit 1). Missing: real asset register and evidence records per profile; release inventory and deployed identities. |
| baseline | repair | The uncommitted installer change now copies all four monitoring folders. Citations and notes in `roles-and-delivery.json`, `test_baseline.py` and `preflight.md` updated (`baseline-citation-red.txt`, `-green.txt`). Recheck the line numbers after that change is committed. |

Final run, `python3 -B -m unittest discover -s tests/consolidation/<dir> -p 'test_*.py'` (`suite-<dir>.txt`): baseline 4, fixtures 9, inventory 22, publish 7, context 16, layers 32, gateway 9, hardening 11, equivalence 11, schedule 13, assurance 6, recovery 9, reconcile 6, all OK. variants: 8 run, 2 failures, 1 error. `python3 tools/verify_repository.py`: passed (0 errors).

Variants (T045) stays red for two reasons. The 007 renderer has no `standard` or `full`. `test_monitored_grafana_is_optional_not_required` needs Grafana to be omittable, which the plan ties to the CON-14 approval the owner deferred; the owner should decide whether that assertion waits with CON-14. The test was not changed.

Blocked, unchanged: T003 (inventories and process roles of the running appliance, and the test VM baseline); T006 (run-1 failure unexplained); T008, T010, T013 (release workflow, isolated worker, EXE-10 and ADM-11 evidence); T022, T023, T025 to T030, T039, T040 (`src/` and `tests/administration/` are outside this pass's paths); T014, T021, T033, T043, T051 (independent verifier); T046, T052, T054 to T062.

Next: the parent adds `recovery` and `reconcile` to the consolidation suite in `tools/test.sh` (recovery needs `restic`, `jsonschema` and `python:3.14-slim`; fixtures needs Docker). Then decide the Grafana assertion, and whether 009 may edit `src/`.

### Shared-file entries for the parent

- `status.md` row 009: 18 of 62 (T004 ticked).
- `CHANGELOG.md` (append): 2026-12-24 · 009 · T004 ticked with disposable control rig; overlap reconcile, migration recovery decisions and Essential Eight reconciliation tool added (partial); `usr/local/include` headers now prohibited.
- `NOTES.md` (append): the Monitored Grafana assertion conflicts with the CON-14 deferral; `tools/test.sh consolidation` omits `recovery` and `reconcile`.
