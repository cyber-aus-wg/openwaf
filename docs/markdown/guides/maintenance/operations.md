# Maintenance operations

Under development. No maintenance job has been installed or run on a host.

| Item | Detail |
| --- | --- |
| Component | OpenWAF maintenance jobs, unreleased (no version yet) |
| Purpose | Advisory refresh, assessment and patch deadlines, release decisions, backup and restore |
| Needs | Python 3 with `jsonschema`, OpenSSL 3, Trivy 0.77.0, restic (0.20.0 tested), systemd |
| Administration | Headless: files in `/etc/openwaf`, `systemctl`, `journalctl`. No web interface |
| Upstream | [restic documentation](https://restic.readthedocs.io/), [Trivy documentation](https://trivy.dev/docs/) |

## State

Everything is in `/var/lib/openwaf/maintenance`. Keep `findings.json`: it holds the original
due times. If it is damaged the assessment stops with an error; restore it, do not delete it.

| File | Read it for |
| --- | --- |
| `*.job.json` | Last attempt, last success, missed runs, last error |
| `feeds/*.feed.json` | Each source's last success, digest, expiry and error |
| `scanner-db.json` | Trivy database: last success, data time and error |
| `scan-coverage.json` | Gaps, findings, missed updates, alerts, next due time |

A finding's `releaseSource` says what its due time rests on: the signed feed, a vendor
report, or the scanner's publication date. Without a signed-feed or vendor release time the
finding is flagged `UNKNOWN_RELEASE_TIME` and is due at discovery, or earlier if the
publication date plus the period has already passed (also flagged
`RELEASE_FROM_PUBLICATION`). The publication date is usually the CVE date, not the vendor's
release, so it never moves a due time later. Add the vendor release to the signed feed.

The scheduled jobs write alerts to `scan-coverage.json` only. Nothing delivers them yet.

## Backup

`tools/recovery/backup_job.py CONFIG.json` takes one set. It is not scheduled: the schedule
follows the approved recovery point, and it runs from the separately administered worker.
`backup-alert.json` names why the last attempt was incomplete. See [recovery](https://cyber-aus-wg.github.io/openwaf/maintenance/recovery/).
