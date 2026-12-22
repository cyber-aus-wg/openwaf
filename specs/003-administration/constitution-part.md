# 003 · Secure administration and documentation · Constitution addendum

OpenWAF · 21 December 2026 · Management and identity engineer · [Repository instructions](../../AGENTS.md) · [Acceptance](../acceptance.md)

These principles apply within `specs/003-administration/` and its implementation. Apply them together with the repository rules. Record a conflict before changing a boundary.

## 003.1 · Destination authorisation

A visible link conveys no authority. Check every permitted destination and each privileged action at the enforcement point.

## 003.2 · Revocation

Current revocations override older releases and restored menus. Failure of the identity service closes protected pages.

## 003.3 · Content integrity

The menu and documentation derive from verified inventory. Never expose secrets, raw configuration or a privileged discovery interface.

## 003.4 · Independent recovery

Guide access survives WebAssembly failure. Independent recovery remains possible when the entire appliance is offline.

## Ownership

Use the read-only WebAssembly client with the root shared assembly and local guides. Private NGINX, Authelia and each native interface enforce access. No custom API is required.

Changes to any of these principles require a recorded design decision, corresponding requirement and negative test, and review by the affected interface owner. Recheck the [plan](plan.md) and [acceptance criteria](spec.md) before integration.
