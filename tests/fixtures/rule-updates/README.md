# Rule-update fixtures (feature 008)

One canonical corpus, read by the .NET tests in `tests/administration/CyberAus.OpenWAF.Tests/RuleUpdates/` and the Python tests in `tests/maintenance/rule_updates/`. Every expectation is written here by hand, from the spec, and is never copied from program output.

All values are synthetic.

- Signer fingerprints are placeholders (`0123...`, `fedc...`). They are not the OWASP signing identity and must never be used as a production trust reference.
- No private key, signature, archive or secret is committed. Signing keys are generated at test time and discarded. Archives are built at test time from the inert members in `archive/expected.json`; only their digest is fixed here.
- Engine and CRS facts are observed from the pinned gateway image (`ghcr.io/coreruleset/modsecurity-crs@sha256:f53985c6...`): CRS 4.25.2 and libModSecurity 3.0.18. The LTS support bound (`2027-07-01`) is the earliest date consistent with "Q3 2027" in the image's `docs/BACKPORT_POLICY.md`, adopted on 2026-12-23 until upstream publishes an exact date.
- Releases marked `engineMinimum` above 3.0.18, another branch, a draft, a preview or an ended branch are fixtures for negative cases, not real releases.
- The release catalogue is a normalised form. The live listing is not captured here: this session had no network access, so nothing in this folder is a recorded live response.

## Layout

| Folder | Contents | Read by |
| --- | --- | --- |
| `provider/` | Provider record; `invalid/` for each refusal; registry with a second CRS claim | RULE-01 |
| `settings/` | Settings; `invalid/` for each invalid channel combination | RULE-01, RULE-02 |
| `request/` | Submitted version requests; `invalid/` for ambiguous or unknown input | RULE-01 |
| `catalogue/` | Normalised release catalogue with mixed releases; `expected.json` gives the independent selection | RULE-02 |
| `clock/` | Controlled UTC timeline and hand-computed counts | RULE-03 |
| `archive/` | Inert archive members and the expected digest of the archive built from them | RULE-04, RULE-05 |
| `sites/` | Two site policies with distinct exclusions, one expired | RULE-06 |
| `receipts/` | Expected 1, 0, 1 baseline and a deliberately wrong expectation for observer checks | RULE-10, T004 |
