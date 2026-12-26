# Start OpenWAF implementation

**Base** · [experimental at 2996e3eefa](https://github.com/cyber-aus-wg/openwaf/commit/2996e3eefa1b13222c117893586ad70a7e0fc395cbd38ad8651cd28302d51aff)
**First task** · [100-foundation T001](specs/100-foundation/tasks.md)
**Default stopping point** · [109 installed proof](specs/109-mvp-proof/spec.md)

## Apply the package once

1. Use the root of your existing OpenWAF checkout on `experimental`. Keep the ZIP outside the checkout. Check `git status --short` and `git rev-parse HEAD`. Save any uncommitted work before overlaying matching files. For a newer revision or a previous package, extract to a temporary directory first and compare the paths below. Merge later edits and record any new task IDs in the migration map before starting.
2. Extract the ZIP contents directly beside `CyberAus.OpenWAF.slnx`, preserving the hidden `.specify/` directory. Replace the listed baseline files. Do not delete entire directories. The package supplies no application binaries, production code, local feature pointer, private inputs, personal evidence or build outputs.
3. Check `git status --short`, `git diff --check` and `bash tools/test.sh repository`. The development harness already uses Python. Its required file inventory now recognises the new documents. Existing checks remain in force. The new compiled graph and architecture tests are work for 100.
4. In an agent session at the repository root, enter **implement**. The [agent instructions](AGENTS.md) select 100 and maintain the checkout-local Spec Kit pointer. Reuse existing C# and validated configuration. Evaluate the historical task evidence before changing code. A source checkmark is a lead, never an automatic completion.
5. Continue through the ready predecessors of 109. Use a specific target for further work. The later features cover lifecycle operations, site assurance, distribution and release.

## Files replaced at the baseline

| Path | Why it changes |
| --- | --- |
| `AGENTS.md` | Direct all agents to the same active graph and C# conventions |
| `.specify/memory/constitution.md` | Version 6.0.0, compiled implementation and new ownership |
| `.specify/instructions/implement.md` | Resume the next eligible task without selecting an old queue |
| `status.md` | Reset active progress and keep links to the previous record |
| `CONTRIBUTING.md` | Assign shared changes and parallel work |
| `README.md` | Replace the public index of retired features |
| `design/README.md` | Link to the approved direction and the amended design |
| `design/mvp-scope.md` | Keep the installed proof and its documented limits under new owners |
| `specs/acceptance.md` | Resolve old numerical references without changing the cases |
| `tools/verify_repository.py` | Extend only the required file list for the existing development verifier |

## What survives

The [feature register](specs/features.json) contains 18 active features. All 458 original tasks and their previous flags are in [the archive](specs/archive/README.md). Of these, 452 map to the 321 active tasks, which also cover the compilation and migration work. Six remain [on hold](specs/deferred.md) under Q8. The task and requirement maps retain the original identifiers.

Folders 001–009 stay at their original paths for historical handoffs, contracts, tests and control links. They receive a retirement notice only. The previous scheduling proposal under `specs/delivery/`, if present, has no authority. Keep any prior evidence. Do not run both schedulers.

For rollback, compare the extracted files to the pre-extraction snapshot. Restore the ten replaced paths from that snapshot and remove only newly added package files that have no later edits. Retain subsequent implementation evidence and any unrelated work. The ZIP neither migrates production state nor changes the active appliance.
