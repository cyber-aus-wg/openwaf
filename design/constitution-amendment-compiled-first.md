# Constitutional amendment · Compiled implementation and feature ownership

Applied as constitution 6.0.0 in this Spec Kit package. Major version because ownership, execution order and the shipped implementation boundary change. The original principles I–X, technical thresholds, two profiles, independent observations, authority and control baseline remain binding. No installed appliance or code change follows from extraction.

## Approval

| Role | Decision | Date |
| --- | --- | --- |
| Repository owner | Directed retirement of the existing feature queues, redistribution of their tasks, C# as default and integration of the supplied .NET guidance. | 2026-12-25 |

This record captures the requested planning change only. Interface owner reviews, acceptance evidence, site decisions and any publication approval remain unrecorded. Obtain applicable review before changing a live interface. No exemption is granted.

## Decisions and required negative checks

| Change | Scope | Adverse test |
| --- | --- | --- |
| New feature ownership | OW-100-01, all source IDs | Reject an unassigned task, duplicate owner, backwards reference, cycle or old queue selected for implementation. |
| Compiled shared behaviour | FR-009-08, FR-009-09, FR-009-10 | Fail on a browser reference to privileged services or different CLI and API decisions. |
| Runtime integrity | FR-009-02, FR-009-03, FR-009-04, FR-009-11 | Fail a release with a mutable executable mount, an OpenWAF interpreter entry point or an unlisted layer. |
| Honest recovery | FR-001-09, FR-006-10 | Delay status publication after an applied result. Reject false final isolation, silent replay and unverified recovery. |
| Evidence | FR-009-06, FR-009-07 | Reject structural-only behaviour checks, wrong middle outcome, missing observations and failed measurements. |

Revert the planning overlay using the pre-extraction snapshot if necessary. Keep existing evidence tagged with its original version. The [amended design](OpenWAF-v2.md) overrides scheduling sections of earlier designs and registration notes.
