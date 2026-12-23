# Updates, backup and recovery

Under development and not validated for production. These tools are libraries and
command-line programs exercised against synthetic fixtures. Nothing is installed or
scheduled on a host yet, and unattended updates are not available.

| Purpose | Code |
| --- | --- |
| Patch deadlines, feed freshness, coverage, escalation | `tools/maintenance/assessment/assessment.py` |
| Locked, retried scheduled job with missed-run record | `tools/maintenance/assessment/job.py` |
| Signed release eligibility | `tools/maintenance/selection/selection.py` |
| Recoverable activation | `tools/maintenance/activation/activation.py` |
| Promotion decision | `tools/maintenance/release/decide.py` |
| Consistent backup and isolated restore | `tools/recovery/recovery.py` |
| Scan inventory, scan and coverage, fixable and carried-findings gates | `tools/release/inventory.py`, `collect_scan.py`, `scan_gate.py` |
| SBOM licence check | `tools/release/licence_gate.py` |
| Acceptance ledger, one verdict per case | `tools/release/ledger.py` |

Requirements: Python 3, `jsonschema`, OpenSSL 3 (Ed25519) and restic.

[Recovery](https://cyber-aus-wg.github.io/openwaf/maintenance/recovery/) covers backup custody and restore order.
[Release gates](https://github.com/cyber-aus-wg/openwaf/blob/main/docs/maintenance/release-gates.md) covers the scan, licence and ledger checks and their current results.
The [licence review pack](https://github.com/cyber-aus-wg/openwaf/blob/main/docs/maintenance/licence-review-pack.md) is what a qualified reviewer needs.

## Decide a candidate

```
python3 tools/maintenance/release/decide.py candidate.json
```

Exit status 0 means promote, 1 blocked, and 2 that no decision could be made. A finding
that is not fixed blocks promotion, including one with an accepted or suppressed status.
