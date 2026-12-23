# 006 · Setup wizard and configuration API · Handoff

**Last updated**: 2026-12-23 · **Branch**: experimental · **Revision**: uncommitted (on bde589d)

## Stopping point

US1 (data contracts and draft store), T002 to T007, is built and its tests pass
on the server runtime, as are decisions R2 (draft rebase) and R3 (offered
settings) from `NOTES.md`. T001 is open only for its `status.md` entry. Nothing of
US2, US3 or US4 has been started. There is no screen, API or activation path.

This work was done ahead of the usual feature order, at the user's request,
while other agents worked on 001 to 005.

## Next action

Have the owner of `status.md` record 006, then tick T001. The next feature task
is T008 (WelcomeViewModelTests, red).

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| T002 | Draft fixtures with expected codes and projection refusals in `tests/006-wizard/fixtures/`, written before the rules; digests computed in Python | `evidence/006-t002-exclusion.log` |
| T003 | `SetupContractTests.cs` | `006-t003-red.log`: 46 failed, 5 passed against a naive reader |
| T004 | `SetupTypes.cs`, `SiteConfiguration.cs`, `SetupJson.cs`, `SetupRules.cs`, `SetupProjection.cs` in `src/CyberAus.OpenWAF/Setup/` | `006-t004-green.log`: 51 passed |
| T005 | `SetupDraftStoreTests.cs` | `006-t005-red.log`: 13 failed, 2 passed against a naive store |
| T006 | `SetupDraftStore.cs` | `006-t006-green.log`: 67 passed (all setup cases then present, plus T007) |
| T007 | `SetupIndependentTests.cs`; the combined two-site candidate is judged by `tools/contracts.py` | `006-t007-us1.log`: 1 passed |

| R2 | `SetupDraftStore.Rebase`, `ActiveSnapshot`, `RebaseResponse`, `SetupProjection.Compare`; `SetupRebaseTests.cs` | `006-r2-r3-red.log`: 10 failed, 5 passed against a naive version; `006-r2-r3-green.log`: 82 setup cases passed |
| R3 | `SetupRules.CheckOffered`, applied to every store write; same test file | Same logs |

Evidence is in `tests/006-wizard/evidence/`, which Git ignores, so it exists only
in this checkout. The tests are in
`tests/administration/CyberAus.OpenWAF.Tests/Setup/`. The T007 run was made by
the implementing agent; no independent person or agent has reviewed it.

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T001 | Open | `status.md` entry by its owner |
| T008 to T040 | Not started | Contracts are ready; views go in 003's web project, so agree with 003 |
| T041, T042 | Not started | 001 T046 installed; 002 validation |
| T043, T044 | Not started | `CyberAus.OpenWAF.Api`; 003 identity; 001 T047 needs this API's user ID |
| T046 to T062 | Not started | Earlier stories |

## Note for the screens (T016 to T035)

The 001 host service refuses any origin that is not already in the approved
network matrix (`ORIGIN_NOT_APPROVED`), including an origin given as a hostname.
The wizard cannot add one. The Website, Review and Verification screens must say
so, state that an operator changes the matrix first, and show the refusal in
plain words. `SetupProjection` reports the same code, matching address and port
exactly.

## Interfaces and dependencies

| Interface | Direction | Contract version | Real or stand-in |
| --- | --- | --- | --- |
| Site configuration (002) | Consumes and produces | `site` 1.0.0 | C# mirror of the schema, held to the shared examples |
| Activation request and result (001) | Will produce and consume | 1.0.0 | Read only; no C# type yet (T041) |
| `SetupContext`: approved origins, trust, profiles, policies, active revision | Consumes from 001 and 002 | None | Test fixture only |
| Activation status (R4, 001 building it) | Will consume | `activation-status` 1.0.0, in progress | No C# reader; see the gaps below |
| `SetupPrincipal`: subject, grant, expiry | Consumes from 003 | None | Constructed by tests |
| Setup draft and result projections | Provides to 006 screens and 007 import | 1.0.0 | No schema in `schemas/` |

## Decisions

