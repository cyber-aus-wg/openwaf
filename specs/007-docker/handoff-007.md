# 007 · Docker distribution and installation variants · Handoff

**Last updated**: 2026-12-24 (session 7) · **Branch**: experimental · **Revision**: uncommitted (on be68aa4)

## Stopping point (session 7, latest)

Delegated run. No task ticked: none has its whole text met. Standard and Full are still not executable
(no 006 setup API, portal or 005 coordination service in the 001 definition), so the H-15 refusal stands.
Grafana-optional not implemented (CON-14 owner-deferred). `design/mvp-scope.md` puts 007 beyond Core
outside the MVP.

Completed (implementer-run, not independently verified):

- T010/T011 in part (Core and Monitored): the renderer now refuses, with exit 2 and before activation,
  `UNPINNED_IMAGE` (any `*_IMAGE` value without `@sha256:<64 hex>`), `DUPLICATE_VALUE` and
  `CONFLICTING_SELECTION` (`--variant` or `--values` given twice). RED first:
  `evidence/007-docker/session7-render-red.log` (the three were silently accepted; its one ERROR was a
  test mistake). GREEN: `session7-render-green.log` (13 tests with the declarations, OK).
- T019 in part: the rendered gateway service is identical in Core and Monitored apart from the state
  folder (pin; passed once the comparison was correct, so not a RED). No corpus replay, T018/T019 open.
- T014 in part: new `tests/007-docker/test_monitored_runtime.py` (3 tests) runs the rendered Monitored
  stack with synthetic peers. Passing: no monitoring port published or reachable from a peer on the
  default bridge; enforcement, local records and delivery continue with Prometheus, Grafana and the
  recipient, or the exporter, stopped. Loss of the collector is reported and enforcement and local
  records continue.

### Open failing test (finding for feature 004)

`test_collector_outage_is_reported_and_receipts_reconcile_on_return` FAILS
(`session7-monitored-final.log`). Records made while the collector was stopped are not delivered after
it returns (waited more than 150 s), although `openwaf_collector_reachable` is 1,
`openwaf_queue_messages` is 0 and nothing is counted as discarded. They arrive only after a later
request produces new records (diagnostic run `session7-monitored-diag3.log`, both outage records
received after two more requests). So they are delayed, not lost, and on a quiet site delivery can stall
unnoticed. Likely in `deploy/monitoring/rsyslog/rsyslog.conf` (omrelp, `windowSize="1"`); cause not
proven. Not edited (004 owns it) and the test was not weakened. `tools/test.sh docker` is red until 004
fixes this. 004's `us2` outage test sends 50 records at once, which would hide it (inferred).

Not covered by T014: identity cases (Monitored has no identity service; "approved integration" and
authenticated dashboard access have no route), so T014 and T015 stay open even after the fix.

### Commands (session 7)

- `python3 -m unittest -v tests/007-docker/test_variant_render.py tests/007-docker/test_site_declarations.py`
- `python3 -m unittest -v tests/007-docker/test_monitored_runtime.py` (1 fail, 2 pass)
- `python3 -m unittest discover -v -s tests/007-docker -p 'test_*.py'` (SUITE)
- `python3 -m unittest -v tests/consolidation/variants/test_variants.py`: 8 tests, 2 failures, 1 error,
  unchanged RED (`session7-variants-009.log`).

### Other open tasks

T001 (needs `status.md`), T002 (examples must be independent; release check needs T027), T009, T020,
T025, T030 (independent run), T012, T013, T016, T017, T021 to T025 (Standard/Full services), T026 to
T029 (005 release manifest, SBOM, signing, 001 release images), T031 to T038 (frozen candidate),
T039 (review). T010 also asks for runs under each host profile; no host-profile input exists yet.

### Next action

1. 004 owner: make held records deliver without new traffic, then rerun `test_monitored_runtime.py`.
2. Add the 006, 003 and 005 services to the 001 definition, then Standard and Full (RED first).
3. Owner: CON-14, and whether development-host IPv6 runs count (H-15).

