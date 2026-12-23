# Constitution amendment for 009 consolidation

**Applied as constitution 3.1.0 on 2026-12-23**, on the repository owner's
instruction to register [009](../specs/009-consolidation/spec.md) with the
constitution. No independent review is recorded. Nothing is implemented.

## Changes

- **Addenda:** adds the [009 principles](../specs/009-consolidation/constitution-part.md),
  including that no source or build toolchain enters a build context or shipped
  layer. Recipes that build inside Docker or mount source at run time do not yet
  meet this.

MINOR, because a feature addendum is added and no existing rule changes.

## Not decided

The private NGINX route and the required observation stack stay as the
constitution states them. Replacing management NGINX (FR-009-12) or making
Grafana optional (FR-009-14) needs a further recorded decision.

## Requirements and negative tests

FR-009-03 and FR-009-04 with cases CON-03 and CON-04. Both are planned; neither
has been executed.

## Approval

| Role | Decision | Date |
| --- | --- | --- |
| Repository owner and owner of every affected interface | Accepted (Q4 of review.md) | 2026-12-23 |
| Independent reviewer | Not required by Governance; none performed | |
