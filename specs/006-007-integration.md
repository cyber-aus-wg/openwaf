# OpenWAF · Register 006 and 007

Extract at the repository root. The archive adds files under `specs/` only. The existing five features, agent instructions, status, implementation history, constitution and verifier are intentionally untouched.

| Feature | Design and acceptance | Implementation |
|---|---|---|
| 006 · Wizard | [Spec](006-wizard/spec.md) · [Wireframes](006-wizard/wireframes.md) · [Contracts and references](006-wizard/contract.md) | [Principles](006-wizard/constitution-part.md) · [Plan](006-wizard/plan.md) · [Tasks](006-wizard/tasks.md) · [Checklist](006-wizard/checklist.md) |
| 007 · Docker | [Spec](007-docker/spec.md) · [Variants](007-docker/variants.md) | [Principles](007-docker/constitution-part.md) · [Plan](007-docker/plan.md) · [Tasks](007-docker/tasks.md) · [Checklist](007-docker/checklist.md) |

## Agent instructions before implementation

1. Read root `AGENTS.md`, the current constitution, instructions, design, status and active handoff. Check for local changes, existing folders, number conflicts and pending work. Preserve the active session. Use the repository's experimental branch workflow. Do not create worktrees or reset local work.
2. Register the requested 006-wizard and 007-docker identifiers. Leave previously reserved provider access and community reporting deferred and unnumbered. Record the reassignment in AGENTS.md and design history. Do not implement those deferred ideas.
3. Follow the constitution amendment process for `IV and the affected boundaries. Record decision, owner, version rationale, change impact, negative tests and approval. Keep `X's catalogue read-only at `/` and Hugo independent at `/docs/`. Authorise only the separate private `/setup` and `/api/setup` functions and the required internal calls. Document proposed source, destination, protocol, port, authenticated role, logging, denial test and removal path for each new flow, including ACME. Do not enable unapproved paths. Resolve any mandatory service omissions through approved equivalent controls or block the affected variant. Do not assume approval from extraction.
4. Reconcile 001 activation and gateway ownership, 002 validation and signatures, 003 identity and private routing, 004 audit delivery and 005 update/recovery with both plans. Link affected stories and tests in the original specs. Record any new authority explicitly. New code must demonstrate the existing configured components cannot meet the requirement themselves.
5. Update the design index, README, CONTRIBUTING, AGENTS.md, status.md and `.specify/instructions/implement.md`. Preserve order 001 → 002 → 004 → 003 → 005 and append 006 → 007. Preserve completed history. Add the two folder names to FEATURES in `tools/verify_repository.py` and update any five-feature assumptions in tests, instructions and CI. Until registration the verifier may report unknown requirements or directories. Keep the original 47 families and 30 work order owners. Add negative fixtures for a missing feature, missing task, broken case or missing inherited control link. Run `python3 tools/verify_repository.py` and the repository's tests. Do not silence failed checks.
6. Use the existing ignored `.specify/feature.json` pointer, for example `{"feature_directory":"specs/006-wizard"}`, only when that feature becomes active. Execute `/speckit-implement specs/006-wizard` then `/speckit-implement specs/007-docker` following the local command syntax. Create `handoff-006.md` or `handoff-007.md` inside its feature folder from the existing template on first entry. On “implement”, resume the first unfinished eligible task using status.md, tasks.md and its handoff. Record exact red/green commands, observations, next action and blockers at each checkpoint. Never mark a feature complete on a plan or mock alone.
7. Keep reference files in source only. Exclude them from container contexts, published docs and runtime assets. Do not publish, push or change a running appliance as part of registration.

## Essential Eight acceptance

Use the [control crosswalk](006-007-controls.md) alongside `specs/control-matrix.json` and `specs/acceptance.md`. The target is the repository's [ASD Essential Eight Maturity Level Two](https://www.cyber.gov.au/publication/essential-eight-maturity-model) baseline. Follow the [assessment guide](https://www.cyber.gov.au/publication/essential-eight-assessment-process-guide). Review the edition and amendments at implementation time.

| Strategy | Required implementation and evidence |
|---|---|
| Patch applications | Inventory images, dependencies, rules, browser assets and management applications. Exercise stale feeds, interrupted updates and verified rebuilds. Check affected versions after replacement. |
| Patch operating systems | Identify container OS and host separately. Exercise approved Debian updates and reboot verification or obtain current customer-host evidence. Reject unsupported versions. |
| Multi-factor authentication | Verify identity at each private destination, including direct requests. Test password plus WebAuthn, lost factors, recovery, replay and expired sessions. Require external administrator evidence on smaller stacks. |
| Restrict administrative privileges | Separate enrolment, operator, deployment and backup authority. Recheck grants after restore. Exercise revocation, idle accounts and periodic validation. |
| Application control | Permit approved workloads and signed policy only. Exercise altered images and unexpected execution. Require host and endpoint enforcement evidence separately. |
| Restrict Microsoft Office macros | Supply no macro-based installation steps. Retain assessed operator endpoint policy and enforcement evidence. Container absence of Office cannot satisfy the organisation's obligations. |
| User application hardening | Test browser policy, protected origins, restrictive content policy, navigation and error redaction. Require customer evidence for managed browsers and other relevant endpoint applications. |
| Regular backups | Restore configuration, identity and trust state to a clean installation under independent authority. Verify current revocations, isolation and health before accepting unattended changes. |

Implement the matrix time rules as clock-controlled tests immediately before, at and after each deadline. Include stale feeds, patch deadlines from vendor release, privileged access reviews, restore cadence and change-triggered checks. Use the stricter applicable repository or site rule. Treat unavailable or expired evidence as unresolved. Assess individual controls, the release and the customer installation separately. Completing these specifications cannot certify an organisation.
