# Maintenance tasks

Under development; these steps have not been exercised on an installed host.

## Run an assessment now

`systemctl start assessment.service`, then read `gaps` in
`/var/lib/openwaf/maintenance/scan-coverage.json`. A gap means that part is not covered.

| Gap | Do |
| --- | --- |
| `feed:NAME:...` | Check the source and `feeds/NAME.feed.json`, then start `advisories.service` |
| `ASSET:NO_REPORT` | Supply the vendor report |
| `ASSET:SCAN_FAILED` | Read `reason` for the asset under `reports` |
| `ASSET:UNSUPPORTED` | Obtain vendor evidence; a scanner does not cover all of it |
| `ASSET:SCANNER_DATA_STALE` | Read `scanner-db.json`, then start `advisories.service` |
| `ASSET:REPORT_PREDATES_FEED` or `_CHANGE` | Assess again |
| `escalation:NO_OWNER` | Name the escalation owner |

## Check from outside the appliance

```
python3 tools/maintenance/assessment/assess.py overdue assessment.json scan-coverage.json
```

Exit status 1 lists assets whose assessment is late or missing. Run it from a monitor that
does not depend on the appliance's timers, on a copy of the coverage file.

## Import advisories offline

See [advisory sources](https://github.com/cyber-aus-wg/openwaf/blob/main/ops/advisories/README.md).
