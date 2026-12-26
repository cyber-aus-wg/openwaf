# Contributing

Read [AGENTS.md](AGENTS.md), the constitution in `.specify/memory/constitution.md`, [shared acceptance](specs/acceptance.md) and all
five documents of your feature before changing it.

## Branches

There are two branches.

| Branch | Use |
| --- | --- |
| `experimental` | All implementation work happens here. |
| `main` | The verified state. It moves only by merging `experimental` after the repository checks and the affected suites pass. |

Nothing else is needed: no feature branches and no worktrees. Keep each change
within the feature you are working on so that files have one owner.

`.specify/feature.json` selects the feature for the Spec Kit commands. It is
local to your checkout. Set it when you switch feature:

```bash
printf '{"feature_directory":"specs/100-foundation"}\n' > .specify/feature.json
```

An implementer:


1. Reads `AGENTS.md`, `.specify/memory/constitution.md`, the whole feature
   package and [shared acceptance](specs/acceptance.md).
2. Identifies the applicable control work orders and reviews the shared
   [contracts](schemas/README.md) and [fixtures](tests/fixtures/README.md).
3. Implements the assigned tasks, runs the feature's tests and repairs defects.
4. Keeps `handoff-NNN.md` in the feature folder current (for example
   `specs/100-foundation/handoff-100.md`), updates [status.md](status.md),
   appends to [CHANGELOG.md](CHANGELOG.md) and [NOTES.md](NOTES.md), and
   reports integration dependencies and open issues.

## File ownership

The [feature register](specs/README.md) supersedes earlier ownership numbers for implementation. The integration owner serialises edits to the solution, shared projects, schemas, fixtures, build configuration, CI, authority files, control matrix and shared acceptance. A feature may propose an interface change alongside an executable compatibility test. Agree with affected consumers before cutover.

| Feature | Responsible-area |
| --- | --- |
| 100 | Root models, service ports, CLI composition and repository tests |
| 101 | Services, scoped draft store and activation client |
| 102 | Gateway fragments and portable site validation |
| 103 | Management NGINX, Authelia and grant enforcement |
| 104 | Telemetry executable and delivery fragments |
| 105 | Recovery use cases and provider adapters |
| 106 | Host Worker, privileged adapters and systemd definitions |
| 107 | Private Minimal API, setup ViewModels, components and sequence |
| 108 | Installer executable, runtime assembly, root Compose and bindings |
| 109 | Installed proof and independent evidence |
| 110 | Inventory adapters and execution controls |
| 111 | Access, recovery and incident work orders |
| 112 | Maintenance operations, release selection and host integration |
| 113 | Rule provider, release coordinator, private API and CLI |
| 114 | Blazor, local guides, private administration and alert presentation |
| 115 | Compiled variant selection and migration |
| 116 | Independent verification, load comparisons and control reconciliation |
| 117 | Candidate evidence, remediation and release decision |

Separate files inside Services and Infrastructure by the operation they support. The application contract owner reviews public surface changes. 106 supplies unit definitions to 108. 107 owns setup views and 114 owns integrated navigation and common UI. 115 extends renderer inputs through 108. 117 collects evidence once for the exact candidate.

## Concurrent test environments

Each feature runs its disposable Compose environment with its own project
name (for example `openwaf-002-test`), its own networks and volumes, and
loopback listener ports that no other feature uses. Never reuse the appliance's
real bindings in a test environment. Only 108 changes the root `compose.yaml`;
other features supply service fragments under their own `deploy/` folder.

## Integration order

Use the [feature dependencies](specs/features.json) and start at 100. No archived folder can supply an active queue. Keep the local Spec Kit pointer out of commits.

## Contract changes

Agree changes to schemas, fixtures and interfaces with every consumer. Report a
conflict with the affected requirement and a proposed resolution before changing
behaviour. Only 108 changes the root `compose.yaml` and its bindings.

## Testing

Run the [repository checks](tests/README.md) before requesting review. Write the
expected negative result before repairing a defect. Run fault,
load, interruption and restore cases only on isolated replicas.

## Evidence

Preserve original failures. Never report a planned, skipped or unexecuted test
as passing. Keep real site data, credentials and raw records out of the
repository; use synthetic examples and secret references.

## Naming

- `CyberAus.OpenWAF`: root shared assembly and namespace.
- `CyberAus.OpenWAF.Web`: client.
- `CyberAus.OpenWAF.Tests`: xUnit tests.
- `CyberAus.OpenWAF.Api`: only if real server behaviour needs ASP.NET Core Minimal APIs.

Classes are nouns or noun phrases, methods are verb phrases and asynchronous
methods end in `Async`. Organise code by feature. Use SPDX `MIT` in project
metadata.

## Documentation

Supply component identity, version, purpose, dependencies, administration
method, developer, operations and how-to guides and a labelled upstream
reference. See [docs](docs/README.md).

## Review

A reviewer checks the diff, the commands run and their results, and the feature
checklist. Security boundaries need at least one independent expectation. An
implementer cannot approve their own exception. Release candidates complete
SEC-01 through SEC-06 after the final change. Keep the numbered
`handoff-NNN.md` in the feature folder current and finalise it after
implementation.
