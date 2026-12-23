# Release gates: scan, licence and acceptance ledger

Under development. These checks read a candidate and say whether it may be promoted. None of them
accepts an exception, and none of them treats a missing result as a pass.

| Check | Code | Input | Fails when |
| --- | --- | --- | --- |
| Inventory | `tools/release/inventory.py` | tracked compose files and Dockerfiles | a reference has no inventory target; a variable has no binding |
| Scan | `tools/release/collect_scan.py` | inventory, cached Trivy database | a target cannot be read (`SCANNER_ERROR`) |
| Scan gate | `tools/release/scan_gate.py` | inventory, scan, prior register, exceptions, causes | coverage, freshness (24 h), fixable, carried or unexcepted findings |
| Licence gate | `tools/release/licence_gate.py` | SBOM per image, allow list, notices, sources | a missing SBOM, no licence, disallowed or unrecognised licence, no notices line, AGPL without an exact-version source |
| Ledger | `tools/release/ledger.py` | `specs/acceptance.md`, verdict records | any case without a current, independent, passing record for this candidate |

## Commands

```
python3 tools/release/inventory.py --check
python3 tools/release/collect_scan.py tools/release/scan-inventory.json OUT/scan.json
python3 tools/release/scan_gate.py GATE_INPUT.json
python3 tools/release/licence_gate.py LICENCE_INPUT.json
python3 tools/release/ledger.py --candidate "$(python3 tools/release/ledger.py --candidate-id)" --records RECORDS.jsonl
```

Each gate exits 0 to promote, 1 when blocked and 2 when its input cannot be read. The Trivy database
is read from the local cache only (`--skip-db-update --offline-scan`); nothing is downloaded during a scan.

## Counts from one raw result

`scan_gate.py` prints occurrences (one per vulnerability record in each Trivy result) and unique
package and advisory pairs, from the same result, with the database date. Both are needed: occurrence
counts overstate the number of distinct problems when one library appears in several binaries.

## Ledger rules

One verdict per case in `specs/acceptance.md` (36 table rows: PATH-01 to PATH-30 and GATE-01 to GATE-06).
A pass needs a record for the exact candidate (commit plus a digest of every uncommitted change, from
`ledger.py --candidate-id`), a verifier other than the implementer, an evidence reference, and an
expiry in the future. A failure followed by a pass is `Failed` until the passing record names a cause.
The ledger does not yet read records produced by an independent verifier: none exists (review H-07).

## Current state, 2026-12-23

Evidence is in the ignored `evidence/maintenance/` folder. Results are for the checkout as it stood,
not a frozen candidate.

- Scan: `scan-gate-2026-12-23/scan-run2.json` scanned all 19 inventory targets with Trivy 0.77.0
  (database updated 2026-12-22 19:13 UTC). The gate blocks: 261 fixable findings (fix exists, so they
  must be fixed), 3,770 unfixable findings with no accepted exception, and one unbound reference.
  The earlier run (`scan-run1-digest-refs.json`) used digest references that the local Docker daemon
  cannot resolve for three local images; it is kept as the record of that fault. The database goes
  stale at 2026-12-23 19:13 UTC, so the next run needs a fresh database.
- Licence: `licence-2026-12-23/` holds Syft SBOMs of the seven shipped images (1,612 components). The
  gate blocks on 2,078 reasons: 874 components with no licence (`NOASSERTION`), 695 licences given only
  as `LicenseRef-*` hashes, 448 components with no line in `THIRD-PARTY-NOTICES.md`, and 61 licences
  outside the proposed allow list. No AGPL component was visible, because Syft reports no licence for
  Grafana's Go modules; that is a gap, not a pass.
- Ledger: `ledger-2026-12-23/` holds 36 cases, all `Inconclusive` (`NO_RECORD`). No verdict record exists.

## What blocks promotion and who acts

| Finding | Owner | Action |
| --- | --- | --- |
| Fixable findings in the Playwright, Node, Alpine, Go, nginx and Python test images | 002, 007, 009 and the image owners | Update the pin or rebuild; rescan and record before and after |
| Fixable findings in `openwaf-004-rsyslog:test` and the `openwaf-002-browser:test` image | 004, 002 | Rebuild with fixed packages |
| `BASE_REFERENCE` (009's test Dockerfile, per-run base image) | 009 | Remove the variable from the shipped scan set or give it an immutable binding |
| Unfixable findings, including critical libxml2 `CVE-2026-6653` in the gateway | Owner, with an exception | Sign a scoped, dated, expiring exception per candidate; agents never accept |
| Allow list, notices and sources | Owner | Approve or amend `tools/release/licence-allow.json`; decide how distribution packages get notices lines (H-05) |
| Legal review | Qualified reviewer | See [licence review pack](licence-review-pack.md) |

## Not covered yet

- Debian host packages of the test VM are not in the inventory (no rootfs scan has run on a host).
- The scanner has no per-release SBOM binding; the release manifest does not yet name the inventory digest.
- `tools/test.sh` and `.github/workflows` are not changed here; the ledger and gates need a CI step (T051).
