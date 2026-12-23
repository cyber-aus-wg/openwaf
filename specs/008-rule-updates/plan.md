# 008 · Rule updates · Implementation plan

[Spec](spec.md) · [Principles](constitution-part.md) · [Backlog](tasks.md) · [Review](checklist.md)

## Registration and boundaries

Extract at the OpenWAF repository root. New files live only under `specs/008-rule-updates/`. First reconcile the 006 and 007 registration instructions with the active checkout. Append 008 after 007 in AGENTS.md, status.md, the implementation sequence, feature indexes and `tools/verify_repository.py`. Update corresponding test expectations without relaxing previous checks. Preserve partially completed work. Run `python3 tools/verify_repository.py` before implementation and again after registration. No new root files or pre-filled handoff are supplied.

002 owns the composed policy and validator. 005 owns release decisions, durable activation and recovery using 001. 003 owns identity and catalogue. 004 owns audit delivery. 006 supplies private management operations and interface conventions. 007 renders variant packaging. 008 supplies discovery, rule acquisition, evidence and orchestration across these boundaries. Review any new egress or privilege with affected owners before enabling it.

## Architecture and proposed locations

| Target | Responsibilities and tests |
|---|---|
| `src/CyberAus.OpenWAF/RuleUpdates/` | Shared records and portable validation in the product namespace. Use noun classes and verb-phrase methods. Test serialization and validation in CyberAus.OpenWAF.Tests with xUnit. |
| `tools/maintenance/rule_updates/` | Extend existing maintenance tooling for discovery, constrained retrieval and staging. Use its native test runner in `tests/maintenance/rule_updates/`. No duplicate implementation of approval or activation. |
| `tools/maintenance/selection/` and `tools/maintenance/activation/` | Integrate existing 005 eligibility and recovery. Reuse the actual 002 validator and 001 installation interface. Test with independent receipts and controlled interruption. |
| `src/CyberAus.OpenWAF.Api/` | Thin private Minimal API over approved management operations. Verify scoped grants and CSRF controls server-side. No endpoint accepts arbitrary shell commands, source URLs, file paths or trust anchors. |
| `src/CyberAus.OpenWAF.Web/` | MudBlazor management view separate from the read-only catalogue. Use the established theme and Playwright Chromium suite. |
| `deploy/` and `tests/maintenance/rule_updates/variants/` | Extend 007 manifests and host scheduler integration. Verify the service inventory and network model independently. |

Confirm proposed subfolders against the actual checkout. Keep configuration in the established schema, privileged work in the trusted host boundary and test keys in isolated ephemeral fixtures. Use one canonical fixture corpus across languages. Use existing open-source tools for release discovery, OpenPGP verification and archive validation.

## Update protocol

