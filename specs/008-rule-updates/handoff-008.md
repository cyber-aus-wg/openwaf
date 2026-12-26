# 008 · Rule updates · Handoff

**Last updated**: 2026-12-23 (session 5) · **Branch**: experimental · **Revision**: uncommitted (on d3729a0 and later checkpoints)

## Stopping point

Session 5 (2026-12-23, delegated brief "work the open tasks in order", Haiku agent) continued from the session 4 position. Closed two gaps named in the session 4 table, both in `tools/maintenance/rule_updates/retention.py`, under RED first:

- T028: `restore_candidates` takes an optional `eligible` callable, asked again for each candidate at the point of use. An ineligible retained revision is not offered for restore.
- T027: `apply_plan` reports `{"removed", "failed"}` instead of raising. A storage failure on one revision (injected ENOSPC) is reported with its reason, the remaining surplus is still removed, and the active revision is refused even if a plan lists it. `plan_retention` now returns `"active"` so the guard has the name.

Neither T027 nor T028 is ticked: T027 still lacks a live fifth-revision install and a real full-volume run; T028 still lacks BAK-10 and BAK-11 evidence and in-flight protection is a parameter only. T024, T025 and T026 are unchanged from session 4 (see its table). No task was newly ticked in session 5. Nothing committed; the coordinator commits.

Session 4 details, per task:

Session 4 (2026-12-23, coordinator brief "work through open tasks in order") continued from T020. Ticked T023 (activation RED, 8 cases, then 9 with the proof-removal case; GREEN in `tools/maintenance/rule_updates/activation.py`). Added T024 (GREEN, not ticked), T025 (RED partial, not ticked), T026 (partial GREEN, not ticked), T027 (RED partial, not ticked) and T028 (GREEN, not ticked). Nothing committed; the coordinator commits.

Session 4 details, per task:

| Task | State | What is missing for the tick |
| --- | --- | --- |
| T023 | Ticked. RED recorded in `evidence/008-rule-updates/T023-red.txt` (8 failed, against the stub) and `T023-red-late-case-stub.txt` (9 failed, the proof-removal case added afterwards and recorded against the stub). GREEN: 9 OK | None. Two of the RED cases were added after the first RED run; both were RED against the stub before GREEN |
| T024 | GREEN, not ticked. `T024-green.txt` 9 OK | "Trusted time" is not checked; the pre-checks run before 005's lock (only the isolate and revert points run under it); ADM-10, BAK-12, APP-10 evidence not made |
| T025 | RED partial. `T025-red.txt`: 4 errors (`resume_activation` absent), 2 passed on first run (wrong loaded digest, revoked predecessor) because 005 already handles them through the wrapper. Not a clean RED for those two | The live 1, 0, 1 proof through interrupted activation on a gateway (not built); RED for the two passing cases |
| T026 | GREEN for the fake host. `T026-green.txt` 6 OK | Verification of the loaded revision and site behaviour on the live gateway; automatic recovery is shown on fakes only; BAK-12, VUL-13, IR-10 evidence |
| T027 | RED partial. `T027-red.txt`: 6 errors, 1 failure (module stub). Session 5: storage-failure and active-guard RED and GREEN added (`T028-session5-*.txt`, the file name is historical) | A real full-volume run and a live fifth revision install are not done |
| T028 | GREEN for the plan logic. `T028-green.txt` 7 OK. Session 5: recheck on use added (`T028-session5-red.txt`, `T028-session5-green.txt`) | In-flight protection is a parameter only; BAK-10, BAK-11 evidence |

Design points (session 4):
- `request_activation` wraps 005 `activate`. Duplicate operation IDs return `duplicate` with no switch. The base revision, approval and restore proof are checked before journaling, and again at 005's `isolate:before` or `revert:before` point under the lock. A refusal at those points removes the journal, because no host operation has happened yet.
- A timer request without `unattended` is refused with `UNATTENDED_NOT_GRANTED`. No unattended authority is implied for manual requests.
- `resume_activation` is a pass-through to 005 `resume` (eligibility asked again). Resume results are not recorded in `operations.json`.
- `retention.plan_retention`: active and protected revisions are kept, the three newest verified prior revisions are kept, and the rest are removed. A protected and revoked revision is reported under `blocked`. `apply_plan` only removes folders directly under the revisions folder.

Session 3 (2026-12-23, delegated brief) continued from T020. Ticked T020 (RED recorded). Added the replica gate `tools/maintenance/rule_updates/replica.py` and `tests/maintenance/rule_updates/test_replica.py`; the gate tests pass GREEN, but T021 stays unticked because no real replica run has happened (see Session 3 tests). Nothing was committed; the coordinator commits.

Session 2 (2026-12-23, brief from the coordinating session) continued from T011. Ticked this session: T012 (RED), T014 (RED), T016 (RED). Worked to GREEN but left unticked, because the work-order reconciliation is incomplete: T013, T015, T017. Reconciliation done and left unticked: T006, T008, T010 (details under "Control reconciliation"). T011 was run and its observed result recorded, but it is not ticked because it needs an independent verifier. T018 to T019 are blocked (see Blockers). Nothing outbound is enabled; the production signer fingerprint is not recorded anywhere; tests generate OpenPGP keys in a temporary home at run time.

Session 1 (earlier, same date): T001 to T010 worked; T003, T004, T005, T007, T009 ticked; T002 stays unticked (integration inputs open).

## Tier 1 brief item 3 (2026-12-24): 001 did not register the refresh timer

`openwaf-rules-refresh.{service,timer}` stays unregistered: `tools/maintenance/rule_updates/refresh.py` does not exist, so the unit would fail visibly. 001 installs nothing without an entrypoint. Next action for 008: write `refresh.py` (T010 GREEN) on `scheduler.step()`, with the real approved source and the owner's signer decision. Only then can 001 add the unit to its installer list and enable it.

## Next action

Session 5 position: 11 of 56 tasks ticked in tasks.md (T001, T003, T004, T005, T007, T009, T012, T014, T016, T020, T023; `grep -c '^- \[X\]'` gives 11). Session 5 ticked nothing.

