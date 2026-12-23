# Constitution amendment for 008 rule updates

**Applied as constitution 3.0.0 on 2026-12-23**, on the repository owner's
instruction to register [008](../specs/008-rule-updates/spec.md) with the
constitution. No independent review is recorded. Nothing is implemented.

## Changes

- **III:** rule updates fetch only from approved official sources over a
  declared outbound path, or from offline media. An upstream signature grants no
  release authority. The updater holds no signing key and no control over the
  gateway, host or Docker.
- **X:** configuration changes are made through the private setup **and
  rule-update** functions, and approved host tools.
- **Addenda:** adds the [008 principles](../specs/008-rule-updates/constitution-part.md).

MAJOR, because X's rule that only the setup functions change configuration is
redefined. 005 still owns release decisions and activation.

## Requirements and negative tests

FR-008-04, FR-008-07, FR-008-09 and FR-008-12 with cases RULE-04, RULE-07,
RULE-09 and RULE-12. All are planned; none has been executed.

## Open before the outbound path is enabled

Exact source and redirect destinations, signer rollover, resource bounds, the
005 approval delivery path and the notification destination
([plan](../specs/008-rule-updates/plan.md)).

## Approval

| Role | Decision | Date |
| --- | --- | --- |
| Repository owner and owner of every affected interface | Accepted (Q4 of review.md) | 2026-12-23 |
| Independent reviewer | Not required by Governance; none performed | |
