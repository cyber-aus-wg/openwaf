# Security scan, 2026-12-22

Partial run of SEC-01 to SEC-03 on the uncommitted `experimental` tree. **Every SEC gate remains open.** The candidate is not frozen: there is no release manifest, clean build or final image set, and the tree was still changing. The findings below are the original run. The repairs and the rescan are recorded at the end.

Tools: Trivy 0.77.0 (vulnerability database updated 2026-12-22 19:13 UTC), Syft 1.58.0, Gitleaks 8.30.1, NuGet vulnerability audit. Platform: linux/amd64 only. Raw output and SPDX SBOMs are in `evidence/security/2026-12-22/` (local, not tracked).

## Images

The C / H / M / L and "No fix" columns count every occurrence, so an advisory present in several binaries of one image counts more than once. "Fixable" counts each package and advisory once. Severity is as reported by the source Trivy selects and has not been checked for exposure in this configuration.

| Service | Image | Digest prefix | SBOM entries | C / H / M / L / unknown | Fixable C / H | No fix C / H |
| --- | --- | --- | --- | --- | --- | --- |
| gateway | ghcr.io/coreruleset/modsecurity-crs | `f53985c6fe56` | 172 | 1 / 83 / 211 / 227 / 23 | 0 / 0 | 1 / 83 |
| identity | authelia/authelia | `bd97cff4fcbf` | 103 | 0 / 13 / 17 / 1 / 1 | 0 / 13 | 0 / 0 |
| management | nginxinc/nginx-unprivileged | `f5116ed4606f` | 71 | 5 / 34 / 36 / 60 / 0 | 5 / 34 | 0 / 0 |
| grafana | grafana/grafana-oss | `adaf2d6b44c7` | 604 | 10 / 181 / 189 / 84 / 1 | 8 / 123 | 0 / 2 |
| prometheus | prom/prometheus | `63805ebb8d2b` | 421 | 5 / 120 / 131 / 13 / 2 | 3 / 57 | 0 / 6 |
| exporter | python (3.14-slim) | `f184ac0582d6` | 96 | 0 / 54 / 72 / 69 / 19 | 0 / 1 | 0 / 53 |
| logging | built from deploy/monitoring/rsyslog (debian:13-slim base) | `3227b6eebf61` | 91 | 0 / 65 / 106 / 92 / 21 | 0 / 0 | 0 / 65 |

"Fixable" means an upstream package or module has a fixed version. For Go binaries that means a rebuilt image from the upstream project, not a change we can apply to the pinned one.

Coverage gaps:

- identity: the image carries no operating system package database, so only its language binaries are covered.
- prometheus: no operating system was identified; only its Go binaries are covered, not its base userland.
- logging: built locally with unpinned `apt` packages, so the digest above is not reproducible and the result applies to this build only.

No secrets were reported in any image.

## Source, configuration and dependencies

| Check | Result |
| --- | --- |
| Gitleaks, tracked and unignored files | No leaks |
| Gitleaks, history of all refs | No leaks |
| Trivy secret scan of the same files | No findings |
| Trivy dependency scan (NuGet lock files for the portal and browser tests, `tests/requirements.txt`) | No vulnerabilities |
| NuGet audit, direct and transitive, four .NET projects | No vulnerable packages |
| Trivy misconfiguration scan | One low finding: DS-0026, no `HEALTHCHECK` in `deploy/monitoring/rsyslog/Dockerfile` |

## Recommendations

1. management: move to an nginx-unprivileged build that has nginx 1.30.7 or later and the current Alpine packages. It serves the private management route.
2. grafana and prometheus: move to newer upstream releases and rescan; decide whether Grafana is worth its finding count if the newest release does not clear the critical ones.
3. gateway: it is the exposed service. Check for a newer CRS image, and assess the unfixed libxml2 finding against Debian's security tracker and whether XML body parsing reaches it.
4. identity: move to a newer Authelia build when one carries the fixed Go toolchain.
5. exporter and logging: remove setuptools from the Python runtime image (or use a base without it), pin the rsyslog build's packages, and track Debian's unfixed findings.
6. Open one tracked finding per component and advisory (SEC-04) before any promotion, and rescan the frozen candidate.

## Not run

- SEC-01: release manifest, lockfile and configuration digests, SBOMs for portal bundle, installer, updater and recovery assets, other platforms.
- SEC-02: static security analysis (.NET analysers as a security gate, Python and shell analysis) and the manual review of authorisation, input handling, privileged operations, error paths and log redaction.
- SEC-03: the Debian host packages, rendered-configuration scanning, and listener, privilege, mount, enforcement and logging checks on a clean isolated installation as part of this gate. Trivy does not check Compose files.
- SEC-04 to SEC-06.

