# 003 · Wave 0 contract confirmation

Confirmed by the repository owner, Maryanne Lynch, on 2026-12-25 (task T001).
This record states what was confirmed, the versions in force and the
assumptions that remain open. Under constitution 5.0.0 (amendment
`design/constitution-amendment-review-gate.md`, 2026-12-24) no separate
independent-review gate blocks a task; the owner's confirmation completes
T001, and the whole product is subject to review after development.

## What was confirmed

- The Wave 0 shared contracts (sixteen schemas at version 1.0.0, `schemas/`,
  validated by `tools/contracts.py`) are the contract 003 builds against.
- The read-only WebAssembly client uses the root shared assembly and local
  guides; private NGINX, Authelia and each native interface enforce access.
  No custom API is required for the portal.
- The owner of all roles named in `specs/blocker-resolutions.md` (identity
  administrator, site access owner, endpoint owner, artwork owner) is the
  repository owner until a real site names others.

## Versions in force

| Interface | Version | Direction | State |
| --- | --- | --- | --- |
| Inventory (`asset`) | 1.0.0 | consumes from 001 | Stand-in fixtures |
| `portal-entry` | 1.0.0 | provides | Real builder output, validated by C# and Python |
| Compose fragment | n/a | provides to 001 | Passes `compose_policy.py`; integrated |
| Publication directory, `revoked.json` | n/a | provides to 005 | Not consumed yet |
| Grafana sign-in | n/a | with 004 | Withheld until revocation is shown to end a Grafana session |

## Assumptions and open items

- 001 supplies observed inventory, network bindings and host state; 004
  provides Grafana and collector integration; 005 stages and restores the
  matching portal with current revocations. Stand-ins are used until each
  consumer is ready.
- The artwork owner supplies the final square PNG; the current
  `artwork/logo.png` is not yet recorded as final.
- Contract changes go through the integration owner (`CONTRIBUTING.md`,
  "Contract changes").

## Evidence this record rests on

- `tools/test.sh contracts` — the shared validator and example tests pass.
- `tools/test.sh administration` — us1, us2, us3, access-coverage and
  access suites pass on the tree as of 2026-12-24; xUnit 265 of 265.
- Fixtures: `tests/administration/fixtures/valid/` and `invalid/`, per T002/T003.
