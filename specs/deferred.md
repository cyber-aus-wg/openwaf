# Decisions held outside the release

The [recorded Q8 decision](../design/owner-decisions-2026-12-23.md) keeps management NGINX and the approved Grafana coverage in place. The portal owner 114 keeps both alternatives here outside the active graph. Neither hold is an implementation gate. No feature may remove a capability or weaken an existing test to close a hold.

## HOLD-CON-12

Deferred (review.md Q8a, 2026-12-23; not in the first release). Offer one private management runtime serving prepublished Blazor WASM, generated guides, setup and the Minimal API through Kestrel only after the required architecture decision and parity proof.

**Source scope** · 009-T034–T037.

**Re-entry** · Require an explicit topology decision and an amended service inventory before scheduling implementation. Preserve this parity test.

Deferred (FR-009-12). Test management routing, identity checks, trusted headers, claims, CSRF, TLS, certificate renewal, static fallback and outage behaviour before and after cutover. No public administration route. API and docs errors cannot fall through to the SPA. The catalogue remains read-only. Preserve independent recovery instructions.

## HOLD-CON-14

Deferred (review.md Q8a, 2026-12-23; not in the first release). Keep rsyslog and Prometheus where required. Make Grafana optional only with approved coverage of required dashboard workflows and private access.

**Source scope** · 009-T041–T042.

**Re-entry** · Require an explicit topology decision and an amended service inventory before scheduling implementation. Preserve this parity test.

Deferred (FR-009-14). Enable and omit Grafana on eligible stacks. Test unavailable identity, stale metrics and direct access without a grant. No public or anonymous dashboard. Missing observability remains explicit. Required alerting and evidence persist with the optional UI absent.

Provider support and community reporting remain outside every variant. The licence and distribution review remains required for pilot. Keep any unresolved external inputs visible, including platform proof, signer confirmation and commissioning limits.
