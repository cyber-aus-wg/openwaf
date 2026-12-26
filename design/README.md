# Design

**Current decomposition** · [Compiled appliance](OpenWAF-v2.md) · [Active features](../specs/README.md) · [.NET conventions](dotnet-guidance.md) · [Constitution change](constitution-amendment-compiled-first.md). Earlier feature numbers and execution order below are historical.

Public design inputs for CyberAus OpenWAF. The feature packages under
[specs](../specs/acceptance.md) are derived from these and govern day-to-day work.

| Document | Contents |
| --- | --- |
| [OpenWAF-design.md](OpenWAF-design.md) | Problem, goals, feature decomposition, object model, runtime, component decisions and test requirements |
| [OpenWAF-implementation-plan.md](OpenWAF-implementation-plan.md) | Implementation order and the full theme mapping |
| [OpenWAF-portal.md](OpenWAF-portal.md) | Administration boundaries and documentation requirements |
| [OpenWAF-test-plan.md](OpenWAF-test-plan.md) | Individual cases, verdicts, evidence and release criteria |

[OpenWAF-specifications.md](OpenWAF-specifications.md) is a dated reading copy
(21 December 2026) of the specification set for people. It is not regenerated;
edit the individual documents under `specs/`.

## Decisions since 21 December 2026

| Date | Decision | Record |
| --- | --- | --- |
| 2026-12-23 | 006 is the setup wizard and 007 is Docker distribution. Provider access and community reporting stay deferred, unnumbered. The dated documents above still describe five features. | [Registration](../specs/006-007-integration.md) |
| 2026-12-23 | Constitution 2.0.0 applied for 006 and 007, with decisions D1 to D5 | [Amendment](constitution-amendment-006-007.md) |
| 2026-12-23 | 008 is rule updates; constitution 3.0.0 | [Amendment](constitution-amendment-008.md) |
| 2026-12-23 | 009 is consolidation; constitution 3.1.0; management NGINX and Grafana unchanged | [Amendment](constitution-amendment-009.md) |
| 2026-12-23 | Automated independent verification, owner as exception authority, CI gate for `main`; constitution 4.0.0 | [Amendment](constitution-amendment-verification.md) |
| 2026-12-23 | Owner answers to the review questions | [Decisions](owner-decisions-2026-12-23.md) |
| 2026-12-23 | Companion table corrected: `OpenWafTheme.cs` is present in the checkout; the other two companions stay unrestored (review item H-25) | [Decisions](owner-decisions-2026-12-23.md) |

## Companion documents not supplied

The design names these companions. Two are absent from this checkout and are
not reconstructed here. The third is present in the checkout.

| Named companion | Where the content currently lives |
| --- | --- |
| `OpenWAF-feature-decomposition.md` | Feature table in the design; ownership in [CONTRIBUTING](../CONTRIBUTING.md) |
| `essential-eight-tasks.md` | Work orders in each feature's `tasks.md` and [control matrix](../specs/control-matrix.json) |
| `OpenWafTheme.cs` | Present at `src/CyberAus.OpenWAF.Web/OpenWafTheme.cs`: static class `OpenWafTheme` with `CreateTheme()` |

Private generation inputs do not belong in this folder. See the ignore rules in
the repository root.