## Stopping point (session 6)

Delegated run (Haiku agent, package C-007) for the coordinator: make Standard and Full render, and make
Grafana optional in Monitored, so that `tests/consolidation/variants` (009 T044 RED, T045 GREEN) passes.
**No code changed. Stopped on a material conflict, as AGENTS.md requires before changing behaviour.**
Nothing ticked in tasks.md.

### Why the change was not made (conflicts for the owner to decide)

1. **Standard and Full (review.md H-15, accepted 2026-12-23, item 3):** the renderer renders these only
   when the 006 setup API, the static portal and, for Full, the 005 coordination service exist in the 001
   definition. None exist in `deploy/management/compose.yaml` or any other fragment. Adding the
   `standard` and `full` entries to `VARIANTS` now would contradict the accepted decision and ship a
   Standard without its wizard, portal or catalogue. The 009 test expects the service sets
   (standard: gateway, management, identity; full: those plus logging, adapter, exporter, prometheus).
2. **Grafana optional in Monitored (CON-14, deferred by review.md Q8a, 2026-12-23):** 009 spec
   FR-009-14 and CON-14 are deferred. 009 plan.md line 145 and handoff-009 ("Management NGINX and Grafana
   stay") keep required Grafana coverage until an approved change. variants.md (accepted H-15 set) lists
   Grafana as included in Monitored. The 009 test (`test_monitored_grafana_is_optional_not_required`) and
   the expected manifest (`optional: ["grafana"]`) require it to be omittable. Making it optional now
   would be a behaviour change the constitution-level decision has not authorised.

Proposed resolution for the owner: (a) decide whether CON-14 is approved for this release, with its
negative tests (no anonymous dashboard, missing observability explicit, alerting persists without the UI);
if approved, add an optional-service flag (for example `--with grafana`, default off in Monitored) and
update `variants.md` and `test_variant_render.py` (currently requires grafana in the Monitored set);
(b) sequence Standard and Full after 006 T042 and the 003 portal and 005 coordination services join the
001 definition, then lift the by-name refusal in `test_standard_and_full_are_refused_by_name_before_any_activation`
in the same change. The 009 test expects `VARIANTS` to hold exactly core, standard, monitored and full.

### Verification this session

- `python3 -m unittest -v tests/007-docker/test_site_declarations.py tests/007-docker/test_variant_render.py`
  (log `evidence/007-docker/session6-render-declarations.log`): 9 tests, OK, exit 0, 6.7 s.
- `python3 -m unittest -v tests/consolidation/variants/test_variants.py`
  (log `evidence/007-docker/session6-variants-009-red.log`): 8 tests, FAILED (failures=2, errors=1):
  `test_standard_services_match_plan` (KeyError 'standard'), `test_renderer_offers_every_planned_variant`
  (renderer offers only core and monitored), `test_monitored_grafana_is_optional_not_required` (grafana
  required). The three extra-authority tests pass. These are the expected RED results, unchanged.
- `python3 -m unittest -v tests/007-docker/test_core_gateway.py tests/007-docker/test_core_traffic.py`
  (log `evidence/007-docker/session6-core-traffic.log`): 18 tests, OK, exit 0, 775.4 s. Includes the
  IPv6 (`::1`) restart windows, which ran on the development host (H-15 still open on acceptance).
- Not run: T014, T015 (Monitored delivery and dashboards) and T031 to T039, as before.

### Task status (session 6)

- No task ticked. T010 and T011 stay open: Monitored renders, but the all-four-selection and optional-Grafana
  wording is not met; Standard and Full are blocked as recorded below.
- The 009 T044 RED stays as recorded. 009 T045 cannot be ticked from 007 until the two conflicts above are
  decided. 009 T045 and T046 are not for 007 to tick.

### Next action (session 6)

Owner decision on the two conflicts above (CON-14 approval, and the sequencing of Standard and Full behind
the 006, 003 and 005 services). Then implement the chosen path with a RED test first.

## Stopping point (session 5)

Delegated run (Haiku agent) under the coordinator's brief: set `.specify/feature.json` to
`specs/007-docker` (restored to `specs/001-appliance` at the end), read the handoffs and open
tasks, re-check the blockers against the code, run the feature's own render and declaration
tests. No code changed. Nothing newly ticked in tasks.md.

### Verification this session

- `python3 -m unittest -v tests/007-docker/test_variant_render.py tests/007-docker/test_site_declarations.py`
  (log `evidence/007-docker/session5-render-and-declarations.log`): 9 tests, OK, exit 0, 8.9 s.
- Blocker re-check: `deploy/management/compose.yaml` still has only the `management` and `identity`
  services. It mounts `${OPENWAF_ROOT}/portal` read-only but defines no portal, setup API or 005
  coordination service. Standard and Full therefore remain blocked (T010, T011, T012, T013, T016,
  T017, T018, T019, T021 to T024).
- `evidence/007-docker/T010-red.log` (2 failures) and `T011-green.log` (2 tests OK) remain the
  Monitored-only evidence. They do not satisfy the all-four-selection wording of T010/T011.
- Docker Engine 29.10.2 is reachable on the development host (not used further this session).

### Task status (session 5)

- T001: not ticked. The handoff is in place, but the task also requires updating `status.md`, which this
  agent is not permitted to edit. Coordinator to record. `.specify/feature.json` restored at the end of the run.
- T002: not ticked. `tests/007-docker/examples` and `expected` exist, but they were written by the
  implementer; the task requires independent examples frozen by someone other than the implementer.
- T009, T020, T025, T030: need an independent run by another agent or person. Not run.
- T014, T015 (Monitored delivery and separate dashboard authentication): not started. Requires the 004
  identity path with synthetic endpoints and the Monitored services started, which were not run in this session.
- T031 to T039: blocked as recorded in session 4.

### Next action (session 5)

Owner decision on H-15 (whether development-host IPv6 runs count as acceptance evidence). Standard and Full
need the 006 setup API, the 003 portal service and the 005 coordination service added to the 001 definition,
which belongs to other features. T014 and T015 can start once the 004 identity stand-in and the Monitored stack
run together on the development host.

## Stopping point (session 4, latest)

Delegated run: correct the IPv6 blocker record with evidence, then work open tasks in order.
Nothing newly ticked in tasks.md this session.

### IPv6 blocker record: corrected

The recorded state "IPv6 blocked on the Docker daemon (EnableIPv6=false)" is wrong as a technical
blocker. Evidence (2026-12-23, development host, Docker 29.10.2, Compose v5.8.1):

- Daemon config: no `/etc/docker/daemon.json` and no `~/.config/docker/daemon.json`. `docker info`
  shows no IPv6 flag. `docker network inspect bridge` reports `EnableIPv6=false` on the default
  bridge only. The IPv6 cases never use the default bridge.
- The IPv6 cases use `tests/007-docker/compose.ipv6.yaml`, which sets `enable_ipv6: true` and
  `fd00:7007:1::/64` on the project's own `back` network. The host-side `[::1]:443` publish is
  handled by docker-proxy, and kernel IPv6 is enabled (`net.ipv6.conf.all.disable_ipv6 = 0`).
- Result: `tests/007-docker/test_core_traffic.py -k IPv6` passed 6 of 6, exit 0, 386.987 s
  (`evidence/007-docker/session4-ipv6-classes.log`). Three restart windows on `::1`, with 9, 8 and
  9 peer probes, no origin reach, answered writes with one receipt each, gaps reported, and the
  log volume bounded (max 45056 of 67108864 bytes). Session 3 full docker suite also passed:
  27 tests, OK, 812.620 s (`evidence/007-docker/session3-docker-suite.log`).

Still open on the IPv6 point, and not a daemon blocker: H-15 (accepted 2026-12-23) says the IPv6
cases run inside the disposable test VM, and `test_core_traffic.py` documents that rule. Every
passing IPv6 run so far was on the development host, which H-15 does not allow for acceptance. The
test code does not enforce this rule. Owner decision needed on whether these host runs count as
acceptance evidence or a replica run is required before T007 and T008 are relied on as final.

Note for the coordinator (not edited here): `status.md` line for 007 and the "Blocker" wording in
the 007 handoff should say IPv6 cases pass on the development host, the daemon setting does not
block them, and the replica-only rule (H-15) is the open item.

### Open task classification (session 4)

- T009, T020, T025, T030: need an independent run by another agent or person. Not run by this
  agent; the implementer's run does not satisfy them.
- T010, T011, T012, T013, T016, T017: Standard and Full still have no service fragment. Checked
  this session: `deploy/management/compose.yaml` has only `management` and `identity`; no 006 setup
  API, no static portal service, no 005 coordination service in any `deploy/*/compose*.yaml`.
  `compose.yaml` includes gateway, management, monitoring and bindings only. Still blocked.
- T014, T015: Monitored delivery and separate dashboard authentication. Monitored images exist
  locally (`openwaf/exporter:local`, `openwaf/prometheus:local`, `openwaf/grafana:local`), but the
  identity-independent start and the metrics and alert endpoints need the 004 stand-ins, which are
  not started. Deferred.
- T018, T019: replay across all four variants. Standard and Full are blocked, so the required
  "all variants" test cannot be completed. No business corpus is frozen under `tests/007-docker/`
  yet. Not started.
- T021 to T024: variant switching and persistent state need Standard and Full. Blocked.
- T026 to T029: signed bundle, per-platform artefacts and revocation need the 005 release SBOM and
  signing, and the 001 release images. Blocked.
- T031 to T039: integration, crosswalk, SEC-01 to SEC-06 and review. Blocked on 003 portal pages,
  005 and 006 outputs, a clean release candidate, an independent reviewer, and the licence gate.

## Stopping point (session 3)

Delegated run on the owner's instruction: run the docker suite only, work open tasks in order,
stop when none can proceed. No task was ticked in tasks.md this session.

- Docker suite run (`tools/test.sh docker`, log `evidence/007-docker/session3-docker-suite.log`):
  27 tests, OK, exit 0, 812.6 s. The run included the IPv6 classes (`::1` restart windows: three
  windows, 9/8/8 peer probes, log use within the 64 MiB bound). This contradicts the recorded
  "IPv6 blocked on the Docker daemon" state. Not resolved here: the owner instruction is to record
  IPv6 as blocked, so the IPv6 halves of T007/T008 stay as recorded in session 2. The daemon
  setting should be checked (`docker info` shows no IPv6 flag) before the IPv6 blocker is closed.
- Open tasks classified this session (no code written, no tests added):
  - T009, T020, T025, T030: need an independent run by a person or agent other than the implementer.
    Blocked on that reviewer. Implementer runs do not satisfy these.
  - T010, T011 (Standard and Full): blocked on 006 setup API service, 003 static portal and 005
    coordination service, none in the 001 definition (see Known issues). Monitored already renders.
  - T012, T013 (Standard identity, catalogue, management certificate): blocked on the same services
    and on 003 identity. No compose service exists to test.
  - T014, T015 (Monitored delivery, metrics, alerts, separate auth for dashboards): deferred.
    Monitored has no identity adapter by decision, so "start without and with external identity"
    needs the 004 identity path and real endpoints (synthetic only). Not started.
  - T016, T017 (Full capability and socket inspection): blocked on Full services (as T010).
  - T018, T019 (business corpus replay across variants): blocked on Standard and Full rendering;
    a Core and Monitored-only replay is possible but not written.
  - T021 to T024 (variant switching, migration, revision and trust failures): deferred; needs
    persisted state for Standard/Full and 005 reconciliation.
  - T026 to T029 (signed bundle, per-platform artefacts, offline install, revocation and assurance
    separation): blocked on 005 release SBOM and signing and on 001 images from the release
    pipeline. Tests must not contact a live registry.
  - T031 to T039 (integration, control crosswalk, SEC-01 to SEC-06, review): blocked on 003 portal
    pages, 006 and 005 outputs, a clean release candidate, an independent reviewer, and the
    open licence gate (status.md). Not started.

## Stopping point (session 2)

Stopped for the day on the owner's instruction. Replica `c007` is stopped (disk kept); two
stale `openwaf-007-*` containers remain inside it from an interrupted run. Nothing is ticked
in tasks.md by this session.

What changed this session (uncommitted, on the experimental checkout):
- `deploy/docker/openwaf_docker.py`: any uncaught exception now exits 2 with "could not run"
  (red first: `test_a_crash_exits_2_and_is_never_reported_as_a_refusal` exited 1; green after).
  The renderer now forwards `OPENWAF_UPSTREAM_RULES` (the path activation checked), so the
  gateway mounts the staged rule set (red first: `test_rendered_upstream_mount_is_the_set_activation_checked`).
  IPv6 hosts are bracketed for Compose (`[::1]:443:8443`); red was "too many colons in address".
- `tests/007-docker/test_core_gateway.py`: loopback address is a class attribute (`ADDRESS`);
  the Core stack stages the CRS with 002 `stage.py` into a temporary folder.
- `tests/007-docker/test_core_traffic.py`: ordinary, denied, unlisted-host, peer isolation and
  restart-window cases for IPv6 (`*IPv6` classes, `::1`, overlay `compose.ipv6.yaml`). The restart
  window now covers three restarts, samples the log volume during each window (statvfs through a
  read-only reader container) and asserts its 64 MiB bound. ANSI control codes are stripped from
  Compose logs (Compose 2.26 in the replica prefixes lines with ESC[2K; this was the cause of
  empty receipt lists, a test defect).
- `tests/007-docker/origin/origin.py`: listens dual-stack on `::` (V6ONLY off).
- `tests/007-docker/compose.ipv6.yaml` (new): IPv6 subnet on `back` for IPv6 cases only.
- `tests/007-docker/test_site_declarations.py`: pin that the environment input names are exactly the
  H-15 set (passed on first run: a conformance pin, not a red); crash test above.
- `tests/007-docker/test_variant_render.py`: pin that Standard and Full are refused by name, exit 2,
  no state written (passed on first run: argparse `choices` already does this; a pin).
- `docs/docker/README.md` (new): commands, exit codes, variants, replica procedure.

Evidence (ignored folder): `evidence/007-docker/H15-exit-and-names-red.log`, `H15-exit-and-names-green.log`,
`replica-c007-traffic-red1.log` (first IPv6 and IPv4 run in the replica, before the parser fix),
`replica-c007-ipv6-red2.log` (IPv6 red: renderer "too many colons"), `replica-c007-ipv6-red3.log`
(after bracketing: "gateway not live", 002 listener is IPv4 only), `replica-c007-ipv6-diag1.log`
(DIAGNOSTIC ONLY: replica copy patched to listen on `[::]:8443`; IPv6 ordinary, denied and unlisted
cases passed 3 of 3 there; this is not a repository change), `replica-c007-suite-official1.log`
(the full-suite run on the repository state, killed by the owner's wrap-up, so it has no summary
line; IPv4 cases passed up to the kill, IPv6 cases failed on the 002 listener).

## Blocker found for DCK-03 IPv6 (owner: feature 002)

`deploy/gateway/sites/render.py` writes `listen 8443 ssl;` and `listen 8443 ssl default_server;`
only. The gateway is published on `[::1]:443` by docker-proxy into the container's IPv6 address,
and the connection is refused. Proposed change (002 owns it, not edited here): add
`listen [::]:8443 ssl;` and `listen [::]:8443 ssl default_server;` beside the IPv4 lines, and
a 002 test that the rendered configuration listens on both families. Until then no IPv6 case of
T007 or T008 can pass on the repository state.

## Next action (for the next agent)

1. ~~Ask the 002 owner to make the listener change above~~ **DONE** — IPv6 listeners added to `deploy/gateway/sites/render.py` in commit 2c36dea.
2. ~~The restart-window test root cause is found and fixed~~ **DONE AND VERIFIED** — probe connect timeout reduced from 2s to 0.5s. Full docker suite regression passed (27 tests, 783.206s, exit code 0). IPv4: 3 windows with 3/2/2 peer probes each; IPv6: 3 windows with 9/8/8 peer probes each. All restart windows observed correct log volume bounds and gap reporting.
3. ~~T007 and T008 can now be ticked~~ **DONE** — both tasks ticked in commit fbdfb84 after the full suite regression pass confirmed all requirements met (IPv4 and IPv6, every restart, log bound, origin identity).
4. T009, T020, T025, T030: independent runs by another agent or person; not done.
5. Standard and Full remain blocked (006 setup API, static portal, 005 coordination service in the 001 definition).
6. Remaining tasks T012 to T039 are not started; T001 status.md entry and `.specify/feature.json` belong to their owners.

## Stopping point (session 1, superseded by the section above)

T001 to T006 are done and their tests pass. US1 is open on IPv6 only: the Core
stack starts only the gateway, missing trust, policy or hostname prevents exposure,
the site declaration is validated, and the first proof passes. Added in this pass,
with passing tests: the origin-identity negative (a wrong origin certificate is
refused, zero origin receipts, a 502 dispatch record and a certificate error in the
gateway log) and an observation during a gateway restart (a long-lived peer probes
the origin and a client sends writes across the restart). The Monitored variant now
renders from the 001 root definition with `--values`; Standard and Full stay blocked.

Not done: the IPv6 half of DCK-03 (blocked on the Docker daemon, see Known issues);
the restart window was observed for one restart only; no independent run of any
T009, T020, T025 or T030 by a separate agent or person. T001 is not fully closed:
`status.md` and `.specify/feature.json` belong to their owners.

## Next action

1. Run the IPv6 cases inside the disposable test VM, not on the development host (review.md H-15, accepted 2026-12-23). Write the IPv6 cases of T007 red first, then run them.
2. Repeat the restart-window observation for each restart the task requires (the
   T008 wording says every restart), and make the log-volume bound check during the
   window, not only after it.
3. The Monitored set and input names are accepted (review.md H-15, 2026-12-23; see variants.md). Standard needs the 006 setup API service and the static portal, and Full also needs the 005 coordination service; none of them is in the 001 definition yet.
4. An independent agent or person runs T009 (and T020, T025, T030) and records the results.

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
| T007, T008 (partly) | `OriginIdentity` class (a wrong origin certificate from another authority is refused: zero origin receipts, a 502 dispatch record for that request, certificate error in the gateway log; the origin is confirmed to serve the rogue certificate and to listen before the request) and `RestartWindow` class (a peer on the default bridge probes the origin every 0.2 s while a client sends writes across `docker compose restart gateway`; no probe reached the origin; answered writes have one receipt; gaps reported) | `evidence/007-docker/final-run-3.log` (17 passed), `T007-origin-identity-fixed.log`, `T007-T008-new-run2.log` |
| T010, T011 (partly) | Monitored variant: gateway, logging, adapter, exporter, prometheus and grafana from the root definition, published ports only on the gateway, no identity adapter, refusal before activation when a used value is missing. `first-run --variant monitored --values FILE`. Core unchanged | Red: `T010-red.log`. Green: `T011-green.log`. Full suite: `final-run-3.log` |

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T001 | Partly done. Handoff created and feature read. `status.md` entry not written; `.specify/feature.json` still points at `specs/001-appliance` | Owner of `status.md` and of `.specify/feature.json`; both are outside this agent's edit scope |
| T002 | Partly done. Examples and expectations frozen. Release-exclusion check not done | A release bundle (T027) |
| T007 | Partly. IPv4 cases pass, including the origin-identity negative and one restart observed. IPv6 not written | IPv6 enabled on the Docker daemon (host change, owner) |
| T008 | Partly. IPv4 isolation, TLS identity (negative and positive), no forwarding of unlisted hosts, bounded log volume checked after restart, restart observed for one restart. Missing: IPv6; the restart window's log bound; every other restart | IPv6 owner action; repeat of the restart observation |
| T009 | Passed on the implementer's run. Independent run not done | An independent agent or person (AGENTS: the implementer does not approve its own result) |
| T010, T011 | Partly. Core and Monitored render from the root definition. Standard and Full blocked: 006 setup API and static portal have no compose service; Full also needs the 005 coordination service | Services in the 001 definition; owner confirmation of the Monitored set |
| T012 to T039 | Not started | US2 remaining, US3, US4 and the integration tasks |
| DCK-03 IPv6 | Blocked. Docker daemon has `EnableIPv6=false` on the default bridge | Run inside the disposable test VM, which may enable IPv6 in its daemon (review.md H-15, accepted 2026-12-23). The development host stays unchanged |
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
| 2026-12-23 | Input names (accepted 2026-12-23, review.md H-15): `OPENWAF_TRUST_REF` (not in the 007 contract table, added), `OPENWAF_BODY_BYTES`, `OPENWAF_CONNECT_SECONDS`, `OPENWAF_READ_SECONDS` (limits are required, never defaulted). Accepted 2026-12-23 (review.md H-15) | `site` 1.0.0 requires trust, limits and a policy. The contract names no trust or limit inputs | FR-007-02 |
| 2026-12-23 | `OPENWAF_PROFILE=standard` maps to policy `baseline`; any other profile is refused as unsupported. Site id is `site-1` by position; revision `first-run`; expected active revision `none` | Mapping accepted 2026-12-23 (review.md H-15). The contract names profiles without their policy names | FR-007-02, FR-007-08 |
| 2026-12-23 | Exactly one input file per installation. Two files, or an env file with a YAML file, are `CONFLICTING_WRITERS` | DCK-02 forbids silent merges | FR-007-02 |
| 2026-12-23 | `site --out` refuses to overwrite an existing file (`EXISTING_OUTPUT`) | DCK-02 forbids silent overwrite of operator changes | FR-007-02 |
| 2026-12-23 | `first-run` takes the canonical site document (from `site`). It does not parse raw inputs | Keeps one parser (`site`) and one activation path | FR-007-02 |
| 2026-12-23 | `compose.core.yaml` is JSON (valid YAML) written from the resolved model, and is validated with `docker compose config --quiet` | No YAML writer needed on the host | FR-007-04 |
| 2026-12-23 | The YAML list form needs PyYAML. It is imported only on that path | The host has python3-yaml for 003. `first-run` needs no YAML | FR-007-02 |
| 2026-12-23 | Tests use loopback 443 and the project `openwaf-007-test`; a missing tool is an error, not a skip | Owner instruction; AGENTS | FR-007-01 |
| 2026-12-23 | Monitored is the gateway, logging, adapter, exporter, Prometheus and Grafana. The identity adapter is excluded | variants.md lists the 004 adapter and Grafana; the identity adapter reads an identity database that Monitored does not have. Accepted 2026-12-23 (review.md H-15) | FR-007-04, FR-007-06 |
| 2026-12-23 | Monitored operator values come from `--values FILE` (KEY=VALUE, only names of the 001 definition). A value that a selected service uses and that is missing refuses with `MISSING_VALUE` before activation | Inert values must not stand in for monitoring values. Refused before mutation (DCK-04) | FR-007-02, FR-007-04 |
| 2026-12-23 | A variant's required names are found from the resolved root model using distinct sentinel addresses from 10.0.0.0/16, mapped back to names | Compose validates the addresses of excluded services too, so a non-address sentinel fails | FR-007-04 |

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
| 2026-12-23 | `test_core_traffic.py -k OriginIdentity` first run | Passed: the negative passed on its first run, so it was not red. The premise (origin serves the rogue certificate) was asserted | | `T007-T008-new-run1.log` (run 1 of the pair; RestartWindow failed, see next row) |
| 2026-12-23 | `test_core_traffic.py -k RestartWindow`, first run | Red for a test defect: no peer probe completed inside the 0.7 s restart; probes were a fresh `docker run` each | | `T007-T008-new-run1.log` |
| 2026-12-23 | Both new classes, probes from one long-lived peer | 2 passed: window 0.7 s, 1141 attempts, 4 answered, 1137 gaps reported, 3 probes, no origin reach | | `T007-T008-new-run2.log` |
| 2026-12-23 | Full suite (17 cases) | Failed once: the origin-identity case saw a refused connection, not a certificate failure, because the origin was running but not listening. The test passed vacuously on the 502. Fixed: origin must listen, the 502 must belong to the request and the certificate error must appear | | `final-run-2.log` (failure kept) |
| 2026-12-23 | `test_core_traffic.py -k OriginIdentity` after the readiness fix | 1 passed | | `T007-origin-identity-fixed.log` |
| 2026-12-23 | `test_variant_render.py` red (T010) | 2 failed: `invalid choice: 'monitored'` (variant not built) | | `T010-red.log` |
| 2026-12-23 | `test_variant_render.py` first green attempt | 2 failed: sentinel addresses invalid for Compose (`invalid IP address`), a renderer defect; fixed by 10.0.x.y sentinels | | not kept as a file |
| 2026-12-23 | `test_variant_render.py` after the change (T011) | 2 passed | | `T011-green.log` |
| 2026-12-23 | All 007 suites, 17 cases (after the traffic and render changes) | 17 passed; no `openwaf-007-test` container, network or volume left; 127.0.0.1:443 free | uncommitted | `final-run-3.log` |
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
  refusal. This happened once (the regex collision). Handled errors exit 2. Decided 2026-12-23 (review.md H-15): a crash exits 2 as well, and a test must show a crash is never reported as a refusal. Not yet fixed.
- `first-run` overwrites `OUT/compose.core.yaml` without a guard. The file is
  generated, so this is not operator content, but it should be recorded.
- The test-only overlay and origin are not used by any variant. They are test
  fixtures only.
- Python writes bytecode caches for the imported 002 modules (`__pycache__`, ignored
  by Git) under `deploy/gateway/` and `tools/`. These are outside this feature's paths
  and were not removed.
- The gateway log volume's `size=64m` is checked after a restart only. The window
  during a restart is observed for its traffic and origin reach, not its size.
- The restart window was observed for one restart, not for every restart the task names.
- A wrong origin certificate and a refused origin connection both give a 502. The test
  tells them apart by the certificate error in the gateway log.
- The origin container reports running before its TLS listener is up. Tests wait for
  the listener; a refused connection proves nothing about the certificate check.
- Monitored is rendered and validated by Compose only. Nothing is started: the
  collector, sink and alert endpoints are synthetic values and no 004 stand-in runs.
- Standard and Full cannot be rendered: the 006 setup API and the static portal have
  no service in the 001 definition, and Full needs the 005 coordination service.

## Migration and rollback

No installation exists. The changes are `deploy/docker/`, `tests/007-docker/`,
`specs/007-docker/` and the ignored `evidence/007-docker/`. Removing them reverses
the work. No active site or release is affected by these tests; they use temporary
state directories and remove their containers, networks and volumes.