## Fixable critical and high findings

### gateway

No critical or high finding has a published fix.

Critical with no published fix: libxml2 CVE-2026-6653.

### identity

| Package | Installed | Critical | High |
| --- | --- | --- | --- |
| github.com/klauspost/compress | v1.20.0 | - | CVE-2026-116591 |
| golang.org/x/net | v0.59.0 | - | CVE-2026-78661 CVE-2026-78669 CVE-2026-97044 |
| stdlib | v1.27.1 | - | CVE-2026-111943 CVE-2026-78667 CVE-2026-78669 CVE-2026-97031 CVE-2026-97044 CVE-2026-97048 CVE-2026-97049 CVE-2026-97050 CVE-2026-97053 |

### management

| Package | Installed | Critical | High |
| --- | --- | --- | --- |
| brotli-libs | 1.2.0-r1 | CVE-2026-111497 | - |
| busybox | 1.37.0-r31 | - | CVE-2026-124747 CVE-2026-140044 CVE-2026-38754 |
| busybox-binsh | 1.37.0-r31 | - | CVE-2026-124747 CVE-2026-140044 CVE-2026-38754 |
| curl | 8.22.0-r0 | - | CVE-2026-92392 |
| libcrypto3 | 3.5.9-r0 | - | CVE-2026-107494 CVE-2026-124709 |
| libcurl | 8.22.0-r0 | - | CVE-2026-92392 |
| libexpat | 2.9.0-r0 | - | CVE-2026-113351 CVE-2026-115506 CVE-2026-117610 CVE-2026-118370 |
| libssl3 | 3.5.9-r0 | - | CVE-2026-107494 CVE-2026-124709 |
| libxml2 | 2.13.9-r2 | - | CVE-2026-11979 CVE-2026-86138 CVE-2026-86139 CVE-2026-86140 CVE-2026-86142 CVE-2026-86143 CVE-2026-86144 |
| libxslt | 1.1.43-r3 | - | CVE-2026-125350 CVE-2026-87636 CVE-2026-9947 |
| musl | 1.2.6-r2 | - | CVE-2026-107891 |
| musl-utils | 1.2.6-r2 | - | CVE-2026-107891 |
| nginx | 1.30.6-r1 | CVE-2026-113425 CVE-2026-121810 CVE-2026-123007 CVE-2026-123633 | CVE-2026-118899 CVE-2026-123634 |
| ssl_client | 1.37.0-r31 | - | CVE-2026-124747 CVE-2026-140044 CVE-2026-38754 |
| zlib | 1.3.2-r0 | - | CVE-2026-85091 |

### grafana

