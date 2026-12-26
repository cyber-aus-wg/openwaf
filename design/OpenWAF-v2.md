# OpenWAF · Compiled appliance design amendment

**Decision date** · 25 December 2026. This amendment replaces the feature decomposition and execution order of the [original design](OpenWAF-design.md). It preserves product intent, the two host responsibility profiles, application behaviour, control baseline, named interfaces, approved topology and existing [owner decisions](owner-decisions-2026-12-23.md). The new decomposition is the [active feature index](../specs/README.md).

## Architectural rule

A provider publishes a tested contract before any consumer needs it. A later test joins real outputs without becoming a prerequisite of the provider. Runtime communication may go both ways. Package references and delivery dependencies remain acyclic.

```mermaid
flowchart TD
    F["100 Foundation"] --> S["101 Operations"]
    F --> G["102 Gateway"]
    F --> I["103 Identity"]
    F --> E["104 Events"]
    F --> R["105 Recovery"]
    S --> H["106 Host"]
    G --> H
    H --> W["107 Setup"]
    I --> W
    E --> A["108 Installer"]
    R --> A
    W --> A
    A --> M["109 MVP proof"]
    M --> N["110 Inventory"]
    N --> C["111 Assurance"]
    N --> U["112 Maintenance"]
    C --> L["113 Rules"]
    U --> L
    L --> P["114 Portal"]
    P --> V["115 Distribution"]
    V --> T["116 Integration"]
    T --> Z["117 Release"]
```

## Project reference direction

| Project under src/ | References and responsibility |
| --- | --- |
| CyberAus.OpenWAF | Existing portable data, enums and executable validation. No dependency on Services, infrastructure or hosts. |
| CyberAus.OpenWAF.Services | Existing application services and ports. References root only among product assemblies. Remaining operational decisions leave the root once compatibility is established. |
| CyberAus.OpenWAF.Infrastructure | Planned concrete adapters referencing service ports and models. Create for real provider reuse. Keep privileged providers physically out of the private API and browser. A host-only provider can live directly in Host. |
| CyberAus.OpenWAF.Host | Planned compiled .NET worker for real host events and activation. Composes host adapters and services. No runtime socket crosses into an application container. |
| CyberAus.OpenWAF.Installer | Planned compiled installer. Composes services and host-safe providers. Invokes approved native tools through bounded typed arguments. Never references the API or CLI executable. |
| CyberAus.OpenWAF.Cli | Existing CLI. Keep published name openwaf. Compose Services and only the adapters appropriate to the caller. Systemd schedules one-shot jobs here. |
| CyberAus.OpenWAF.Api | Existing private Minimal API. Add the Services reference where currently only the root is referenced. Use narrow unprivileged adapters. The host is reached through the dedicated request volume. |
| CyberAus.OpenWAF.Web | Existing Blazor WASM references the root. Uses HTTP for server operations. No assembly reference to Api, Services or Infrastructure. |
| CyberAus.OpenWAF.Telemetry | Existing compiled executable. One binary, isolated adapter and exporter modes with separate identities, state paths and authority. No control-plane access. |

Keep CyberAus.OpenWAF.slnx and the existing tests under tests/administration and tests/006-wizard. Add tests/CyberAus.OpenWAF.IntegrationTests only where real cross-process testing lacks a suitable host. Check dependencies from actual project references and published artefacts. Do not generate empty projects to satisfy the diagram.

## Migration by observable equivalence

| Existing implementation | Destination | Required proof |
| --- | --- | --- |
| Python schema readers and domain projections | 100 root models and fixtures | Same accepted and rejected data, unknown version, serialisation and diagnostics |
| SetupActivation and FileActivationHost | 101 Services and adapter, 106 host, 107 private API | Save, conflict, replay, partial observation and restart with one effective change |
| Gateway site, TLS and policy generation | 102 C# decision and renderer, native NGINX and CRS | Same routing and origin effects, denied candidate keeps prior revision |
| Grant scripts and producer adapters | 103 scoped checks, 104 compiled telemetry | Current session and revocation behaviour, exact redacted events and enforced role isolation |
| Recovery tooling and backup jobs | 105 compiled use cases and restic | Consistent cut and staging, real restore at 109 |
| request_service.py and appliance_activator.py | 106 Host and installer-owned systemd activation | Current grants, interruption, refusal, restored inventory and coherent terminal status |
| Missing website, certificate and validation calls | 107 private API and existing ViewModels | An actual authorised operator can progress beyond Website and resume |
| install_appliance.py, openwaf_docker.py and image assembly | 108 installer and 115 renderer | Real installed state agrees with independent expectations. No interpreter-dependent OpenWAF runtime commands |
| Inventory, assessment and rule scheduler | 110–113 providers and CLI | Actual running identities, freshness, deadlines, offline parity and no duplicate scheduling |
| Existing WASM, Razor, MudBlazor, Hugo and monitoring configuration | 107 and 114 | Reuse the approved views. Exercise keyboard, roles, offline guides and connected Chromium workflows |
| Hardening and equivalence checks | 102, 109 and 116 xUnit evidence | Known-bad input must fail for the intended cause. The verifier must reject missing data and wrong middle outcomes |

For every port capture original bytes, schema, side effects, call order, cancellation, return codes, ownership and failure behaviour. Compare on independent copies. Intentional corrections require the specific regression and a recorded difference. Never run two privileged writers against one host. Retire a caller only after moving all its unit, CLI, Compose, docs and recovery references. Test rollback to the earlier eligible version using compatible protected state.

Shipped interpreted units covered by this register: `openwaf-process-adapter.service` (`deploy/monitoring/adapter/process_events.py`, grant scripts and producer adapters row) and `openwaf-policy-check.service` (`tools/maintenance/policy/policy.py`, inventory, assessment and rule scheduler row). A shipped unit requiring an interpreter that is not named here or in the rows above is not covered by the transitional clause in constitution Principle XI.

## Foundation and integration boundaries

100 checks the existing packaged image as a prerequisite using its current isolated harness. It does not wait on a new renderer. 101–105 use the agreed examples and test their own real providers. Avoid shared-file conflicts through the integration owner. 106 supplies a checked host channel. 107 uses it and 103 identity. 108 consumes all fragments and installs the selected services. 109 demonstrates the resulting appliance. An existing test result is a reuse lead until matched to the actual inputs.

The foundation owns shared interfaces. Functional coverage of each port follows its feature. For example, basic CLI startup is due at 100, operational grant and journal behaviour at 101, timer entry points at 106 and full CLI/HTTP parity at 113. No fake success is permitted in the interim.

The original execution queues are retired. For historical numbers in the stable product requirements, use the [requirement mapping](../specs/requirement-map.csv) and [control owners](../specs/control-owners.csv). The common implementation conventions and product-specific exceptions are in [the .NET guidance](dotnet-guidance.md).