1. **Discover.** Query [official releases](https://github.com/coreruleset/coreruleset/releases) using the approved network path and the [GitHub release API](https://docs.github.com/en/rest/releases/releases#list-releases). Handle pagination, caching, timeouts and rate limits. A global latest tag cannot identify all LTS patches. Keep the 15-minute policy check and independent six-hour catalogue refresh. A changed listing triggers immediate evaluation. Identical or cached metadata alone cannot prove current authorisation. Manual online mode reports availability without activation. Explicitly disconnected sites use the same scheduled local checks against approved imported material.
2. **Authenticate.** Use the [OWASP CRS release verification instructions](https://coreruleset.org/docs/1-getting-started/1-1-crs-installation/). Match the exact archive and detached signature for the selected tag. Verify with an established OpenPGP tool, an isolated trusted keyring and the independently approved full signer fingerprint. Validate the tag against authenticated content and approved digest. Account for approved download redirects without permitting arbitrary destinations. Never retrieve keys on demand from untrusted metadata. Test key rotation, revoked keys, ambiguous tags and reissued bytes. Do not assume upstream metadata is signed.
3. **Stage.** Keep immutable versioned rules separate from writable local configuration and the container image. If the current gateway bakes rules into the image, first establish a tested read-only policy mount through 001 and 007. Prove that only the intended collection loads, including after recreation. Limit bytes, time, entry count and expanded size using reviewed bounds. Verify before extraction and reject unsafe paths and unsupported file types. Preserve upstream notices. Never modify files being served.
4. **Approve.** Build the complete candidate with local policy and effective exclusions. Validate using 002 and a compatible pinned go-ftw suite. Retain provenance, test results and SBOM delta. Obtain 005 independent signed approval for this exact combination. An upstream OpenPGP signature proves source provenance only. Automatic operation consumes preauthorised, independently approved candidates. If approval is absent show Pending approval and leave production unchanged. No signing key in the updater.
5. **Switch and observe.** Under 005 control recheck current grants, revocations, compatibility, expiry, expected active revision, content digests and restore eligibility. Reconcile interrupted operations with the observed revision before retry. Verify the loaded collection using the actual deployment, configuration identity and an independent behaviour check. Use an authorised isolated canary or designated test endpoint for write tests. Never replay customer writes.
6. **Recover.** Record the failed revision and reason. Restore only a currently eligible previous combination through 005. Verify actual enforcement again. Isolate affected routes if neither revision is safe. Do not treat upstream unavailability alone as proof the active policy is invalid. Protect recovery references during cleanup. Retention is separate from independent backups.

## Operator contract

Proposed lifecycle — Checking → Available → Verifying → Staged → Pending approval → Applying → Verifying live → Active. Show No change, Rejected, Failed, Rolled back or Isolated as separate outcomes. Record the correlation ID, channel, observed version, digest, signer identity, timestamps, reason and next action. Do not display a success badge from a download alone.

| Variant | Scheduling | Operator access | Failure delivery |
|---|---|---|---|
| Core | Host timer invokes a transient job | Authorised host tool | Local status plus approved external delivery |
| Standard | Same host boundary | Host and private GUI | Local status plus approved external delivery |
| Monitored | Same host boundary | Authorised host tool | 004 integrated reporting |
| Full | Existing 005 coordination | Host and private GUI | 004 integrated reporting |

For customer-host require verified operator scheduling and maintenance evidence. For managed-debian integrate with existing host timers. No second scheduler for Full. No privileged container, engine socket, extra public listener or new mandatory cloud account.

In the private management settings show active and available versions, last successful check, last attempt and next check. Offer Check now, Review changes, Apply approved update, Import offline bundle and Retry where applicable. Place channel, automatic updates, connectivity, notifications and retention under Settings. Explain why an action is unavailable. Confirm the exact target for manual recovery. Never offer a bypass for signature or test failure. Apply the same decisions to headless actions. Keep rejection visible without exposing private payloads.

## TDD and execution order

Write tests before production changes. For each red task record the expected failure and why it occurred. A broken harness is not a valid red test. Implement the smallest passing behaviour, refactor, repeat the targeted tests and run prior regressions. Derive expectations from independent fixtures. Use xUnit for .NET contracts, services and request paths, existing native maintenance tests for host code, and Playwright Chromium for real browser behaviour. Verify exact call counts and order for critical actions and zero privileged calls on refusal.

Freeze contract fixtures first. Independent verifier fixtures and isolated management views can then be prepared in separate files. Complete candidate validation before activation. Test services before API handlers, and isolated view models before the connected page. Require the real signed fixture, real gateway and independent observer for end-to-end acceptance. Network unit tests use controlled local substitutes. Record a separately approved upstream interoperability check without publishing or modifying production.

## Essential Eight

Target the existing [ASD Essential Eight ML2 assessment baseline](https://www.cyber.gov.au/publication/essential-eight-maturity-model). Use `specs/control-matrix.json` and `specs/acceptance.md` as the authoritative assignments and time rules. Reconcile the current edition before release. Reuse the 30 owning work orders across 107 baseline statements. Do not assign them new owners in 008. Preserve separate engineering and customer outcomes. The following checks supplement existing evidence.

| Strategy | Verification for 008 |
|---|---|
| Patch applications | Track gateway, rule, provider tooling and application versions separately. Preserve vendor release times. Check 48-hour urgent and applicable 14-day deadlines using 005. A compensating rule never closes the underlying finding. |
| Patch operating systems | Check actual running host and container base. Require Debian update and reboot evidence or customer-host reports. An image or rule inventory cannot stand in for host evidence. |
| Multi-factor authentication | Require current administrator proof at private destinations. Test password-only denial, current password plus WebAuthn, session expiry and approved machine identity scope separately. |
| Restrict administrative privileges | Separate acquisition, approval, deployment and backup custody. Test immediate revocation, expired grants, 45-day inactivity and revalidation deadlines under the existing matrix. |
| Application control | Enforce approved executables and immutable inputs. Deny unknown helpers and provider-supplied executables. Require independent host and endpoint policy evidence. |
| Restrict Microsoft Office macros | Keep update media free of macro-based tooling. Preserve operator endpoint macro policy and negative enforcement evidence. |
| User application hardening | Test private-browser controls and safe rendering of untrusted metadata. Retain separately assessed user application and endpoint evidence. |
| Regular backups | Prove independent restore of effective policy, local exceptions, trust references and current revocation state before enabling unattended changes. |

Keep rule discovery, vulnerability feed freshness and patch deadlines distinct. Test one second before, exactly at and after applicable thresholds. For VUL-10 preserve six-hour refresh and the 24-hour incomplete threshold or earlier expiry or known unprocessed data. Mark failures immediately. Reconcile exact profile, asset, owner, source, UTC time, expiry, candidate digest, evidence reference, verdict and next review. Reject missing, stale, wrong-asset, duplicated or altered evidence. Follow matrix dependencies and individual failure actions. No product-only maturity claim.

| Requirement | Supplemental check | Inherited work orders |
| --- | --- | --- |
| FR-008-01 | RULE-01 | INV-10 EXE-10 |
| FR-008-02 | RULE-02 | APP-10 VUL-12 |
| FR-008-03 | RULE-03 | VUL-10 INV-11 |
| FR-008-04 | RULE-04 | EXE-10 APP-10 |
| FR-008-05 | RULE-05 | ADM-11 EXE-11 |
| FR-008-06 | RULE-06 | APP-10 ADM-12 |
| FR-008-07 | RULE-07 | EXE-10 APP-10 |
| FR-008-08 | RULE-08 | APP-10 VUL-13 |
| FR-008-09 | RULE-09 | ADM-10 BAK-12 APP-10 |
| FR-008-10 | RULE-10 | BAK-12 VUL-13 IR-10 |
| FR-008-11 | RULE-11 | BAK-10 BAK-11 |
| FR-008-12 | RULE-12 | IAM-10 IAM-11 ADM-11 |
| FR-008-13 | RULE-13 | USR-10 ADM-10 |
| FR-008-14 | RULE-14 | INV-10 VUL-11 OS-10 |
| FR-008-15 | RULE-15 | LOG-12 IR-10 IR-11 |
| FR-008-16 | RULE-16 | VUL-10 VUL-11 VUL-12 VUL-13 APP-10 |

All other work orders remain inherited, including enterprise endpoint and customer-side checks. Re-run each applicable existing test. Record independently reviewed scope decisions for exclusions.

## Constitution check and complexity tracking

Record these decisions before implementation and repeat against the running result. All checks start pending.

| Article | Required evidence |
|---|---|
| I | Actual loaded revision, rule action and independent origin observations |
| II | Refusal, interrupted recovery and no uninspected path |
| III | Effective privileges, egress list, listeners and mounts |
| IV | Reuse 005 and approved free tools. Justify any added code or network path in the decision record |
| V | Direct destination checks for management, host actions and approval |
| VI | Independent expected results and red-before-green history |
| VII | Verified provenance, independent approval, restore and revocation tests |
| VIII | Sanitised evidence, upstream notices and no private keys in public material |
| IX | Per-asset matrix results, remaining customer work and no unsupported certification |
| X | Independent operator completes update and recovery from local instructions |

No new general-purpose backend or signing authority is proposed. Keep Current unavailable beyond the approved CRS 4.25.x line until the compatibility decision is ratified. Review the [CRS support policy](https://github.com/coreruleset/website/blob/main/content/blog/2026-03-28-announcing-crs-v4-25-lts.md) before the LTS support window ends.

**NEEDS CLARIFICATION during integration** — resolve the exact approved source and redirect destinations, signer rollover policy, resource bounds, 005 approval delivery path and notification destination with the responsible owners. Record these in versioned configuration with negative fixtures. Where a required input is absent, block that operation and keep the last eligible state. Never invent an approval service or turn an unapproved source into a trusted one. Decided 2026-12-23 (review.md H-13, Q9a and Q9b): the source, redirects, bounds, retry policy and LTS date 2027-07-01 are as recorded in spec.md. The signer fingerprint and rollover remain a person's two-channel confirmation. Notification destination: none by default, local status only (review.md H-21).