0. Session 4 position: T023 is ticked. In order, T024 to T028 need the items in the session 4 table. T025 and T026 need the live gateway run, and T029 needs an independent verifier. Resume at T021 (blocked on an application owner and a disposable replica run) or ask for the owner decisions in Blockers.
1. Blocked on people or other features, in this order: (a) the production signer fingerprint and rollover record, a person's check from two channels (review.md H-13 input 2); (b) the 005 approval delivery path and its candidate-approval schema, which are not in 008's paths (H-13 input 4; `schemas/` and `tools/contracts.py` are shared); (c) a read-only policy mount for upstream rules through 001 and 002 with a negative write test (H-13 input 10; the gateway still reads rules from `/opt/owasp-crs` in the image, and 002 now has `/opt/openwaf/upstream`, not yet used by 008); (d) the notification destination (H-21, none by default).
2. T021 is next and is open. The gate logic exists (T020 GREEN, session 3), but the real run is not done: start the 002 full configuration checks, a pinned go-ftw run (`~/.local/bin/go-ftw`, reuse `tests/protection/regression/run.py` read only) and independent application tests on a disposable Compose project named `openwaf-008-*` (the T004 harness is reusable), then feed the observed records to `replica.evaluate`. The independent application tests have no owner yet. T022 needs an independent verifier.
3. Each GREEN left open needs the reconciliation named below before it can be ticked: T013 and T015 need EXE-10, ADM-11 and EXE-11 evidence from a host (001 and 003); T017 needs the pinned engine and the 002 order composed for real.
4. Independent verification (T011, T022, T029, T042, T045) must be run by a verifier other than the implementing agent. Record the exact command and result in this handoff.

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| T001 | Registration of 008 after 007 (owner) | `tools/verify_repository.py` passed at the start of this session |
| T002 | Inspection record below. Integration inputs open | This handoff |
| T003 | `tests/fixtures/rule-updates/` (README, provider, settings, request, catalogue, clock, archive, sites, receipts, `expected-reasons.json`); `tests/maintenance/rule_updates/fixturegen.py` (deterministic inert archive, disposable Ed25519 keys at run time); `tests/maintenance/rule_updates/test_fixtures.py` | `evidence/008-rule-updates/T003-red-broken-copy.txt` (2 failed), `T003-green.txt` (6 passed) |
| T004 | `tests/maintenance/rule_updates/harness/baseline.py` (imports `tests/protection/rig` read only; one Compose project per run, torn down); `harness/observer.py` (Passed, Failed or Inconclusive per step); `tests/maintenance/rule_updates/test_harness.py` | `T004-observer-red.txt` (3 failed), `T004-observer-green.txt` (4 passed), `T004-proof-run1.txt` (6 passed, live), `T004-observations.json` (the live 1, 0, 1 records) |
| T005 | `src/CyberAus.OpenWAF/RuleUpdates/RuleRecords.cs`, `RuleDocuments.cs`, `RuleUpdateValidator.cs` (RED shell first); `tests/administration/CyberAus.OpenWAF.Tests/RuleUpdates/RuleFixtures.cs`, `RuleUpdateContractTests.cs`; `tests/fixtures/rule-updates/expected-reasons.json` | `T005-red.txt`: 12 failed, 8 passed (the 8 are the valid fixtures and round trips), failures are `Collections differ ... Actual: []` |
| T006 | Validator and strict reader (undeclared properties refused as SCHEMA) | `T006-green.txt`: 20 of 20 at that time; 21 of 21 after `current-approved.json` was added to the table |
| T007 | `tests/maintenance/rule_updates/test_selection.py`; `catalogue/expected.json` (hand-derived cases) | `T007-red.txt`: 10 failures, stub selects the first listed release |
| T008 | `tools/maintenance/rule_updates/selection.py` | `T008-green.txt`: 5 of 5 |
| T009 | `tests/maintenance/rule_updates/test_scheduler.py` (controlled clock, scripted fake provider, no network) | `T009-red.txt`: 7 failures and 2 errors against the stub; two earlier vacuous passes were given positive controls first |
| T010 | `tools/maintenance/rule_updates/scheduler.py` | `T010-green.txt`: 9 of 9 |
| T010 (reopened) | Scheduler backoff from one minute with deterministic jitter, capped at six hours, Retry-After honoured and not counted as failure (H-13 input 7). `freshness()` marks a feed incomplete at 24 h inclusive (VUL-10 reading) | `T010-backoff-red.txt` (2 failed), `T010-backoff-green.txt` (20 OK), `T010-freshness-red.txt` (5 failed), `T010-freshness-green.txt` (25 OK) |
| T011 | Observed selection on the recorded catalogue at 2026-12-23T12:00Z: selects 4.25.2; 4.26.0 gives MIGRATION_REQUIRED; 4.25.3-rc1 PREVIEW; 4.25.0 and 4.25.1 OLDER_PATCH; 4.24.1 END_OF_SUPPORT; 4.25.4 UNSUPPORTED_ENGINE; 4.25.5 DRAFT. Matches the hand-derived expectation | `T011-observed.txt` (own check; not independent) |
| T012 | `tests/maintenance/rule_updates/test_provenance.py` (Provenance class): substituted bytes, truncated, other key, expired key (faked time), revoked key (generated through a pseudo-terminal), signer mismatch, digest mismatch, redirect, admission | `T012-red.txt`: 11 failed with `NOT_IMPLEMENTED` against the stub; the positive control also failed |
| T013 | `tools/maintenance/rule_updates/provenance.py`: `verify` (gpg in a throw-away home, `--no-default-keyring --keyring` of the pinned signer only, `--trust-model always`), `check_redirect`, `admit`, `https_get` (verified TLS, redirect hop allowlist), `fetch` (origin and hop checks, length check, writes only after checks). Offline import uses the same `verify`. Fetch tests (Fetch class) written red first | `T013-red.txt` (6 failed), `T013-green.txt` (18 OK) |
| T014 | `tests/maintenance/rule_updates/test_staging.py`: unsafe paths, absolute path, symlink, hardlink, duplicate destination, fifo, unexpected file with exec bit, expansion, entry count, byte bound, full disk (injected ENOSPC), interruption, time bound | `T014-red.txt`: 14 failed against the stub |
| T015 | `tools/maintenance/rule_updates/staging.py`: all checks from tar headers before any write; writes only regular files under `rules/*.conf`, LICENSE, NOTICE, README.md; cleanup leaves the root empty; file mode 0644; nothing executed | `T015-green.txt` (14 OK) |
| T016 | `tests/maintenance/rule_updates/test_composition.py` and `tests/fixtures/rule-updates/composition/collections.json` (synthetic CRS IDs chosen by hand): two sites; collection replaced; orphan; collision; expired exclusion; blocking exclusion; engine directive; blocking rule missing | `T016-red.txt`: 9 failed, 1 error (KeyError from the stub) |
| T017 | `tools/maintenance/rule_updates/composition.py`: refuses the whole composition on any reason; local digest independent of the collection; expired exclusion rendered with its time gate and reported as a notice | `T017-green.txt` (10 OK). Not integrated with the 002 renderer or the pinned engine |

