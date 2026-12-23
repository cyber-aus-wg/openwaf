# Blockers · Assessment and recommendations · 2026-12-23

Prepared by a delegated agent for the coordinating session. Each item gives what was
checked today, a recommendation and who decides. Nothing here is a decision. No blocker
was changed in code, and no container was removed.

## 1 · Stale 004 container breaks the 001 images source (001 T016, T018)

**Checked.** `docker ps -a` still lists `openwaf-004-us3-53eac6-logging-1` (image ID
`05a96fa22254`, up 12 hours) with seven other containers of the same 004 project.
`tools/inventory/collect.py` `images()` calls `docker image inspect` once per running
container and lets the first error fail the whole source.

**Recommendation: per-container reporting, and keep the source failed.** An appliance can
meet the same state after an image prune, so a clean stack only hides it. Record every
container that resolves, and list each one that does not under `unresolved` with its
container name, image ID and error. The source status stays `failed` (fail closed, prior
records stay stale as T018 requires), but the report now names the one container at fault.
A clean stack is still needed for the acceptance run, since the development host is not the
appliance.

**Test to write first** (`tests/appliance/us1/`): a fake `docker` with three running
containers, where `image inspect` fails for the second. Expect two image items, one
`unresolved` entry naming the second container, source status `failed`, and no deletion of
the earlier records for that container. It fails today because the first error discards
all three.

**Decides:** 001 owner. The 004 owner removes its own stack.

## 2 · Rollback gate for 001 T021: which inventory describes the predecessor

**Recommendation: the inventory snapshot saved with the predecessor release when it was
admitted, judged against today's `policies/support.json` and today's clock.** The running
inventory describes the release being left, and the recovery inventory describes media, so
neither says what a revert would start. `activate.py revert` refuses when that snapshot is
missing, unreadable or has a `blocked` entry (unsupported or undated). This needs the
admission step to keep the snapshot beside `release.json`, keyed by revision.

**Test to write first:** revert to a predecessor whose saved snapshot holds a component
past its support date is refused with no activation call. A predecessor with no snapshot is
refused. A supported one proceeds.

**Decides:** 001 owner, with 005 (which owns release selection and recovery).

## 3 · 006 T048: the `?state=` contract and where the cards mount

**Checked.** `specs/006-wizard/wireframes.md` ("Page sequence") already states that
`Pages/Setup.razor` owns `/setup` and `/setup/{Step}` with stable slugs, and restores the
last authorised draft on entry. `plan.md` places the views in `src/CyberAus.OpenWAF.Web/`.

**Recommendation.**

- `?state=` is **not** a product contract. The product page reads no state from the query
  string. The position comes from the saved draft, and the step from `/setup/{Step}` after
  the same guards as the timeline. A query that selects state would let a link skip a
  prerequisite, which WIZ-12 forbids.
- Seeding stays in the test host only: `tests/006-wizard/host` registers fake clients, and
  its own wrapper page reads `?state=` to pick a named scenario (as `CardScenarios` does for
  `/mount/{card}/{scenario}`). The existing red tests keep their addresses. Add one product
  test that `/setup?state=completed` on the real page changes nothing.
- The page mounts in the 003 web project as the wireframe says. The file is 006's
  (`Pages/Setup.razor`, `Components/Setup/`). 003 keeps `Home.razor`, the layout and the
  catalogue unchanged, and reviews the one route addition and the stylesheet link in
  `index.html`.

**Decides:** owner confirms the seam is test-only. 003 and 006 agree the route addition.

## 4 · 006 T001: owner approval of the 006 and 007 registration

**Checked.** Earlier sessions looked only in `specs/006-007-integration.md`. The record is
elsewhere: `design/constitution-amendment-006-007.md` opens with "applied as constitution
2.0.0 on 2026-12-23. The repository owner … accepted D1 to D5 and approved the changes".
`design/owner-decisions-2026-12-23.md` Q4 accepts constitution 3.0.0 and 3.1.0, which carry
the 006 and 007 text. The registration commit `d3729a0` is authored by the owner. Features
006 and 007 are in `AGENTS.md`, the constitution (4.0.0) and `status.md`.

**What satisfies T001:** that record, plus the dependency list in `status.md`, the feature
pointer check, a clean baseline (`git status` was clean at the start of this session) and
the existing handoff. All of those now exist.

**What an agent cannot supply:** confirmation that the owner personally made the approval
statement. It was written into the amendment file by an agent session, and the file notes
that no independent review is recorded. T001 was left unticked. One line from the owner
("the 006 and 007 registration is approved as recorded in the amendment") closes it.

## 5 · 009 Grafana and the 256 MiB member limit

**Checked.** `tools/consolidation/layers.py` reads the whole layer and each member into
memory. `MAX_MEMBER` is 256 MiB. Grafana's binary is 480.7 MiB, so the layer is
`uninspectable`.

**Recommendation: stream, do not raise the number.** The limit guards memory. The checks
on a regular file need its type, mode, path, size and at most a digest and the first bytes,
none of which needs the content held in memory. Hash each member in chunks and keep the
header bytes for the executable-type check. Keep bounds that still fail closed: a per-member
ceiling of 2 GiB, a total decompressed ceiling per layer, and a member count ceiling.
Raising the constant to 512 MiB would admit Grafana today and fail again on the next larger
binary, while doubling peak memory.

**Test to write first** (`tests/consolidation/layers/`): a synthetic layer with one sparse
member just over 256 MiB and one forbidden member after it. Expect the finding for the
forbidden member (today: none, the layer is uninspectable), and a peak memory bound. A
member over the new ceiling is still `uninspectable`.

