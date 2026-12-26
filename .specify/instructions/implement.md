# Implement OpenWAF

## Determine scope

Read `AGENTS.md`, `status.md` and `specs/features.json`. Use the feature registry only. Do not use branch numbers, alphabetical discovery, the highest directory number or a stale local feature pointer. The default target is 109. For a specifically requested later target follow its predecessor closure. A request limited to a named feature does not authorise implementing other features.

## Determine what can run

1. Form the target plus all its transitive requirements. Reject duplicate IDs, unknown predecessors, cycles, missing packages and missing evidence for a claimed completion. Only 100 has no prerequisites.
2. A predecessor must have its feature exit evidence, completed in-scope tasks and checklist, handoff and a current verified row. Reopen a claim affected by changed inputs before relying on it. Reassess only the dependent observations that may have changed.
3. Choose the lowest ready ID with actionable work and no conflicting assignment. If a task is blocked, record the exact missing input and continue other eligible work. No consumer may start by assuming its producer passes.
4. Follow the selected folder's task order. Establish the contract against approved examples before a real producer is required. Verify real IO on the scope's intended infrastructure. A later system proof has its own task. Do not convert it into a reverse edge.

## Select Spec Kit

For the first feature, the local `.specify/feature.json` selection is

```json
{"feature_directory":"specs/100-foundation"}
```

Set it to the current active path when switching. Preserve unrelated local state. Never commit the local selection. Use the installed Spec Kit implement command for the selected folder, for example `/speckit-implement specs/100-foundation`. If the command would select an older directory or execute beyond scope, follow the active tasks directly.

## Implement and verify

Read the five documents in the selected folder and any current numbered handoff. Use the existing handoff template when starting real work. Confirm the solution and relevant dependencies. On 100, begin with a baseline build, existing checks and migration reconciliation. A documentation registration check cannot satisfy the compiled architecture tests.

Write and observe the adverse case, implement the smallest correct change, rerun, refactor and regress. For already-correct behaviour run the existing positive case and a deliberately incorrect isolated fixture. Never damage a working implementation to manufacture a red test. Existing commands and tests are compatibility evidence until replaced by equally strong checks. New product behaviour and test oracles use the compiled stack.

Use the actual published process for executable claims. On a disposable Debian host use the documented replica process and reset before clean-host cases. Preserve failures, inconclusive input, missing environment and owner decisions separately. No site value, approval or third-party evidence may be invented. If only a customer observation is missing, complete the engineering test and explicitly leave that site assessment open. Never enable a dependent operation that needs the missing evidence.

## Record and continue

Update the current task, checklist and numbered handoff with revision, expected and actual outcomes, commands, inputs, observations, evidence paths, rollback and next action. Keep a compact current checkpoint. Append historical decisions and changes to NOTES.md and CHANGELOG.md. Update only the affected rows of status.md. Mark verified only at the assigned feature boundary. Store the revision and evidence link alongside the row. Do not grant release credit to an MVP result.

Recompute eligibility. Continue until the requested target has evidence or no eligible task can proceed. Run the relevant existing and compiled tests and report failures and unrun checks. Default stop is the installed proof at 109. Final release work through 117 requires the corresponding scope. Never commit, push, publish or deploy to a live installation merely because a spec is selected.
