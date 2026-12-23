# 006 · Shared data and service boundaries

[Wireframes](wireframes.md) · [Plan](plan.md) · [Reference design](reference/OpenWAF-wizard-design.md) · [CSS](reference/wizard.css) · [Interactive mock](reference/OpenWAF-wizard.html)

The three original reference files are unchanged visual aids. This feature owns setup. The historical 003 placement, demo defaults and simulated checks are superseded by the requirements here. Never deploy the mock, its JavaScript or test routes.

## Build data first

Use the repository schema as the authority. Extend existing contracts only where necessary. These are proposed projections, independent of MudBlazor. Keep JSON fixtures in the test project. Run the same valid and invalid examples through the server, WASM and 007 importer.

| Type | Data and validation |
|---|---|
| SetupDraft | Schema version, opaque draft ID, installation, site ID, owner scope, expected active revision, draft version, last eligible step and typed site inputs. Derive identity on the server. No client-supplied permission fields. |
| WebsiteSettings | Public DNS name, approved internal host or IP, HTTPS port 1–65535, expected certificate identity, trust reference and application profile. Reject URL credentials, paths in host fields and collisions after normalisation. |
| CertificateSettings | Mutually exclusive mode, reference, applicable challenge and renewal choice. Provisioning returns a scoped handle. Require matching name and chain, valid dates and key pairing. Never serialise key bytes in a draft. |
| ProtectionSettings | Approved policy ID and version, typed request bounds, rate and burst, permitted exceptions with owner, reason, scope and expiry. Reject out-of-policy values. |
| ValidationResult | Immutable candidate digest, base revision, policy and trust versions, expiry, per-check status and field issues. A browser result never authorises Apply. |
| ActivationOperation | Stable operation ID and request identity, caller scope, previous and candidate revisions, phase, observed revision, recovery outcome and safe error code. |
| SetupSummary | Derived masked changes, trusted management links, evidence times and outstanding operator actions. Do not echo submitted secrets. |

Write xUnit tests for missing, null, oversized, conflicting and duplicate fields, unknown versions and discriminators, canonical round trips, invalid IDN/port values, redaction and equality across import paths. Use a separate protected server store with atomic optimistic writes. Keep secrets, tokens and trust decisions out of web storage and URLs. Never save incomplete input as active configuration.

## Rebasing a stale draft

Decided 2026-12-23 (R2). A draft moves to a newer active revision only by an
explicit rebase; saving never does it. The caller states the draft version it
saw. The server supplies the active revision and configuration; the client
cannot. A rebase keeps the inputs, sets the expected revision and raises the
draft version, so no earlier validation result applies. It returns a
`SetupSummary` of the revision change and of each `site` member the draft would
now change, with references masked and no evidence times. It is refused,
changing nothing, when the draft version has moved, the draft is not stale, or
the active configuration is missing or disagrees with the revision.

The report compares the draft with the live site. It does not say which of those
differences someone else introduced since the draft's old revision.

## Offered settings

Decided 2026-12-23 (R3). `site` stays at 1.0.0. The first release offers only
settings the gateway enforces. Request rate, burst and exceptions are not offered
until 002 supports them per site: the draft store refuses them (`NOT_OFFERED`),
and projection still refuses them. Certificate mode, challenge, renewal, private
issuer and application profile stay in the draft and are not part of `site`.
This narrows the protection row of the table above and the Protection wireframe.

## Proposed private Minimal API

Use the existing management hostname. Route only the approved paths. No public listener or separate host port. Anonymous bootstrap is confined to the local enrolment mechanism described in the wireframe. All configuration routes require current administrator authority, including reads. Protect cookie-authenticated writes against CSRF and enforce the expected origin. Deny forged proxy identity, stale sessions and cross-site object access at the destination.

