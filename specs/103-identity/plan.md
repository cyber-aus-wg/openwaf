# 103 · Private sign-in and grants · Implementation plan

**MVP · 25 December 2026 · Planned**

**Requires** · [100 · Compiled foundation](../100-foundation/spec.md)

## Technical context

**Responsibility** · Management NGINX, Authelia and grant enforcement.

**Reuse first** · deploy/identity/, deploy/management/, grants.py, tests/administration/. Treat existing interpreted code as a compatibility oracle during the port. Keep its tests until equivalent or stronger observable coverage passes.

**Test locations** · tests/administration/CyberAus.OpenWAF.Tests and tests/administration/CyberAus.OpenWAF.BrowserTests. Keep existing test paths for regression evidence. New C# tests go in the owning xUnit project or the planned integration test project.

Use a scope per privileged operation, current principal and destination-side authorisation. Keep the identity file and SQLite state under Authelia custody. Port only OpenWAF grant and watcher logic.

## Dependency and project decisions

Follow the [compiled architecture](../../design/OpenWAF-v2.md) and [reliability rules](../../design/dotnet-guidance.md). Fixture destinations exercise identity before 107. Real access to the installed host is a separate 109 decision.

**Consumers** · [107 · Setup API and operator sequence](../107-setup/spec.md). This is a handoff list only.

## Implementation sequence

### US1 · Enrol and authenticate privately

Retain private NGINX, Authelia and verified WebAuthn. Use configured claim mappings in C# and verify private hostname, cookie scope and independent destination checks. Keep the native identity database under its owner. Bind against synthetic private endpoints and the existing content fixture.

**Evidence** · Use disposable identities and fresh Chromium contexts. Confirm authorised access, failed direct navigation, expiry and a closed protected route when the provider stops.

**Original scope** · 003-T005–T007.

### US2 · End a grant deterministically

Port grant transitions and watcher decisions behind the identity interface. Preserve separation of actor and approver, immediate revocation, shorter expiries, inactivity at 45 days and revalidation within 12 months. Record use at the authoritative destination without adding write access to the setup container.

**Evidence** · Check the same grant before and after revocation at the destination and after reopening its store. Export synthetic identity and access events for the local delivery contract.

**Original scope** · 003-T008.

## Verification commands

From the repository root, use the same configuration and target for every step. The following baseline assumes a locked Release restore and build. Include the new xUnit project in the solution as soon as it exists.

```sh
dotnet test CyberAus.OpenWAF.slnx -c Release --no-build
bash tools/test.sh administration
```

The second command exercises the existing development harness. Preserve its original failures. Run the feature-specific observations above separately, including any required VM, live browser, restore and reconciliation exercises absent from the runner. A missing prerequisite blocks the affected observation. A compatibility suite that reaches into a later feature cannot certify that integration early. Do not ship the development harness.

## Constitution check

| Review | Application |
| --- | --- |
| I and VI · evidence | Use the adverse controls above before changing behaviour. Record the failing condition and the passing rerun with the same inputs. |
| II, III and V · authority | The destination owns the final decision. Bootstrap grants enrolment only. Restored data can never revive revoked access. |
| IV · reuse | Use a scope per privileged operation, current principal and destination-side authorisation. Keep the identity file and SQLite state under Authelia custody. Port only OpenWAF grant and watcher logic. |
| VII and VIII · release | Preserve previous eligible binaries and readable state. Run the prior implementation only on isolated copies during comparison. Keep raw evidence and secrets private. |
| IX and X · operations | Link obligations through [the control index](../control-owners.csv), update the affected guides and preserve site-specific gaps. |

## Cutover and rollback

Compare the current and proposed paths on equivalent disposable inputs. Reuse existing tests and correct any weak oracle before using it for parity. Disable the old writer before enabling a replacement. On divergence stop promotion, retain the failed evidence and restore an eligible prior version with current grants. Changes to persisted formats need before/after and interrupted-migration tests before deployment.

**Exit record** · Identity configuration, revocation watcher contract and private listener fragment. Record the commands and observations in `handoff-103.md` when implementation starts.