**Decides:** 009 owner. Within 009 paths.

## 6 · 009 test folders not registered in `tools/test.sh`

**Checked.** The `consolidation` entry runs `baseline fixtures inventory publish context
layers gateway`. `tests/consolidation/` also holds `variants`, `schedule`, `assurance`,
`hardening`, `equivalence`, `adapters`, `contracts`, `services` and `telemetry`. So more than
the three named folders are outside the suite.

**The change:** extend the `for d in …` list in the `consolidation` case. `tools/test.sh`
is a shared file: it is **not** within 009 paths, and the integration owner (the
coordinating session, owner decision Q10) makes the edit.

**Recommendation.** Register `hardening` and `equivalence` now (recorded as passing, 22
tests). Register `variants`, `schedule` and `assurance` only when they pass: `variants` and
`schedule` fail today for reasons owned by 007 and by the missing timers, and a red suite
would hide other regressions. Until then list them as open in handoff-009, and run them by
direct invocation. Check the remaining folders before adding them. None of this was run
today.

## 7 · 004 monitoring suite needs `jmespath==1.0.1`

**Checked.** The pin is already in `tests/requirements.txt`. The host Python is externally
managed (PEP 668), so the package is absent, one check skips and the suite exits 1 by design.

**Recommendation: one repository virtual environment that `tools/test.sh` uses, not a
change to the test.** `tools/install-dev-tools.sh` creates `.venv` from
`tests/requirements.txt` (with hashes), and `tools/test.sh` puts `.venv/bin` first on
`PATH` and fails at the start if it is missing. CI installs the same file. Do not turn the
skip into a pass, and do not install into the system interpreter. Both files are shared:
the integration owner edits them. `status.md` says a `.venv` was created by hand; that is
not reproducible until the script does it.

## 8 · `packages.lock.json` drift after a local build

**Checked.** No `global.json` exists. The local SDK is 10.0.116. CI installs 10.0.405
(`.github/workflows`). `src/Directory.Build.props` sets `RestorePackagesWithLockFile` but
not locked mode, so a restore with a different SDK rewrites the lock file. The added
package (`Microsoft.DotNet.HotReload.WebAssembly.Browser`) is an SDK-supplied reference.
The cause is inferred from these facts and was not reproduced on both SDKs today.

**Recommendation: pin the SDK, then lock.** Add a root `global.json` naming one SDK version
with `rollForward: latestPatch` at most, used locally and in CI. Regenerate the lock files
once on that SDK and commit them. Then set `RestoreLockedMode` to true (at least in CI and
in the test scripts) so a drift fails the restore instead of rewriting a tracked file.
Do **not** exclude the lock file from tracking: it is a build input, and SEC-02 needs it to
check transitive dependencies. `global.json` is a shared root file (integration owner).

## 9 · Gateway image: findings with no fix (record, do not suppress)

Recorded from the 002 handoff scan of 2026-12-23 (Trivy, not rerun in this session).

| Field | Value |
| --- | --- |
| Component | Gateway image `ghcr.io/coreruleset/modsecurity-crs@sha256:f53985c6…` (Debian 13.8 base, CRS 4.25.2), owner 002 |
| Finding | CRITICAL CVE-2026-6653 in `libxml2`. Status: no fixed version published (`affected` or `fix_deferred`) |
| Others | 551 further findings, none with a fixed version: 87 HIGH, 211 MEDIUM, 227 LOW, 26 UNKNOWN (552 in total) |
| Fixable | None at that scan |
| Action | Nothing is suppressed or filtered. Recheck at every scan (SEC-03). Fix on the day a corrected package or image exists |
| Exception | None accepted. Only the owner may accept a scoped, dated exception (owner decision Q5). Without one the release gate stays closed |

**Recommendation.** Two things reduce the count without suppression, and both are already
directed: (a) the 009 Alpine gateway candidate (T016) removes the Debian base, so scan that
candidate and compare by component; (b) check whether the gateway loads `libxml2` at all
with the shipped rules and, if it does not, whether the package can be removed from the
image (removal is a fix under AGENTS.md). Neither was done today. The existing register is
`specs/005-maintenance/security-scan-2026-12-22.md`; the 005 owner adds this row there.

## 10 · Support dates in `policies/support.json`

Checked today against the official pages, fetched directly:

| Entry | Recorded | Vendor page today | Result |
| --- | --- | --- | --- |
| Alpine 3.24 | 2028-06-01 | alpinelinux.org/releases: v3.24, branched 2026-06-09, end of support 2028-06-01 | Matches |
| Alpine 3.25 | 2028-11-01 | alpinelinux.org/releases: v3.25, branched 2026-12-03, end of support 2028-11-01 | Matches |
| Debian 13 and recovery media | 2028-08-09 | debian.org/releases/trixie: full support "until August 9th, 2028"; LTS "until June 30th, 2030", with fewer architectures | Matches |
| Python 3.14 | 2030-10-31 | devguide.python.org/versions: end of life 2030-10 (scheduled, may change; month only) | Matches the month. The day is the repository's assumption |

Limits of this check: it was made by the implementing side through a page-reading tool,
not by an independent verifier, and the pages were read once. The Debian host entry still
shows `checked: 2026-12-22`; the file was not edited. The NOTES entry saying Alpine 3.24 is
supported "until at least 2026-10" is wrong and already superseded. Priority products
without a date (Node, Grafana, Go, Prometheus, nginx-unprivileged, Playwright base, rsyslog
base) stay `review` and still block.
