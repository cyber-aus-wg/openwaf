# 007 · Docker distribution and installation variants · Handoff

**Last updated**: 2026-12-23 · **Branch**: experimental · **Revision**: uncommitted (on bde589d)

## Stopping point

T001 to T006 are done and their tests pass. US1 is partly done: the Core stack
starts only the gateway, missing trust, policy or hostname prevents exposure, the
site declaration is validated from environment and YAML, and the first proof
(ordinary write once, denied write never, control write once) passes on this host
with synthetic origin receipts. Not done: the IPv6 half of DCK-03, the origin
identity negative, and an independent run of T009. T001 is not fully closed: the
`status.md` entry and the feature pointer belong to their owners.

## Next action

Give the owner the open items in "Outstanding work" and the status entries in the
final report. Then, in order: add the origin-identity negative (a wrong origin
certificate must be refused) to `test_core_traffic.py` (red first), and check
DCK-03 IPv6 once the Docker daemon has IPv6 enabled by its owner. Then T009 needs an
independent run by a separate agent or person.

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| T001 | Read the registration, constitution 2.0.0 amendment (applied, owner-accepted, no independent review), the 007 spec, plan, tasks, variants, checklist, constitution part, the 006 handoff and contract, the 001 handoff, `compose.yaml` and the included fragments. This handoff created. Not closed: `status.md` and `.specify/feature.json` are owned elsewhere | Commands under "Tests executed" |
| T002 | Synthetic positive examples (`examples/site-env-valid.env`, `examples/site-yaml-valid.yaml`), refused examples under `examples/invalid/`, `expected/site-valid.json`, `expected/cases.json`, and a folder README. The expected document validates against `schemas/site.schema.json`. Not closed: the check that no public release includes test material needs a release (T027) | `python3 -c` schema check, see "Tests executed" |
| T003 | `tests/007-docker/test_core_gateway.py` (4 cases) | Red: `evidence/007-docker/T003-red.log` (no tool, no case ran). Pass: `evidence/007-docker/final-run.log` |
| T004 | `deploy/docker/openwaf_docker.py` `first-run --variant core`: activates the site through 002 `activate.activate` unchanged, then renders `compose.core.yaml` from the root model keeping only `gateway`, with the networks and volumes it uses. `deploy/docker/core-inert.env` gives inert values to the 23 variables only excluded services need; the renderer asserts they do not reach the output | Pass: `evidence/007-docker/T004-green-final.log`, `T004-green-rerun.log`, `final-run.log`. Earlier failures kept: `T004-green-first.log` (readiness race in the test), `T004-green-strict.log` (a refused case was stale, not the reason named), `T004-green-second.log` (negatives reused the control's state) |
| T005 | `tests/007-docker/test_site_declarations.py` (3 cases, then 4 with the no-overwrite case) | Red: `evidence/007-docker/T005-red.log` (`invalid choice: 'site'`, 11 subtests failed). No-overwrite red: `T006-overwrite-red.log` |
| T006 | `site` command in `openwaf_docker.py`: env and YAML sources, the canonical document, field-level refusals (`MISSING_REQUIRED`, `INVALID_VALUE`, `UNSUPPORTED_OPTION`, `DUPLICATE_HOSTNAME`, `CONFLICTING_WRITERS`, `SECRET_IN_INPUT`, `EXISTING_OUTPUT`), and a final check with the 002 `contracts.check("site")` | Pass: `T006-green-overwrite.log`. Earlier: `T006-green.log` failed (`UNSUPPORTED_OPTION` on `limits`) and was fixed |
| T007 | `tests/007-docker/test_core_traffic.py`, `origin/origin.py`, `compose.origin.yaml` (synthetic origin on the `back` network with alias `app.internal.example`, no published port). Red run recorded before the origin existed | `evidence/007-docker/T007-red.log` (5 failed at `up`, the overlay file missing). This is a fixture-caused red, not a behaviour red. The IPv6 part is not written |
| T008 | Traffic cases pass: ordinary write reaches the origin once; denied write stopped by rule 942100 with no origin receipt; control write after denial succeeds once; unlisted host not forwarded; peer on the default bridge cannot reach the origin, while the same probe succeeds from the gateway's network; restart keeps isolation and the gateway log volume is `size=64m` | Pass: `evidence/007-docker/final-run.log`. Earlier failure kept: `T008-green.log` (control race and volume name, both test defects, fixed) |
| T009 (partly) | The first proof runs on the Core stack with only the gateway and the origin overlay | Pass: `final-run.log`. Not closed: the run is the implementer's, not an independent one |

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T001 | Partly done. Handoff created and feature read. `status.md` entry not written; `.specify/feature.json` still points at `specs/001-appliance` | Owner of `status.md` and of `.specify/feature.json`; both are outside this agent's edit scope |
| T002 | Partly done. Examples and expectations frozen. Release-exclusion check not done | A release bundle (T027) |
| T007 | Partly. IPv4 cases written and run red; IPv6 not written | IPv6 enabled on the Docker daemon (host change, owner) |
| T008 | Partly. IPv4 isolation, TLS identity on the client side, no forwarding of unlisted hosts and bounded log pass. Missing: origin-identity negative; IPv6; "restart window" is checked after the restart, not during it | Origin-identity negative (write red first); IPv6 owner action |
| T009 | Passed on the implementer's run. Independent run not done | An independent agent or person (AGENTS: the implementer does not approve its own result) |
| T010 to T039 | Not started | US1 closure; the variants Standard, Monitored, Full (T010 onwards need 003/004/005 services) |
| DCK-03 IPv6 | Blocked. Docker daemon has `EnableIPv6=false` on the default bridge | Owner to enable IPv6 on the daemon, a host change this task did not make |
| Checklist items other than CHK002 and CHK003 | Open | Evidence for each DCK case and the full variant matrix |

## Interfaces and dependencies

| Interface | Direction | Contract version | Real or stand-in |
| --- | --- | --- | --- |
| Root `compose.yaml` and included gateway and bindings fragments (001) | Consumes. `compose.core.yaml` is rendered from the resolved model | Current repository files | Real. The renderer never copies service definitions |
| Excluded services' required variables | Consumes, as inert values only | Current | `deploy/docker/core-inert.env`; a test must check it stays in step with 001 (not yet written) |
| Gateway activation (002 `activate.py`, `bundle.py`, `contracts.py`) | Consumes, unchanged | Current | Real, run unprivileged with a temporary state directory |
| Site declaration (`schemas/site.schema.json`, `site` 1.0.0) | Produces (`site` command) | 1.0.0 | Real schema. No 006 setup API |
| Management, identity, monitoring fragments | Not used by Core | Current | Not exercised |

## Decisions

| Date | Decision | Reason | Affected requirement |
| --- | --- | --- | --- |
| 2026-12-23 | Core is the gateway service only, rendered from the resolved root model. Networks and volumes it uses are kept, the rest dropped | Variants come from the 001 definition, never copied | FR-007-04, FR-007-08 |
| 2026-12-23 | Names the root file pins on networks and volumes (`openwaf_back`, `openwaf_gateway-logs`) are dropped in the rendered output, so the project name from `-p` scopes them | Found by test: two projects would otherwise share one network and volume. Also a finding for 001 (see Known issues) | FR-007-04 |
| 2026-12-23 | Excluded services get inert placeholder values that must not reach the output | The root file cannot render without every required variable. Placeholders are checked, not trusted | FR-007-04 |
| 2026-12-23 | Proposed input names: `OPENWAF_TRUST_REF` (not in the 007 contract table, added), `OPENWAF_BODY_BYTES`, `OPENWAF_CONNECT_SECONDS`, `OPENWAF_READ_SECONDS` (limits are required, never defaulted). Owner to confirm | `site` 1.0.0 requires trust, limits and a policy. The contract names no trust or limit inputs | FR-007-02 |
| 2026-12-23 | `OPENWAF_PROFILE=standard` maps to policy `baseline`; any other profile is refused as unsupported. Site id is `site-1` by position; revision `first-run`; expected active revision `none` | Proposed mapping, owner to confirm. The contract names profiles without their policy names | FR-007-02, FR-007-08 |
| 2026-12-23 | Exactly one input file per installation. Two files, or an env file with a YAML file, are `CONFLICTING_WRITERS` | DCK-02 forbids silent merges | FR-007-02 |
| 2026-12-23 | `site --out` refuses to overwrite an existing file (`EXISTING_OUTPUT`) | DCK-02 forbids silent overwrite of operator changes | FR-007-02 |
| 2026-12-23 | `first-run` takes the canonical site document (from `site`). It does not parse raw inputs | Keeps one parser (`site`) and one activation path | FR-007-02 |
| 2026-12-23 | `compose.core.yaml` is JSON (valid YAML) written from the resolved model, and is validated with `docker compose config --quiet` | No YAML writer needed on the host | FR-007-04 |
| 2026-12-23 | The YAML list form needs PyYAML. It is imported only on that path | The host has python3-yaml for 003. `first-run` needs no YAML | FR-007-02 |
| 2026-12-23 | Tests use loopback 443 and the project `openwaf-007-test`; a missing tool is an error, not a skip | Owner instruction; AGENTS | FR-007-01 |

## Configuration and usage

```
# Declaration (no Docker)
python3 deploy/docker/openwaf_docker.py site --input SITE.env --out site.json
# First run and render (Docker, gateway only)
python3 deploy/docker/openwaf_docker.py first-run --variant core --site site.json \
    --bundle BUNDLE_DIR --secrets SECRETS_DIR --public-key sign.pub \
    --state STATE_DIR --out OUT_DIR --public-ip ADDRESS [--gid N]
docker compose -p openwaf -f OUT_DIR/compose.core.yaml up -d
```

Inputs: `OPENWAF_PUBLIC_IP` (explicit, never a wildcard), state directory, secrets
directory (`tls/<name>.crt|.key`, `trust/<name>.crt`), signed bundle directory and
the public key. No secret values are taken from the environment.

Test run: `python3 -m unittest -v tests/007-docker/test_site_declarations.py tests/007-docker/test_core_gateway.py tests/007-docker/test_core_traffic.py`.

## Tests executed

All on the uncommitted tree on bde589d, on this workstation (Docker 29.10.2, Compose
v5.8.1, OpenSSL 3.5.5). Logs are in `evidence/007-docker/` (ignored by Git).

| Date | Command or case | Result | Candidate | Evidence |
| --- | --- | --- | --- | --- |
| 2026-12-23 | `git status --short -- deploy/docker tests/007-docker specs/007-docker` | `specs/007-docker/` untracked only, at the start | bde589d | Console |
| 2026-12-23 | `docker info`; `ss -ltn` for 127.0.0.1:443 | Server 29.10.2; port free | | Console |
| 2026-12-23 | Root compose render with `tests/appliance/composition/synthetic.env` | Passed | | Console |
| 2026-12-23 | `expected/site-valid.json` against `schemas/site.schema.json` | Passed | | Console |
| 2026-12-23 | `test_core_gateway.py` red (T003) | Error: no tool, no case ran | | `T003-red.log` |
| 2026-12-23 | `test_core_gateway.py`, first run (T004) | 1 passed, 3 failed (test race) | | `T004-green-first.log` |
| 2026-12-23 | `test_core_gateway.py` after the race fix | 1 passed, 2 failed (a refused case was stale) | | `T004-green-strict.log` |
| 2026-12-23 | `test_core_gateway.py` with fresh state for refused cases | 4 passed | | `T004-green-fresh.log` |
| 2026-12-23 | `test_core_gateway.py` with SCHEMA assertion | 4 passed | | `T004-green-final.log` |
| 2026-12-23 | `test_core_gateway.py -k positive` with identity check | 1 passed | | `T004-positive-identity.log` |
| 2026-12-23 | `test_core_gateway.py` rerun after the renderer name fix | 4 passed | | `T004-green-rerun.log` |
| 2026-12-23 | `test_site_declarations.py` red (T005) | 11 failed: `invalid choice: 'site'` | | `T005-red.log` |
| 2026-12-23 | `test_site_declarations.py` (T006) first run | 3 failed (YAML `limits` key rejected) | | `T006-green.log` |
| 2026-12-23 | `test_site_declarations.py` after YAML fix | 3 passed | | `T006-green-recheck.log` |
| 2026-12-23 | Regex name collision found: the site code's `REQUIRED` tuple shadowed the variable regex, which made `first-run` crash after activation | Fixed; `first-run` rerun passes (`T004-green-rerun.log`) | | Console |
| 2026-12-23 | `test_site_declarations.py` no-overwrite red | 1 failed: overwrote the operator file | | `T006-overwrite-red.log` |
| 2026-12-23 | `test_site_declarations.py` after the guard | 4 passed | | `T006-green-overwrite.log` |
| 2026-12-23 | `test_core_traffic.py` red (T007), before the origin existed | 5 failed at `up`: overlay missing (fixture) | | `T007-red.log` |
| 2026-12-23 | `test_core_traffic.py` first green (T008) | 2 failed: control race; volume name (test defects) | | `T008-green.log` |
| 2026-12-23 | `test_core_traffic.py` after the readiness and name fixes | 5 passed | | `T008-green-2.log` |
| 2026-12-23 | Peer probe control added, `-k peer` | 1 passed | | `T008-peer-control.log` |
| 2026-12-23 | `-k unlisted` after the rename | 1 passed | | `T008-unlisted-rename.log` |
| 2026-12-23 | All 007 suites together (13 cases) | 13 passed; no `openwaf*` container, network or volume left; 127.0.0.1:443 free | uncommitted | `final-run.log` |
| | IPv6 (DCK-03) | Blocked: daemon IPv6 disabled | | |
| | Origin-identity negative (T008) | Not written | | |
| | Independent run of T009 | Not run | | |

## Known issues and deviations

- The root `compose.yaml` sets `name: openwaf`, which Compose resolves into fixed
  network and volume names (seven networks and nine volumes, for example `openwaf_back` and `openwaf_gateway-logs`).
  The variant renderer drops these names. 001 should decide whether the root
  definition needs them at all; two projects on one host would otherwise collide.
- The bridge names (`owaf-back` and others) are host-wide. A Core stack and the
  appliance cannot run on one host at the same time. This is a 001 issue.
- `first-run` with a missing hostname is refused as `SCHEMA` with no field name, from
  002. The `site` command gives the field. Clear field errors (DCK-02) need the
  `site` step before `first-run`.
- An uncaught Python exception in `openwaf_docker.py` exits 1, the same code as a
  refusal. This happened once (the regex collision). Handled errors exit 2. Not yet
  fixed: a crash should exit 2 as well.
- `first-run` overwrites `OUT/compose.core.yaml` without a guard. The file is
  generated, so this is not operator content, but it should be recorded.
- The test-only overlay and origin are not used by any variant. They are test
  fixtures only.
- Python writes bytecode caches for the imported 002 modules (`__pycache__`, ignored
  by Git) under `deploy/gateway/` and `tools/`. These are outside this feature's paths
  and were not removed.
- The gateway log volume's `size=64m` is checked after a restart only. The window
  during a restart is not observed.

## Migration and rollback

No installation exists. The changes are `deploy/docker/`, `tests/007-docker/`,
`specs/007-docker/` and the ignored `evidence/007-docker/`. Removing them reverses
the work. No active site or release is affected by these tests; they use temporary
state directories and remove their containers, networks and volumes.
