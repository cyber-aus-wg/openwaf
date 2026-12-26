# 117 · Final candidate and promotion · Implementation plan

**Release · 25 December 2026 · Planned**

**Requires** · [116 · Independent integration and control evidence](../116-integration/spec.md)

## Technical context

**Responsibility** · Candidate evidence, remediation and release decision.

**Reuse first** · tests/release/, tools/release/, specs/acceptance.md, release manifest and per-platform evidence from 116. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/release/ and the compiled verification tests. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Collect the final evidence in one manifest per candidate and platform. Read actual binary and image identities. Preserve artefacts and logs under the existing private evidence policy.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). Approval and distribution are separate authorised actions. No task grants signing authority or permits automatic publication.

**Consumers** · None. This is a handoff list only.

## Implementation sequence

### US1 · Freeze and inspect the candidate

Run SEC-01, SEC-02 and SEC-03 once per exact candidate over the union of all owner scopes. Freeze source, lock files and build provenance. Reconcile licences, direct and transitive dependencies, SBOMs, shipped assets, effective restrictions and real host responsibilities. Keep Grafana distribution review explicit.

**Evidence** · Match the observed candidate to the tested outputs. Verify no shipped OpenWAF Python or shell logic, runtime build tools, mutable code mounts or hidden build stages. Retain declared third-party component identities.

**Original scope** · 001-T037–T039, 002-T026–T028, 003-T052–T054, 004-T036–T038, 005-T053–T055, 006-T056–T058, 007-T033–T035, 008-T049–T051, 009-T055–T057.

### US2 · Repair and repeat the decision

Exercise the release decision with bad fixtures first. Run SEC-04 through SEC-06 and the full GATE-01 through GATE-06 fixture set from specs/acceptance.md. Match every 117 row in specs/case-map.csv to actual independent evidence after the final change. Assign and repair each confirmed finding at source with a regression, regenerate a new candidate after any correction and rerun all six checks and affected operational cases. Keep original failures, independent approvals and expiring dispositions. Repeat on every supported profile.

**Evidence** · Compare local and CI decisions. Verify all applicable P0 gates for pilot and P0 plus P1 for supported release. Never rebuild or retag after acceptance. Match installed digests and decision evidence exactly.

**Original scope** · 001-T040–T042, 002-T029–T031, 003-T055–T057, 004-T039–T041, 005-T051, 005-T056–T058, 006-T059–T061, 007-T036–T038, 008-T052–T055, 009-T058–T061.

### US3 · Close the release record

Reconcile all active checklists, control links, candidate identifiers, notices, change log, operating guides and commissioning records. Give each deferred alternative a separate disposition. Verify the real release authority and recorded distribution obligations before publication.

**Evidence** · Record the scoped decision and remaining site obligations. Exercise rollback instructions against the eligible prior release. Keep the archive immutable.

**Original scope** · 001-T043, 002-T032, 003-T058, 004-T042, 005-T059, 006-T062, 007-T039, 008-T056, 009-T062.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | One immutable candidate per assessment. A changed digest invalidates related evidence. No implementer approves their own exception. |
| IV · reuse | Collect the final evidence in one manifest per candidate and platform. Read actual binary and image identities. Preserve artefacts and logs under the existing private evidence policy. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Final manifest, signed release decision, reproduction instructions and unresolved obligation register. Record the commands and observations in `handoff-117.md` when implementation starts.