| Package | Installed | Critical | High |
| --- | --- | --- | --- |
| busybox | 1.37.0-r19 | - | CVE-2026-124747 CVE-2026-140044 CVE-2026-38754 |
| busybox-binsh | 1.37.0-r19 | - | CVE-2026-124747 CVE-2026-140044 CVE-2026-38754 |
| c-ares | 1.34.6-r0 | - | CVE-2026-33630 |
| curl | 8.14.1-r2 | - | CVE-2026-5773 CVE-2026-6276 CVE-2026-8286 CVE-2026-8927 CVE-2026-92392 |
| github.com/apache/thrift | v0.22.0 | - | CVE-2026-41602 CVE-2026-43871 CVE-2026-48586 |
| github.com/buger/jsonparser | v1.1.1 | - | CVE-2026-32285 |
| github.com/getkin/kin-openapi | v0.133.0 | GHSA-r277-6w6q-xmqw | CVE-2026-100349 CVE-2026-100352 CVE-2026-100354 CVE-2026-76905 CVE-2026-77354 |
| github.com/go-jose/go-jose/v4 | v4.1.2 | - | CVE-2026-116587 CVE-2026-34986 |
| github.com/go-openapi/swag/yamlutils | v0.25.1 | - | CVE-2026-85280 |
| github.com/grafana/grafana | 12.3.1 | - | CVE-2026-42127 CVE-2026-42129 CVE-2026-9029 |
| github.com/grafana/tempo | v1.5.1-0.20250529124718-87c2dc380cec | - | CVE-2026-21728 CVE-2026-28377 |
| github.com/grpc-ecosystem/grpc-gateway/v2 | v2.27.2 | CVE-2026-37236 | - |
| github.com/jackc/pgx/v5 | v5.7.6 | CVE-2026-33815 CVE-2026-33816 | - |
| github.com/klauspost/compress | v1.18.0 | - | CVE-2026-116591 CVE-2026-63209 |
| github.com/moby/moby | v27.5.1+incompatible | - | CVE-2026-34040 |
| github.com/prometheus/prometheus | v0.303.1 | - | CVE-2026-42151 CVE-2026-42154 |
| go.opentelemetry.io/otel | v1.38.0 | - | CVE-2026-29181 |
| go.opentelemetry.io/otel/sdk | v1.38.0 | - | CVE-2026-24051 CVE-2026-39883 |
| golang.org/x/crypto | v0.43.0 | - | CVE-2026-39828 CVE-2026-39829 CVE-2026-39830 CVE-2026-39831 CVE-2026-39832 CVE-2026-39835 CVE-2026-42508 CVE-2026-46595 CVE-2026-46597 CVE-2026-56854 |
| golang.org/x/net | v0.46.0 | - | CVE-2026-25681 CVE-2026-27136 CVE-2026-33814 CVE-2026-39821 CVE-2026-46600 CVE-2026-78661 CVE-2026-78669 CVE-2026-97044 |
| golang.org/x/text | v0.30.0 | - | CVE-2026-56851 CVE-2026-56852 |
| google.golang.org/grpc | v1.76.0 | CVE-2026-33186 | CVE-2026-84304 CVE-2026-84445 GHSA-hrxh-6v49-42gf |
| libcrypto3 | 3.5.4-r0 | CVE-2026-31789 | CVE-2025-15467 CVE-2025-69421 CVE-2026-107494 CVE-2026-124709 CVE-2026-14456 CVE-2026-28387 CVE-2026-28388 CVE-2026-28389 CVE-2026-28390 CVE-2026-45447 |
| libcurl | 8.14.1-r2 | - | CVE-2026-5773 CVE-2026-6276 CVE-2026-8286 CVE-2026-8927 CVE-2026-92392 |
| libssl3 | 3.5.4-r0 | CVE-2026-31789 | CVE-2025-15467 CVE-2025-69421 CVE-2026-107494 CVE-2026-124709 CVE-2026-14456 CVE-2026-28387 CVE-2026-28388 CVE-2026-28389 CVE-2026-28390 CVE-2026-45447 |
| musl | 1.2.5-r10 | - | CVE-2026-107891 CVE-2026-40200 |
| musl-utils | 1.2.5-r10 | - | CVE-2026-107891 CVE-2026-40200 |
| nghttp2-libs | 1.65.0-r0 | - | CVE-2026-27135 |
| ssl_client | 1.37.0-r19 | - | CVE-2026-124747 CVE-2026-140044 CVE-2026-38754 |
| stdlib | v1.25.5 | CVE-2025-68121 | CVE-2025-61726 CVE-2026-111943 CVE-2026-25679 CVE-2026-27145 CVE-2026-32280 CVE-2026-32281 CVE-2026-32283 CVE-2026-33811 CVE-2026-33814 CVE-2026-33818 CVE-2026-39820 CVE-2026-39821 CVE-2026-39822 CVE-2026-39836 CVE-2026-42499 CVE-2026-42504 CVE-2026-56853 CVE-2026-56858 CVE-2026-56859 CVE-2026-56860 CVE-2026-56862 CVE-2026-78667 CVE-2026-78669 CVE-2026-97031 CVE-2026-97044 CVE-2026-97048 CVE-2026-97049 CVE-2026-97053 |
| zlib | 1.3.1-r2 | - | CVE-2026-22184 CVE-2026-85091 |

### prometheus

| Package | Installed | Critical | High |
| --- | --- | --- | --- |
| github.com/grpc-ecosystem/grpc-gateway/v2 | v2.26.3 | CVE-2026-37236 | - |
| github.com/klauspost/compress | v1.18.0 | - | CVE-2026-116591 CVE-2026-63209 |
| go.opentelemetry.io/otel | v1.36.0 | - | CVE-2026-29181 |
| go.opentelemetry.io/otel/sdk | v1.36.0 | - | CVE-2026-24051 CVE-2026-39883 |
| golang.org/x/crypto | v0.39.0 | - | CVE-2025-47913 CVE-2026-39828 CVE-2026-39829 CVE-2026-39830 CVE-2026-39831 CVE-2026-39832 CVE-2026-39835 CVE-2026-42508 CVE-2026-46597 CVE-2026-56854 |
| golang.org/x/net | v0.41.0 | - | CVE-2026-25681 CVE-2026-27136 CVE-2026-33814 CVE-2026-39821 CVE-2026-46600 CVE-2026-78661 CVE-2026-78669 CVE-2026-97044 |
| golang.org/x/text | v0.26.0 | - | CVE-2026-56851 CVE-2026-56852 |
| google.golang.org/grpc | v1.73.0 | CVE-2026-33186 | CVE-2026-84304 CVE-2026-84445 GHSA-hrxh-6v49-42gf |
| stdlib | v1.24.5 | CVE-2025-68121 | CVE-2025-61726 CVE-2025-61729 CVE-2026-111943 CVE-2026-25679 CVE-2026-27145 CVE-2026-32280 CVE-2026-32281 CVE-2026-32283 CVE-2026-33811 CVE-2026-33814 CVE-2026-33818 CVE-2026-39820 CVE-2026-39821 CVE-2026-39822 CVE-2026-39836 CVE-2026-42499 CVE-2026-42504 CVE-2026-56853 CVE-2026-56858 CVE-2026-56859 CVE-2026-56860 CVE-2026-56862 CVE-2026-78667 CVE-2026-78669 CVE-2026-97031 CVE-2026-97044 CVE-2026-97048 CVE-2026-97049 CVE-2026-97053 |

