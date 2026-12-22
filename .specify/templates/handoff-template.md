# [NNN] · [Feature name] · Handoff

Save as `specs/[NNN-feature]/handoff-[NNN].md` when implementation of the
feature starts. Update it as work proceeds, not at the end: after each task,
each decision and each test run. Record what is true now. Never record a
planned, skipped or unexecuted test as passing.

**Last updated**: [YYYY-MM-DD] · **Branch**: [branch] · **Revision**: [commit or "uncommitted"]

## Stopping point

[The exact place work stopped: task ID, file, and what was in progress.]

## Next action

[The single next step, specific enough to start without rereading history.]

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| [T000] | [files, behaviour] | [test, command or record] |

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| [T000] | [not started, in progress, deferred, blocked] | [dependency, decision or environment] |

## Interfaces and dependencies

| Interface | Direction | Contract version | Real or stand-in |
| --- | --- | --- | --- |
| [name] | [provides or consumes, and with which feature] | [version] | [state] |

## Decisions

| Date | Decision | Reason | Affected requirement |
| --- | --- | --- | --- |

## Configuration and usage

[Commands to build, run and test this feature from a clean checkout. Settings,
their defaults and where they live.]

## Tests executed

| Date | Command or case | Result | Candidate | Evidence |
| --- | --- | --- | --- | --- |
| [date] | [command or case ID] | [Passed, Failed, Error, Inconclusive, Skipped, Expired, NotApplicable] | [revision or digest] | [reference] |

## Known issues and deviations

[Defects, gaps, departures from the plan, and anything a reviewer would not
expect. Include original failures that were later repaired.]

## Migration and rollback

[What changes for an existing installation and how to reverse it. Active
revisions after this work.]
