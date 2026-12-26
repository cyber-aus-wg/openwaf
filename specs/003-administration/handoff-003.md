# 003 · Secure administration and documentation · Handoff

**Last updated**: 2026-12-23 · **Branch**: experimental · **Revision**: uncommitted on bde589d

## Change record, 2026-12-24 (Tier 1 brief, feature 006 WIZ-12, made by a 006 agent)

Files in this 003-owned project that changed, with the reason. The 003 owner reviews them; no 003 task is ticked by them.

- `src/CyberAus.OpenWAF.Web/Components/Setup/CompletionView.razor`: "Add another website" is an anchor, not a MudButton, and calls `OnAction("another")`.
- `src/CyberAus.OpenWAF.Web/Components/Setup/VerificationStep.razor`: adds the "Edit website" button (calls `OnAction("edit-website")`).
- `src/CyberAus.OpenWAF.Web/ViewModels/Setup/VerificationViewModel.cs`: `VerificationContext` takes an optional `Operation`; an in-progress activation shows "Activation already requested" and offers no Activate action.
- `tests/administration/CyberAus.OpenWAF.Tests/Setup/VerificationViewModelTests.cs`: one new case (red, then green), and the helper's `observed` parameter made nullable.

Evidence: `tests/006-wizard/evidence/006-t048-s9-*.log`. Details in `specs/006-wizard/handoff-006.md`, Session 9.
The production `/setup` page is still not mounted in this project.

## Change record, 2026-12-24 (feature 006 WIZ-13 fallback, made by a 006 agent)

Files in this 003-owned project that changed, with the reason. The 003 owner reviews them; no 003 task is ticked by them.

- `src/CyberAus.OpenWAF.Web/wwwroot/index.html`: appended an offline-fallback script (WIZ-13, FR-006-13). When the Blazor runtime cannot load (`blazor.webassembly.js` script error) or never starts (30-second timer), the static page replaces `#app` with a `role="alert"` card: "OpenWAF setup could not start in this browser", "Protection continues with the active configuration.", and local Setup guide (`docs/`) and Recovery guide (`docs/recovery/`) links. Blazor replaces `#app` once it runs, so the fallback disappears on a healthy load. The expected text was required by the red test `BlockedWebAssemblyLeavesAStaticPageWithTheLocalGuideAndRecovery` (`tests/006-wizard/browser/SetupExperienceTests.cs`) and existed nowhere before this change.

Evidence: `tests/006-wizard/evidence/006-s11-browser-full.log` (full browser suite 94 of 94, including the previously red blocked-WebAssembly case) and `006-s10-browser-run1.log`/`run2.log` (the red). Details in `specs/006-wizard/handoff-006.md`, Session 11. The production `/setup` page is mounted by commit 7ad165d (`Components/Setup/SetupPage.razor`); this change adds only the static fallback.

## Stopping point

The portable slice, grant enforcement at the management service, the separate
recovery package, the endpoint evidence check and the access path check are
built and tested on loopback with synthetic data. Nothing is integrated with
another feature or a site. The feature is not complete.

## Next action

