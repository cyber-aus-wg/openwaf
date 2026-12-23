# 002 · Web application protection · Handoff

**Last updated**: 2026-12-22 · **Branch**: experimental · **Revision**: uncommitted (on 6971572)

## Stopping point

US1 and US2 gateway slice built and passing against synthetic origins. US3 not started.

## Next action

An independent verifier (not the gateway implementer) writes `tests/verification/` for RIG-01..04 and WAF-01 (T015, T016).

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| T006 | `deploy/gateway/sites/render.py` | us1 and us2 suites |
| T007 | `deploy/gateway/tls/material.py`, per-site trust and name | us1 identity and certificate replacement case |
| T010 | `tests/protection/us2/` | First run failed at import (modules absent), then behaviour failures, then passed |
| T011 | `policies/gateway/baseline`, `test-only` | us2 |
| T012 | `deploy/gateway/validation/` | us2 refusals; CLI accept then stale refusal |
| T013 | `deploy/gateway/compose.yaml`, readiness, dispatch log | us2 restart, stop, composition policy cases |

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T001 | open | Independent review. Ticking it also breaks `tests/repository` which asserts an unticked T001 line in each feature |
| T002, T003 | open | Static fixture sets; suites currently generate material at run time |
| T004 | open | Wiring into shared commands and CI (integration owner) |
| T005 | partial | WEB-01 browser case: Playwright not installed |
| T008, T009 | open | Playwright, a protected UI, an evidence store |
| T014 | open | A feature evidence reference to store the redacted run |
| T015, T016, T019, T021 | open | Independent verifier; Windows Server and IIS; Goat |
| T017 | open | Trex and Goat operations |
| T018 | open | go-ftw suite pinned to CRS 4.25.2 not fetched or run; k6 not run; load budgets not agreed |
| T020 | open | 001 network controls on a host |
| T022, T023 | partial | 004 event consumer, 003 portal checks; `docs/protection/` written |
| T024-T031 | open | Real producers, final candidate, 005 |
| T032 | partial | Review items besides CHK010, CHK011 |

## Interfaces and dependencies

| Interface | Direction | Contract version | Real or stand-in |
| --- | --- | --- | --- |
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

## Configuration and usage

See `docs/protection/README.md` and `tests/protection/README.md`.

## Tests executed

| Date | Command or case | Result | Candidate | Evidence |
| --- | --- | --- | --- | --- |
| 2026-12-22 | `discover -s tests/protection/us1` (13) | Passed | uncommitted | terminal run, not retained |
| 2026-12-22 | `discover -s tests/protection/us2` (22), then 2 added cases run alone | Passed | uncommitted | terminal run, not retained |
| 2026-12-22 | `discover -s tests/protection/packaged` (6) | Passed | uncommitted | terminal run, not retained |
| 2026-12-22 | `tools/test.sh repository` | Passed | uncommitted | terminal run, not retained |

## Known issues and deviations

- Original failures, since repaired: a rule with `@streqq` still enforced (test now uses `@nosuchoperator`); CRS refused an octet-stream upload and PUT/DELETE (now asserted and documented); stopping an origin leaves the dispatch upstream empty because its name stops resolving (outage case now pauses it).
- The plan's `PROXY_SSL_*` image settings are replaced by rendered directives.
- Listener is HTTP/1.1 only; no WebSocket.
- Reload confirmation reads `/ready`; old workers finish in-flight requests under the previous release.
- Active release survives an expired exception, but no new activation is accepted until it is removed.
- WAF-01 here is the implementer's run of steps 1-7; step 8 (deployment mode) and independent adjudication are open.

## Migration and rollback

New installation only. Roll back by activating the previous site file and bundle.
