# 004 · Wave 0 contract confirmation

Confirmed by the repository owner, Maryanne Lynch, on 2026-12-25 (task T001).
This record states what was confirmed, the versions in force and the
assumptions that remain open. Under constitution 5.0.0 (amendment
`design/constitution-amendment-review-gate.md`, 2026-12-24) no separate
independent-review gate blocks a task; the owner's confirmation completes
T001, and the whole product is subject to review after development.

## What was confirmed

- The Wave 0 shared contracts (sixteen schemas at version 1.0.0, `schemas/`,
  validated by `tools/contracts.py`) are the contract 004 builds against.
  The event contract is `event` 1.0.0.
- The customer collector stays separate from the appliance: protected local
  delivery is 004's; customer-side collection, custody and retention are
  the customer's. 004 imports independent observer results read-only.
- The owner of all roles named in `specs/blocker-resolutions.md` (site
  security lead, customer collector custodian, incident coordinator) is
  the repository owner until a real site names others.

## Versions in force

| Interface | Version | Direction | State |
| --- | --- | --- | --- |
| `event` (gateway decisions, identity, privilege, process, execution, release, configuration) | 1.0.0 | consumes from 002, 003, 005 | Real producers, component tests |
| Gateway dispatch and audit files, `gateway-logs` volume | 1.0.0 draft events | consumes from 002 | Real producer, component test |
| `authentication_logs` table, `identity-state` volume, `identity/configuration.yml` | Authelia 4.39 schema, unversioned | consumes from 003, read-only | Real producer, component test |

## Assumptions and open items

- 001 supplies inventory, execution and clock state; 002 supplies decisions;
  003 supplies sign-in and privilege events and Grafana access policy; 005
  supplies update, recovery and scan status.
- Source-specific required fields in the shared schema are not reviewed
  here; the schema is not this feature's to edit.
- Contract changes go through the integration owner (`CONTRIBUTING.md`,
  "Contract changes").

## Evidence this record rests on

- `tools/test.sh contracts` — the shared validator and example tests pass.
- `tools/test.sh monitoring` — us1 (including the access adapter), us2 and
  us3 suites pass on the tree as of 2026-12-24.
- Fixtures: `tests/monitoring/fixtures/valid/` and `invalid/`, per T002/T003.