Nothing calls `grants.py use` yet: each privileged enforcement point (006, and
the host tools of 001, 005, 008) must call it, and those call sites are owned
outside 003 (T031, T033 open). The grant-change journal (`grant-changes.jsonl`,
approver of each revocation and administrator change) is in place for 004 (H-16). 001 installs `deploy/management/compose.yaml` and
supervises `deploy/identity/grants.py watch` on the host. Then finish T007 on
the installed profile. T033 stays open until `grant-transitions.json` is saved
and the restart-during-session case is shown on the live stack.

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| T002, T003 | `tests/administration/fixtures/`: inventories, grants, role change, guide set, unsafe link, duplicate, missing guide, stale status; session expiry is exercised live | `us2` and browser tests |
| T006 | `deploy/identity/`: password plus verified WebAuthn, admin group, in-memory sessions, SQLite, lost-authenticator recovery | Browser tests with a virtual authenticator |
| T010 | `tests/administration/us2/`, plus the UI-01 cases in `CyberAus.OpenWAF.BrowserTests` | Failed before `portal/build.py` existed; now pass |
| (H-16, 004 change request) | `grants.py revoke ID --approver NAME` is required on the command line and refused without it. Every revocation, administrator grant and withdrawal is appended to `grant-changes.jsonl` beside the revocation list, never rewritten. Withdrawals name the governing grant, its approver and the cause. Python callers without an approver (004's tests) record `unrecorded`. Test first: seven cases red against the previous tool (unknown `--approver`, no journal), 18 of 18 green after | `us1` (18 tests); `evidence/003-administration/2026-12-23/us1-approver-journal-green.log` |
| T013 | Revocation now also applies to a build in progress and removes links to withdrawn guides | Two tests in `us2`, seen failing first |
| (T005, T031, T033 partial) | `deploy/identity/grants.py`: grants decide the administrator group | `us1`; `GrantTests.cs` on the live stack |
| (T031, T033 partial) | `grants.py use ID` records privileged use of a current grant (sets `lastUsedAt`, refuses non-current grants, writes nothing on refusal). Sign-in never records use. Test first: four cases red against the HEAD tool, green after | `us1` (13 tests); `evidence/003-administration/2026-12-23/us1-use-*.log` |
| (T015, T016 partial) | `portal/recovery/package.py`, `portal/endpoint.py`, recovery guide sections | `us3`, seen failing first |
| (T019, T021 partial) | `deploy/identity/access-paths.yaml`, `access_paths.py` | `access-coverage`, including injected defects |
| T012 | `src/CyberAus.OpenWAF/`, `src/CyberAus.OpenWAF.Web/`, `portal/hugo/`, `docs/administration/` | xUnit (all 67 palette rows), browser and publication tests |

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T001 | open | Confirmation by supplying teams and independent review |
| T004 | partial | `tools/test.sh administration` runs the suites; CI result and external denied path on a real network |
| T005 | partial | Grants covered at the portal; no native destination exists for PORT-04 |
| T007 | partial | Integration and port exposure with 001, native destination roles |
| T008 | open | A running 002 behind the same composition (PORT-05) and a native Grafana destination |
| T009, T014, T018 | open | Story checks against a release, installed inventory and replica |
| T011 | partial | Comparison with real installation results |
| T015 | partial | PORT-05 allow and denial pair with portal and WAF stopped (needs 002); PORT-07 operator |
| T016 | partial | Validation on a clean offline workstation |
| T017 | open | Independent walkthrough; 005 release checks |
| T019, T021 | partial | Inventory (`INV-10`), site and provider paths, `authentication-coverage.json` |
| T025, T027 | open | Grafana sign-in (see decisions), host console and jump-host evidence |
| T031, T033 | partial | Recording privileged use, host supervision of `watch`, site grant store, `grant-transitions.json` |
| T020, T022-T024, T026, T028-T030, T032, T034-T048 | not started | Site owners, providers, managed endpoints; `config/`, `commissioning/`, `policies/`, `tools/` paths have no owner or are outside 003 |
| T049-T051 | open | Real producer output, independent operator, matrix owners |
| T052-T058 | open | Final candidate, 005 release gates and the review |

## Interfaces and dependencies

| Interface | Direction | Contract version | Real or stand-in |
| --- | --- | --- | --- |
| Inventory (`asset`) | consumes from 001 | 1.0.0 | Stand-in fixtures |
| `portal-entry` | provides | 1.0.0 | Real builder output, validated by C# and Python |
| Compose fragment | provides to 001 | n/a | Passes `compose_policy.py`; not integrated |
| Publication directory, `revoked.json` | provides to 005 | n/a | Not consumed yet |
| Grafana sign-in | with 004 | n/a | Not started (no OIDC client configured) |

## Decisions

| Date | Decision | Reason | Affected requirement |
| --- | --- | --- | --- |
| 2026-12-23 | Grafana sign-in stays withheld until its revocation behaviour is shown. A destination that cannot end a session on revocation is not granted (principle V) | Accepted (review.md H-16, item 1) | — |
| 2026-12-23 | Each privileged enforcement point calls `grants.py use` when it authorises an action: the setup API, and the host tools of 001, 005 and 008. Sign-in never does. A privileged action without a current grant is refused and writes nothing; a test is required | Accepted (review.md H-16, item 3). Grants lapse after 45 days if a path omits the call, which fails closed | — |
| 2026-12-22 | Guides are maintained in `docs/administration/`; `portal/hugo/` holds only the site | One authoritative copy; plan names `portal/content/` | FR-003-05 |
| 2026-12-22 | Authelia's image healthcheck is disabled and Compose checks health | It writes to the root filesystem | FR-001 hardening |
| 2026-12-22 | No Blazor import map or fingerprinted entry script | CSP allows no inline script | FR-003-04 |
| 2026-12-22 | Identity re-reads groups on every request | Removal must apply at once | FR-003-03 |
| 2026-12-23 | Grants are enforced by a host tool that gives or withdraws the administrator group; no new service | Uses the existing per-request group check; ends running sessions | FR-003-03 |
| 2026-12-23 | The revocation list is separate from grant store and user file, and must exist | A restore must not return access; a lost list fails closed | FR-003-03 |
| 2026-12-23 | A grant is refused from the instant of each limit (day 45 included); 12 months is never more than 365 days | Stricter reading of ADM-10. `tools/contracts.py` still accepts exactly day 45 | FR-003-03 |
| 2026-12-23 | Grant changes are journalled append-only in `grant-changes.jsonl` with the approver of the governing grant; a CLI revocation needs `--approver` and is refused otherwise | 004 change request (approver of each grant change), review H-16 | FR-003-03 |
| 2026-12-23 | Privileged use is not inferred from sign-in; the site store maintains `lastUsedAt` | ADM-10: ordinary login must not reset inactivity | FR-003-03 |
| 2026-12-23 | Grafana stays without an OIDC client until revocation can be shown to end its own session | Plan: withhold a privilege the destination cannot enforce | FR-003-02, PORT-04 |
| 2026-12-23 | The management proxy publishes no native route; revoking removes the link, `routes.json` entry and guides. On this basis T013 is ticked; 005 consuming the output is integration | Native consoles are separate destinations | FR-003-06 |
| 2026-12-23 | Access register and grant tooling live in `deploy/identity/`, using the shared `access-grant` schema rather than `config/grants.schema.json` | `config/` has no owner; one schema | IAM-10, ADM-10 |
| 2026-12-23 | Endpoint evidence is current when bound to the asset's present software inventory digest; no age limit is invented. Record format is internal to 003 | Adding software must invalidate absence claims | FR-003-09 |

## Configuration and usage

`tests/administration/run.sh` runs everything. Settings and site files are listed
in `deploy/management/README.md` and `deploy/identity/README.md`. Publication:
`portal/build.py publish INVENTORY --web WWWROOT --out DIR`;
`portal/recovery/package.py build DIR/current --out COPY`;
`portal/endpoint.py ASSETS.json`. Grant records: `deploy/identity/README.md`.

## Tests executed

| Date | Command or case | Result | Candidate | Evidence |
| --- | --- | --- | --- | --- |
| 2026-12-22 | `dotnet test tests/administration/CyberAus.OpenWAF.Tests` | Passed (12) | uncommitted | console |
| 2026-12-22 | `python3 -m unittest discover -s tests/administration/us2` | Passed (10) | uncommitted | console |
| 2026-12-22 | `python3 -m unittest discover -s tests/administration/access` | Passed (11) | uncommitted | console |
| 2026-12-22 | browser tests through `rig.py`, Chromium 156 | Passed (22) | uncommitted | console |
| 2026-12-22 | `tools/test.sh repository contracts branding` | Passed | shared tree | console |

| 2026-12-23 | `python3 -m unittest discover -s tests/administration/us1` after the approver journal (H-16) | Passed (18); seven new or changed cases red before the change | working tree | `evidence/003-administration/2026-12-23/us1-approver-journal-green.log` |
| 2026-12-23 | `python3 -m unittest discover -s tests/monitoring/us1/test_access_adapter.py` (004, uses `revoke()` without an approver) | Passed (4) | working tree | console |
| 2026-12-23 | `tests/administration/run.sh` before changes | Passed (12, 10, 11, 22) | working tree | console |
| 2026-12-23 | `tests/administration/run.sh` after changes | Passed: xUnit 79 (includes 006's cases), us1 8, us2 12, us3 10, access 11, browser 24 | working tree | console |
| 2026-12-23 | `access-coverage`, added after that run | Passed (6) | working tree | console |
| 2026-12-23 | `tools/test.sh repository contracts branding website` | Website failed (1 of 12): generated guide pages stale; the others passed | shared tree | console |

| 2026-12-23 | `python3 -m unittest discover -s tests/administration/us1` (new `use` tests) | Passed (13); before the change, 4 new tests failed (`invalid choice: 'use'`) | working tree | `evidence/003-administration/2026-12-23/us1-use-*.log` |
| 2026-12-23 | us2, us3, access-coverage, access (live Compose, `openwaf-003-test`) | Passed (12, 10, 6, 11) | working tree | `evidence/003-administration/2026-12-23/unittest-us2-us3-coverage-access.log` |
| 2026-12-23 | `dotnet test tests/administration/CyberAus.OpenWAF.Tests` | Passed (99 of 99); an earlier run failed to build on an unread parameter in `src/CyberAus.OpenWAF.Web` (006's in-progress file), which later built | working tree | `evidence/003-administration/2026-12-23/xunit-rerun.log` |
| 2026-12-23 | Browser suite, live stack (`rig.py run`, Chromium) | 21 of 24 passed; `LayoutFollowsTheWidth(600)`, `TheMenuLoadsAndNavigates...`, `GuidesStayReadable...` failed (empty component list; `ERR_NETWORK_CHANGED`). Rerun of those cases with a name filter: 11 of 11 passed. Cause not found; treated as flaky, open | working tree | `evidence/003-administration/2026-12-23/browser-live.log`, `browser-rerun-3.log` |

These are local developer runs on one machine. No retained evidence package, no
CI run, no independent adjudication. PORT-01 to PORT-07 are not passed cases.

## Mapped groups (coordinator request from 004, review H-16)

`deploy/identity/groups.yml` defines `openwaf-analyst` and `openwaf-monitoring-admin`
as labels with `grants: []` and `signIn: withheld`. No access rule names them, the
identity service has no OIDC client, and `grants.py` manages only `openwaf-admins`.
Test first: `tests/administration/us1/test_groups.py` (red: catalogue absent), then
green (4 cases). `tests/monitoring/us3/test_policy.py::test_the_mapped_groups_are_defined_by_the_identity_service`
passes. The role-mapping case in that file is skipped because `jmespath` is not installed,
so the Viewer and Editor mapping is not evaluated here (004 to decide). Evidence:
`evidence/003-administration/2026-12-23/groups-monitoring-policy.log`, `us1-groups-green.log`.

## Call-site and change-request status (for other owners)

| Owner | Request | State |
| --- | --- | --- |
| 003 (this feature) | Record approver of each grant change; keep `lastUsedAt` maintained through `use` | Done in `grants.py`; no privileged call site is owned by 003 in this checkout |
| 001 | Install and supervise `grants.py watch`; call `use` from the host tools it installs | Open |
| 005, 008 | Call `use` before each privileged host step | Open |
| 006 | Call `use` from the setup API before each privileged change | Open |
| 004 | Pass the revocation approver from the access adapter (`--approver`); the library default records `unrecorded` | Open; 004 tests still pass |
| Integration owner (`tools/contracts.py`) | Refuse a grant idle for exactly 45 days, matching `grants.py` | Open, not in 003's paths |
| H-16 item 4 | Commissioning check that fails while the only recovery copy is on the appliance | Open; not started in 003 |

## Known issues and deviations

Failures found and repaired, each seen failing first:

- The dependency audit refused `Microsoft.AspNetCore.Components.WebAssembly`
  10.0.10 and 10.0.13 (GHSA-rqwp-67g9-2w53); 10.0.16 is pinned.
- Authelia would not start: an SMTP password variable also enabled a second
  notifier, and then the image healthcheck needed a writable root.
- `/routes.json` answered before authentication (nothing was served).
- With identity stopped, requests hung past 20 seconds instead of refusing.
- The menu drawer was closed on screens of 960 px and above.

- Browser enrolment failed in about 1 run in 4 (Playwright load-state wait never
  returning); it now asks the document, 14 of 14 passed.
- A revocation during a publication was undone by it, and revocation left links
  to withdrawn guides.
- Grant expiry and revocation were not enforced.

Open:

- The SMTP notifier and NTP source have not been exercised against real services.
- Grant enforcement takes effect only where `grants.py` runs; nothing installs it
  yet. Without it, access is group membership only.
- The recovery copy is generated beside the portal; nothing yet moves it off the
  appliance.
- The first-site step in Get started cannot be performed until 002's renderer is
  integrated, and says so.
- 200% zoom is emulated by halving the CSS viewport.

## Migration and rollback

No existing installation. Rollback of a publication is publishing the earlier
inventory again; recorded revocations still apply. Removing the fragment leaves
the `identity-state` volume, which holds enrolments.
The first `grants.py reconcile` removes the administrator group from anyone
without a current grant: record the grants first. To stop using it, stop `watch`
and set groups in the user file by hand.

## Delegated run, 2026-12-23 (no task ticked)

Re-ran the non-live suites on the current tree. Nothing new was built and no
task was ticked, because every open task still needs output from another
feature (001 installed profile, 002 running origin, 005 release, 006 call
sites), a site owner, an independent operator or an external provider.

| Command | Result | Evidence |
| --- | --- | --- |
| `python3 -m unittest discover -s tests/administration/{us1,us2,us3,access-coverage}` | Passed (22, 12, 10, 6) | `evidence/003-administration/2026-12-23/session-unittest.log` |
| `dotnet test tests/administration/CyberAus.OpenWAF.Tests` | Passed (254 of 254) | console |

Not run in this run: the live `access` suite (`rig.py`, Docker Compose) and the
browser suite (Chromium on the live stack). Their earlier results stand as
recorded above and are not re-verified here.

Stopping point: unchanged from the section above. Next action: the 001 host
service installs `deploy/management/compose.yaml` and supervises `grants.py
watch`; then T007 and T008 can run on the installed profile.

## Delegated run, 2026-12-23 (second, no task ticked)

Re-ran the portable suites on the tree as found (`git status` showed the 003
paths clean). `dotnet test` rewrote `src/CyberAus.OpenWAF.Web/packages.lock.json`;
reverted with `git checkout` as the feature note allows. Nothing was built or
ticked. Open tasks still need output from 001 (installed profile), 002 (running
origin), 005 (release), 006 (call sites), a site owner, an independent operator,
a Windows host or an endpoint owner, as listed in "Outstanding work".

| Command | Result | Evidence |
| --- | --- | --- |
| `python3 -m unittest discover -s tests/administration/{us1,us2,us3,access-coverage,access}` | Passed (22, 12, 10, 6, 11) | `evidence/003-administration/2026-12-23/session-rerun-*.log` |
| `dotnet test tests/administration/CyberAus.OpenWAF.Tests` | Passed (254 of 254) | same log |

Stopping point and next action are unchanged from the sections above.

## Delegated run, 2026-12-23 (third, no task ticked)

Feature pointer set to `specs/003-administration`; prerequisites checked. Read
status.md, tasks.md, both handoffs and the 001 handoff section on the management
fragment. Re-ran the suites on the tree as found. Nothing new was built and no
task was ticked: every open task still needs output from 001 (installed
profile on a host), 002 (running origin), 005 (release), 006 (call sites), a
site owner, an independent operator, a Windows host or an endpoint owner.
T004 stays partial (external denied path on a real network not shown).

| Command | Result | Evidence |
| --- | --- | --- |
| `python3 -m unittest discover -s tests/administration/{us1,us2,us3,access-coverage,access}` | Passed (22, 12, 10, 6, 11) | console, this session |
| `dotnet test tests/administration/CyberAus.OpenWAF.Tests` | Passed (254 of 254) | console, this session |

`dotnet test` rewrote `src/CyberAus.OpenWAF.Web/packages.lock.json`; reverted
with `git checkout`. No 003 containers were running at the end of the run.
Docker shows 004 containers (`openwaf-004-us3-*`) that were not created here and
were left alone. Browser suite (Chromium) not run in this session.

Stopping point and next action are unchanged: 001 installs
`deploy/management/compose.yaml` and supervises `grants.py watch`; then T007 and
T008 run on the installed profile. Call sites for `grants.py use` remain open in 001, 005,
008 and 006.

## Delegated run, 2026-12-23 (fourth: T012 link labelling and artwork checks, no task ticked)

Feature pointer set to `specs/003-administration`; prerequisites checked.

**T012 (TASK-PORT-02), tests added, not ticked.** New
`tests/administration/us2/test_link_labelling.py` (12 tests, run by `run.sh` through `us2`):

- The labelling rule itself, with a positive control and six named defects.
- Every published page (release A, guides plus the synthetic extension) keeps the rule: an
  external link is HTTPS, ends with "(external website)" and carries `noreferrer noopener`; a
  local link is not labelled external and opens no new window.
- Inline, autolink, bare and reference-style external links are all labelled by the render
  hook. A raw HTML anchor is not rendered at all.
- The Blazor source has exactly one external link (the upstream link in `Home.razor`), labelled
  and with `rel`. An upstream address that is not HTTPS is refused as `UNSAFE_LINK`.
- Artwork: `artwork/logo.png` is a square PNG of at least 512 px; `logo-dark.png` and the badge
  are reproduced exactly by `tools/artwork.py` from the originals; the dark variant has the
  same transparency; the published portal ships byte-identical copies; the menu and guides
  reference them.

These tests passed on the existing product, so there is no red against a missing feature. The
red shown is by mutation: with the label and `rel` removed from the render hook and from
`Home.razor`, two tests fail (`run3-mutation-label-removed.log`); both files were restored.
One test of mine was wrong and was removed after its first run (`run1-first.log`, 1 failure):
it required an external reference in the shipped guides, but the upstream reference is in the
menu, not the guides. The injected-link test is the positive control instead.

Evidence: `evidence/003-administration/2026-12-23/t012/` (`run1-first.log`,
`run2-after-test-correction.log` 12 OK, `run3-mutation-label-removed.log` 2 failures,
`run4-us2-all.log` us2 24 OK).

Not met, so T012 stays open:

- **"Final" artwork.** The spec says the artwork owner supplies the final square PNG. No record
  says the current `artwork/logo.png` is that final file (owner decision Q6 approves the group
  mark and puts `artwork/` outside the MIT grant; it does not name the product logo as final).
  Needs one line from the owner.
- **"Labelled if it tracks latest"** (`design/OpenWAF-portal.md`). The three upstream addresses
  in `portal/data/components.json` are unversioned, and the label does not say so. Saying so
  needs a field in the shared `portal-entry` contract (strict, `additionalProperties: false`),
  which changes only through CONTRIBUTING. Not changed here.
- The link rule in the running menu is read from source, not from a browser. The browser suite
  (live stack) was not run in this session.

Not run in this session: xUnit, us1, us3, access-coverage, the live `access` suite and the
browser suite. Their earlier results stand as recorded and are not re-verified here.

Stopping point and next action for the other tasks are unchanged. For T012: owner confirms the
final logo; the integration owner agrees a `portal-entry` field for an upstream reference that
tracks latest, then 003 writes that test first.

## Delegated run, 2026-12-23 (fifth, no task ticked)

Feature pointer set to `specs/003-administration` and prerequisites checked. Read
status.md, tasks.md, this handoff, the website handoff, and the blockers assessment
(no 003 item in it beyond section 3, 006 `?state=`, and section 4, 006 registration,
both owned by 006). The brief's step 2 contains a garbled instruction ("Continue T012
only if its whole text is met"); T012's text is not met (see the fourth run), so T012
was not continued.

Re-ran the portable suites on the tree as found. Nothing new was built and no task was
ticked. Every open task still needs a live stack, a site or owner value, an independent
operator, a Windows host or output from 001, 002, 005 or 006.

| Command | Result | Evidence |
| --- | --- | --- |
| `python3 -m unittest discover -s tests/administration/us1` | Passed (25) | `evidence/003-administration/2026-12-23/session-fifth-unittest.log` |
| `python3 -m unittest discover -s tests/administration/us2` | Passed (24) | same log |
| `python3 -m unittest discover -s tests/administration/us3` | Passed (10) | same log |
| `python3 -m unittest discover -s tests/administration/access-coverage` | Passed (6) | same log |
| `dotnet test tests/administration/CyberAus.OpenWAF.Tests` | Passed (254 of 254) | `evidence/003-administration/2026-12-23/session-fifth-xunit.log` |

Not run in this session: the live `access` suite (Docker Compose) and the browser suite
(Chromium on the live stack). The `dotnet test` run rewrote
`src/CyberAus.OpenWAF.Web/packages.lock.json`; it was reverted with `git checkout`.
`specs/001-appliance/handoff-001.md` shows as modified in the working tree; this run did
not touch it and it is left for its owner.

Stopping point and next action are unchanged: 001 installs `deploy/management/compose.yaml`
and supervises `grants.py watch`; call sites for `grants.py use` remain open in 001, 005,
008 and 006; then T007 and T008 run on the installed profile.

## Delegated run, 2026-12-24 (MVP sign-in slice, S-003, no task ticked)

Scope: MVP private management sign-in only (identity, session, grant enforcement,
lost-authenticator recovery). Portal (T011-T014, T049 portal part), WASM catalogue
(T012) and guide assembly are outside MVP scope and stay unticked for that reason.
Read: AGENTS.md, status.md, design/mvp-scope.md, tasks.md, checklist.md, this handoff.
No file under `deploy/identity/` or `deploy/management/` was changed. No
`src/CyberAus.OpenWAF.Web` file was touched. `tools/test-server/` was not read.

Commands run (logs under `evidence/003-administration/2026-12-24/`, git-ignored):

| Command | Result | Evidence |
| --- | --- | --- |
| `python3 -m unittest discover -s tests/administration/us1` | Passed (25) | `us1-run1.log` |
| `python3 -m unittest discover -s tests/administration/access-coverage` | Passed (6) | `access-coverage-run1.log` |
| `python3 -m unittest discover -v -s tests/administration/access` (live Compose rig, 11 cases, 33.7 s) | Passed (11) | `access-live-run1.log` |
| `dotnet build tests/administration/CyberAus.OpenWAF.BrowserTests` | 0 warnings, 0 errors | console |
| `python3 tests/administration/access/rig.py run dotnet test tests/administration/CyberAus.OpenWAF.BrowserTests --no-build` (full browser suite, live stack) | Failed 2, Passed 22 of 24 | `browser-live-run1.log` |
| Same rig, filter `AnApprovedAdministratorSeesEveryComponentOnce` or `LayoutFollowsTheWidth` (fresh stack) | Passed 10 of 10 | `browser-live-rerun-filtered.log` |

Browser failures in the full run: `AnApprovedAdministratorSeesEveryComponentOnce`
(no `.component` rendered) and `LayoutFollowsTheWidth(959, 2)` (sign-in stopped at
`/auth/2fa/webauthn`; static assets failed with `ERR_NETWORK_CHANGED`). Both pass on a
fresh stack. This is the same intermittent `ERR_NETWORK_CHANGED` flake already recorded
as open. Cause not found; not treated as fixed. Full-suite pass is not claimed.

Mount check: the root `compose.yaml` already includes `deploy/management/compose.yaml`,
and the live rig brings that fragment up on a loopback management address. The
sign-in slice is therefore mountable on the management listener. What is missing is
001's supervision of `deploy/identity/grants.py watch` on the host (see below).

Tick decisions (none changed):
- T005 stays open: PORT-04 has no native destination; IDENTITY-01 coverage not shown.
- T007 stays open: integration with the 001 installed profile and port exposure not shown.
- T008 stays open: needs a running 002 origin (PORT-05) and a native Grafana destination.
- T025, T027 stay open: Grafana OIDC is withheld (decision 2026-12-23 in this file);
  console and jump-host evidence absent.
- T031, T033 stay open: no site grant store connected; `grant-transitions.json` not saved;
  restart-during-session case not shown on the live stack.
- T026, T028-T030, T032 and T034-T048 are site, provider or endpoint owner work outside this package.

Change needed outside this package (001 installer, not edited here): the host-side
installer must install and supervise `deploy/identity/grants.py watch --grants G
--revocations R --users U --interval 300` (python3-yaml and python3-jsonschema required),
and report management as not ready until it runs. Without it, access is group
membership only.

Stopping point: unchanged. Next action: 001 installs the watcher; then rerun the full
browser suite until the `ERR_NETWORK_CHANGED` flake is explained; then T007 and T008 on the
installed profile; T031 and T033 once a site grant store and `grant-transitions.json` exist.

## 2026-12-25 (Pass 2 — T016 ticked)

Recovery package validated on a clean offline workstation (the second VM,
`REPLICA_NAME=second`, fresh `pristine` snapshot, no appliance installed):
publication built from `tests/administration/fixtures/valid/inventory-release-b.json`,
`portal/recovery/package.py build` produced separate `before-installation/`
and `recovery/` parts, copied by scp, and `package.py verify` inside the VM
exits 0 (manifest digests match). Required headings present in both parts;
offline/no-script link behaviour already covered by `tests/administration/us3`
(10 tests OK). T016 ticked.

## 2026-12-25 (Pass 2 — T021 ticked)

`deploy/identity/coverage.py` builds `deploy/identity/authentication-coverage.json`
from the access register and the management proxy template (one entry per
user class and service combination, judged by access_paths.check()); the
five `open:` paths are reported uncovered with their owners. RED first
(module missing), then GREEN: access-coverage suite 10 OK, CLI exit 0,
4 entries covered, 0 findings. T021 ticked. T019 stays open: the register
itself needs inventory (INV-10) and site/provider paths (T020).
