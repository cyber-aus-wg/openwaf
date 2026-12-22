# 005 · Updates, backup and recovery · Constitution addendum

OpenWAF · 21 December 2026 · Release engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

These principles apply within `specs/005-maintenance/` and its implementation. Apply them together with the repository rules. Record a conflict before changing a boundary.

## 005.1 · Release integrity

Identify the entire release by immutable inputs. Revalidate eligibility and active revision before activation and rollback.

## 005.2 · Effective state

Measure effectiveness from running components, kernel and site behaviour. A completed job cannot close a finding by itself.

## 005.3 · Recovery first

Prove recovery and access revocation before enabling unattended mutation. Isolate routes if no verified combination remains.

## 005.4 · Independent approval

Only a clean, tested candidate can be promoted. Preserve original failures and link corrections to a rebuilt candidate.

## Ownership

Use the 001 installation operation, 002 validator, 003 identity and content state and 004 audit format. The recovery custodian and approval reviewer operate independently.

Changes to any of these principles require a recorded design decision, corresponding requirement and negative test, and review by the affected interface owner. Recheck the [plan](plan.md) and [acceptance criteria](spec.md) before integration.
