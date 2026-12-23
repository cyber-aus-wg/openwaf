# 006 · Setup wizard and configuration API · Implementation plan

[Registration and Essential Eight](../006-007-integration.md) · [Wireframes and screen contracts](wireframes.md) · [Service contract](contract.md) · [Requirements](spec.md) · [Additional principles](constitution-part.md) · [Tasks](tasks.md)

## Technical context and order

Use .NET 10, the repository MudBlazor pin and existing Blazor WASM theme. Place contracts under `src/CyberAus.OpenWAF/Setup/` in the product namespace, private services and Minimal API in `src/CyberAus.OpenWAF.Api/` and views in `src/CyberAus.OpenWAF.Web/`. Use noun class names and verb phrases for methods. Add tests to the existing CyberAus.OpenWAF.Tests and CyberAus.OpenWAF.BrowserTests projects. Use an isolated test host excluded from release.

1. Freeze valid and invalid fixtures, serialization, validation and safe persistence first.
2. Implement each view model and its card independently with a fake client. After contracts go green, services may proceed concurrently on disjoint files. Verify service calls before exposing each API operation.
3. After every view passes alone, connect the coordinator, history and drawer. Integrate the real private API last. Run against an isolated signed candidate and a controlled HTTPS test application.
4. Regress the static catalogue and Hugo site with the API offline. Check activation and recovery across container restarts.

The separate API is justified by the need to protect signing, authorisation and durable operation state. Keep the web app free of system privileges.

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
