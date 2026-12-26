# 005 · Wave 0 contract confirmation

Confirmed by the repository owner, Maryanne Lynch, on 2026-12-25 (task T001).
This record states what was confirmed, the versions in force and the
assumptions that remain open. Under constitution 5.0.0 (amendment
`design/constitution-amendment-review-gate.md`, 2026-12-24) no separate
independent-review gate blocks a task; the owner's confirmation completes
T001, and the whole product is subject to review after development.

## What was confirmed

- The Wave 0 shared contracts (sixteen schemas at version 1.0.0, `schemas/`,
  validated by `tools/contracts.py`) are the contract 005 builds against.
  The release contract is `release-manifest` 1.0.0; the recovery contract
  is `recovery-set` 1.0.0.
- 005 uses the 001 installation operation, 002 validation, 003 identity
  state, guide and portal hashes, and 004 source and restore observations.
  Stand-ins are used until each producer is ready; 005 requests a new
  contract revision through the host interface only.
- The owner of all roles named in `specs/blocker-resolutions.md` (release
  owner, vulnerability manager, backup custodian, independent backup
  custodian) is the repository owner until a real site names others.
  Signing authority for development is a test signer generated at run
  time; production promotion stays gated on a recorded production
  fingerprint.

## Versions in force

| Interface | Version | Direction | State |
| --- | --- | --- | --- |
| `release-manifest` | 1.0.0 | provides | Real schema, shared decision function |
| `recovery-set` | 1.0.0 | provides | Real export manifest |
| `asset` (inventory) | 1.0.0 | consumes from 001 | Stand-in fixtures |
| `policy-validation` | 1.0.0 | consumes from 002 | Real producer, not yet consumed |
| Portal hashes / revocations | n/a | consumes from 003 | Not consumed yet |
| Update / recovery / scan status | n/a | consumes from 004 | Not consumed yet |

## Assumptions and open items

- 005 uses site trust roots and a separately administered recovery worker.
- Release owner verification of signing authorities, expiry and revocation
  sources, exact supported builds and platforms before promotion is a
  commissioning duty; the customer approves maintenance and reboot
  windows, backup schedule, custody, retention and recovery objectives.
- Contract changes go through the integration owner (`CONTRIBUTING.md`,
  "Contract changes").

## Evidence this record rests on

- `tools/test.sh contracts` — the shared validator and example tests pass.
- `tools/test.sh maintenance` — us1, us2, us3, us4, activation, timers and
  release suites pass on the tree as of 2026-12-24.
- Fixtures: `tests/maintenance/fixtures/valid/` and `invalid/`, per T002/T003.
