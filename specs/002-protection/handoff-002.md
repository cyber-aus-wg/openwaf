# 002 · Web application protection · Handoff

**Last updated**: 2026-12-24 (Windows track session, W-002 package; earlier entry 2026-12-23 IPv6 listeners added to gateway render.py) · **Branch**: experimental · **Revision**: committed (on 32df4c6)

## Stopping point

Latest (2026-12-24): Windows track session, see "Windows track session" below. The synthetic origin is torn down and the host is clean. T004, T017 and T019 remain open because Goat and Trex are not built.


T002, T003, T005, T008, T014 and T018 are done against synthetic origins (11 of
32 tasks). T022 has a producer side and stays open. US3 verdict work is not
started. T018 gives a baseline only: no PERF, API-04 or WAF-05 verdict.

Signed policy `limits` (`settings.json`: `defaults`, `maximums`) are built and
enforced by the validator. A site above a signed maximum is refused as
`LIMIT_ABOVE_MAXIMUM`. No task ticks for this; it serves 006 (FR-002-08 budgets).
The owner has not supplied values, so the shipped bundles carry none.

2026-12-23 session (review H-13 row 10, H-10): the upstream Core Rule Set is now
staged by `deploy/gateway/upstream/stage.py` and mounted read-only at
`/opt/openwaf/upstream`. The renderer includes it from there, not from the image,
and activation refuses a missing, other-version or altered set. A tracked limits
template (`policies/gateway/limits.template.json`, all values `null`) and its
schema are in `docs/protection/README.md`. No task is ticked by this work.

2026-12-23 (IPv6 listeners): gateway render.py now listens on both IPv4 and IPv6; the test VM had shown the appliance refusing IPv6 clients before this fix. Not independently verified.

2026-12-23 review pass (delegated, protection suite only): re-ran `tools/test.sh protection`, which passed (us1 20, us2 57). No further task could be ticked: T001, T004, T009, T015-T017, T019-T025, T026-T032 each need an independent verifier, Windows Server and IIS, Goat, a site or application owner, 001 host network controls, 003 portal checks, real producer output, or the frozen candidate from 005. Their state is recorded under Outstanding work and must not be ticked from synthetic runs.

2026-12-23 delegated pass (open tasks, local only): no code changed and no task ticked. Ran a Trivy scan of the pinned gateway image (`ghcr.io/coreruleset/modsecurity-crs@sha256:f53985c6...`, Debian 13.8, CRS 4.25.2). Result: 552 findings (1 CRITICAL, 87 HIGH, 211 MEDIUM, 227 LOW, 26 UNKNOWN); 0 with a fixed version. Every finding is `affected` or `fix_deferred`, so no corrected package exists to upgrade to. Unfixed items to recheck at each scan: CRITICAL CVE-2026-6653 in libxml2 (already in NOTES, 005 owns the release gate), and 83 HIGH in the same base. This is SEC-03 input only, not SEC-03: the scan covers the upstream image and not the rendered deployment, host coverage or privileges. Owner decision needed before a derived rebuild could change anything: the rebuild would add no fixes, so the upstream digest stays pinned unless a newer upstream release lands. The earlier browser-image scan is unchanged.

2026-12-23 later pass (open-task review, no ticks): re-read tasks.md and this handoff; confirmed the stopping point (11 of 32 ticked, per the tick list). Re-ran `tools/test.sh protection` (passed, see Tests executed). Open tasks and why none was ticked or started:
- T015, T021: US3 RED assertions would encode expectations for RIG-03 and RIG-04 that acceptance.md and the plan give to the independent verifier. Not written by the implementer. Writing them would also leave T015 unticked, because its second sentence (live two-path rig) is not met.
- T016: assign an independent verifier. Not done by the implementer. `tests/verification/verifier.py` belongs to another owner and was not changed.
- T017, T019: Trex and Goat on an isolated Windows Server and IIS session. No Windows host available.
- T020: host network controls on both address families, from 001. Not run here.
- T022, T023: depend on 004, 001, 005 consumers and 003 portal checks. Still partial.
- T024: needs versioned producer output from real 004, 001 and 005 consumers, and the owner's application values. Still stand-ins.
- T025: needs the designated matrix-row owners.
- T001, T004, T009: independent review, the separate IIS and Goat records, and the application owner's critical workflows respectively.
- T026-T031 (SEC-01 to SEC-06): run on the frozen candidate after the final change, which 005 coordinates. Not started. The gateway image scan has no fixable findings (see above), so there is nothing to repair before the freeze.
- T032: finalise this handoff only after implementation. Not yet.

