# Constitution amendment: automated independent verification and main gate

**Applied as constitution 4.0.0 on 2026-12-23**, approved by the repository owner
in answer to questions Q2, Q3, Q5 and Q6b of the review recorded in [owner decisions](owner-decisions-2026-12-23.md).

## Changes

- **New rule after VI (MAJOR):** "independent" may be met by an automated
  verifier under six conditions. **Assurance given up:** two models can share a
  blind spot; verifier and implementer share host, toolchain, fixtures and
  repository; nobody is accountable for a verdict; an assessor or customer may
  not accept it.
- **VII:** the owner may be the exception authority for changes the owner did not
  implement. Agents never accept.
- **VIII:** names and marks under `artwork/` are not MIT licensed.
- **Workflow 3:** `main` receives only commits whose full suites and verifier
  passed in CI.

## Affected owners

All nine features. The repository owner owns every interface.

## Requirements and negative tests

Planned, none executed: a brief containing a handoff is refused; a verdict with
no prior expectation file is `Inconclusive`; a verifier on an implementer's model
is refused; a commit with a failed, missing or skipped check cannot be merged.

## Not yet in force in practice

No verifier runner exists, so no automated verdict is valid yet. Branch
protection is not yet configured.

## Approval

| Role | Decision | Date |
| --- | --- | --- |
| Repository owner and owner of every affected interface | Accepted (Q2, Q3, Q5 and Q6b of review.md) | 2026-12-23 |
| Independent reviewer | Not required by Governance; none performed | |
