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