## Next action

Owner decision needed before 006 can offer a policy: approve the limit values,
copy `policies/gateway/limits.template.json`, fill it and sign it with
`bundle.py build --limits FILE`. 001 must set `OPENWAF_UPSTREAM_RULES` and run
`deploy/gateway/upstream/stage.py` into it before the first activation; until then
activation is refused as `UPSTREAM_MISSING`. 001 must also change the expectation in
`tests/appliance/us2/test_appliance_activator.py` to `absent` (H-10; not edited here).
008 must replace the staged folder as a whole, through a verified stage, and never
write into the mount. Independent verification (T001, T004, T015, T016, T019, T021)
stays with the independent verifier, who has not started.

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| T006 | `deploy/gateway/sites/render.py` | us1 and us2 suites |
| T007 | `deploy/gateway/tls/material.py`, per-site trust and name | us1 identity and certificate replacement case |
| T010 | `tests/protection/us2/` | First run failed at import (modules absent), then behaviour failures, then passed |
| T011 | `policies/gateway/baseline`, `test-only` | us2 |
| T012 | `deploy/gateway/validation/` | us2 refusals; CLI accept then stale refusal |
| T013 | `deploy/gateway/compose.yaml`, readiness, dispatch log | us2 restart, stop, composition policy cases |
| T002, T003 | `tests/protection/fixtures/`, `us2/test_fixtures.py` | First run failed (no fixtures); 7 cases pass |
| T005 | `us1/`, including TLS floor, untrusted origin chain, download, browser journey | Browser, session and upload cases failed before the origin had them. The TLS and chain cases were shown to fail with verification and the protocol floor deliberately weakened |
| T008 | `tests/protection/application/`: parity and Chromium journey in a pinned container | Loaded by `us1/test_application.py` |
| Signed limits (no task) | `deploy/gateway/validation/bundle.py` (`check_limits`, `--limits`), `activate.py` (`LIMIT_ABOVE_MAXIMUM`), `tests/protection/us2/test_policy.py` (three cases), `docs/protection/README.md` | `evidence/002-protection/limits-red-before-validator.log` (7 failures), `limits-green.log` (14 passed) |
| T014 | `us2/test_sc_002_02.py` | Record in `evidence/002-protection/sc-002-02.json` (local, git-ignored) |
| T018 | `tests/protection/regression/` | `evidence/002-protection/regression.json`; results below |
| Upstream mount (no task; 008 input, H-13 row 10) | `deploy/gateway/upstream/stage.py`, `deploy/gateway/compose.yaml` (read-only mount), `deploy/gateway/validation/activate.py` (`upstream_check`, `UPSTREAM_*` refusals, mount in the probe container), `deploy/gateway/sites/render.py` (`UPSTREAM`), `tests/protection/us2/test_upstream.py` (12 cases) | `evidence/002-protection/T-upstream-red*.txt` (red: module absent), `T-upstream-green-4.txt` (12 passed), `T-us1-after-upstream.log` (20 passed) |
| Limits template (no task; H-10) | `policies/gateway/limits.template.json`, `tests/protection/us2/test_limits_template.py` (5 cases), `docs/protection/README.md` schema | `evidence/002-protection/T-upstream-red-limits.txt` (4 red, template absent), then green |

## Windows track session (W-002, 2026-12-24, implementer-run, not independently verified)

Scope: T004 (separate IIS and Goat records), T017 (Trex and Goat operations, scheduled isolated session, clock and state, sanitised export before teardown) and T019 (SC-002-03). T021 is the independent verifier's and is not ticked. No task is ticked by this session.

### What was done

