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
local to your checkout (ignored by Git). Set it when you switch feature:

```bash
printf '{"feature_directory":"specs/002-protection"}\n' > .specify/feature.json
```

An implementer:


1. Reads `AGENTS.md`, `.specify/memory/constitution.md`, the whole feature
   package and [shared acceptance](specs/acceptance.md).
2. Identifies the applicable control work orders and reviews the shared
   [contracts](schemas/README.md) and [fixtures](tests/fixtures/README.md).
3. Implements the assigned tasks, runs the feature's tests and repairs defects.
4. Keeps `handoff-NNN.md` in the feature folder current (for example
   `specs/002-protection/handoff-002.md`), updates [status.md](status.md),
   appends to [CHANGELOG.md](CHANGELOG.md) and [NOTES.md](NOTES.md), and
   reports integration dependencies and open issues.

## File ownership

| Path | Owner |
| --- | --- |
| `compose.yaml`, `deploy/appliance/`, `deploy/debian/` | 001 |
| `tools/inventory/`, `tests/appliance/`, `docs/appliance/` | 001 |
| `deploy/gateway/`, `policies/gateway/`, `tests/protection/`, `docs/protection/` | 002 |
| `tests/verification/` | Independent verification, coordinated with 002 |
| `deploy/management/`, `deploy/identity/`, `portal/`, `src/CyberAus.OpenWAF.Web/` | 003 |
| `tests/administration/`, `docs/administration/` | 003 |
| `deploy/monitoring/`, `tests/monitoring/`, `docs/monitoring/` | 004 |
| `deploy/maintenance/`, `tools/maintenance/`, `tools/recovery/` | 005 |
| `tests/maintenance/`, `tests/release/`, `docs/maintenance/` | 005 |
| `src/CyberAus.OpenWAF.Api/`, `src/CyberAus.OpenWAF/Setup/`, `tests/006-wizard/` | 006 |
| `deploy/docker/`, `tests/007-docker/` | 007 |
| `src/CyberAus.OpenWAF/RuleUpdates/`, `tools/maintenance/rule_updates/`, `tests/maintenance/rule_updates/`, `tests/fixtures/rule-updates/` | 008 |
| `tools/consolidation/`, `tests/consolidation/`, `src/CyberAus.OpenWAF.Services/`, `src/CyberAus.OpenWAF.Cli/`, `src/CyberAus.OpenWAF.Telemetry/` | 009; changes to another feature's paths are agreed with its owner |
| `ops/`, `runbooks/` | Integration owner (owners pending assignment per status.md) |

Shared files change only through the integration owner: `AGENTS.md`, `README.md`, the constitution, `schemas/`,
`tests/fixtures/`, the shared assembly `src/CyberAus.OpenWAF/`, solution files,
`.github/workflows/`, `specs/acceptance.md` and `specs/control-matrix.json`.
Work on one feature does not change a shared file as a side effect; make the
shared change deliberately, as its own change, with the consumers' agreement.

Known overlaps to settle before parallel work starts:

- `deploy/debian/apt/` is a 005 task target inside a 001 folder. 005 supplies
  the fragment; 001 integrates it.
- 006 adds views under `src/CyberAus.OpenWAF.Web/`, which 003 owns, and code in
  the shared assembly. 007 extends the renderer that 001 owns. Agree these with
  the owner first.
- `release-manifest.json` is named by SEC-01 in every backlog. 005 produces the
  manifest; other features supply their component identities to it.
- `ops/`, `build/`, `config/`, `commissioning/`, `runbooks/`, `records/` and
  the flat control-test folders under `tests/` are task targets with no agreed
  owner per root. Each file has one feature today; keep it that way.
- Every feature must record build and test commands. Put them in the feature's
  own `docs/<feature>/` or `tests/<feature>/README.md`; the integration owner
  links them from the root README.

## Concurrent test environments

Each feature runs its disposable Compose environment with its own project
name (for example `openwaf-002-test`), its own networks and volumes, and
loopback listener ports that no other feature uses. Never reuse the appliance's
real bindings in a test environment. Only 001 changes the root `compose.yaml`;
other features supply service fragments under their own `deploy/` folder.

## Integration order

Features are built concurrently and integrated in this order: protection
(001, 002, 004), independent verification (Goat and Trex) alongside
administration (003), maintainability (005, with unattended changes enabled
only after recovery is proven), then the setup wizard (006) and Docker
distribution (007), then rule updates (008), then consolidation (009), then release readiness with SEC-01 through SEC-06.

## Contract changes

Agree changes to schemas, fixtures and interfaces with every consumer. Report a
conflict with the affected requirement and a proposed resolution before changing
behaviour. Only 001 changes the root `compose.yaml` and its bindings.

## Testing

Run the [repository checks](tests/README.md) before requesting review. Write the
independently expected negative result before repairing a defect. Run fault,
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
