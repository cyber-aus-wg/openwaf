# Design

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

## Companion documents not supplied

The design names these companions. They are absent from this checkout and are
not reconstructed here.

| Named companion | Where the content currently lives |
| --- | --- |
| `OpenWAF-feature-decomposition.md` | Feature table in the design; ownership in [CONTRIBUTING](../CONTRIBUTING.md) |
| `essential-eight-tasks.md` | Work orders in each feature's `tasks.md` and [control matrix](../specs/control-matrix.json) |
| `OpenWafTheme.cs` | To be created by 003 under `src/CyberAus.OpenWAF.Web/` |

Private generation inputs do not belong in this folder. See the ignore rules in
the repository root.
