# 009 · Consolidation · Preflight (T002)

[Spec](spec.md) · [Plan](plan.md) · [Tasks](tasks.md) · [Principles](constitution-part.md) · [Amendment 3.1.0](../../design/constitution-amendment-009.md)

Recorded 2026-12-23 on `experimental` in `/git/openwaf`. This preflight changes no behaviour. It states what is true now, what is missing, and which decisions remain open. It does not decide CON-12 or CON-14; the owner answers of 2026-12-23 (review.md Q8a to Q8d) are recorded in the tables below.

## Environment observed

| Item | Observed | Source |
| --- | --- | --- |
| Development host | Ubuntu 26.04.1 LTS, x86_64 | `/etc/os-release` |
| Docker daemon | 29.10.2, linux/amd64, no containers present | `docker version`, `docker ps -a` (read-only) |
| .NET SDK | 10.0.116 at `/usr/bin/dotnet` | `dotnet --version` |
| Test VM | Debian 13 through `tools/replica.sh`; not started in this preflight | [test VM guide](../../docs/test-vm.md) |
| Constitution | 3.1.0, amended for 009 on 2026-12-23 | `.specify/memory/constitution.md` |

## Actual paths against plan targets

| Plan target | State in checkout | Note |
| --- | --- | --- |
| `tools/consolidation/` | Absent | Being written by another agent. Not edited here |
| `tests/consolidation/` | Created here: `baseline/`, `fixtures/` only | Other folders belong to other agents |
| `src/CyberAus.OpenWAF/` | Present | Root contracts project |
| `src/CyberAus.OpenWAF.Web/` | Present (MudBlazor 9.16.0, Blazor WASM 10.0.16) | |
| `src/CyberAus.OpenWAF.Services/`, `.Cli/`, `.Api/`, `.Telemetry/`, `.Tests/` | Absent | T023 to T030 and T040 create or fill them |
| `deploy/gateway/compose.yaml` | Present; upstream CRS image pinned by digest | `compose.yaml:5` |
| `deploy/management/` (compose, nginx template, `images/nginx`, `images/authelia`) | Present | |
| `deploy/monitoring/` (compose, `images/exporter`, `images/grafana`, `images/prometheus`, `rsyslog/`, `adapter/`, `exporter/`) | Present | |
| `deploy/appliance/compose.bindings.yaml`, `deploy/appliance/profiles/managed-debian.json`, `customer-host.json` | Present | Host profiles named by CON-15 |
| `artifacts/runtime/<platform>/<role>/` | Absent; `/artifacts/` is ignored | Export target for T008 |
| `release-manifest.json` | Not produced. Schema at `schemas/release-manifest.schema.json` and fixture at `tests/fixtures/release-manifest` only | SEC-01 and T055 |
| `evidence/009-consolidation/` | Created, ignored by `.gitignore` (`evidence/`) | Raw records |

## Supported platforms and budgets

| Item | Status | Evidence |
| --- | --- | --- |
| Platforms with evidence | linux/amd64 only | `status.md` (packaged check), `specs/005-maintenance/security-scan-2026-12-22.md`, `tests/release/test_gates.py` |
| Supported platform list for 009 | **Decided 2026-12-23: linux/amd64 only** (review.md Q8b). Another platform needs its own digests and results | Owner answer; platform evidence rows above |
| Supported Alpine release and digest | **Resolved 2026-12-23** under the owner rule (review.md Q8c): newest stable release with at least 12 months of vendor support on the build day. Alpine release table (alpinelinux.org/releases, fetched 2026-12-23): v3.25 branch dated 2026-12-03, end of support 2028-11-01, latest stable 3.25.1; it qualifies. Digest `alpine@sha256:deacde40308b959536d03736c06b3d40e090189155a25fe244ec5c606cf9dc2e` (`docker pull alpine:3.25`, reported `/etc/alpine-release` 3.25.1). v3.24 (end 2028-06-01) is not the newest. The digest is not yet in the release manifest; the gateway candidate is still unbuilt (T016) | Evidence: `evidence/009-consolidation/alpine/alpine-3.25-selection.txt` |
| Approved performance budgets (cold start, size, memory, CPU, throughput, error rate, latency) | **Rule decided; baseline not frozen** (review.md Q8d): frozen baseline of the current appliance; no measure worse by more than 10 per cent; resident memory growth under 5 per cent over a six-hour soak | `tests/protection/regression/run.py:8` and `:246` still record "budgets not agreed" until the baseline is frozen |
| Existing k6 budget | **Missing** | Only `deploy/gateway/validation/bundle.py:61` (owner-approved signed `limits`), which has no values agreed (NOTES 2026-12-23) |
| Patch deadlines | Fixed by the constitution's threshold table | Not a performance budget |
| Owner for the private routing and alternate-dashboard decision | **Deferred** (review.md Q8a): CON-12 and CON-14 are out of the first release; management NGINX and Grafana stay | Owner answer |

The budget rule is decided (review.md Q8d), but no threshold applies until the baseline is frozen before measurement (constitution VI). Measurements in T020, T052 and SC-009-02 cannot pass until then.

## Constitution preflight, articles I to X

Status key: **Gap** means the current checkout conflicts with the article as applied to 009; **Open** means evidence is not yet obtainable; **Partial** means some evidence exists.

