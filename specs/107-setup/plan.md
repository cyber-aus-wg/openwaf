# 107 · Setup API and operator sequence · Implementation plan

**MVP · 25 December 2026 · Planned**

**Requires** · [103 · Private sign-in and grants](../103-identity/spec.md), [106 · Host isolation and activation](../106-host/spec.md)

## Technical context

**Responsibility** · Private Minimal API, setup ViewModels, components and sequence.

**Reuse first** · src/CyberAus.OpenWAF.Api/SetupApi.cs, src/CyberAus.OpenWAF.Web/ViewModels/Setup/, Components/Setup/, specs/006-wizard/contract.md and wireframes.md. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/006-wizard/api/, tests/006-wizard/browser/, tests/006-wizard/live/. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Compile the API against Services. Use only safe projections and the typed HTTP client in WASM. Exercise real activation with isolated private identity and fixture-backed trust.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). Existing wire layouts remain authoritative. Connected browser acceptance uses approved values. Unavailable methods stay unavailable.

**Consumers** · [108 · Compiled installer and appliance assembly](../108-installer/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Connect the private operations

Reference Services from Api and retain the supported routes. Test and connect the missing POST draft connection, certificate and validate operations. Enforce the approved address and port at connection time, including a hostname after resolution. Refuse redirects outside the approved destination and bound all waits and certificate imports. Verify TLS and certificate references without returning key bytes. Enforce If-Match and CSRF, return 412 for version conflict and 409 for changed idempotency content. Return 202 with the operation location on submission. Preserve stable field issues, safe unavailable errors and audit correlation.

**Evidence** · Run in-process HTTP assertions for call order and real private stack tests for current sessions, rejection and recovery. Confirm 400, 401, 403, 422 and 503 outcomes at their respective boundaries. Verify the actor is derived at the destination.

**Original scope** · 006-T043–T044.

### US2 · Reuse the wizard cards

Characterise every existing ViewModel method in xUnit before modifying its component. Retain the supported settings and separate private and public trust. Recheck signed defaults and bounds. Keep rate, burst and exception fields unavailable under site 1.0.0. Explain ORIGIN_NOT_APPROVED on Website, Review and Verification. Only the operator can update the network matrix outside the wizard. Test review masking, cancellation, retry and observed completion. Mount each Razor view independently with the existing deterministic client.

**Evidence** · Run isolated Chromium at 390 and 1280 CSS pixels. Confirm actual field updates and disabled actions, no secrets in browser persistence and no activation on a validation-only action.

**Original scope** · 006-T008–T040.

### US3 · Complete the private sequence

Test SetupViewModel guards before wiring the responsive sequence page. Reuse the tested cards and typed API client. Support deep links, back and forward, save and exit, edits and subsequent websites. Invalidate only dependent checks. Preserve pending state until operation and served revision agree.

**Evidence** · Run the published WASM and API on a disposable stack through Website and the rest of the sequence. Confirm one submit, subsequent polling and the independent final observation. Leave full responsive and guide acceptance to 114.

**Original scope** · 006-T046–T048.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh administration wizard
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | A draft is never active state. Rebase is explicit. All configuration operations require current destination authority. Every browser check is advisory. |
| IV · reuse | Compile the API against Services. Use only safe projections and the typed HTTP client in WASM. Exercise real activation with isolated private identity and fixture-backed trust. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Private API contract, eight isolated card results and evidence from one connected sequence. Record the commands and observations in `handoff-107.md` when implementation starts.
