# Tests

## Commands that run today

```bash
python3 tools/verify_repository.py
python3 -m unittest discover -s tests/repository -p 'test_*.py'
```

CI runs the same two commands.

## What a pass means

These are structural checks of files, links, identifiers, the control matrix and
the ignore rules. They are **not** appliance verification. No gateway, identity,
monitoring or recovery behaviour has been tested.

Baselines held by the checker: 47 original P0 and P1 test families, counted from
the feature case tables, separate from supplemental feature checks and control
work-order tests; 107 statements, 30 work orders, 58 Enterprise IT actions and
19 ISM records. Change a baseline only with a recorded design change, in the
same commit as the checker.

## Future suites

| Folder | Owner |
| --- | --- |
| `tests/appliance/` | 001 |
| `tests/protection/` | 002 |
| `tests/verification/` | Independent verifier, coordinated with 002 |
| `tests/administration/` | 003 |
| `tests/monitoring/` | 004 |
| `tests/maintenance/`, `tests/release/` | 005 |

Folders are created when they have content. Shared examples are catalogued in
[fixtures](fixtures/README.md).