### exporter

| Package | Installed | Critical | High |
| --- | --- | --- | --- |
| setuptools | 70.3.0 | - | CVE-2025-47273 |

### logging

No critical or high finding has a published fix.

## Repairs and rescan, 2026-12-23

Same tools and platform. Raw output and SBOMs are in `evidence/security/2026-12-22-after/` (local, not tracked); the original evidence is unchanged. "Fixable" counts each package and advisory once, at every severity.

| Service | Fixable before | Fixable after | Repair |
| --- | --- | --- | --- |
| management | 135 | 0 | nginx-unprivileged 1.31.7 (mainline, was 1.30.6) plus exact Alpine package upgrades (`deploy/management/images/nginx`) |
| identity | 32 | 0 | Authelia 4.39.28 rebuilt from source: Go 1.27.5; `x/net` 0.64.0 (upstream `replace` removed), `x/crypto` 0.60.0, `klauspost/compress` 1.20.2; browser modules updated; Alpine 3.24 base. The Swagger UI API explorer is left out (`deploy/management/images/authelia`) |
| grafana | 354 | 0 | `grafana/grafana` 13.4.1 distroless slim (was `grafana-oss` 12.3.1) plus the Prometheus data source 13.3.2, rebuilt from its published revision with Go 1.27.5 and `x/net` 0.64.0 (`deploy/monitoring/images/grafana`) |
| prometheus | 134 | 0 | 3.17.0 rebuilt with Go 1.27.5 and `x/net` 0.64.0 on the upstream distroless base, without web interface assets (`deploy/monitoring/images/prometheus`) |
| exporter and adapter | 3 | 0 | pip removed, and with it the bundled setuptools (`deploy/monitoring/images/exporter`) |
| gateway | 0 | 0 | unchanged |
| logging | 0 | 0 | unchanged |

Build inputs: every stage of the Authelia, Prometheus and Grafana data source builds has no fixable finding. The Authelia browser build uses a reduced package list with a committed lock file, which scans clean including development dependencies. The source tree dependency scan and the NuGet audit report no vulnerabilities.

`tools/build-images.sh` builds the images; the Compose fragments take their digests from `OPENWAF_*_IMAGE`.

### Trade-off to accept or reverse

The rebuilt data source cannot carry Grafana Labs' signature. `grafana.ini` allows that one unsigned plugin ID; its integrity rests on the image digest. Reverting means shipping the published plugin with its nine fixable findings until Grafana releases a corrected one.

The distroless Grafana image ignores `GF_PATHS_CONFIG`, so the fragment now sets the entrypoint to read OpenWAF's `grafana.ini`. The monitoring tests found this: an anonymous request succeeded until it was corrected.

### Still open

- Findings with no published fix remain, mainly Debian packages: the gateway image keeps 1 critical (libxml2 CVE-2026-6653) and 83 high; the exporter and logging images carry similar Debian sets. Check them at every scan.
- Test-only images are not repaired: the synthetic origins still use the unmodified `python:3.14-slim`, which carries the three setuptools findings through pip. They are not shipped.
- Debian host packages were not scanned.
- Rebuilds of Authelia, Prometheus and the Grafana data source are OpenWAF's to maintain until upstream releases carry the fixes. Image digests of local builds are not bit-for-bit reproducible; 005 must record the digest it releases.
- Trivy reports low DS-0026 (no `HEALTHCHECK`) for the built Dockerfiles. This is a configuration note, not a vulnerability; Compose declares the health checks used.
- Gitleaks flags two strings in Playwright's bundled JavaScript under an ignored `bin/` directory; no tracked file is flagged.
- The gates SEC-01 to SEC-06 remain open: the candidate is not frozen.
