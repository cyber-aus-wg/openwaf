# Changelog

Chronological record of material changes. **Append only**: add new entries at
the end, never edit or remove earlier ones. One entry per change: date, feature
or `repo`, what changed, and where the evidence is.

## 2026-12-22

- repo · Ratified the project constitution at `.specify/memory/constitution.md` (1.0.0), compiled from the design, the five feature addenda and the common appliance guidance. Not yet exercised by a Spec Kit run.
- repo · Added `design/README.md` and `artwork/README.md`; the repository checks went from 2 errors to passing (`python3 tools/verify_repository.py`, 18 verifier tests pass).
- repo · Catalogued the twelve shared contracts in `schemas/README.md` and the thirteen shared fixtures in `tests/fixtures/README.md`. None is defined.
- repo · Added worktree, file ownership, shared-file and concurrent test environment rules to `CONTRIBUTING.md`.
- repo · Added `tools/install-dev-tools.sh` with pinned, checksum-verified Hugo 0.173.0, Goss 0.4.10, go-ftw 2.8.0, k6 2.4.0, Syft 1.58.0, Trivy 0.77.0 and restic 0.20.0, and `docs/getting-started.md`.
- repo · Replaced the root `AGENTS.md` with a lightweight version that points to the constitution, specifications and purpose-specific instructions.
- repo · Introduced `status.md`, `CHANGELOG.md`, `NOTES.md`, `.specify/templates/handoff-template.md` and `.specify/instructions/implement.md`. Feature handoffs are now `specs/NNN-feature/handoff-NNN.md`; the final task of each backlog and the constitution (1.0.1) were updated to match.
- repo · Added `tools/replica.sh` and `docs/replica.md`: a disposable Debian 13 virtual machine (pinned cloud image build 20261217-2695) for host-level tests.
- repo · The reading copy now lives at `design/OpenWAF-specifications.md`; the verifier, README and the copy's 13 control-matrix links follow it.
- repo · Branch strategy simplified to `main` (verified) and `experimental` (all work). Feature branches and worktrees removed from `CONTRIBUTING.md`, the implement workflow and the constitution (1.1.0).
- repo · Added `tools/setup-vm.sh` and `tools/remove-vm.sh` as the one-command entry points for the test VM; the guide is now `docs/test-vm.md` and states that it is for developers, not operators.
- repo · Created the `experimental` branch from `main`; implementation work continues there.
