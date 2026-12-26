# CyberAus OpenWAF · Agent instructions

OpenWAF protects configured web applications at the edge of a local network. Deliver an on-premises, open-source appliance that an independent operator can install, verify, maintain and recover. Preserve legitimate application behaviour. The first proof is an ordinary authorised write reaching a healthy origin exactly once, followed by a specifically denied test write reaching it zero times and another successful control write.

Product code is added only where configuring the selected open-source components cannot deliver the behaviour. Treat configuration as software and test its effect on a running system.

## Start and resume

1. Work on `experimental`. Read [status](status.md), the [constitution](.specify/memory/constitution.md), [current design](design/OpenWAF-v2.md) and [reliability rules](design/dotnet-guidance.md). Verify the checked-out files before trusting a handoff.
2. Resolve the target from [features.json](specs/features.json). Only those 18 entries can be scheduled. A bare `implement` starts or resumes the [continuous workflow](.specify/instructions/implement.md) through 109. A named active feature stays within its scope. A retired task ID resolves through [task-map.csv](specs/task-map.csv). Do not run a whole retired backlog.
3. Read only the selected folder's constitution-part.md, spec.md, plan.md, tasks.md, checklist.md and current handoff if one exists. Read [acceptance](specs/acceptance.md) and the applicable [control orders](specs/control-owners.csv). Read the evidence for required inputs rather than entire historic logs. Select the actual active folder in the local Spec Kit pointer. For each group, consult its mapped archive rows for test details. Record a result per source obligation, even when several share one run. Apply the new owners and compiled implementation rules.
4. Confirm the earliest unmet task, its predecessor outputs, assignment, files and prior results. Start with an executable negative control. Reuse working C#, declarative configuration and credible evidence. Port custom interpreted runtime logic behind the tested boundary. Preserve positive and negative fixtures across languages.
5. Update the active checklist and handoff with commands, inputs, outcomes, remaining evidence, rollback and the next action. Leave another owner's assignments intact.

## C# and integration rules

- Use the existing `CyberAus.OpenWAF.slnx` and `CyberAus.OpenWAF` root namespace. Keep portable validation in the root, reusable decisions in Services and deployment privileges on the host. New application behaviour and behavioural test oracles use compiled C# and xUnit. Preserve verified specialist tools. No new Python or shell product implementation. Keep traditional development commands outside the shipped images.
- Start with contracts and validation, then interfaces and supported persistence, service behaviour, actual providers, host composition, ViewModels and connected UI. Apply Microsoft.Extensions configuration, typed Options, DI, logging, health and OpenTelemetry. Apply current grants at the destination and keep sensitive data out of diagnostics.
- Check the existing profile before adding infrastructure. Public offline operation, Authelia, Compose, NGINX, restic and the established monitoring services remain authoritative. The [implementation policy](design/dotnet-guidance.md) resolves generic platform defaults.
- Every behaviour needs observable results. A file check cannot prove deployment, a 200 response cannot prove a write and a completed job cannot prove protection. A missing measurement is never a pass. Keep the original failing record and rerun the same test after repair.
- 100 owns shared interfaces. 106 owns the physical activation operation. 108 alone integrates root Compose, installer and bindings. 112 selects releases. 117 makes the candidate decision with the authorised owner. Parallelise ready work only on disjoint files with separate replica state. Coordinate shared changes as described in [CONTRIBUTING](CONTRIBUTING.md).
- Ignore old ordering in 001–009, earlier registration instructions and any `specs/delivery/` proposal. Existing design and protocol material still governs product behaviour unless explicitly superseded. Never reassign a deferred decision silently.

## Active schedule

