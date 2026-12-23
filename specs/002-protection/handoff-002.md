# 002 · Web application protection · Handoff

**Last updated**: 2026-12-23 · **Branch**: experimental · **Revision**: uncommitted (on bde589d)

## Stopping point

T002, T003, T005, T008, T014 and T018 are done against synthetic origins (11 of
32 tasks). T022 has a producer side and stays open. US3 verdict work is not
started. T018 gives a baseline only: no PERF, API-04 or WAF-05 verdict.

## Next action

An independent verifier (not the gateway implementer) writes `tests/verification/`
for RIG-01..04 and WAF-01 (T015, T016).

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
| T014 | `us2/test_sc_002_02.py` | Record in `evidence/002-protection/sc-002-02.json` (local, git-ignored) |
| T018 | `tests/protection/regression/` | `evidence/002-protection/regression.json`; results below |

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

## Known issues and deviations

- Original failures, since repaired: a rule with `@streqq` still enforced (test now uses `@nosuchoperator`); CRS refused an octet-stream upload and PUT/DELETE (now asserted and documented); stopping an origin leaves the dispatch upstream empty because its name stops resolving (outage case now pauses it).
- The plan's `PROXY_SSL_*` image settings are replaced by rendered directives.
- Listener is HTTP/1.1 only; no WebSocket.
- Reload confirmation reads `/ready`; old workers finish in-flight requests under the previous release.
- Active release survives an expired exception, but no new activation is accepted until it is removed.
- Found and repaired 2026-12-23: XML attribute injection was allowed (above). The run before the repair is kept as `evidence/002-protection/regression-first-run-before-xml-fix.json`. That run's `overrides` text is wrong: go-ftw ignored the Host override.
- Harness failures on 2026-12-23, since repaired and kept: a browser abort from unread response bodies (`us1-failed-browser-abort.log`); a go-ftw lost log marker (`regression-failed-lost-marker.log`, retries raised); an earlier run's 30 errors outside the outage did not recur after the synthetic origin's listen backlog was raised.
- Soak memory rose 16 to 25 MiB in 300 s across runs; no budget or longer soak says whether it levels off.
- `identity.json` is written with a new release only; an image change under an unchanged revision and digest keeps the old release folder.
- WAF-01 here is the implementer's run of steps 1-7; step 8 (deployment mode) and independent adjudication are open.

## Migration and rollback

New installation only. Roll back by activating the previous site file and bundle.
