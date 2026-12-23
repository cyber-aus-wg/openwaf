# 007 · Docker distribution and installation variants · Implementation plan

[Registration and Essential Eight](../006-007-integration.md) · [Variants and operator flows](variants.md) · [Requirements](spec.md) · [Additional principles](constitution-part.md) · [Tasks](tasks.md)

## Technical context and order

Extend the existing 001 deployment renderer and its schema. Proposed new paths are `deploy/docker/` for templates and sanitised examples, `tests/007-docker/` for independent fixtures and `tools/` for thin release integration. Reuse the established locations where present. Keep runtime docs in the private guide build and publish only sanitised installation guidance in `docs/`.

1. Agree the 006 schema, private route and readiness contract. Core fixtures and rendering can proceed independently after that freeze.
2. Prove a clean Core install first. Then implement Standard and Monitored independently. Full requires both and 005 recovery evidence.
3. Exercise restart, migration, failure and restore on disposable hosts. Integrate real 006 for Standard and Full before release.
4. Produce the four signed bundles from one versioned service definition. Test the downloaded package from an empty directory without source checkout.

Separate rendered manifests allow exact service and port assertions. Shared inputs prevent variant drift. Avoid a permanently privileged management container.

## Constitution check before design and after integration

Proposed checks are pending. Record preflight decisions and repeat with evidence after implementation. Stop on unresolved authority changes.

| Article | Required decision or proof |
| --- | --- |
| I | Record actual observations against independent fixtures. |
| II | Deny stale, incomplete or failed changes and retain last known good. |
| III | Check listeners, identities, mount access and privilege boundaries. |
| IV | Record approval for new code and explicit network paths. Reuse the existing renderer and identity provider. |
| V | Test each protected destination directly with omitted and insufficient authority. |
| VI | Observe each intended failure before the smallest passing change. |
| VII | Require signed artefacts, tested restore and no promotion on incomplete results. |
| VIII | Publish sanitised examples only. Keep private guidance, evidence and demo files out of runtime. |
| IX | Trace the applicable work orders and identify customer responsibilities. |
| X | Give an independent operator local help, a recovery path and access to the read-only catalogue where installed. |


## Complexity tracking

The private write path and distribution variants need the registration review. Do not assume an exception. Use existing services for identity, signing, audit, rollback and updates. NEEDS CLARIFICATION at installation only — approved addresses, trust anchors, site owner, recovery destination and external controls. Reject missing required values. Never discover them by probing arbitrary networks.
