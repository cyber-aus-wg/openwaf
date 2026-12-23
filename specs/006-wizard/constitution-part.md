# 006 · Setup wizard and configuration API · Additional principles

Adopted with constitution 2.0.0. No existing obligation is waived.

[Registration and Essential Eight](../006-007-integration.md) · [Wireframes and screen contracts](wireframes.md) · [Service contract](contract.md)

1. The catalogue works independently with no mutation authority. Setup and its API use private routes. Every destination verifies identity, role, resource and freshness.
2. A saved draft conveys no authority to publish. One explicit action applies one checked revision. Stale or indeterminate operations require reconciliation.
3. Credentials and private keys remain outside browser persistence, snapshots, exports and draft records. Never infer public trust from local TLS.
4. Tests for contracts precede implementation. Every view model and card must work independently before navigation is assembled.
