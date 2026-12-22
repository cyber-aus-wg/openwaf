# 001 · Appliance installation and isolation · Constitution addendum

OpenWAF · 21 December 2026 · Platform engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

These principles apply within `specs/001-appliance/` and its implementation. Apply them together with the repository rules. Record a conflict before changing a boundary.

## 001.1 · Permitted paths

Only approved paths exist. Test host input and forwarded container traffic separately on each configured IP family.

## 001.2 · Host custody

No process inside a public or management container may administer the host, mount its runtime socket or choose a release.

## 001.3 · Observed readiness

A declared image is an expectation. Readiness requires observed identity, network restrictions and a verified enforcing policy.

## 001.4 · Execution evidence

A missing observation is a gap. Runtime execution decisions require actual allow and deny evidence.

## Ownership

Assign one maintainer to root composition. 005 may request a new revision through the host interface. Only 001 may change the root bindings.

Changes to any of these principles require a recorded design decision, corresponding requirement and negative test, and review by the affected interface owner. Recheck the [plan](plan.md) and [acceptance criteria](spec.md) before integration.