- Host: the Windows test host (Windows Server 2025 Standard Evaluation, IIS 10 with ASP.NET 4.5 installed, OpenSSH). Real address, account and host name are not in tracked files. They are supplied at run time through `OWF_WIN_TARGET` and `OWF_WIN_SANITISE`.
- Clock: the host was about 19 hours ahead of UTC and `w32tm /resync` refused the correction. It was set from an HTTP Date header and resynchronised with `time.windows.com`. Afterwards the offset was about +0.003 s. Before and after output: `evidence/002-protection/windows/clock-correction.txt`. The clock change is kept (not reverted).
- Synthetic origin: `tests/protection/windows/kit/origin/synthetic-origin.ashx` under IIS on `127.0.0.1:18080` only (app pool and site `owf-synthetic-origin`). It has one record (`Alive` to `Eaten`, revision, invocation count). It is a stand-in, not Goat.
- Session: `tests/protection/windows/kit/session.ps1`, run as a one-off scheduled task (SYSTEM), eight origin calls (state, reset, marked eat, state, reset, unmarked eat, state, reset). Records: `session-result.json`, `clock.json`, IIS W3C log, origin receipts.
- Teardown: site, app pool, scheduled task and `C:\owf-test` removed and verified absent.
- Docs: `docs/protection/windows-reference.md`; `tests/protection/README.md` gained a `windows/` row.

### Commands and results (all implementer-run)

| Command | Result | Evidence |
| --- | --- | --- |
| `python3 -I -m unittest discover -s tests/protection/windows -p test_sanitise.py` before `sanitise.py` existed | RED: `ModuleNotFoundError: sanitise` | `evidence/002-protection/windows/red-sanitise-module-absent.txt` |
| same, after `sanitise.py` | GREEN, 4 tests | `green-sanitise.txt` |
| `run.py session` before setup (origin absent) | RED: `Unable to connect to the remote server`, session failed | `red-session-before-setup.txt` |
| `run.py run setup` | Site, pool and ACL created; binding `127.0.0.1:18080` | `setup-run1.txt`, `setup-run2.txt` |
| `run.py session s1` (first full run) | Exit 1. Six assertions passed; `iis-records-every-step` failed: the driver read the default site's log (W3SVC1) and the request IDs were only in headers. Kept as failing evidence in `s1/sanitised/` | `s1/sanitised/session-result.json`, `session-s1-driver.txt` |
| fix: request ID in `rid=` query string; log folder from the new site's ID; custom-field registration removed (it had silently failed) | `teardown` then `setup` again | `teardown-after-s1.txt`, `setup-run2.txt` |
| `run.py session s2` | Exit 0. All seven assertions passed: control read 200, each eat accepted once (one origin receipt), state Eaten after each eat, reset Alive, IIS records every step after 10 s | `s2/sanitised/` |
| origin reachability from workstation to `18080` | Timed out, no connection; origin listener is loopback-bound; no firewall rule for 18080 | `host-state-before-teardown.txt` |
| sanitisation leak scan of `s2/sanitised` for address, host name and account | No matches | command output (grep exit 1) |
| `s1/sanitised/iis-w3c-log.txt` | Contained a lab client address; scrubbed to `<lab-client>` and the driver now maps the lab prefix too | `run.py` |
| `python3 -I -m unittest discover -s tests/protection/windows -p 'test_*.py'` | 5 tests OK (sanitiser 4, guard 1) | `green-unit-windows-track-final.txt` |
| `run.py run teardown`, then host probe | Site, app pool, task, folder absent; 18080 listener absent | `teardown-after-s2.txt`, `host-state-after-teardown.txt` |

### Host state observed (not changed by this session unless stated)

