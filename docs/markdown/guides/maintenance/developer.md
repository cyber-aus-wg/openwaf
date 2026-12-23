# Maintenance development

```
tools/test.sh maintenance
python3 tests/maintenance/record_evidence.py
```

The suite needs OpenSSL, restic and `systemd-analyze`. Trivy is replaced by canned reports,
so no scanner database or image is contacted. Evidence goes to the ignored `evidence/` folder.

Code is in `tools/maintenance/` and `tools/recovery/`, units in `ops/systemd/`, and the list
001 installs in `deploy/maintenance/host-jobs.json`. Every function that depends on time takes
it as an argument. Missing data never closes a finding or lengthens a deadline.

## Release gates and host runs

```
python3 -m unittest discover -s tests/release -p 'test_*.py'
REPLICA_NAME=b005 tests/maintenance/host/run-t027.sh
```

The release gate tests (`tests/release/test_scan_gate.py`, `test_licence_gate.py`, `test_ledger.py`,
`test_inventory.py`) use synthetic inputs and one bad fixture per failure. `test_inventory.py` also
fails when `tools/release/scan-inventory.json` no longer matches the tracked compose files and
Dockerfiles; run `python3 tools/release/inventory.py` after changing one. The backup host run
(`tests/maintenance/host/run-t027.sh`) streams the recovery code into a disposable test VM and runs
it with synthetic data only. Its evidence goes to `evidence/maintenance/t027-<replica>-<stamp>/`.
See [release gates](https://github.com/cyber-aus-wg/openwaf/blob/main/docs/maintenance/release-gates.md) for what each check blocks.