Full 008 runs at the end of this session: `python3 -m unittest discover -s tests/maintenance/rule_updates -p 'test_*.py'` gave 26 tests OK (12.6 s, includes the live gateway proof). `dotnet test tests/administration/CyberAus.OpenWAF.Tests --no-restore --filter "FullyQualifiedName~RuleUpdates"` gave 21 passed.

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T002 | Partly done. Inspection recorded. Integration inputs open (below) | Owners of the inputs (signer fingerprint, 005 approval path, notification destination) |
| T006 | GREEN passed. Not ticked: INV-10 and EXE-10 are not met by contract evidence (see Control reconciliation) | 001 inventory and execution manifest producers for the CRS collection and its non-executable status |
| T008 | GREEN passed. Not ticked: APP-10 and VUL-12 need the candidate path (T017 to T021) and deadline evidence from 005; automatic gates are not yet enforced | T013 to T021, 005 deadlines |
| T010 | GREEN passed (with backoff and freshness added). Not ticked: "process a newly eligible release through the gates" is not built (the scheduler only emits `evaluate`), and INV-11's 90 and 30 day support warnings are not built | Gates (T013 to T021); a support-warning function under 008 |
| T011 | Run and recorded. Not ticked: an independent verifier must run it | Independent verifier |
| T013 | GREEN passed. Not ticked: EXE-10 needs the execution manifest to list the rule archive as non-executable (T015 and 001); APP-10 is covered for unsigned or altered candidates only | 001 execution manifest; T015 reconciliation |
| T015 | GREEN passed. Not ticked: ADM-11 and EXE-11 need host evidence (named test locations, approved and unapproved fixtures across profile and temporary folders), which needs 001 and 003 on a host | 001 and 003 host runs |
| T017 | GREEN passed against the composition function. Not ticked: the pinned engine and the 002 order are not composed in the real renderer; ADM-12 is a credential-rotation case and does not apply | 002 renderer integration and the read-only upstream mount |
| T018, T019 | Blocked. The approval path (005) and its candidate-approval schema are not in 008's paths, and `schemas/` is shared | 005 approval delivery path and schema (H-13 input 4), integration owner (Q10) |
| T020 | RED ticked (session 3). Gate logic GREEN in `replica.py` | Real evidence for T021 |
| T021 | Open. Gate logic exists; no real replica run yet | 002 full checks, pinned go-ftw, application tests on `openwaf-008-*` |
| T022 | Not started. Independent verification of SC-008-02 | T020, T021, independent verifier |
| T024 to T028 | Partly done (see session 4 table) | Items listed in the session 4 table |
| T029 to T056 | Not started | Later in order; see Blockers for the inputs they need |

## Control reconciliation (session 2)

Checked against `specs/control-matrix.json` (work orders as written):

