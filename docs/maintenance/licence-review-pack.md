# Licence review pack

For one review by a qualified person (review H-05). This pack records facts the repository can
show. It is not legal advice, and an agent's reading of a licence is not a legal review.

## 1. The question

1. Does the disclaimer in `DISCLAIMER.md` hold where it matters, once the indemnity section is removed (Q7)?
2. Does distributing Grafana OSS, in the pinned image or in an offline bundle, meet its licence?

Only these two. The repository also ships Go and Debian components under their own licences; the
automated check in [release gates](release-gates.md) covers those.

## 2. The disclaimer

- `LICENSE` is the MIT licence and is not changed by this work.
- `DISCLAIMER.md` contains an indemnity section ("Indemnity when you offer your own warranty or
  support"). The owner's answer Q7 is yes: remove it so the file only restates the MIT position.
  That edit is not made here, because `DISCLAIMER.md` is outside this feature's paths.
- Reviewer's decision requested: whether the remaining text of `DISCLAIMER.md` is effective.

## 3. Grafana distribution, as built here

| Fact | Where it is |
| --- | --- |
| Image built from `grafana/grafana:13.4.1-distroless-slim`, pinned by digest | `deploy/monitoring/images/grafana/Dockerfile` |
| Prometheus data source plugin 13.3.2 rebuilt from source commit `6448787d9fd564f5b8c7b257185d68b5a16bb846` of its upstream repository | same Dockerfile, `ARG COMMIT` |
| Rebuilt plugin cannot carry Grafana's signature; `grafana.ini` allows that one unsigned ID | same Dockerfile header and `deploy/monitoring/grafana/grafana.ini` |
| Grafana OSS is listed as AGPL-3.0 with "verify distribution and source obligations separately" | `THIRD-PARTY-NOTICES.md` |
| The SBOM of the built Grafana image reports no licence for Grafana's Go modules (`NOASSERTION`) | `evidence/maintenance/licence-2026-12-23/grafana.spdx.json` |
| Distribution route not yet chosen: pulled by digest from upstream, or shipped in an offline bundle by 007 | [007 specification](../../specs/007-docker/spec.md) |

What the reviewer needs to decide:

1. Whether the AGPL-3.0 obligations (source offer for the exact version, including the rebuilt
   plugin) are met for each distribution route.
2. Whether the offline bundle (007) may include the image at all.
3. Whether the rebuilt plugin's source reference above is the right one to give recipients.

Exact-version source references for Grafana are not yet recorded in `tools/release/licence-sources.json`.
Recording one needs the exact upstream tag or commit for the image's Grafana version, checked by a person.

## 4. Automated checks that stay in place

- The SBOM licence check fails on a missing SBOM, no licence, a disallowed or unrecognised licence,
  no line in the notices file, and AGPL without a source reference for the exact version.
- The check cannot see an AGPL component whose SBOM licence is missing; the reviewer must check that
  case by hand (see section 3).
- Re-run the review only if the licence of a shipped component, the disclaimer or the way Grafana is
  distributed changes.

## 5. Record of the review

| Item | Reviewer | Date | Result |
| --- | --- | --- | --- |
| Disclaimer effectiveness | _pending_ | _pending_ | _pending_ |
| Grafana distribution route | _pending_ | _pending_ | _pending_ |
