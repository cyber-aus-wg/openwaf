# 007 · Docker distribution and installation variants · Acceptance review

[Registration and Essential Eight](../006-007-integration.md) · [Variants and operator flows](variants.md)

- [ ] CHK001 Registration is approved and pre/post constitution decisions recorded.
- [X] CHK002 DCK-01 · Start only the gateway with expected image and policy. Missing trust, policy or hostname prevents exposure. Evidence: tests/007-docker/test_core_gateway.py, evidence/007-docker/final-run.log (4 cases pass).
- [X] CHK003 DCK-02 · Equivalent effective settings and clear field errors. No silent merge, fallback or overwrite of existing operator changes. Evidence: tests/007-docker/test_site_declarations.py, evidence/007-docker/T006-green-overwrite.log (4 cases pass).
- [ ] CHK004 DCK-03 · No forbidden origin access or transient bypass. Log gaps are reported. Missing site evidence blocks site acceptance. Evidence is linked for FR-007-03.
- [ ] CHK005 DCK-04 · Each valid selection starts exactly the approved services. Wrong combinations are rejected before mutation. Evidence is linked for FR-007-04.
- [ ] CHK006 DCK-05 · Different installations have distinct keys. Restart preserves identity. Only private trusted setup is reachable before commissioning. Evidence is linked for FR-007-05.
- [ ] CHK007 DCK-06 · No unauthenticated dashboard or metrics port. Enforcement and local audit continue. Report loss and reconcile receipts. Evidence is linked for FR-007-06.
- [ ] CHK008 DCK-07 · No root mount, engine socket, host control or backup deletion authority. Required enforcement continues independently. Evidence is linked for FR-007-07.
- [ ] CHK009 DCK-08 · Same intended decisions and no duplicated writes. A healthy response alone is insufficient. Record effective digests. Evidence is linked for FR-007-08.
- [ ] CHK010 DCK-09 · Preserve current revocations, remove disabled routes and orphan services, retain eligible state and reject incompatible restoration. Evidence is linked for FR-007-09.
- [ ] CHK011 DCK-10 · Retain or recover only an eligible release, else isolate. No silent public self-signed fallback or unapproved restart. Evidence is linked for FR-007-10.
- [ ] CHK012 DCK-11 · Verify all identities and block each defective release. No source checkout, build tools, production keys or live registry publication required in tests. Evidence is linked for FR-007-11.
- [ ] CHK013 DCK-12 · Preserve defensible product results. Refuse installation assurance for missing evidence. Revoked privileges never reappear. Evidence is linked for FR-007-12.
- [ ] CHK014 All eight variant and host combinations have a clean-install result and an independent restore result. No unexpected published sockets.
- [ ] CHK015 All 12 directed variant changes per host profile either complete with preserved state or refuse safely before mutation with a tested alternative.
- [ ] CHK016 Every released artefact matches its approved digest. An invalid manifest or incomplete mandatory evidence stops promotion.
- [ ] CHK017 Review all inherited Essential Eight assignments, operator evidence and expiries. No unsupported maturity claim.
- [ ] CHK018 All six security gates ran on the final candidate after the last change. Repair, regression and rescan evidence agree.
- [ ] CHK019 Independent operator followed the delivered instructions. Handoff and status match observed results.
