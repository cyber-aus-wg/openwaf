# 004 · Monitoring and incident response · Constitution addendum

OpenWAF · 21 December 2026 · Security operations engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

These principles apply within `specs/004-monitoring/` and its implementation. Apply them together with the repository rules. Record a conflict before changing a boundary.

## 004.1 · Independent evidence

Keep gateway dispatch, origin receipt, collector receipt and independent enforcement observations distinct. A health response cannot assert enforcement.

## 004.2 · Data minimisation

Export only approved fields. Treat matched data, identifiers, URL parameters and diagnostic material as potentially sensitive.

## 004.3 · Continuity

Collector, dashboard and identity failures must leave customer protection and local audit operating. Bound buffering without hiding loss.

## Ownership

Keep the customer collector separate from the dashboard and the public request path. Publish a projection for other features without giving those features write access to the evidence.

Changes to any of these principles require a recorded design decision, corresponding requirement and negative test, and review by the affected interface owner. Recheck the [plan](plan.md) and [acceptance criteria](spec.md) before integration.
