# 114 · Operator portal, guides and dashboards · Implementation plan

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [113 · Rule lifecycle and transport parity](../113-rules/spec.md)

## Technical context

**Responsibility** · Blazor, local guides, private administration and alert presentation.

**Reuse first** · src/CyberAus.OpenWAF.Web/, portal/, deploy/management/, deploy/monitoring/, specs/006-wizard/wireframes.md. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/administration/CyberAus.OpenWAF.BrowserTests/, tests/006-wizard/browser/ and tests/monitoring/. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Reuse the existing MudBlazor theme, generated static guides, test browser hosts and dashboard provisioning. Keep generated guide assets separate from public Pages.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). One author for each UI area. No new management runtime or optional dashboard topology is authorised by this feature.

**Consumers** · [115 · Installation variants and migration](../115-distribution/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Present the actual inventory and recovery guides

Preserve the read-only catalogue and Hugo guides, inventory-derived entries, existing theme and four walkthroughs. Cover TASK-PORT-01 through TASK-PORT-06. Validate content using a compiled build command. Keep recovery notes outside the appliance. Test ViewModel methods before the components and the rendered pages.

**Evidence** · Verify PORT-01 through PORT-07 with the correct role and an independent operator. Check offline access, revoked links, no secrets in generated output and recovery with the gateway or WASM stopped.

**Original scope** · 001-T034, 002-T023, 003-T010–T013, 003-T015–T017, 003-T049, 004-T033, 005-T049.

### US2 · Complete setup and rule management

Reuse 107 cards and 113 private operations. Bind the timeline, settings, manual import, eligibility explanations, review, retry and eligible recovery through tested ViewModels. Exercise each component before the page. Retain accessible help and keyboard navigation.

**Evidence** · Use Playwright Chromium at 320, 390, 599, 600, 959, 960, 1279, 1280 and 1920 CSS px, both themes, long labels and 200% zoom. Observe connected outcomes, focus, history, pending state and redacted exports.

**Original scope** · 006-T049–T052, 008-T034–T037.

### US3 · Expose only approved monitoring views

Keep the approved private metrics and Grafana deployment. Bind roles, alerts, existing audit evidence and operator runbooks. Reconcile the pending management and Grafana alternatives against the retained topology. Leave proposed replacement work on hold.

**Evidence** · Stop each observation dependency on an isolated stack, check private access and alerts, observe ongoing protection and prove equivalent independent evidence where external services apply.

**Original scope** · 004-T013–T016.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh administration branding wizard monitoring website
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | A catalogue entry cannot authorise access. Keep private NGINX and required Grafana coverage. Offline recovery remains usable when the application fails. |
| IV · reuse | Reuse the existing MudBlazor theme, generated static guides, test browser hosts and dashboard provisioning. Keep generated guide assets separate from public Pages. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Published accessible portal, offline guides, role observations and complete browser journeys. Record the commands and observations in `handoff-114.md` when implementation starts.
