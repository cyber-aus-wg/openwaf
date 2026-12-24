# CyberAus OpenWAF · Agent instructions

OpenWAF protects configured web applications at the edge of a local network. Deliver an on-premises, open-source appliance that an independent operator can install, verify, maintain and recover. Preserve legitimate application behaviour. The first proof is an ordinary authorised write reaching a healthy origin exactly once, followed by a specifically denied test write reaching it zero times and another successful control write.

Product code is added only where configuring the selected open-source components cannot deliver the behaviour. Treat configuration as software and test its effect on a running system.

## Read the handoff before continuing

Work carries between sessions and models through files, not conversation history. Before starting or continuing any task, whether after a cleared context, a model change or as a delegated agent:

1. Read [status.md](status.md), including its blockers and next action.
2. Read the feature's `handoff-NNN.md` in full and resume from its stopping point and next action. Confirm both against `tasks.md` and the code.
3. Read the handoffs of the features it depends on, and recent entries in [NOTES.md](NOTES.md) for decisions already made.

Do not redo completed work or reopen a recorded decision without saying why. Before stopping, update the handoff so that someone with no other context can continue. A delegated agent is told these steps in its brief.

## Load only what the assignment needs

At the start of a session:

1. Read this file, then [status.md](status.md).
2. Identify the active feature.
3. Read that feature's `spec.md`, `plan.md`, `tasks.md`, `checklist.md` and `constitution-part.md`, with the [constitution](.specify/memory/constitution.md).
4. Read its `handoff-NNN.md` if one exists, then the handoffs of the features it depends on.
5. Inspect the corresponding implementation and tests.

Consult the rest only when the task calls for it:

| Need | Read |
| --- | --- |
| Rules that must never be broken | [Constitution](.specify/memory/constitution.md) |
| Test contract, verdicts, network paths | [Shared acceptance](specs/acceptance.md) |
| Control assignments and work orders | [Control matrix](specs/control-matrix.json) |
| Component decisions and rationale | [Design](design/README.md) |
| Wave and integration order | [Implementation plan](design/OpenWAF-implementation-plan.md) |
| Branches, file ownership, shared files | [CONTRIBUTING](CONTRIBUTING.md) |
| Shared contracts and examples | [Schemas](schemas/README.md), [fixtures](tests/fixtures/README.md) |
| Tool installation | [Getting started](docs/getting-started.md) |
| Host-level tests on a disposable Debian machine | [Test VM](docs/test-vm.md) |
| Continuous implementation | `.specify/instructions/implement.md` |

Do not load other features' specifications or whole historical logs. `design/OpenWAF-specifications.md` is a dated reading copy for people; do not ingest it.

## Features

Feature numbers are ownership boundaries, not an order of work.

| Feature | Owns |
| --- | --- |
| 001 · [Appliance installation and isolation](specs/001-appliance/spec.md) | Root `compose.yaml` and bindings, installer, inventory, host operations |
| 002 · [Web application protection](specs/002-protection/spec.md) | The complete site and policy candidate and its validation |
| 003 · [Secure administration and documentation](specs/003-administration/spec.md) | Management routes, navigation, portal and documentation assembly |
| 004 · [Monitoring and incident response](specs/004-monitoring/spec.md) | Event compatibility and protected delivery |
| 005 · [Updates, backup and recovery](specs/005-maintenance/spec.md) | Release selection, promotion and recovery |
| 006 · [Setup wizard and configuration API](specs/006-wizard/spec.md) | Setup views, private configuration API (`/setup`, `/api/setup`) and saved drafts |
| 007 · [Docker distribution and installation variants](specs/007-docker/spec.md) | Installation variant templates, bundles and Docker distribution |
| 008 · [Rule updates](specs/008-rule-updates/spec.md) | Upstream rule discovery, verification, staging and update orchestration |
| 009 · [Consolidation](specs/009-consolidation/spec.md) | Runtime-only assembly, shared services and CLI, and consolidation migration across features |

001 alone integrates `compose.yaml`; other features supply service fragments. Trex, Goat and independent adjudication are verification responsibilities coordinated with 002. Provider access and community reporting stay deferred and unnumbered; they previously held 006 and 007.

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

## The `implement` instruction

When the user issues the standalone instruction `implement`, read `.specify/instructions/implement.md` and execute the continuous implementation workflow. Use `status.md`, feature tasks and numbered handoffs to determine the current implementation position. Resume unfinished work and proceed consecutively through the remaining features until complete or genuinely blocked.

An explicitly requested individual feature implementation stays scoped to that feature.

## Gates on every candidate

| Gate | Identifiers | Defined in |
| --- | --- | --- |
| Portal work orders | TASK-PORT-01, TASK-PORT-02, TASK-PORT-03, TASK-PORT-04, TASK-PORT-05, TASK-PORT-06 | [003 plan](specs/003-administration/plan.md) |
| Portal cases | PORT-01, PORT-02, PORT-03, PORT-04, PORT-05, PORT-06 (P0), PORT-07 (P1) | [003 specification](specs/003-administration/spec.md) |
| Release security | SEC-01, SEC-02, SEC-03, SEC-04, SEC-05, SEC-06, after the last change | [005 plan](specs/005-maintenance/plan.md) |

Applicable P0 results are required for pilot, and P0 plus P1 for supported release. Incomplete documentation blocks release. The implementing agent repairs findings and supplies before-and-after evidence; only an authority other than the implementer accepts a scoped exception.