| Work order | Criterion (short) | What 008 evidence shows | Verdict |
| --- | --- | --- | --- |
| INV-10 (T006) | Inventory diff of a synthetic host and unexpected package; collector outage leaves records stale | Contract records carry provider, release and digest; no inventory diff exists for the CRS collection | Not met |
| EXE-10 (T006, T013) | Signed inventory of executable files; manifest diff flags unknown and replaced files | The CRS collection is non-executable content that must be declared so; no manifest entry exists. T015 refuses executable and script members | Not met |
| APP-10 (T008, T013, T017) | Unsigned or altered candidate refused; tested candidate with expected digest takes traffic; old digest under an updated tag rejected | Unsigned and altered archives refused (T012 tests); the traffic and smoke-test steps are not built | Partly met |
| VUL-12 (T008) | Deadlines from vendor release time, clock tests | Not evaluated by 008 | Not met |
| VUL-10 (T010) | Six-hour refresh; error flagged at once; 24 h incomplete; last success unchanged on failure | Refresh and error flag tested; last success unchanged tested; 24 h incomplete added and tested (`freshness`) | Partly met (the scan that cannot return clean is 005's) |
| INV-11 (T010) | 90 and 30 day warnings; reject unsupported release; blocked promotion on expiry | Ended branch is excluded (END_OF_SUPPORT); the warnings are not built | Partly met |
| ADM-12 (T017) | Rotate a test credential | Not applicable to composition | Out of scope for this task |
| ADM-11, EXE-11 (T015) | Host-level admin path and execution control | Not in 008's tests | Not met (host runs) |

## Blockers

| Input | Owner | Effect |
| --- | --- | --- |
| Production signer fingerprint and the two-channel check (H-13 input 2) | Repository owner and an independent authority | No production trust reference. Tests use generated keys only |
| 005 approval delivery path and candidate-approval schema (H-13 input 4) | 005 and 001 owners; integration owner for shared schemas | T018, T019 |
| Read-only policy mount for upstream rules, with a negative write test (H-13 input 10) | 002 and 001 | T017 integration; the RULE-14 mount evidence |
| OpenPGP verifier on the host and a keyring holding only the confirmed key (H-13 input 9) | 001 | Only the test verifier exists. The production keyring is not provisioned |
| Notification destination (H-13 input 5, H-21) | Site owner. None by default | T041 delivery targets |
| Independent verifier for T011, T022, T029, T042, T045 | Independent verification | Those tasks cannot be ticked by this agent |

## Session 2 tests executed

| Command or case | Result | Evidence |
| --- | --- | --- |
| `python3 -m unittest -v tests/maintenance/rule_updates/test_scheduler.py` (Backoff, red) | 2 failed (the stub retried every tick: 1440 calls) | `T010-backoff-red.txt` |
| same, after backoff | 20 OK | `T010-backoff-green.txt` (one earlier outage assertion adjusted; see Known issues) |
| same, Freshness red (stub returns no verdict) | 5 failed | `T010-freshness-red.txt` |
| same, after freshness | 25 OK | `T010-freshness-green.txt` |
| `/tmp/claude-1000/s/807485416963/scratchpad/t011_check.py` (selection on recorded listing; a scratch script, not in the repository) | selected 4.25.2, with the excluded reasons above | `T011-observed.txt` |
| `test_provenance.py` red | 11 failed, positive control included, all `NOT_IMPLEMENTED` | `T012-red.txt` |
| `test_provenance.py` with fetch red | 6 failed | `T013-red.txt` |
| `test_provenance.py` green | 18 OK | `T013-green.txt` |
| `test_staging.py` red | 14 failed | `T014-red.txt` |
| `test_staging.py` green | 14 OK | `T015-green.txt` |
| `test_composition.py` red | 9 failed, 1 error (stub) | `T016-red.txt` |
| `test_composition.py` green | 10 OK | `T017-green.txt` |
| Non-live suites: fixtures, selection, scheduler, provenance, staging, composition | 73 OK | `T-session2-python-nonlive.txt` |
| `python3 tools/verify_repository.py` | Passed, 0 errors, 0 pending inputs | `T-session2-verify.txt` |

| Full `rules` suite: `python3 -m unittest discover -s tests/maintenance/rule_updates -p 'test_*.py'` (includes the live Docker proof, project `openwaf-002-008-t004`, removed afterwards) | 79 OK, 14.7 s | `T-session2-rules-suite.txt` |

Not re-run in session 2: the .NET `RuleUpdates` filter (session 1: 21 passed). No change was made to the .NET side in session 2.

## Session 3 tests executed

| Command or case | Result | Evidence |
| --- | --- | --- |
| `python3 -m unittest -v tests/maintenance/rule_updates/test_replica.py` before the gate (stub returns NOT_IMPLEMENTED) | 6 failed, 1 error. The positive control also failed, so the failures are not vacuous | `evidence/008-rule-updates/T020-red.txt` |
| same, after the gate | 7 OK | `evidence/008-rule-updates/T020-green.txt` |
| `python3 -m unittest discover -s tests/maintenance/rule_updates -p 'test_*.py'` | 86 OK, 13.9 s | `evidence/008-rule-updates/T-session3-rules-suite.txt` |
| `python3 tools/verify_repository.py` | Passed, 0 errors, 0 pending inputs | `evidence/008-rule-updates/T-session3-verify.txt` |

Session 3 decisions: an unsupported go-ftw case is disclosed under `unsupported` and does not refuse publication on its own (the test's positive control keeps it). This is a reading of "Disclose unsupported cases" and is not yet approved by the owner. A replica record that is missing or incomplete gives `EVIDENCE_MISSING`.

## Session 2 decisions

| Date | Decision | Reason | Affected requirement |
| --- | --- | --- | --- |
| 2026-12-23 | Backoff: `min(6 h, (1 min * 2^(n-1)) + jitter)`, jitter up to one fifth of the nominal delay, seeded by SHA-256 of action, failure count and instant, so runs are repeatable. A failure keeps the due time; only the retry gate moves | review.md H-13 input 7 | FR-008-03 |
| 2026-12-23 | The six-hour cap applies to both the policy check and the catalogue refresh, as the text of FR-008-03 reads | Stricter reading of "capped at the six-hour check interval" | FR-008-03 |
| 2026-12-23 | The outage test now asserts one catch-up after recovery at the first backoff-permitted instant, not at `outage_end` exactly. The property (one catch-up, no burst, no call during outage) is kept | The decided backoff can delay the first success after an outage. This is a test change to match the decision, recorded here | FR-008-03, RULE-03 |
| 2026-12-23 | Freshness: incomplete at 24 h inclusive of the last successful refresh (stricter reading of "after 24 hours") | VUL-10 | VUL-10 |
| 2026-12-23 | Provenance order: signature, then pinned fingerprint, then approved digest. Reasons: SIGNATURE_INVALID, UNKNOWN_SIGNER, KEY_EXPIRED, KEY_REVOKED, SIGNATURE_EXPIRED, SIGNER_MISMATCH, DIGEST_MISMATCH, UNAPPROVED_SOURCE, REDIRECT_REFUSED, TLS_FAILED, TRANSFER_FAILED, TRUNCATED. Not yet in the shared reason table | RULE-04 | FR-008-04 |
| 2026-12-23 | Release-asset hosts allowed for redirects: `objects.githubusercontent.com` and `release-assets.githubusercontent.com`. Origin: `github.com/coreruleset/coreruleset/releases/` and `api.github.com/repos/coreruleset/coreruleset/`. This is a reading of "that platform's release-asset host" (review.md Q9a); it has not been checked against a recorded live response | Q9a approved the platform, not the hostnames | FR-008-04 |
| 2026-12-23 | Gpg is run with `--no-default-keyring --keyring <pinned file>`, `--trust-model always` and a throw-away home. Trust comes only from the fingerprint the provider record names; no keyserver or feed key retrieval | Plan step 2; H-13 input 9 (the production verifier is still a host decision) | FR-008-04 |
| 2026-12-23 | Staging bounds are parameters. Production values are four times the measured current archive and 120 s (Q9b), which needs the measured archive from the approved source; tests use hand-chosen values | The archive has not been measured (no network) | FR-008-05 |
| 2026-12-23 | Staging refuses every name outside `rules/*.conf`, LICENSE, NOTICE and README.md. This is a stricter allowlist than the archive; it must be widened only with a recorded upstream listing | RULE-05 | FR-008-05 |
| 2026-12-23 | Composition reasons: ORPHANED_EXCLUSION, COLLISION, BLOCKING_PROTECTED (949000 to 949999), BLOCKING_MISSING (949110 absent), UNSUPPORTED_DIRECTIVE. Notice: EXCLUSION_EXPIRED. The blocking range is a hand-chosen reading of "mandatory blocking" | RULE-06 | FR-008-06 |

## Session 2 known issues and deviations

- Earlier intermediate runs of the same evidence name were overwritten in this session (`T010-backoff-red.txt`, `T010-backoff-green.txt`, `T013-red.txt`). The final content of each is the run described above. Earlier session 1 files were not touched.
- The session 1 handoff said the fixture still used 2027-09-30. Checked this session: `tests/fixtures/rule-updates/catalogue/owasp-crs.json` and `catalogue/invalid/conflicting-duplicate.json` already use 2027-07-01. Only the `sites/site-a.json` exclusion expiry is 2027-06-30 (a site value, not the LTS date).
- The session 1 finding that the scheduler retried at every tick is resolved: the backoff is in place and tested (T010, session 2).
- The provenance tests create throw-away homes under the system temporary directory (`openwaf-008-*`) and remove them afterwards. Revocation is generated through a pseudo-terminal because gpg refuses to generate it in batch mode.
- T013's redirect hop check is tested in `fetch` through a substitute transport. The live `https_get` redirect path is not exercised by a test.
- The staging test for an unprivileged identity and for a real disk-full condition is not run; full storage is an injected ENOSPC.
- The composition output is a text model, not the 002 renderer's output. It is not yet written to any release directory.

## T002 inspection record (2026-12-23)

**Actual paths checked** (all exist in this checkout):

| Area | Path | Relevant fact |
| --- | --- | --- |
| 002 validator | `deploy/gateway/validation/activate.py`, `bundle.py` | Signed bundle (Ed25519 over `policy.json`, `probes.json`, `settings.json`). `CRS_VERSION = "4.25.2"`. `activate(state, document, bundles, secrets, public_key, ...)` returns the policy-validation result. Behaviour probes are part of validation. |
| 002 gateway fragment | `deploy/gateway/compose.yaml` | Image pinned by digest `ghcr.io/coreruleset/modsecurity-crs@sha256:f53985c6...`. Read-only root, `cap_drop: ALL`, the only mount is the state folder (`/etc/openwaf:ro`), publishes `443` only. |
| 002 rendering | `deploy/gateway/sites/render.py` | Includes `/opt/owasp-crs/rules/*.conf` from **inside the image**. Upstream rules are baked into the image today. |
| 002 policies | `policies/gateway/baseline`, `policies/gateway/test-only` | Test-only synthetic marker is rule 100001 (IDs 100000-100999 reserved). |
| 002 rig (read only) | `tests/protection/rig/rig.py`, `origin.py`, `compose.yaml` | Real gateway and synthetic origins under Compose. Used by the T004 harness. |
| 005 release manifest | `schemas/release-manifest.schema.json` (1.0.0), `tools/contracts.py` | Requires `sequence`, `expiresAt`, `restoreCompatibleWith`, `recoveryAssets`, `licenceReview`, `evidence`. Has no field for a rule collection or a rule candidate. |
| 005 eligibility | `tools/maintenance/selection/selection.py` | `check(data, signature, context)`: trust, revocation, expiry, Ed25519 via OpenSSL, then `STALE_REVISION`, `PROHIBITED_ROLLBACK`, `SITE_INVALID`. |
| 005 activation | `tools/maintenance/activation/activation.py` | `flock` lock, journal written before change, `eligible` asked again on every resume or revert. The `host` operations come from 001. Unattended activation needs a passed restore proof. |
| 005 promotion | `tools/maintenance/release/decide.py` | One promotion decision. Findings must be `fixed`. Exceptions by another approver. |
| 005 host jobs | `deploy/maintenance/host-jobs.json` | Existing host timers for feed and assessment. |
| 001 activation | `deploy/appliance/activation/request_service.py`, `appliance_activator.py` | Host service that accepts one typed request per operation from a volume (`requests/`, `candidates/`, `results/`) and activates at most once. |
| 006 | `specs/006-wizard/handoff-006.md`, `src/CyberAus.OpenWAF/Setup/*.cs` | Setup types and draft store exist. No rule-update type. Setup activation goes through 001. |
| 007 | `specs/007-docker/handoff-007.md`, `deploy/docker/openwaf_docker.py` | Renders variants from the 001 definition. Variant `core` is the gateway only. |
| Shared tests | `tools/test.sh` (not edited by 008) | The `maintenance` suite lists `us1 us2 us3 activation` and `tests/release`. It does not list `tests/maintenance/rule_updates`. The `administration` suite runs the whole .NET test project, so RuleUpdates tests run there already. |

**Toolchain checked**: Python 3.14.4 with jsonschema and PyYAML. OpenSSL 3.5.5 (Ed25519 works). gpg. .NET SDK 10.0.116 (`dotnet build --no-restore` works offline). Docker daemon up. `go-ftw` and `trivy` in `~/.local/bin`. Gateway image present locally, reporting nginx 1.30.9 and libModSecurity 3.0.18 (`/usr/local/modsecurity/lib/libmodsecurity.so.3.0.18`) and CRS 4.25.2 (`/opt/owasp-crs`). The image's `docs/BACKPORT_POLICY.md` says the 4.25.x LTS line receives security fixes until "Q3 2027".

**Approved traffic**: none declared for rule updates. The repository mentions `github.com/coreruleset` in the 002 regression archive (`tests/protection/regression/run.py`, v4.25.2) and in this plan. The network matrix (`tests/fixtures/network-matrix/v1`) has no update egress. Enabling one is a 001 network change and needs the owner's approval.

**Pre-design decisions (articles I to X)**:

| Article | Decision | Status |
| --- | --- | --- |
| I, VI | Every verdict comes from independent records: gateway decision, dispatch record and origin receipt. Fixture digests and reason codes are hand-written, not copied from program output. | Applied in T003 and T004 |
| II | A refused candidate leaves the active revision and local content unchanged. The selection and scheduler never change a live route. | Selection refuses on any defect (T008). Activation is not built here. |
| III | The updater holds no signing key, no Docker socket and no listener. The scheduler makes no call when disconnected. | Scheduler applies it (T010). No egress is configured. |
| IV | Reuse 005 selection and activation code and the 002 rig. New code only for release selection, scheduling and the contract types. | Applied |
| V | Each action checks its own grant at its endpoint. | From T030; not started |
| VII | Trust references are absent from production configuration. | Applied: provider records carry a fingerprint only in fixtures |
| VIII | Production signer fingerprints and approved sources are not invented. Fixtures are synthetic. Keys are generated at test time and never committed. | Applied; a check in `test_fixtures.py` |
| IX, X | No compliance claim is made. | From T047 |

**Integration inputs** (plan, "NEEDS CLARIFICATION"):

| Input | Owner | Effect on this work |
| --- | --- | --- |
| Approved source and redirect destinations | Repository owner; approved 2026-12-23 (review.md Q9a) | Official CRS project release listing and archive on its hosting platform only; redirects only to that platform's release-asset host. No production configuration is written yet |
| Production signer fingerprint and rollover policy | Repository owner and an independent authority; the person's check stays open (review.md H-13, input 2) | Still blocks any production trust reference. A person confirms the fingerprint from two channels, and each rollover is never automatic. Tests use a placeholder fingerprint only |
| Resource bounds (bytes, time, entries, expanded size) | Accepted 2026-12-23 (review.md Q9b) | Four times the measured current approved release archive for bytes, entries and expanded size; 120 seconds. Not yet enforced in code (T013 and T015) |
| 005 approval delivery path | 005 and 001 owners | Not implemented. |
| Notification destination | Owner | Not implemented. Tests never contact a notification endpoint. |
| LTS support end date | Accepted 2026-12-23 (review.md H-13, input 6) | 2027-07-01 until upstream publishes an exact date. The fixture still uses 2027-09-30; changing it is a test change under 008, not made in the decision pass |

**Gap found**: 002 renders the upstream rule include from the image's `/opt/owasp-crs`. An update needs a tested read-only policy mount (plan step 3). That change belongs to 002 and 001 and is not made here.

## Decisions

| Date | Decision | Reason | Affected requirement |
| --- | --- | --- | --- |
| 2026-12-23 | Production signer fingerprint and approved source are not invented | AGENTS.md and the owner's instruction for this session | FR-008-04 |
| 2026-12-23 | Shared models live in the root namespace `CyberAus.OpenWAF`, in folder `RuleUpdates/` | Constitution: no `.Shared` or `.Contracts` namespace | CHK003 |
| 2026-12-23 | Reason codes are the shared set in `tests/fixtures/rule-updates/expected-reasons.json`. The validator refuses undeclared properties (SCHEMA) and unknown schema versions (UNSUPPORTED_VERSION) | Schemas refuse undeclared properties | FR-008-01 |
| 2026-12-23 | Only the GitHub release source of `coreruleset/coreruleset` is approved in the validator, and only for production. Fixture sources need `testScope` | Plan names this source; the owner approved this source on 2026-12-23 (review.md Q9a) | FR-008-01, FR-008-04 |
| 2026-12-23 | `Current` needs approved compatibility. It is manual only, so it is never automatic (`AUTOMATIC_NOT_STABLE`). This is my reading of "Current needs approved compatibility" and accepted 2026-12-23 (review.md H-13, input 8) | The spec does not say how Current is activated | FR-008-02 |
| 2026-12-23 | The Stable channel selects the highest eligible patch on the approved line. A newer stable release on another branch raises `MIGRATION_REQUIRED` and is never selected. If the approved line has ended, the reason is `END_OF_SUPPORT` and no migration notice is given | Never jump branches automatically (RULE-02) | FR-008-02 |
| 2026-12-23 | Check intervals are capped at 15 minutes and 6 hours (`SCHEDULE_TOO_SLOW`) | Constitution thresholds that may not be weakened | FR-008-03 |
| 2026-12-23 | Current code retries at every tick (60 s in the fixture) with no backoff. Only a rate limit defers, by Retry-After. The accepted policy is in the reason | Retry policy decided 2026-12-23 (review.md H-13, input 7): exponential backoff with jitter from one minute, capped at the six-hour interval; honour Retry-After. The code change is an 008 change under a red test | FR-008-03 |
| 2026-12-23 | Python selection and scheduler live in `tools/maintenance/rule_updates/`, not `tools/maintenance/selection/` as the plan table says | Brief's ownership limits: 005 owns `tools/maintenance/selection/` | FR-008-02, FR-008-03 |
| 2026-12-23 | The T004 harness imports the 002 rig read only and runs its own Compose project | Reuse without editing 002 | T004 |
| 2026-12-23 | The catalogue fixture is normalised, not a captured GitHub response | No network access in this session; nothing here is a recorded live response | RULE-02 |

## Configuration and usage

```
python3 -m unittest discover -s tests/maintenance/rule_updates -p 'test_*.py'   # needs Docker and OpenSSL
dotnet test tests/administration/CyberAus.OpenWAF.Tests --no-restore --filter "FullyQualifiedName~RuleUpdates"
python3 tools/verify_repository.py
```

The 008 Python suite is registered in `tools/test.sh` as the `rules` suite (checked 2026-12-23). The proof test creates and removes a Compose project named `openwaf-002-008-t004`.

## Tests executed

| Date | Command or case | Result | Candidate | Evidence |
| --- | --- | --- | --- | --- |
| 2026-12-23 | `python3 tools/verify_repository.py` (start) | Passed, 0 errors, 0 pending inputs | uncommitted on d3729a0 | console |
| 2026-12-23 | `python3 tools/verify_repository.py` (end, after 008 files) | Passed, 0 errors, 0 pending inputs | uncommitted | console |
| 2026-12-23 | T003 `test_fixtures.py` on a broken copy (wrong archive digest, wrong count) | Failed as expected (2 failures, each stating the wrong value) | uncommitted | `T003-red-broken-copy.txt` |
| 2026-12-23 | T003 `test_fixtures.py` on the corpus | Passed (6) | uncommitted | `T003-green.txt` |
| 2026-12-23 | T004 `ObserverUnit` with a stub that always passes | Failed as expected (3 failures) | uncommitted | `T004-observer-red.txt` |
| 2026-12-23 | T004 `ObserverUnit` after implementation | Passed (4) | uncommitted | `T004-observer-green.txt` |
| 2026-12-23 | T004 `Proof`: live gateway, 002 rig | Passed (2). Observed 200 with one receipt, 403 by rule 100001 with no dispatch and no receipt, 200 with one receipt | uncommitted | `T004-proof-run1.txt`, `T004-observations.json` |
| 2026-12-23 | T005 contract tests before the validator | Failed as expected (12 failures, validator returns no reasons). The 8 passes are valid fixtures and round trips | uncommitted | `T005-red.txt` |
| 2026-12-23 | T006 contract tests after the validator | Passed (21 with `current-approved.json` added) | uncommitted | `T006-green.txt`, then 21 passed |
| 2026-12-23 | T007 selection tests before selection | Failed as expected (10 failures; stub takes the first listed release) | uncommitted | `T007-red.txt` |
| 2026-12-23 | T008 selection tests after selection | Passed (5) | uncommitted | `T008-green.txt` |
| 2026-12-23 | T009 scheduler tests before the scheduler | Failed as expected (7 failures, 2 errors; stub calls nothing) | uncommitted | `T009-red.txt` |
| 2026-12-23 | T010 scheduler tests after the scheduler | Passed (9) | uncommitted | `T010-green.txt` |
| 2026-12-23 | `dotnet build` of the test project in the same tree | Once failed on another agent's `Setup/AdministratorViewModelTests.cs` (xUnit2029, warnings as errors). Passed on retry a minute later; that file was not touched by 008 | uncommitted | console |

## Known issues and deviations

- T007: the first red run passed the preview test by chance, because the preview came after 4.25.2 in the fixture. The test was changed to list the preview first, and the red was re-run. The first red output was overwritten by the second, and the second is the one kept as `T007-red.txt`.
- T009: two tests passed against the stub (unchanged replies and disconnected operation), because they asserted only absence. Positive controls were added first. One test had a bug (a 12-hour run that did not reach the 12:00 instant it checked); the run was extended to 18 hours. That fix was made to the test, not to the scheduler.
- T004 Proof runs a real gateway, but the origin receipts come from the 002 origin's log lines, read by the 002 rig. No independent observer exists yet. The observer only compares; it does not collect.
- The normalised catalogue and archive are synthetic. The archive digest was produced by `sha256sum` on the built file, not by the generator's return value.
- The gateway image's upstream rules come from inside the image, not a read-only policy mount. An update path needs that change first (002, 001).
- The signer decision is still blocked (see integration inputs); source, bounds, retry and LTS date are accepted. No production configuration exists.
- Reason codes not in the shared fixture table (for example `AMBIGUOUS_RELEASE`, `NO_ELIGIBLE_RELEASE`, `SCHEDULE_TOO_SLOW`, `UNKNOWN_CHANNEL`) are defined here only. They should be added to the table when the owner reviews them.

## Migration and rollback

Nothing is deployed. The 008 files are new. Reverting the working tree removes them. No active revision, rule, route or site is changed by this work. `status.md`, `CHANGELOG.md` and `NOTES.md` entries are listed in the report and are not made here. The `tools/test.sh` registration already exists.

## Session 4 tests executed

| Command or case | Result | Evidence |
| --- | --- | --- |
| `python3 -m unittest -v tests/maintenance/rule_updates/test_activation.py` against the stub (RED) | 8 failed | `evidence/008-rule-updates/T023-red.txt` |
| same, with the proof-removal case, against the stub | 9 failed | `evidence/008-rule-updates/T023-red-late-case-stub.txt` |
| same, GREEN | 9 OK | `evidence/008-rule-updates/T024-green.txt` |
| `test_recovery.py` before `resume_activation` (RED) | 4 errors (AttributeError), 2 passed on first run | `evidence/008-rule-updates/T025-red.txt` |
| `test_recovery.py` GREEN | 6 OK | `evidence/008-rule-updates/T026-green.txt` |
| `test_retention.py` RED (stub) | 6 errors, 1 failure | `evidence/008-rule-updates/T027-red.txt` |
| `test_retention.py` GREEN | 7 OK | `evidence/008-rule-updates/T028-green.txt` |
| `python3 -m unittest discover -s tests/maintenance/rule_updates -p 'test_*.py'` | 108 OK, 14.1 s (includes the live gateway proof) | `evidence/008-rule-updates/T-session4-rules-suite.txt` |

Not run in session 4: T021 (no application-test owner and no disposable replica run; the CRS archive used by `tests/protection/regression/run.py` is not in the checkout), and the .NET filter (no .NET change).

Leftover: `/tmp/openwaf-008-t012-nb7o0rp5` from the session 2 provenance tests (a known issue below). It was not removed in this session.

## Session 5 tests executed

| Command or case | Result | Evidence |
| --- | --- | --- |
| `python3 -m unittest -v tests/maintenance/rule_updates/test_retention.py` after adding the 4 new cases, against the unchanged module (RED). Three errors: no `eligible` parameter (TypeError), `apply_plan` returns nothing; the active-guard case errors on a missing key | 3 errors, 8 OK | `evidence/008-rule-updates/T028-session5-red.txt` |
| An earlier RED run had a wrong test plan (`plan_retention` with r4 revoked keeps r1, so it does not remove r1). The plan was written out explicitly and the run recorded again; the earlier output was overwritten | n/a | `T028-session5-red.txt` (final) |
| same file, after the change (GREEN). One follow-up: the active guard needs `"active"` in the plan, added to `plan_retention`, and the test plan was given the same key | 11 OK | `evidence/008-rule-updates/T028-session5-green.txt` |
| `python3 -m unittest discover -s tests/maintenance/rule_updates -p 'test_*.py'` (includes the live gateway proof, project `openwaf-002-008-t004`, removed afterwards) | 112 OK, 14.9 s | `evidence/008-rule-updates/T-session5-rules-suite.txt` |

Not run in session 5: the .NET `RuleUpdates` filter (no .NET change), `tools/verify_repository.py` (no registration change), and any dotnet build (so no `packages.lock.json` revert was needed).

Changes that the coordinator should record and that are not made here: `status.md` should read 008 as 11 of 56 tasks ticked, with the session 5 state above; `CHANGELOG.md` should record the retention recheck and reported cleanup; `NOTES.md` should record that the storage-failure result is an injected ENOSPC, not a real full volume.


## Session 7 record, 2026-12-23 (D-timers: host timer units for the 15-minute and 6-hour cadence)

### What was built

- `deploy/debian/systemd/openwaf-rules-refresh.timer`: `OnUnitActiveSec=6h`, `OnBootSec=6min`, `AccuracySec=1min`, `RandomizedDelaySec=5min`. This is the 008 full source catalogue refresh (FR-008-03, T010).
- `deploy/debian/systemd/openwaf-rules-refresh.service`: oneshot, `NoNewPrivileges`, `ProtectSystem=strict`, `StateDirectory=openwaf/rule-updates`. `ExecStart` names `/opt/openwaf/tools/maintenance/rule_updates/refresh.py refresh ...`. The file does not exist yet, so the unit fails visibly if started.
- The 005 policy availability pair (`openwaf-policy-check.timer` at 15 minutes, `.service`) is recorded in the 005 handoff. It is in the same folder because 009 reads one folder.
- Tests: `tests/maintenance/timers/test_rule_timers.py` (6 tests, including `systemd-analyze verify` on copies with `/opt/openwaf` replaced by the checkout).

### Commands and real results

| Command | Result | Evidence |
| --- | --- | --- |
| `python3 -I -m unittest discover -s tests/maintenance/timers -p 'test_*.py'` before the units existed (RED) | 6 errors (missing unit files) | `evidence/maintenance/timers-2026-12-23/t-red.txt` |
| same, after the units were written (GREEN) | 6 OK | `evidence/maintenance/timers-2026-12-23/t-green.txt` |
| `systemd-analyze verify --man=no deploy/debian/systemd/openwaf-policy-check.* deploy/debian/systemd/openwaf-rules-refresh.*` (systemd 259) | exit 0, no output | n/a (run in shell) |
| `python3 -I -m unittest discover -s tests/consolidation/schedule -p 'test_*.py'` (009, read only, not edited) | 5 OK, 2 ERROR. Both cadence tests now pass. Both errors are `OverlapReconciliationTests`, because `tools/consolidation/schedule.reconcile` is still a stub | `evidence/maintenance/timers-2026-12-23/t-009-schedule-after.txt` |
| `python3 -I -m unittest discover -s tests/maintenance/us1 -p 'test_host_jobs.py'` (005, regression) | 6 OK | `evidence/maintenance/timers-2026-12-23/t-us1-host-jobs.txt` |

### Tasks

No task is ticked by this session. T010 (GREEN) needs the scheduler to run through a real refresh entrypoint, fetch from the approved sources, the 005 verification and the VUL-10 INV-11 evidence check. The timer exists, but the job it starts does not. T009 was already ticked and is unchanged.

### Decisions

- The timer is not enabled and not installed. 001's `deploy/debian/install_appliance.py` copies a fixed list of units (`UNIT_SOURCE`), and this session did not add the new units to it. Adding them to the list and enabling them is a 001 change for the coordinator.
- The 6-hour cadence is a stricter reading of FR-008-03: the same six-hour cap applies to the catalogue refresh, as recorded earlier in this handoff.

### Still open

- No refresh entrypoint exists at `tools/maintenance/rule_updates/refresh.py`. Writing it is 008 T010 and T024 work, not a timer task.
- The overlap semantics in 009 T032 (`schedule.reconcile`) are not decided. They are not 008's to decide here.
- The units are not in the 001 installer list.

### Next action

1. Coordinator: ask 001 to add `openwaf-rules-refresh.*` and `openwaf-policy-check.*` to `install_appliance.py` only when the entrypoints exist, then enable them.
2. 008 T010 GREEN: write `refresh.py` on the existing `scheduler.step()` and rerun `tests/maintenance/rule_updates` and the timer tests.
3. Record the new evidence in `status.md` (008 remains 11 of 56), `CHANGELOG.md` and `NOTES.md`, which this package did not edit.

## 2026-12-25 (Pass 2 — T018 ticked)

The "approval path not in 008's paths" blocker was a misdiagnosis:
`tools/maintenance/rule_updates/approval.py` already verifies a 005 signed
release manifest (signature via 005 selection.check, candidate binding,
anti-replay state) with no schema change. `tests/maintenance/rule_updates/
test_approval.py` covers every T018 case (no approval, altered digest,
other candidate changes, expired, wrong platform, lower version, base
revision, signer, replay) and passes 11/11. No red-first record existed;
supplied by mutation this session: disabling the proceed path fails 3
tests, restoring it returns 11/11, `approval.py` unchanged. T018 ticked.
T019 stays open on EXE-10 (001 execution manifest) and APP-10 (traffic
leg) evidence only.