| Article | 009 concern | Preflight state | Evidence | Affected owners | Open |
| --- | --- | --- | --- | --- | --- |
| I Evidence decides | Desired, rendered, effective and observed states must differ. Image digests must come from inspection | Partial | Image inspection of 11 local records (`tests/consolidation/baseline/images.json`). Comparison control fixtures (`tests/consolidation/fixtures/`) | 009, 002, 004 | No running containers. No origin receipts. No layer contents. Denied-write count not observed |
| II Fail closed | Cutover must not open uninspected traffic | Open | Gateway stays on the 002 rendered config (`deploy/gateway/compose.yaml:8, 18`) | 002, 001 | Failure injection not run |
| III Isolation and least privilege | No source mounts, no host or runtime authority in containers | **Gap** | Runtime source mounts `deploy/monitoring/compose.yaml:45, 62, 84`, run by `:35, :52, :69`. Grafana runs as `472:0` (`:109`). Management publishes through `deploy/appliance/compose.bindings.yaml:6-7`; monitoring publishes no port (`deploy/monitoring/compose.yaml` header comment) | 001, 004, 007 | Effective permissions and mounts not observed on a running stack |
| IV Configure before code | Each rebuild needs a reason configuration cannot meet | Open | Rebuilt upstreams: Authelia, Prometheus, Grafana plugin (`deploy/management/images/authelia/Dockerfile`, `deploy/monitoring/images/prometheus/Dockerfile`, `deploy/monitoring/images/grafana/Dockerfile`) | 009, 003, 004 | Justification not written for each rebuild. Spec does not decide it |
| V Authority at the destination | CLI and API checks, revocation, grants | Open | Not in baseline. Management and identity entries at `deploy/management/compose.yaml` | 003, 006 | Direct CLI, API and destination tests not started |
| VI Negative test first | RED before GREEN, independent expectations | Partial | Control comparison red then green (`tests/consolidation/fixtures/`; evidence `evidence/009-consolidation/t004-red-naive-compare.txt`, `t004-green.txt`). Citation drift test (`tests/consolidation/baseline/test_baseline.py`) | 009 | Disposable images not built (no image builds this session). Verifier for real artefacts not written |
| VII Release integrity | Immutable digests, provenance, no rebuild after approval | **Gap** | Local `openwaf/*:local` tags are mutable and built by `tools/build-images.sh:23`. No `release-manifest.json`. No SBOM | 005, 001, 007 | Whole-image provenance and final digests not available |
| VIII Public and private safe | No private inputs, licences preserved | Partial | `.gitignore` covers `evidence/`, `.private/`. `deploy/docker/core-inert.env:25-30` uses placeholders. Baseline fixtures contain no env values, label values or contacts (`test_baseline.py`). Grafana AGPL verification separate | 009, 005 | Licence inventory per layer not done. Grafana AGPL verification open |
| IX Honest control claims | Essential Eight ML2 per control | Open | Inherited work orders named in `plan.md` (INV-10, INV-11, APP-10, EXE-10 and others). Not reconciled against `specs/control-matrix.json` in this preflight | 005, 009 | Reconciliation is T053 |
| X Operable by someone else | Guides work offline; portal and recovery | Open | No 009 guide yet | 003, 009 | T054 |

## Inherited Dockerfile and mount findings

The full list with file, line and token is in `tests/consolidation/baseline/build-and-mount-findings.json`. Summary:

- 22 build-time findings. Remote fetch or ADD: Authelia (`Dockerfile:8`), Grafana (`:8-9`, `:12`), Prometheus (`:7`). Package install inside an image: nginx (`:5`), rsyslog (`:3-4`). Compile inside Docker: Authelia (`:37`), Grafana (`:18`), Prometheus (`:16`). Deletion in a later layer that does not remove the lower layer: exporter (`:4`).
- 15 mount findings. The adapter, identity adapter and exporter run Python from a runtime source mount (`deploy/monitoring/compose.yaml:45, 62, 84`). At preflight the installer copied only `deploy/monitoring/adapter`. Updated 2026-12-24: it now copies the adapter, exporter, prometheus and grafana folders (`deploy/debian/install_appliance.py:35` and `:174-179`); the sources are still mounted at run time.

## Open decisions (not decided here)

| ID | Decision | Current behaviour | Owners | Needed before |
| --- | --- | --- | --- | --- |
| CON-12 · FR-009-12 | **Deferred** (review.md Q8a, 2026-12-23): replace private management NGINX with one Kestrel runtime serving WASM, guides, setup and the API | Kept: `deploy/management/images/nginx/Dockerfile`, `deploy/management/compose.yaml`. Constitution and amendment 3.1.0 keep it; amendment says "not decided" | 003, 001, 006, 008 owners; independent reviewer | Any T035 to T037 cutover. Needs a recorded constitutional decision, negative tests and parity evidence |
| CON-14 · FR-009-14 | **Deferred** (review.md Q8a, 2026-12-23): make Grafana optional when approved alternate views exist | Kept: `deploy/monitoring/compose.yaml:101-126`, `deploy/monitoring/images/grafana/Dockerfile`. Amendment says "not decided" | 004, 003, 001 owners; repository owner | Any T041 to T042 change. Needs approved coverage of dashboard workflows and private access |

## Missing inputs, recorded as missing

Alpine release and digest and the frozen performance baseline (platform and budget rules decided 2026-12-23); owners' CON-12 and CON-14 deferred (review.md Q8a); independent reviewer and verifier (AGENTS.md blockers); disposable replica for interruption and restore cases; release manifest and SBOM; origin receipt observations; running-container observations.

## Dependency state at preflight

From `status.md`: 001 13 of 48 tasks, 002 12 of 32, 003 6 of 58, 004 9 of 42, 005 18 of 59, 006 6 of 62, 007 4 of 39, 008 6 of 56. Several 009 tasks use these interfaces. Interfaces are not frozen; consumers are fixtures until they are. T045 and T046 depend on 007 variant rendering. T016 and T018 depend on 002 and 001 gateway work.

## Decision of this preflight

T002 is recorded as complete as an inventory of state. Budgets and decisions remain missing or open. No approved service is removed, no Dockerfile changed, no image built or removed.
