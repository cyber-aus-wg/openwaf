# Shared synthetic fixtures

The shared examples. Each contract folder holds `v1/valid/`, `v1/invalid/` and
`v1/expected.json`, which states the reason code for every example. Run them
with `tools/test.sh contracts`. Producers and consumers must pass
the same examples. Base deployment name: `fixture-a`.

| Example | Producer | Consumers | Valid outcome | Failure example |
| --- | --- | --- | --- | --- |
| Deployment and path permissions | 001 | 002, 003, 005 | Declared paths match observation | Unexpected binding |
| Inventory, optional component present and absent | 001 | 003, 005 | Each managed component listed once | Duplicate ID or changed digest |
| Site with approved revision A and candidate B | 002 | 001, 003, 005 | Approved revision is active | Stale edit or mismatched origin trust is rejected |
| Read-only active-revision check | 002 | 005 | Reports the effective digest | Expected revision no longer matches |
| Ordinary and privileged identities | 003 | 002, 004 | Only the privileged identity administers | Ordinary identity reaches a management route |
| Expired grant | 003 | 004, 005 | Access is refused and recorded | Restore revives the grant |
| Correlated decision and change events | 002, 003 | 004 | Records join by request and event ID | Missing, late, duplicate or incompatible version |
| Origin receipts | Independent verifier with 002 | 002, 004, 005 | One receipt per allowed write, none for a denial | Incomplete window reported as inconclusive |
| Two release manifests | 005 | 001, 003 | Installed identities match one manifest | Altered digest or wrong platform |
| Incompatible versions of each contract | Each producer | Each consumer | Rejected with a reason | Silently accepted |
| Valid and invalid policy | 002 | 001, 003, 004, 005 | Valid bundle is accepted with its digest | Invalid bundle is rejected and the active policy is unchanged |
| Activation request and result | 001 | 004, 006 | One typed request, one consistent outcome | Stale, malformed or contradictory document |
| Recovery set | 005 | All | Complete, aligned set restores with current revocations | Incomplete member or stale revocation list |
| Setup draft | 006 | 007 | Typed draft with a matching content digest and last step is accepted | Secret, invalid host or port, unsupported challenge, repeated key, tampered content |

## Coverage of the planned fixture set

| Planned fixture | Catalogue row | Folder |
| --- | --- | --- |
| Deployment | Deployment and path permissions | [deployment](deployment/v1/expected.json) |
| Inventory and inventory variation | Inventory, optional component present and absent | [asset](asset/v1/expected.json) |
| Site | Site with approved revision A and candidate B | [site](site/v1/expected.json) |
| Policy and invalid policy | Valid and invalid policy | [waf-policy](waf-policy/v1/expected.json) |
| Administrator and ordinary user | Ordinary and privileged identities | [access-grant](access-grant/v1/expected.json) |
| Expired grant | Expired grant | [access-grant](access-grant/v1/expected.json) |
| Security events | Correlated decision and change events; origin receipts | [event](event/v1/expected.json) |
| Release A and Release B | Two release manifests | [release-manifest](release-manifest/v1/expected.json) |
| Recovery set | Recovery set | [recovery-set](recovery-set/v1/expected.json) |

## Layout

Shared examples live in `tests/fixtures/<contract>/v<major>/`. They change only
as their own change, with consumer agreement, like the
[contracts](../../schemas/README.md) they exercise.

Feature-local fixtures stay in the feature's own suite, for example
`tests/appliance/fixtures/valid/`. A feature may copy a shared example to extend
it locally; it may not edit the shared one as a side effect.
