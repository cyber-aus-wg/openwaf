# 006 · Setup wizard and configuration API · Acceptance review

[Registration and Essential Eight](../006-007-integration.md) · [Wireframes and screen contracts](wireframes.md) · [Service contract](contract.md)

- [ ] CHK001 Registration is approved and pre/post constitution decisions recorded.
- [ ] CHK002 WIZ-01 · The valid projection preserves IDs and revisions. Reject invalid inputs consistently on client and server. No secret survives projection. Evidence is linked for FR-006-01.
  - Open. 2026-12-23: passed on the server runtime only (handoff-006.md); WebAssembly and 007 importer not run.
- [ ] CHK003 WIZ-02 · Preserve the newest authorised draft. Report conflicts, deny another owner and never mutate active settings through autosave. Evidence is linked for FR-006-02.
  - Open. 2026-12-23: passed at the draft store with test principals (handoff-006.md); no HTTP, real identity or killed process.
- [ ] CHK004 WIZ-03 · Expose only valid actions. No public wizard, account takeover or reset of an active site. Evidence is linked for FR-006-03.
- [ ] CHK005 WIZ-04 · Access requires current grant and correct MFA. No weaker fallback, token replay or persisted secret. Evidence is linked for FR-006-04.
- [ ] CHK006 WIZ-05 · Only approved destinations are contacted. No arbitrary URL fetch. A green result belongs to the current inputs only. Evidence is linked for FR-006-05.
- [ ] CHK007 WIZ-06 · Reject invalid pairs. Resume pending challenges. Preserve eligible certificates or close the route. Never expose the key. Evidence is linked for FR-006-06.
- [ ] CHK008 WIZ-07 · No weakening, policy signing authority or unapproved override reaches the client. Explain affected settings. Evidence is linked for FR-006-07.
- [ ] CHK009 WIZ-08 · Cancel restores exactly the prior draft. Save updates the summary and invalidates affected checks. No secret is displayed. Evidence is linked for FR-006-08.
- [ ] CHK010 WIZ-09 · Block activation on incomplete evidence. Distinguish applied from independently verified. No eighth numbered step. Evidence is linked for FR-006-09.
- [ ] CHK011 WIZ-10 · No state mutation on refusal. Valid activation occurs once. Recover to an eligible version or isolate and audit the outcome. Evidence is linked for FR-006-10.
- [ ] CHK012 WIZ-11 · Deny before side effects, recover by operation ID, return field errors without internals and match one effective activation to one audit trail. Evidence is linked for FR-006-11.
- [ ] CHK013 WIZ-12 · Resume the earliest valid state. No skipped prerequisite, duplicate activation or repeated bootstrap. Preserve unaffected values. Evidence is linked for FR-006-12.
- [ ] CHK014 WIZ-13 · No horizontal document overflow or orphan focus. Local guide and separate recovery routes work within their trust boundaries. Protection continues. Evidence is linked for FR-006-13.
- [ ] CHK015 WIZ-14 · Each allowed write arrives once. Denial matches the expected rule with no dispatch, receipt or state change. Missing proof remains inconclusive. Evidence is linked for FR-006-14.
- [ ] CHK016 All eight views pass independently in both themes before the first sequence task starts.
- [ ] CHK017 Every denied, invalid or stale submission produces zero activation calls. Retrying the same operation yields one effective activation.
- [ ] CHK018 Complete initial setup, restart/resume, review/edit and rollback in Chromium. All specified widths fit without page-level sideways scrolling.
- [ ] CHK019 Review all inherited Essential Eight assignments, operator evidence and expiries. No unsupported maturity claim.
- [ ] CHK020 All six security gates ran on the final candidate after the last change. Repair, regression and rescan evidence agree.
- [ ] CHK021 Independent operator followed the delivered instructions. Handoff and status match observed results.
