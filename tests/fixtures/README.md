# Shared synthetic fixtures

A catalogue of examples to agree in Wave 0. **No fixture or schema exists yet**,
so nothing here is a passing contract test. Producers and consumers must pass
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
| Recovery set | 005 | All | Complete, aligned set restores with current revocations | Incomplete member or stale revocation list |

## Coverage of the planned fixture set

| Planned fixture | Catalogue row | Exists |
| --- | --- | --- |
| Deployment | Deployment and path permissions | No |
| Inventory and inventory variation | Inventory, optional component present and absent | No |
| Site | Site with approved revision A and candidate B | No |
| Policy and invalid policy | Valid and invalid policy | No |
| Administrator and ordinary user | Ordinary and privileged identities | No |
| Expired grant | Expired grant | No |
| Security events | Correlated decision and change events; origin receipts | No |
| Release A and Release B | Two release manifests | No |
| Recovery set | Recovery set | No |

## Layout once agreed

Shared examples live in `tests/fixtures/<contract>/v<version>/valid/` and
`.../invalid/`, each with a short statement of the expected outcome written
independently of the producer. Shared examples change only through the
integration branch, with consumer agreement, like the
[contracts](../../schemas/README.md) they exercise.

Feature-local fixtures stay in the feature's own suite, for example
`tests/appliance/fixtures/valid/`. A feature may copy a shared example to extend
it locally; it may not edit the shared one in its branch.
