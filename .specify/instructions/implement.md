# Continuous implementation workflow

Read this only when the user issues the standalone instruction `implement`.
It runs the features one after another, resumes where a previous session
stopped, and keeps going until everything is complete or genuinely blocked.

A request to implement one named feature is not this workflow. Do that feature
only, using steps 3 to 6.

## 1. Find the position

1. Read `status.md`.
2. If any Wave 0 prerequisite there is unticked, do that work first. Define shared contracts and fixtures as
   `schemas/README.md` and `tests/fixtures/README.md` describe, taking each
   consumer's needs from its specification. Tick the prerequisite when its
   evidence exists. If one needs an owner decision, record it under blockers
   and continue with the rest.
3. Choose the active feature: the first in the order below that is not `[X]`
   in `status.md` and still has a task that is neither done, deferred nor
   blocked.

Order: **001, 002, 004, 003, 005, 006, 007, 008, 009.** 001 to 005 follow the integration
order of the [implementation plan](../../design/OpenWAF-implementation-plan.md):
protection first, then administration, then maintainability. 006 and then 007
follow, as [registered](../../specs/006-007-integration.md), then 008 as set out
in [its plan](../../specs/008-rule-updates/plan.md), then 009 as set out in
[its plan](../../specs/009-consolidation/plan.md).

## 2. Load the feature

Follow "Load only what the assignment needs" in `AGENTS.md`. If the feature has
no `handoff-NNN.md`, create it from `.specify/templates/handoff-template.md`
now. If it has one, trust its stopping point and next action over your own
guess, then confirm them against `tasks.md` and the code.

## 3. Select the feature for Spec Kit

```bash
printf '{"feature_directory":"specs/NNN-feature"}\n' > .specify/feature.json
```

Work on the `experimental` branch; never commit to `main` directly. If the
branch does not exist, create it from `main` and carry any uncommitted work
across with it. Commit only if the user has authorised commits for this run;
otherwise leave the changes in the working tree and say so in the handoff.

## 4. Implement with Spec Kit

Run the installed Spec Kit implement command (`/speckit-implement`) for the
feature. Pass it this guidance:

> Resume at the first unticked task. Skip tasks the handoff lists as deferred
> or blocked. Write and observe the failing test before the implementation it
> covers. Tick a task only when its evidence exists.

Its checklist gate looks for a `checklists/` folder and does not apply here.
`checklist.md` is the evidence review completed at the end.

After **each** task:

- tick it in `tasks.md` if, and only if, its evidence exists;
- update the handoff: completed work, tests executed with actual results,
  stopping point, next action;
- append material changes to `CHANGELOG.md` and discoveries to `NOTES.md`;
- update the feature's row in `status.md`.

## 5. Defer, do not stall

When a task cannot proceed, classify it and move on to the next task that does
not depend on it.

| Situation | Action |
| --- | --- |
| Needs another feature's real output | Use the shared example or a stand-in if the task allows. Otherwise mark it **deferred** in the handoff and under "Outstanding integration work" in `status.md`, naming the dependency. |
| Needs a real Debian host (execution policy, auditd, firewall paths, reboot, clean-host restore) | Use the test VM: `tools/replica.sh up` (first time: `tools/setup-vm.sh --yes`), and `reset` before each clean-host case. See `docs/test-vm.md`. Never substitute a container for these. If the replica cannot run, record the task as **blocked**. |
| Needs an environment not available now (Windows session, independent operator, customer collector, separate site machines) | Build and test what can run locally. Leave the task unticked and record it as **blocked** with the environment it needs. |
| Needs a site value, budget, approval or owner decision | Record it under blockers in `status.md`. Do not invent the value. |
| Would break a MUST in the constitution, or needs a change to another feature's files or a shared contract | Stop that task. Record the conflict with the affected requirement and a proposed resolution. |
| A test fails | Preserve the failure, repair the source, rerun. Do not tick the task until it passes. |

Never tick a task whose test was not executed, and never substitute a weaker
check for a missing tool or environment.

## 6. Close or leave the feature

When no task in the feature can proceed:

- If every task is ticked with evidence and nothing is deferred, complete
  `checklist.md` against that evidence, finalise the handoff and mark the
  feature `[X]` in `status.md`.
- Otherwise leave it `[ ]`, make sure the handoff states the stopping point and
  what each open task waits for, and move to the next feature.

## 7. Return to deferred work

After each feature, reread "Outstanding integration work" in `status.md`. For
every item whose dependency now exists, return to its feature (steps 2 to 6),
replace the stand-in with the real output and finish the task. Repeat until a
full pass releases nothing new.

## 8. Stop

Stop when all nine features are `[X]`, or when every remaining task is blocked
on something outside the session. Before stopping:

1. Run the repository checks and each suite that exists; record actual results.
2. Make `status.md` current: feature state, outstanding integration work,
   blockers and the next action.
3. Report what was completed, what is deferred or blocked and why, and what
   the user must supply to continue.

SEC-01 through SEC-06 run after the last change to a candidate, so they are
the final work of the run, not of each feature. The agent repairs findings but
cannot approve its own exception.
