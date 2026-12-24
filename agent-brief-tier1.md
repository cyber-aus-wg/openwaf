# Agent brief · OpenWAF critical-path implementation (Tier 1)

You are implementing the critical path of the CyberAus OpenWAF repository at `/git/openwaf`, on branch `experimental`. Work only within the feature paths named below. Do not touch shared files (`schemas/`, `tools/contracts.py`, root `compose.yaml`, `CONTRIBUTING.md`, `tools/test.sh`) except through the CONTRIBUTING route, and record any need to do so instead of editing them.

## Before starting (mandatory)

1. Read `/git/openwaf/AGENTS.md` and `/git/openwaf/status.md`.
2. Read the handoff of each feature you touch, in full: `specs/006-wizard/handoff-006.md`, `specs/001-appliance/handoff-001.md`, `specs/008-rule-updates/handoff-008.md`.
3. Read the relevant `tasks.md` entries and confirm each task's actual state against the code before acting. Ticks are evidence-based: never tick a task whose evidence does not exist, and never report a planned or unexecuted test as passing.

## Context you can rely on

- The working tree has uncommitted changes (activation, inventory collector, handoffs, new systemd units under `deploy/debian/systemd/`). Do not discard them; build on them. If they conflict with your work, stop and report rather than reverting.
- 006 session 8 in its handoff records that the test host already mounts `/setup` (`tests/006-wizard/host/Pages/Setup.razor`) and 12 of 15 WIZ-12 cases pass. Three stay red for named reasons; fix exactly those three.
- `status.md` records one active blocker: 001 T047 waits for a setup API service to exist (from 006). Your work closes that chain.

## MVP scope (owner decision 2026-12-23)

Read `design/mvp-scope.md` first. The MVP is the installable Core appliance plus the first proof plus minimal operation: 001 install/activation, 002 validated-policy gateway, 003 private sign-in only, 004 basic event collection, 005 backup and restore. Everything else (007 beyond Core, 008 update pipeline, 009 beyond Core assembly needs, SEC-01–06, SC-xxx runs as gates) is deferred, not cancelled: tasks outside the slice stay unticked with reason "outside MVP scope". Owner decisions that affect your work: licence gate deferred past MVP; synthetic policy limits approved for the MVP demonstration only (marked not production-approved); independent verification runs as a separate agent per session — your evidence is marked not independently verified until covered.

## Work items, in order

### 1. Feature 006 — finish T048 GREEN (setup sequence page)

From `specs/006-wizard/handoff-006.md` session 8, three WIZ-12 cases remain red:

1. `AddingAnotherWebsitePreservesTheApprovedValuesOfTheFirstSite` expects a role Link named "Add another website". `src/CyberAus.OpenWAF.Web/Components/Setup/CompletionView.razor` renders a MudButton; change the card to render an anchor with that name (the test is the contract — do not weaken the test).
2. `ChangingTheHostnameAfterVerificationReturnsToTheWebsiteCard` expects an "Edit website" action on the verification card that returns to the website step while keeping the verification draft. Add it.
3. `ReopeningDuringActivationShowsTheRequestOnceAndDoesNotRepeatIt` expects the text "Activation already requested" and no Activate button when activation is already in progress. Add this state to `VerificationViewModel.cs`, fed by the activation operation status.

Then run the 15 WIZ-12 cases through `tests/006-wizard/run-browser.sh` (filtered to `SetupSequenceTests`), record the results, and tick T048 only if all pass with evidence saved under the feature's evidence directory. The production `/setup` page mount in the 003 web project is out of your paths: report what it needs instead of editing it.

### 2. Feature 001 — T047 setup API service and volume

Per `specs/001-appliance/tasks.md` T047 and its handoff: install the activation request service and its dedicated volume under `deploy/appliance/` and `deploy/debian/systemd/`. Only the setup API may write requests; it cannot write results. No listener, runtime socket or host mount in any container; extend the rendered-composition policy check to reject them. Where the service is not installed, the setup API reports that activation is unavailable. Follow the existing pattern of `deploy/appliance/activation/` and the unit files already present in `deploy/debian/systemd/`.

### 3. Feature 001 — register the new timer units

The untracked `openwaf-rules-refresh.{service,timer}` and `openwaf-policy-check.{service,timer}` exist under `deploy/debian/systemd/`. Per `specs/008-rule-updates/handoff-008.md`: add them to `install_appliance.py` only when their entrypoints exist, then enable them. Verify the entrypoints first; if an entrypoint is missing, implement it in 008's paths or report the gap — do not install a unit with no program to run.

### 4. Feature 006 — T044 GREEN (private API handlers)

Expose thin private Minimal API handlers over the tested services: enforce current grants, input validation, CSRF controls, idempotency and audit correlation. Run the targeted tests from T043's RED suite and repeat all earlier checks. This unblocks 007 Standard/Full and 008 T033; do not start those features yourself.

## Rules that apply throughout

- Write or keep the independently expected negative result before repairing any defect; preserve original failing evidence (save RED logs before fixing).
- Run tests with the repository tooling (`tools/test.sh` suites relevant to your feature, plus the feature's own runner) and record actual output. A missing tool or environment leaves the result open — say so explicitly.
- After each work item: update `status.md`, append to `CHANGELOG.md` and `NOTES.md`, tick tasks in the feature's `tasks.md` only with evidence, and update that feature's handoff so a context-free agent can continue. Keep entries belonging to other features intact.
- Stay within your assigned feature paths (006: `specs/006-wizard/`, wizard test and src paths; 001: appliance installer, activation, systemd units). If a change requires another feature's paths or a shared file, stop that item, record what is needed, and move to the next item.
- Do not resolve owner decisions still open (signer fingerprint, site values) and do not tick independent-verification tasks (T040, T045, T053, SC-xxx runs). List them as blocked with what they need. The licence-gate and policy-limits questions are already decided — see `design/mvp-scope.md`; do not re-open them.

## When you stop

Update the handoff of every feature you touched with: what was done, exact commands run, test results (pass/fail/open), evidence file paths, and the precise next action for the following agent. If you hit a blocker you cannot resolve from the files, write it into the handoff and `status.md` blockers table rather than working around it.