# Tests

## Commands that run today

```bash
python3 -m pip install -r tests/requirements.txt   # once, in a virtual environment
tools/test.sh                                      # all suites
tools/test.sh repository contracts                 # without Docker
```

| Suite | Checks | Needs |
| --- | --- | --- |
| `repository` | Files, links, identifiers, control matrix, ignore rules | Python, Git |
| `contracts` | Every shared example gets its stated verdict | `jsonschema` |
| `appliance` | 001 inventory, host evidence and composition logic | `jsonschema` |
| `branding` | Theme and logo WCAG contrast (proposed values, not a rendered portal) | Python |
| `gateway` | [The packaged gateway image](protection/packaged/README.md) | Docker, OpenSSL |

CI runs `tools/test.sh`.

## What a pass means

The `repository` and `contracts` suites are structural. The `gateway` suite
exercises the upstream image in a disposable project. None is **appliance**
verification: no OpenWAF gateway, identity, monitoring or recovery behaviour has
been built or tested.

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
| `tests/006-wizard/` | 006 |
| `tests/007-docker/` | 007 |

Folders are created when they have content. Shared examples are catalogued in
[fixtures](fixtures/README.md).
