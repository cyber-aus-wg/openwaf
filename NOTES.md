# Engineering notes

Observations, discoveries and unresolved issues. **Append only**: add new notes
at the end, never edit or remove earlier ones. If a note is superseded, add a
new note that says so and refers back by date. Format: date, feature or `repo`,
the observation, and its consequence.

## 2026-12-22

- repo · Spec Kit resolves the active feature from `.specify/feature.json`, which holds one directory and is ignored by `.specify/.gitignore`. Each checkout or worktree sets its own.
- repo · `speckit-implement` gates only on a `checklists/` folder inside the feature. The features use a single `checklist.md`, which is a post-implementation evidence review, so the gate does not apply. Do not move it into `checklists/`; unticked evidence items would stop every run.
- repo · No Spec Kit command reads `constitution-part.md`. The constitution binds each addendum by reference, so the implementer must read both.
- repo · Every specification declares dependencies on most other features. They are integration dependencies met by stand-ins, so they order integration, not the start of work.
- repo · `deploy/debian/apt/` is a 005 task target (OS-10) inside the folder 001 owns. 005 supplies the fragment and 001 integrates it.
- repo · SEC-01 in every backlog names `release-manifest.json`. One manifest exists, produced by 005; other features supply component identities.
- repo · The verifier's private-file pattern matches the guidance file only at the repository root, so a copy under `design/` passes the publication check.
- repo · `artwork/logo.png` is 1254 × 1254 RGBA. Palette derivation must exclude transparent pixels.
- repo · Tool pins in `tools/install-dev-tools.sh` are the latest upstream releases on this date; the specifications name no versions for them. Playwright Chromium is left to the browser test project so the browser matches the library version.
- repo · The previous, longer `AGENTS.md` is kept locally at `.private/AGENTS.original-2026-12-22.md` (ignored by Git).
- repo · Containers cannot stand in for the Debian host in tests of fapolicyd, auditd, host and forwarded packet paths, reboot and clean-host restore, because they share the workstation kernel. Those use `tools/replica.sh`; package-level checks may use a `debian:13` container.
- repo · The replica uses QEMU user-mode networking, reachable only through loopback forwards. It cannot represent separate client, management and origin machines; those path checks remain commissioning work.
- repo · With a single `experimental` branch, two agents working at once share one history. File ownership in `CONTRIBUTING.md` is what keeps their changes apart.
