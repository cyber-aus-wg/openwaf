# 003 · Secure administration and documentation · Handoff

**Last updated**: 2026-12-22 · **Branch**: experimental · **Revision**: uncommitted on 6971572

## Stopping point

The portable slice is built and tested on loopback with synthetic data. Nothing
has been integrated with another feature, a site, or a release. The feature is
not complete.

## Next action

001 integrates `deploy/management/compose.yaml` (approved port, `identity-state`
volume owned 8000:8000, site files). Then finish T007 on the installed profile.

## Completed work

| Task | What exists | Evidence |
| --- | --- | --- |
| T002, T003 | `tests/administration/fixtures/`: inventories, grants, role change, guide set, unsafe link, duplicate, missing guide, stale status; session expiry is exercised live | `us2` and browser tests |
| T006 | `deploy/identity/`: password plus verified WebAuthn, admin group, in-memory sessions, SQLite, lost-authenticator recovery | Browser tests with a virtual authenticator |
| T010 | `tests/administration/us2/`, plus the UI-01 cases in `CyberAus.OpenWAF.BrowserTests` | Failed before `portal/build.py` existed; now pass |
| T012 | `src/CyberAus.OpenWAF/`, `src/CyberAus.OpenWAF.Web/`, `portal/hugo/`, `docs/administration/` | xUnit (all 67 palette rows), browser and publication tests |

## Outstanding work

| Task | State | Waiting for |
| --- | --- | --- |
| T001 | open | Confirmation by supplying teams and independent review |
| T004 | open | Wiring `tests/administration/run.sh` into `tools/test.sh` and CI; external denied path on a real network |
| T005 | partial | Expired and revoked **grants** at a destination, native destinations (PORT-04) |
| T007 | partial | Built and route-tested; integration and port exposure with 001, native destination roles |
| T008 | not started | A running 002 to prove portal loss leaves protection working (PORT-05) |
| T009, T014, T018 | open | Story checks against a release, installed inventory and replica |
| T011 | partial | Projection and secret rejection done; comparison with real installation results |
| T013 | partial | Atomic switch, rollback and revocation tested; no native route exists for the proxy to withdraw, and 005 has not consumed the output |
| T015-T017 | partial | Recovery copy is generated and link-checked; clean offline workstation, PORT-05 and PORT-07 walkthrough by an independent operator |
| T019-T048 | not started | Control work orders: site owners, providers, managed endpoints, paths outside this assignment (`config/`, `commissioning/`, `policies/`) |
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

## Configuration and usage

`tests/administration/run.sh` runs everything. Settings and site files are listed
in `deploy/management/README.md` and `deploy/identity/README.md`. Publication:
`portal/build.py publish INVENTORY --web WWWROOT --out DIR`.

## Tests executed

| Date | Command or case | Result | Candidate | Evidence |
| --- | --- | --- | --- | --- |
| 2026-12-22 | `dotnet test tests/administration/CyberAus.OpenWAF.Tests` | Passed (12) | uncommitted | console |
| 2026-12-22 | `python3 -m unittest discover -s tests/administration/us2` | Passed (10) | uncommitted | console |
| 2026-12-22 | `python3 -m unittest discover -s tests/administration/access` | Passed (11) | uncommitted | console |
| 2026-12-22 | browser tests through `rig.py`, Chromium 156 | Passed (22) | uncommitted | console |
| 2026-12-22 | `tools/test.sh repository contracts branding` | Passed | shared tree | console |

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

Open:

- The SMTP notifier and NTP source have not been exercised against real services.
- Grant leases (approval, expiry, idle limits) are not enforced at any
  destination. Access is Authelia group membership only.
- The recovery copy is generated beside the portal; nothing yet moves it off the
  appliance.
- The first-site step in Get started cannot be performed until 002's renderer is
  integrated, and says so.
- 200% zoom is emulated by halving the CSS viewport.

## Migration and rollback

No existing installation. Rollback of a publication is publishing the earlier
inventory again; recorded revocations still apply. Removing the fragment leaves
the `identity-state` volume, which holds enrolments.