- Changed by this session and removed: site and app pool `owf-synthetic-origin`, scheduled task `owf-test-session`, folder `C:\owf-test`.
- Changed by this session and kept: system clock correction and NTP resync (see above).
- Present before the session and left alone: app pools `OpenWAF-Core` and `OpenWAF-Framework`, folder `C:\inetpub\openwaf` (empty, created before this session's first probe), Default Web Site.
- Not mine: IIS logs for the Default Web Site show requests to `/__owaf_smoke/smoke.aspx` and a request from a lab workstation. Someone else used the host; not investigated here.

### Why T004, T017 and T019 stay unticked

- **Goat is not built.** `/git/goat` contains specs only (features 100 to 103 are Ready, unassigned, no code and no commits). There is no authenticated Goat API, no Goat record and no reset/eat operation of the real kind. The synthetic origin only stands in for the shape.
- **Trex is not in the workspace.** No Trex case runner, request IDs or route records exist.
- **No OpenWAF path was exercised.** The eight-step WAF-01 sequence in `plan.md` needs the gateway decision step (steps 5 and 6) and the deployment-mode step (8). None has run.
- **No independent verifier** has read these records, so SC-002-03 and RIG-01 to RIG-04 remain open (T021 is not ours).
- The T017 clock and state checks were done. The T017 comparison exception removal was not applicable: the origin has no comparison exception because it is loopback-only.

### Stopping point

The synthetic origin is torn down. The host is clean of the test site, pool, task and folder. The clock is corrected. Sanitised proof for `s2` is in `evidence/002-protection/windows/s2/sanitised/` and the failing `s1` run is kept in `s1/sanitised/`.

### Next action

1. Goat feature (100-aspnet or the chosen implementation) must provide an authenticated API with a Goat record, reset and an `eat` operation that changes Alive to Eaten, plus a handler invocation count. Owner: Goat track.
2. Trex case runner with request IDs and route records. Owner: Trex track (no repository yet).
3. Then re-run this track on Goat, through OpenWAF (both paths), with the WAF-01 sessions for steps 1 to 8. The `kit/` scripts can be reused for the scheduled session and sanitised export.
4. Independent verifier (T021) then reads the records. Not this agent.

### Recommendations for the coordinator (not edited here)

- `status.md`: record the Windows host clock correction and the synthetic-origin session as implementer-run results against 002, not as Goat or SC-002-03 progress.
- `NOTES.md`: the Goat repository has no implementation; the 002 Windows comparison cannot run until a Goat build exists. The host clock was 19 hours off; time sync is now verified at the time of the session.
- `CHANGELOG.md`: add the Windows track session entry for 2026-12-24.

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T001 | open | Independent review. Ticking it also breaks `tests/repository`, which asserts an unticked T001 line in each feature |
| T004 | partial | Fixtures run in `tools/test.sh protection`. Separate IIS and Goat records do not exist; verdicts belong to the independent verifier |
| T009 | open | Critical workflows agreed by an application owner; SC-002-01 cannot be concluded without them |
| T015, T016, T019, T021 | open | Independent verifier; Windows Server and IIS; Goat |
| T017 | open | Trex and Goat operations |
| T020 | open | 001 network controls on a host, both address families |
| T022 | partial | 004, 001 and 005 to consume `observations.jsonl` and `identity.json`; 003 to publish the procedures |
| T023 | partial | 003 portal checks |
| T024-T031 | open | Real producers, final candidate, 005 |
| T032 | partial | Review items besides CHK010, CHK011 |

## Interfaces and dependencies

| Interface | Direction | Contract version | Real or stand-in |
| --- | --- | --- | --- |
| `STATE/observations.jsonl`, one `event` 1.0.0 record per decided attempt | to 004 | event 1.0.0 | Real producer; not consumed |
| `STATE/current/identity.json`, image and rule bundle identities | to 001, 005 | not a shared contract | Real producer; not consumed |
| Compose fragment `deploy/gateway/compose.yaml` | to 001 | n/a | Real; passes `compose_policy.py` with port `OPENWAF_PUBLIC_IP:443` |
| `activate.py` returning policy-validation | to 001, 005 | 1.0.0 | Real producer; not yet consumed |
| dispatch and audit log lines | to 004 | not yet the event schema | Stand-in |
| Origin, receipts | from Goat, IIS | n/a | Synthetic stand-in |

001 must: provide `/srv/openwaf/gateway` group-owned by `OPENWAF_GID`, set `OPENWAF_PUBLIC_IP`, run `activate.py` once before first start, and pass an IP origin or a resolver (`--resolver`, default Docker's 127.0.0.11).

## Decisions

| Date | Decision | Reason | Affected requirement |
| --- | --- | --- | --- |
| 2026-12-22 | Bypass the image entrypoint; render the whole NGINX and engine configuration | Image defaults are permissive and need a writable root | FR-002-01, -06 |
| 2026-12-22 | Ed25519 signature over policy, probes and settings | The schema digest covers only the rule list | FR-002-05 |
| 2026-12-22 | Behaviour probes are part of validation | NGINX accepts some misspelt operators | FR-002-05 |
| 2026-12-22 | Rate limit lives in the signed bundle, no schema change | Shared schemas stay untouched | FR-002-08 |
| 2026-12-22 | Rule IDs 100000-100999 reserved for test rules | Keep the marker out of production | 002.4 |
| 2026-12-23 | Baseline sets `tx.crs_xml_attr_inspect=1`, with two XML probes | CRS 4.25 LTS leaves XML attribute values uninspected (GHSA-6jp8-c2w2-x7wr); SQL injection and script in attributes reached the origin. False positives are handled by scoped exceptions | FR-002-06, -11 |
| 2026-12-23 | Browser runs in a digest and hash pinned container | No host install and no change to shared requirements | WEB-01 |
| 2026-12-23 | Static fixtures are checked from `us2/`; parity is loaded from `us1/` | Runs under the existing `tools/test.sh protection` | T004, T005 |
| 2026-12-23 | Run records live in `evidence/002-protection/` | A git-ignored file under `specs/` fails the repository check | T014, T018 |
| 2026-12-23 | Identity is written as `identity.json`, not an `asset` document | `asset` needs deployment, owner and support values that are the inventory's and must not be invented | FR-002 outputs, T022 |
| 2026-12-23 | Baseline load is 100 requests/s, 60 s each path and a 300 s soak; T018 is ticked for execution, with no verdict | Gives a first baseline as the plan asks; budgets remain the application owner's | T018, FR-002-12 |
| 2026-12-23 | Optional CRS UTF-8 validation and argument and upload limits stay unset | Encoding depends on the application and the limits are site values | T018, FR-002-08 |
| 2026-12-23 | The browser image applies the distribution's published fixes at build and removes pip, setuptools and wheel | Vulnerability rule; its base is pinned but the upgraded packages are not, so rebuilds can differ | Build inputs |
| 2026-12-23 | Limits are optional in the signed `settings.json`. Without them no maximum is enforced. A malformed `limits` (missing group or key, non-integer, value below 1, default above maximum) refuses the whole bundle (`LIMITS`), so nothing above a maximum can pass as "absent" | Fail closed: a broken maximum must not stop binding. 001's reader treats such a bundle as carrying no limits, which is the conflict below | FR-002-08, 006 `limits` |
| 2026-12-23 | Limit values are the application owner's and are never set in the repository or in tests beyond synthetic numbers | No invented values (AGENTS.md) | FR-002-08 |
| 2026-12-23 | go-ftw runs in the gateway's network against a replica that answers any Host | Keeps SNI and inspection as shipped; cases send their own Host | T018 |

## Configuration and usage

See `docs/protection/README.md` and `tests/protection/README.md`.

## Tests executed

| Date | Command or case | Result | Candidate | Evidence |
| --- | --- | --- | --- | --- |
| 2026-12-22 | `discover -s tests/protection/us1` (13) | Passed | uncommitted | terminal run, not retained |
| 2026-12-22 | `discover -s tests/protection/us2` (22), then 2 added cases run alone | Passed | uncommitted | terminal run, not retained |
| 2026-12-22 | `discover -s tests/protection/packaged` (6) | Passed | uncommitted | terminal run, not retained |
| 2026-12-22 | `tools/test.sh repository` | Passed | uncommitted | terminal run, not retained |
| 2026-12-23 | `discover -s tests/protection/us1` (20) | Passed | uncommitted | `evidence/002-protection/us1.log` |
| 2026-12-23 | `discover -s tests/protection/us2` (35) | Passed | uncommitted | `evidence/002-protection/us2.log`, `sc-002-02.json` |
| 2026-12-23 | `discover -s tests/protection/packaged` (6) | Passed | uncommitted | `evidence/002-protection/packaged.log` |
| 2026-12-23 | Legitimate corpus (11) | 0 incorrectly blocked | uncommitted | `evidence/002-protection/regression.json` |
| 2026-12-23 | go-ftw 2.8.0, CRS 4.25.2, shipped paranoia 1 | 2820 passed, 16 mismatched (all explained in `run.py`), 2150 not run (2091 above the shipped level or response rules), 1 unsendable | uncommitted | same |
| 2026-12-23 | k6 100/s, 60 s, direct then protected | p50/p95/p99 0.38/0.72/2.55 ms and 3.45/7.75/9.29 ms; no errors | uncommitted | same |
| 2026-12-23 | k6 300 s soak with reload and 10 s origin pause | 797 errors, none outside the outage; 147 iterations dropped; gateway memory 163 to 179 MiB; denial held throughout | uncommitted | same |
| 2026-12-23 | Trivy, browser test image, before and after | 34 fixable findings, then 0; 2 high without a published fix | uncommitted | `evidence/002-protection/trivy-browser-image*.json` |
| 2026-12-23 | `tools/test.sh repository contracts` | Passed | uncommitted | terminal run, not retained |
| 2026-12-23 | `test_policy.Refusals`, before the validator change | 7 of 14 failed: accepted where refusal expected (the three limit tests) | uncommitted | `evidence/002-protection/limits-red-before-validator.log` |
| 2026-12-23 | `test_policy.Refusals`, after the change (14) | Passed | uncommitted | `evidence/002-protection/limits-green.log` |
| 2026-12-23 | `test_fixtures` and `test_observations` (9) | Passed | uncommitted | console |
| 2026-12-23 | CLI `bundle.py build --limits` with synthetic keys, then `bundle.load` | Returns the signed limits | uncommitted | scratchpad only |
| 2026-12-23 | `tests/appliance/us2/test_appliance_activator.py` (12) | 11 passed, 1 failed: `web-broken` offered as `None` expected, validator now refuses it (`absent`) | uncommitted | console; conflict below |
| 2026-12-23 | `test_upstream` and `test_limits_template` before implementation | Failed as expected: module absent (`stage`), template absent (4 errors) | uncommitted | `T-upstream-red.txt`, `T-upstream-red-limits.txt` |
| 2026-12-23 | `test_upstream` (12) after implementation, incl. live gateway write denials and mount flags | Passed | uncommitted | `T-upstream-green-4.txt` |
| 2026-12-23 | `test_limits_template` (5) | Passed | uncommitted | console |
| 2026-12-23 | US1 (20) after the upstream mount | Passed | uncommitted | `T-us1-after-upstream.log` |
| 2026-12-23 | Full US2 (55) before the log-volume fix | 17 failures, 2 errors: all activations rejected `UPSTREAM_MISSING` (stale env path from a closed material) and rig connection refused. Fixed by restoring the variable on close | uncommitted | `T-us2-after-upstream.log` |
| 2026-12-23 | Full US2 (55) after the restore fix, run alongside another agent's rig | 14 failures in `test_policy.Enforcement` (reload, rules, composition, WAF-01) | uncommitted | `T-us2-after-upstream-fix.log` |
| 2026-12-23 | `test_log_volume` (2) before the fix | Failed as expected: log directory `1777 0 0`, not `750 101 <gid>` | uncommitted | `T-logvolume-red.txt` |
| 2026-12-23 | `test_log_volume` (2) after the fix (`--tmpfs` with uid 101, gid, mode 0750) | Passed | uncommitted | `T-logvolume-green.txt` |
| 2026-12-23 | Full US2 (57), no other `openwaf-002` rig up | Passed (57) | uncommitted | `T-us2-after-logvolume-fix.log` |
| 2026-12-23 | US1 (20) after the log-volume fix | Passed | uncommitted | `T-us1-after-logvolume-fix.log` |
| 2026-12-23 | `tools/test.sh protection` (us1 20, us2 57, rc 0) on a fresh pass with no other 002 rig checked | Passed | uncommitted | `evidence/002-protection/T-suite-protection-2026-12-23.log` |
| 2026-12-23 | Trivy `image` on the pinned gateway image, before any change | 552 findings, 0 fixable (no fixed version); 1 CRITICAL (CVE-2026-6653, libxml2) | pinned upstream digest | `evidence/002-protection/trivy-gateway-image-before.json` |
| 2026-12-23 | `tools/verify_repository.py` | 4 errors, all links to `review.md`, which is absent from the working tree (git shows it deleted). Not from 002 files | uncommitted | `T-verify-repository.txt` |
| 2026-12-23 (later pass) | `tools/test.sh protection` (us1 20, us2 57, rc 0), rerun on a clean host with no `openwaf-002` rig up | Passed | uncommitted | `evidence/002-protection/T-suite-protection-2026-12-23-run2.log` |

## Known issues and deviations

- Coordinator defect, fixed test-first (2026-12-23): the activation probe container mounted its log tmpfs with no owner or mode. On Docker 28 that is 755 root, so uid 101 could not write the dispatch log and activation failed. It now declares `uid=101,gid=<OPENWAF_GID>,mode=0750`; `tests/protection/us2/test_log_volume.py`.
- Test isolation (2026-12-23): `Material` now restores `OPENWAF_UPSTREAM_RULES` when it closes. Earlier failures in `test_policy.Enforcement` were rejected activations and refused connections, not logic changes. The clean run with no other `openwaf-002` rig up passed 57 of 57. The cause of the 14 failures was not isolated. I did not confirm another `openwaf-002` rig was up during that run; the coordinator reported 12 failures from another agent's overlapping runs. Those runs are not evidence. The rigs share project names (`openwaf-002-us2`, `openwaf-002-fixtures`), so run the 002 suites only when no other `openwaf-002` rig is up. Run the 002 suites only when no other `openwaf-002` rig is up.
- The image's own `/opt/owasp-crs` is owned by uid 101 and writable by it (verified by `touch` inside the image). Only the read-only root filesystem of the fragment protected it. The upstream mount now replaces the image copy at runtime.
- Upstream mount denials were by read-only mount or by file ownership, depending on the operation (`Permission denied` for appends). The kernel mount flag `ro` is checked directly.

- Original failures, since repaired: a rule with `@streqq` still enforced (test now uses `@nosuchoperator`); CRS refused an octet-stream upload and PUT/DELETE (now asserted and documented); stopping an origin leaves the dispatch upstream empty because its name stops resolving (outage case now pauses it).
- The plan's `PROXY_SSL_*` image settings are replaced by rendered directives.
- Listener is HTTP/1.1 only; no WebSocket.
- Reload confirmation reads `/ready`; old workers finish in-flight requests under the previous release.
- Active release survives an expired exception, but no new activation is accepted until it is removed.
- Found and repaired 2026-12-23: XML attribute injection was allowed (above). The run before the repair is kept as `evidence/002-protection/regression-first-run-before-xml-fix.json`. That run's `overrides` text is wrong: go-ftw ignored the Host override.
- Harness failures on 2026-12-23, since repaired and kept: a browser abort from unread response bodies (`us1-failed-browser-abort.log`); a go-ftw lost log marker (`regression-failed-lost-marker.log`, retries raised); an earlier run's 30 errors outside the outage did not recur after the synthetic origin's listen backlog was raised.
- Soak memory rose 16 to 25 MiB in 300 s across runs; no budget or longer soak says whether it levels off.
- `identity.json` is written with a new release only; an image change under an unchanged revision and digest keeps the old release folder.
- Conflict, accepted by the owner on 2026-12-23 (review.md H-10); the change is owed by 001: `tests/appliance/us2/test_appliance_activator.py` expects a bundle with a broken `limits` group to be offered with `limits: null`. The validator now refuses it, so 001's `policies()` does not offer it. Proposed: 001 changes that expectation to `absent`, since a refused bundle is not offered. 002 has not edited the 001 test; 001 makes the change (review.md H-10).
- 001's `approved_limits` and the validator agree on the shape (`defaults`/`maximums`, three positive integers, defaults not above maximums).
- Nothing reads `limits` from a status document yet beyond 001's `approved_limits`; 006 offers no policy while `limits` is null.
- WAF-01 here is the implementer's run of steps 1-7; step 8 (deployment mode) and independent adjudication are open.

## Migration and rollback

New installation only. Roll back by activating the previous site file and bundle.