| Date | Decision | Reason | Affected requirement |
| --- | --- | --- | --- |
| 2026-12-23 | Draft card values are optional; publication requires all | Safe fields are saved as they are entered | FR-006-02 |
| 2026-12-23 | The server derives owner, installation, ID, version, digest and last step | No client-supplied permission fields | FR-006-02 |
| 2026-12-23 | Stored host names are canonical lower-case ASCII; screens must normalise before saving | Browser and server need not agree on a normalisation | FR-006-01 |
| 2026-12-23 | Content digest is SHA-256 of sorted, compact JSON of site ID, expected revision and inputs | Reproducible outside C# (ASCII fixtures checked) | FR-006-02 |
| 2026-12-23 | `http-01` is refused as `UNSUPPORTED_CHALLENGE` | Amendment D3 | FR-006-06 |
| 2026-12-23 | Projection refuses rate, burst and exceptions rather than dropping them | No weakening | FR-006-07 |
| 2026-12-23 | R2: a draft changes base revision only by explicit rebase, which raises the draft version and reports differences; recorded in `contract.md` | Owner-authorised recommendation | FR-006-02, FR-006-12 |
| 2026-12-23 | R3: `site` stays 1.0.0; rate, burst and exceptions are refused on write (`NOT_OFFERED`) and in projection; certificate mode and application profile stay in the draft; recorded in `contract.md` | Owner-authorised recommendation | FR-006-07 |
| 2026-12-23 | The file store is in the shared assembly, marked unsupported in browsers; move it to `CyberAus.OpenWAF.Api` with T044 | That project does not exist and was outside this assignment | FR-006-02 |

## Configuration and usage

`tests/006-wizard/run.sh` runs the setup cases (.NET 10 SDK, Python with
`jsonschema`). The `administration` suite in `tools/test.sh` also runs them,
because they are in `CyberAus.OpenWAF.Tests`. No packages or project or solution
entries were added. The store takes a folder, a clock and an optional
pre-commit hook used by tests; no production folder or permissions are set.

## Tests executed

All on the uncommitted working tree, in a copy of the checkout so that builds did
not collide with other agents. SDK 10.0.116.

| Date | Command or case | Result | Candidate | Evidence |
| --- | --- | --- | --- | --- |
| 2026-12-23 | `tests/006-wizard/run.sh` (82 cases) | Passed | Uncommitted | Console; same cases in `006-all-dotnet.log` |
| 2026-12-23 | `dotnet test` of `CyberAus.OpenWAF.Tests` (94 cases) | Passed | Uncommitted | `006-all-dotnet.log` |
| 2026-12-23 | Release publish of the web project, warnings as errors | Passed | Uncommitted | `006-t002-exclusion.log` |
| 2026-12-23 | `tools/verify_repository.py` and the `tests/contracts` suite | Passed | Uncommitted | Console |
| | WIZ-01 in the WebAssembly runtime and through the 007 importer | Inconclusive (not run) | | |
| | WIZ-02 over HTTP with a real identity, or with a killed process | Inconclusive (not run) | | |

## Known issues and deviations

- The R4 status schema, as read on 2026-12-23, carries the active revision,
  approved origins and policy name, revision, digest and mode. It does not carry
  the **active site configuration**, which both candidate building (to keep the
  other sites) and rebase (to show differences) require. It also lacks policy
  limit defaults and maximums and the approved trust references. 001 and 002 need
  to add these or name another read path.
- `activeRevision` may be `null` there. A consumer must treat that as
  unavailable, not as `none`.
- `ApprovedPolicy` has no mode. When the status document is consumed, a `detect`
  policy must not be offered for a site that requires enforcement.
- The rebase report compares the draft with the live site; it cannot say which
  differences someone else introduced. An unset limit is listed with no new value,
  meaning the policy default applies, even if the default equals the live value.
- R3 narrows the Protection wireframe and `spec.md` WIZ-07 wording about
  exceptions: T024 to T027 must not show rate or exception controls.
- The store's per-draft lock is advisory between cooperating .NET processes. The
  folder itself is not flushed after the rename. Restart during save was
  simulated with a fault hook and a leftover partial file.
- The certificate choice has no ACME contact e-mail, which the wireframe shows.
- `SetupSummary` and `ActivationOperation` are types with rules only; nothing
  derives or writes them yet (T029, T042).

## Migration and rollback

No installation changes. Remove `src/CyberAus.OpenWAF/Setup/`, the `Setup/` test
folder and `tests/006-wizard/` to reverse it. No active revision is affected.
