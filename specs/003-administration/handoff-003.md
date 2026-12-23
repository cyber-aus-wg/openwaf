# 003 · Secure administration and documentation · Handoff

**Last updated**: 2026-12-23 · **Branch**: experimental · **Revision**: uncommitted on bde589d

## Stopping point

The portable slice, grant enforcement at the management service, the separate
recovery package, the endpoint evidence check and the access path check are
built and tested on loopback with synthetic data. Nothing is integrated with
another feature or a site. The feature is not complete.

## Next action

001 installs `deploy/management/compose.yaml` and supervises
`deploy/identity/grants.py watch` on the host. Run `website/build.py` for the
two changed guides. Then finish T007 on the installed profile.

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| T002, T003 | `tests/administration/fixtures/`: inventories, grants, role change, guide set, unsafe link, duplicate, missing guide, stale status; session expiry is exercised live | `us2` and browser tests |
| T006 | `deploy/identity/`: password plus verified WebAuthn, admin group, in-memory sessions, SQLite, lost-authenticator recovery | Browser tests with a virtual authenticator |
| T010 | `tests/administration/us2/`, plus the UI-01 cases in `CyberAus.OpenWAF.BrowserTests` | Failed before `portal/build.py` existed; now pass |
| T013 | Revocation now also applies to a build in progress and removes links to withdrawn guides | Two tests in `us2`, seen failing first |
| (T005, T031, T033 partial) | `deploy/identity/grants.py`: grants decide the administrator group | `us1`; `GrantTests.cs` on the live stack |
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
| 2026-12-22 | Guides are maintained in `docs/administration/`; `portal/hugo/` holds only the site | One authoritative copy; plan names `portal/content/` | FR-003-05 |
| 2026-12-22 | Authelia's image healthcheck is disabled and Compose checks health | It writes to the root filesystem | FR-001 hardening |
| 2026-12-22 | No Blazor import map or fingerprinted entry script | CSP allows no inline script | FR-003-04 |
| 2026-12-22 | Identity re-reads groups on every request | Removal must apply at once | FR-003-03 |
| 2026-12-23 | Grants are enforced by a host tool that gives or withdraws the administrator group; no new service | Uses the existing per-request group check; ends running sessions | FR-003-03 |
| 2026-12-23 | The revocation list is separate from grant store and user file, and must exist | A restore must not return access; a lost list fails closed | FR-003-03 |
| 2026-12-23 | A grant is refused from the instant of each limit (day 45 included); 12 months is never more than 365 days | Stricter reading of ADM-10. `tools/contracts.py` still accepts exactly day 45 | FR-003-03 |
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

| 2026-12-23 | `tests/administration/run.sh` before changes | Passed (12, 10, 11, 22) | working tree | console |
| 2026-12-23 | `tests/administration/run.sh` after changes | Passed: xUnit 79 (includes 006's cases), us1 8, us2 12, us3 10, access 11, browser 24 | working tree | console |
| 2026-12-23 | `access-coverage`, added after that run | Passed (6) | working tree | console |
| 2026-12-23 | `tools/test.sh repository contracts branding website` | Website failed (1 of 12): generated guide pages stale; the others passed | shared tree | console |

These are local developer runs on one machine. No retained evidence package, no
CI run, no independent adjudication. PORT-01 to PORT-07 are not passed cases.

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
