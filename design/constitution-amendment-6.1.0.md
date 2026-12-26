# Constitutional amendment · Minimal corrections to 6.0.0

Applied as constitution 6.1.0 on 2026-12-26. Minor version: Principle XI is materially expanded
with a transitional rule and the Governance versioning rule is expanded; no principle is removed
or redefined. The remaining changes restore a clause dropped in 6.0.0 and clarify terms. No
installed appliance or code change follows from this amendment.

## Approval

| Role | Decision | Date |
| --- | --- | --- |
| Repository owner | Directed the six minimal amendments below after review of constitution 6.0.0. | 2026-12-26 |

Interface-owner reviews remain unrecorded for this amendment, as for 6.0.0. No exemption is
granted. Obtain applicable review before changing a live interface.

## Decisions and required negative checks

| Change | Scope | Adverse test |
| --- | --- | --- |
| XI transitional clause | Existing interpreted implementations named in the migration register may ship only until a verified successor and rollback are proven equivalent; no new interpreted product logic. | A shipped unit requiring an interpreter but absent from the migration register fails; a new interpreted product module fails. Home: 100 planning checks (OW-100-01) and 108 runtime-integrity checks (FR-009-02 to FR-009-04). |
| Governance precedence and mixed-amendment rule | Design documents are superseded except where a principle expressly delegates; mixed amendments take the highest bump and name removed or redefined principles. | A design document contradicting a MUST without a delegation fails the Constitution Check. |
| Addenda MUST NOT relax restored | Addenda may tighten, never relax; the addenda table is the canonical statement of feature ownership. | A constitution-part.md relaxing a MUST fails. Home: 100 planning checks (OW-100-01). |
| Design detail moved out | Activation request shape is specified by the owning feature (106); exact component versions are pinned in `design/`, not in the constitution. | A plan citing a version only in the constitution fails the Constitution Check. |
| Defined terms and independence | "Every installation variant", "carry no feature number", "client"; 109/116 verifier expectations pre-recorded and not editable by the implementing session; assessment by a non-implementing authority. | An editable expectation record or an implementer-performed assessment fails 109/116 evidence. |

The adverse tests above are specified, not executed. They are written and run at their home
features; until then they are open checks, not passes.

Note on 6.0.0: its MAJOR bump was not justified by the versioning rule as written (adding
Principle XI was a new principle). The number is left un-renumbered to preserve evidence links;
the mixed-amendment rule above prevents a recurrence.

Deferred, not addressed by this amendment: evidence retention periods and signing-key custody.
Record them against the owning features (104/111 and 112) rather than in this file.