| ID | Feature | Requires |
| --- | --- | --- |
| 100 | [Compiled foundation](specs/100-foundation/spec.md) | Start |
| 101 | [Shared operations and durable drafts](specs/101-services/spec.md) | 100 |
| 102 | [Gateway and site validation](specs/102-gateway/spec.md) | 100 |
| 103 | [Private sign-in and grants](specs/103-identity/spec.md) | 100 |
| 104 | [Local evidence and protected delivery](specs/104-events/spec.md) | 100 |
| 105 | [Backup and restore engine](specs/105-recovery/spec.md) | 100 |
| 106 | [Host isolation and activation](specs/106-host/spec.md) | 101, 102 |
| 107 | [Setup API and operator sequence](specs/107-setup/spec.md) | 103, 106 |
| 108 | [Compiled installer and appliance assembly](specs/108-installer/spec.md) | 104, 105, 107 |
| 109 | [Installed appliance proof](specs/109-mvp-proof/spec.md) | 108 |
| 110 | [Inventory and execution trust](specs/110-inventory/spec.md) | 109 |
| 111 | [Access, audit and recovery assurance](specs/111-assurance/spec.md) | 110 |
| 112 | [Maintenance and release eligibility](specs/112-maintenance/spec.md) | 110 |
| 113 | [Rule lifecycle and transport parity](specs/113-rules/spec.md) | 111, 112 |
| 114 | [Operator portal, guides and dashboards](specs/114-portal/spec.md) | 113 |
| 115 | [Installation variants and migration](specs/115-distribution/spec.md) | 114 |
| 116 | [Independent integration and control evidence](specs/116-integration/spec.md) | 115 |
| 117 | [Final candidate and promotion](specs/117-release/spec.md) | 116 |

## Working agreement

- The constitution wins over this file, plans and tasks. Report a material conflict with the affected requirement and a proposed resolution before changing behaviour.
- Work on the `experimental` branch; `main` holds verified work only. Stay within the assigned feature and its paths. Shared files, contracts and fixtures change only as [CONTRIBUTING](CONTRIBUTING.md) describes.
- Paths in plans are targets. Confirm the actual checkout first.
- Write the expected negative result before repairing a defect. Preserve original failing evidence.
- Never report a planned, skipped or unexecuted test as passing. A missing tool or environment leaves the result open.
- Keep `.private/`, credentials, raw records and site details out of tracked files, build context and images. Use synthetic examples and secret references.

## Vulnerabilities

**Every fixable vulnerability must be fixed**, at every severity, in shipped images, dependencies, host packages and build inputs. A vulnerability is fixable when a corrected version exists or the affected part can be upgraded, rebuilt, replaced or removed.

- Update the pin, rebuild or remove the affected part, then rescan and record before-and-after results.
- Do not suppress, ignore or filter out a fixable finding to pass a scan. Only an authority other than the implementer accepts a scoped, dated exception.
- Record findings with no available fix, with their component, and check them again at every scan.

## Development state

These files carry state between sessions. Keep them current as you work, not at the end.

| File | Purpose | Rule |
| --- | --- | --- |
| [status.md](status.md) | Feature completion, dependencies, current activity, blockers, next action | Update on every change of state |
| [CHANGELOG.md](CHANGELOG.md) | Chronological record of material changes | Append only |
| [NOTES.md](NOTES.md) | Observations, discoveries, unresolved issues | Append only |
| `specs/NNN-feature/tasks.md` | Feature tasks | Tick `[X]` only when the task's evidence exists |
| `specs/NNN-feature/checklist.md` | Feature verification and acceptance | Tick against evidence, with the result recorded |
| `specs/NNN-feature/handoff-NNN.md` | Actual state and instructions for the next agent | Create from `.specify/templates/handoff-template.md` when implementation of the feature starts; update incrementally |

Record actual verification results. Preserve entries that belong to other agents and features.

## Gates on every candidate

| Gate | Identifiers | Defined in |
| --- | --- | --- |
| Portal work orders | TASK-PORT-01, TASK-PORT-02, TASK-PORT-03, TASK-PORT-04, TASK-PORT-05, TASK-PORT-06 | [114 portal](specs/114-portal/spec.md) |
| Portal cases | PORT-01, PORT-02, PORT-03, PORT-04, PORT-05, PORT-06 (P0), PORT-07 (P1) | [114 portal](specs/114-portal/spec.md) |
| Release security | SEC-01, SEC-02, SEC-03, SEC-04, SEC-05, SEC-06, after the last change | [117 release](specs/117-release/spec.md) |

Applicable P0 results are required for pilot, and P0 plus P1 for supported release. Incomplete documentation blocks release. The implementing agent repairs findings and supplies before-and-after evidence; only an authority other than the implementer accepts a scoped exception.

## Historical requirements only

The compatibility verifier still indexes these source contracts. They carry no implementation authority.

[001](specs/001-appliance/spec.md) · [002](specs/002-protection/spec.md) · [003](specs/003-administration/spec.md) · [004](specs/004-monitoring/spec.md) · [005](specs/005-maintenance/spec.md) · [006](specs/006-wizard/spec.md) · [007](specs/007-docker/spec.md) · [008](specs/008-rule-updates/spec.md) · [009](specs/009-consolidation/spec.md)
