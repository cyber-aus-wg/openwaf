# 002 · Web application protection · Constitution addendum

OpenWAF · 21 December 2026 · Gateway engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

These principles apply within `specs/002-protection/` and its implementation. Apply them together with the repository rules. Record a conflict before changing a boundary.

## 002.1 · Site integrity

Bind hostname, origin identity and policy as one reviewed change. No unknown host may inherit another site.

## 002.2 · Enforcement

An enforcing route has no uninspected fallback. Detection-only runs belong in the replica.

## 002.3 · Transaction integrity

A decision, a dispatch and an origin receipt are three separate facts. A refusal requires attributable, complete evidence.

## 002.4 · Independent proof

The synthetic marker exercises the enforcement path. Measure the shipped rules separately.

## Ownership

Keep site and policy validation under one owner. Use the packaged module and image. The independent verifier owns expectations and final adjudication.

Changes to any of these principles require a recorded design decision, corresponding requirement and negative test, and review by the affected interface owner. Recheck the [plan](plan.md) and [acceptance criteria](spec.md) before integration.
