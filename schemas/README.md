# Schemas

Shared contracts exchanged between features. All sixteen are **drafted** at
version 1.0.0, with a shared validator (`tools/contracts.py`), examples and a
passing example test. None is **defined** in the sense below: no producer or
consumer exists yet, so items 6 and 7 are open. See [shared acceptance](../specs/acceptance.md) for the rules each
contract must enforce and the [fixture catalogue](../tests/fixtures/README.md)
for the matching examples.

## Contract catalogue

| Contract | Owner | Consumers | Definition | Status |
| --- | --- | --- | --- | --- |
| Deployment configuration | 001 | 002, 003, 004, 005 | [`deployment.schema.json`](deployment.schema.json) | Drafted |
| Installed component inventory | 001 | 003, 004, 005 | [`asset.schema.json`](asset.schema.json) | Drafted |
| Network communications matrix | 001 | All | [`network-matrix.schema.json`](network-matrix.schema.json) | Drafted |
| Protected site configuration | 002 | 001, 003, 005 | [`site.schema.json`](site.schema.json) | Drafted |
| WAF policy definition | 002 | 003, 004, 005 | [`waf-policy.schema.json`](waf-policy.schema.json) | Drafted |
| Policy validation result | 002 | 001, 005 | [`policy-validation.schema.json`](policy-validation.schema.json) | Drafted |
| Administrative access grant | 003 | 004, 005 | [`access-grant.schema.json`](access-grant.schema.json) | Drafted |
| Portal application entry | 003 | All | [`portal-entry.schema.json`](portal-entry.schema.json) | Drafted |
| Security event | 004 | All | [`event.schema.json`](event.schema.json) | Drafted |
| Release manifest | 005 | 001, 002, 003, 004 | [`release-manifest.schema.json`](release-manifest.schema.json) | Drafted |
| Recovery set | 005 | All | [`recovery-set.json`](recovery-set.json) | Drafted |
| Site activation request | 001 | 006 | [`activation-request.schema.json`](activation-request.schema.json) | Drafted; accepted by the owner for 002 and 006 on 2026-12-23 |
| Site activation status | 001 | 006 | [`activation-status.schema.json`](activation-status.schema.json) | Drafted on the owner's acceptance of recommendation R4, 2026-12-23 |
| Site activation result | 001 | 004, 006 | [`activation-result.schema.json`](activation-result.schema.json) | Drafted; accepted by the owner for 004 and 006 on 2026-12-23 |
| Verification result | Independent verification | All | [`verification-result.schema.json`](verification-result.schema.json) | Drafted |
| Setup draft | 006 | 007 | [`setup-draft.schema.json`](setup-draft.schema.json) | Drafted; producer 006 (examples match its copy), 007 importer not built |

The specifications name `config/grants.schema.json` and `portal/schema/` for two
of these. The drafts live here so that all consumers share one place; 003 may
revise that choice before it accepts them.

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

The owner proposes; every listed consumer agrees before merge. A contract change is
its own change, never a side effect of work on another feature.