| Relative to `/api/setup` | Behaviour |
|---|---|
| GET /capabilities | Return supported methods, profiles, limits and enrolment status for this principal. Do not return identity secrets. |
| POST /drafts, GET or PUT /drafts/{id} | Create, resume or conditionally save a draft. Issue ETag and require If-Match on changes. Return 412 on mismatch. Explain reload and preserve unsaved edits for comparison. |
| POST /drafts/{id}/rebase | Require If-Match. Move a stale draft to the observed active revision and return the differences, as above. |
| POST /drafts/{id}/connection | Check only an operator-approved destination and port with bounded timeout. Validate resolved addresses at connect time, reject redirects to other destinations, block infrastructure endpoints, verify TLS and send no user credentials. |
| POST /drafts/{id}/certificate | Submit to the authorised provisioning service. Stream imports under strict bounds. Return status and a reference. No logging request bodies. |
| POST /drafts/{id}/validate | Rebuild the complete candidate and run 002 checks without publishing. Return a result bound to this version. |
| POST /drafts/{id}/activate | Require current revision, fresh authority, validation reference and idempotency key. Return 202 with operation location. Same key and payload returns the existing operation. Changed payload or stale base returns 409. |
| GET /operations/{id} | Read current state after reload or timeout. Never replay activation just because the connection dropped. |

Use 400 for malformed messages, 401/403 for missing authority or denial, 422 for safe field problems and 503 for unavailable dependencies. Return stable field identifiers and a correlation ID. Test every handler through HTTP with a service spy, then use real services and a controlled appliance.

## Activation request (001)

Contract: [request](../../schemas/activation-request.schema.json) and
[result](../../schemas/activation-result.schema.json), accepted 2026-12-23.
Write the candidate to `candidates/<sha256>.json`, then the request to a
temporary name not ending in `.json` and rename it to
`requests/<operationId>.json`. The setup API runs as user 8060, the only
identity the host lets write there, mounts `requests/` and `candidates/`
read-write and `results/` read-only, and reports activation as unavailable where
those mounts are absent.

The host publishes
[`results/status.json`](../../schemas/activation-status.schema.json) on every
run, at boot and after the admission record changes, readable by group 8060 only:

- `activeRevision`: **null means unavailable**, not `"none"`. `"none"` means no
  site is active.
- `activeSite`: the served `site` 1.0.0 document, for keeping other sites and for
  rebase differences. Null when nothing is active or it cannot be confirmed; with
  a revision other than `"none"`, treat null as unavailable.
- `origins`: approved address and port pairs.
- `trustReferences`: `secret:trust/...` names of unexpired authorities. Names
  only; no key or certificate content is published.
- `policies`: name (`ApprovedPolicy.Id`), revision (`Version`), digest, mode and
  `limits`. Only enforcing policies appear: the host refuses a detect-mode bundle,
  so none can be offered. `limits` (`defaults`, `maximums`) comes from the signed
  bundle's `settings.json` and is **null where none is signed, which today is
  every bundle** (002 does not write them yet). Do not substitute numbers; treat
  such a policy as not offerable until limits are signed.

The status does not list application profiles or certificate references. Treat an
absent file as activation unavailable. It is advice: the host checks every request
again, but it does not check limit maximums. A changed bundle or secret shows
after the next run (`systemctl start openwaf-activation.service`).

The host refuses any origin that is not already in the approved network matrix
(`ORIGIN_NOT_APPROVED`), including an origin given as a hostname. The wizard
cannot add one. The Website, Review and Verification screens must say so, state
that an operator changes the matrix first, and show this refusal in plain words.

## Critical service assertions

1. Authorise, load the scoped draft, lock the deployment and compare both versions. Deduplicate under lock. Save a durable operation record before any irreversible effect.
2. Revalidate policy, trust, allowed origins and complete signed candidate. Verify recovery eligibility and audit availability. Record intent. Verify zero publication calls if any precondition fails.
3. Ask 001 to switch once. Observe actual revision, HTTPS identity, a harmless allowed request and a controlled policy denial with independent origin logs. Never infer protection from an HTTP success alone.
4. Persist the outcome and audit through 004. On failed health verification restore an eligible previous revision and verify it. If none is safe, isolate the affected route and show recovery instructions. On interruption reconcile observed state before retry. Inject faults at each boundary and assert call order, counts, lock release and retained audit evidence.

## Browser completion gate

Use xUnit with Playwright Chromium. Run each page in isolation at 390 and 1280 px first. Then test the real sequence at 320, 390, 599, 600, 959, 960, 1279, 1280 and 1920 CSS px in both themes. Include keyboard-only use, 200% zoom, long translated labels, slow saves, history, reload, token expiry, competing sessions, missing API and lost apply response. Assert no clipped controls, sideways page scrolling, focus loss or covered actions. Verify reachable help even on failure. Capture only sanitised traces with synthetic data.
