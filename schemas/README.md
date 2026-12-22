# Schemas

Shared contracts exchanged between features. **No contract is defined yet.**
This page is the catalogue to agree in Wave 0; it is not a passing contract
test. See [shared acceptance](../specs/acceptance.md) for the rules each
contract must enforce and the [fixture catalogue](../tests/fixtures/README.md)
for the matching examples.

## Contract catalogue

| Contract | Owner | Consumers | Target named in the specifications | Status |
| --- | --- | --- | --- | --- |
| Deployment configuration | 001 | 002, 003, 004, 005 | None named | Undefined |
| Installed component inventory | 001 | 003, 004, 005 | `schemas/asset.schema.json` | Undefined |
| Network communications matrix | 001 | All | PATH table in shared acceptance (prose only) | Undefined as a file |
| Protected site configuration | 002 | 001, 003, 005 | None named | Undefined |
| WAF policy definition | 002 | 003, 004, 005 | `policies/gateway/` | Undefined |
| Policy validation result | 002 | 001, 005 | None named | Undefined |
| Administrative access grant | 003 | 004, 005 | `config/grants.schema.json` | Undefined |
| Portal application entry | 003 | All | `portal/schema/` | Undefined |
| Security event | 004 | All | `schemas/event.schema.json` | Undefined |
| Release manifest | 005 | 001, 002, 003, 004 | `schemas/release-manifest.schema.json` | Undefined |
| Recovery set | 005 | All | `schemas/recovery-set.json` | Undefined |
| Verification result | Independent verification | All | None named | Undefined |

Two contracts have targets outside this folder (`config/`, `portal/schema/`).
Decide during agreement whether every shared contract lives here.

## What "defined" means

A contract is defined when all of these exist and its consumers have accepted
them:

1. A versioned definition, with the version carried in each document.
2. Required and optional properties. Undeclared properties are rejected.
3. Validation rules, including those a schema cannot express (uniqueness,
   expiry, digest agreement, expected active revision).
4. A valid example and an invalid example under `tests/fixtures/`.
5. Expected behaviour for each example, written independently of the producer.
6. Compatibility requirements: an unrecognised version is rejected with a reason.
7. A producer test and a consumer test that pass the same examples.

Prefer plain versioned files. Do not add a runtime service only to exchange
configuration.

## Changing a contract

The owner proposes; every listed consumer agrees before merge. Changes land on
the integration branch first, then feature branches rebase. A feature never
edits another owner's contract in its own branch.
