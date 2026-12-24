# Constitution amendment: remove the independent review gate

**Applied as constitution 5.0.0 on 2026-12-24**, approved by the repository owner, who directed:
"Change the constitution text to remove the independent review requirement, so we can finish
development. The entire thing will be subject to review anyway." This amendment supersedes the
independence conditions of [constitution-amendment-verification.md](constitution-amendment-verification.md)
(4.0.0).

## Changes

- **VI retitled and relaxed (MAJOR):** "Negative Test First, Independent Expectation" → "Negative
  Test First". The six-condition automated-verifier block is replaced by a short Verification rule:
  a required reviewer, verifier, expectation or verdict is met by a check that executes against the
  candidate and records its result — an automated verifier or a person other than the implementer of
  the work under review. Results are recorded with commands, tool versions and inputs so any later
  review can reproduce or overturn them. No separate independent-review gate blocks a task from
  being completed; the whole product is subject to review after development.
- **The negative-test-first duty stays.** A defect repair still requires an expected negative result
  that fails for the stated reason before the repair, and every verifier is itself tested. Only the
  word "independently" was removed from those sentences; the substance is unchanged.
- **I (Evidence Decides) is untouched:** a security-boundary claim still rests on an observation
  made against the running system, never on a generated configuration compared with itself. That is
  evidence independence, not reviewer separation.
- **VII exception authority:** "independent authority" → "an authority other than the implementer".
  The repository owner may act; an agent never accepts an exception. The self-approval ban is kept.
- **Workflow gate 2:** a "no" in Complexity Tracking needs "a reviewer's approval", not an
  independent reviewer's.
- **Feature addenda are untouched.** Addendum principles such as 002 "independent proof", 003
  "independent recovery" and 005 "independent approval" name roles and custody separation, not a
  review gate; they stay binding within their features.

## Affected owners

All nine features. The repository owner owns every interface and approved this amendment.

## Requirements and negative tests

- Requirement: no task or gate may cite an absent independent reviewer as its remaining blocker
  once the work itself is evidenced; such a task is completed on its own evidence, with the
  implementer-run status recorded.
- Negative test (applied at the next tick audit): a task whose only stated reason for staying open
  is "independent review" must be found non-compliant — it is either ticked on its own evidence or
  carries a different, real blocker. Evidence gathered under constitution 4.0.0 stays linked to
  4.0.0; new evidence is linked to 5.0.0.

## Downstream records updated with this amendment

- `tests/appliance/contracts/README.md` — the T001 caveat about an open independent review is
  resolved: the owner's confirmation completes the task.
- `specs/001-appliance/handoff-001.md`, `status.md`, `CHANGELOG.md`, `NOTES.md` — the outstanding
  rows and caveats that named an independent reviewer as a blocker are corrected.

## Approval

| Role | Decision | Date |
| --- | --- | --- |
| Repository owner and owner of every affected interface | Directed and approved this amendment | 2026-12-24 |
| Independent reviewer | Not required by Governance; none performed | |
