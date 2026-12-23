# Maintenance host jobs: fragment for 001

Installed and run on the 001 test VM with synthetic fixtures; not on a site host.
[`host-jobs.json`](host-jobs.json) lists what
[`install_host_jobs.py`](../debian/install_host_jobs.py) copies and enables. The units are
in [`ops/systemd`](../../ops/systemd).

```
sudo apt-get install python3 python3-jsonschema openssl
sudo python3 deploy/debian/install_host_jobs.py --trivy-archive trivy_0.77.0_Linux-64bit.tar.gz --enable
```

The installer downloads nothing and creates no site file. Before an assessment can cover an
image, the site also places both Trivy databases in
`/var/lib/openwaf/maintenance/trivy`: `db/`, under 24 hours old, and `java-db/`, needed for
images holding Java archives. Without `java-db/`, `scan.py` lets Trivy try to download it and
the asset reports `SCANNER_ERROR` where there is no route.

| Job | When | State kept |
| --- | --- | --- |
| Advisory refresh | every 6 hours, caught up after downtime | `advisories.job.json`, `feeds/` |
| Assessment | every 12 hours and on change | `assessment.job.json`, `findings.json`, `scan-coverage.json` |

Each job state file records the last attempt, last success, missed runs and last error;
`*.job.json.locked` lists runs that found the lock held. A failed run is retried twice.

## Needed from other features

- 001: supply each asset's running version, image digest and `changedAt` for
  `assessment.json`. Done: installation, `release.json` after each admission of a new revision,
  and the check that `ProtectSystem=strict` leaves Trivy able to read an image from the runtime.
- 005: pass `--skip-java-db-update` (or manage that database), and list the databases among the
  prerequisites.
- Site: feed owner, sources and keys, escalation owner, vendor reports, and a monitor outside
  the appliance running `assess.py overdue`.

`assessment.json` holds `owner`, `requiredSources`, optional `nextWindow` and `assets`. Each
asset has `assetId`, `classes`, `kind` (`image`, `rootfs`, `sbom` or `vendor`), `target`
(an image pinned by digest, a path or the vendor report file), optional `changedAt`,
`components` (`component`, `installed`, `running`) and `osPackages: false` where an asset
is declared to have no operating system packages.
