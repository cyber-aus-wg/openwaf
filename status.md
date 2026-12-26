# OpenWAF · Implementation status

**Target** · 109 Installed appliance proof

**Active** · [100-foundation](specs/100-foundation/spec.md)

**Next** · [T001](specs/100-foundation/tasks.md) · Compare the checkout and evidence to the migration register before changing code.

This is a planning reset against [experimental 2996e3e](https://github.com/cyber-aus-wg/openwaf/commit/2996e3eefa1b13222c117893586ad70a7e0fc395cbd38ad8651cd28302d51aff). No new feature is verified. The original task files contain 136 prior ticks. Consult the [previous status](https://github.com/cyber-aus-wg/openwaf/blob/2996e3eefa1b13222c117893586ad70a7e0fc395cbd38ad8651cd28302d51aff/status.md) and numbered handoffs for context. Reuse verified work. Do not transfer prior ticks automatically.

## Feature state

| Feature | State | Requires | Next |
| --- | --- | --- | --- |
| [100 · Compiled foundation](specs/100-foundation/tasks.md) | Ready | None | T001 |
| [101 · Shared operations and durable drafts](specs/101-services/tasks.md) | Waiting | 100 | T001 |
| [102 · Gateway and site validation](specs/102-gateway/tasks.md) | Waiting | 100 | T001 |
| [103 · Private sign-in and grants](specs/103-identity/tasks.md) | Waiting | 100 | T001 |
| [104 · Local evidence and protected delivery](specs/104-events/tasks.md) | Waiting | 100 | T001 |
| [105 · Backup and restore engine](specs/105-recovery/tasks.md) | Waiting | 100 | T001 |
| [106 · Host isolation and activation](specs/106-host/tasks.md) | Waiting | 101, 102 | T001 |
| [107 · Setup API and operator sequence](specs/107-setup/tasks.md) | Waiting | 103, 106 | T001 |
| [108 · Compiled installer and appliance assembly](specs/108-installer/tasks.md) | Waiting | 104, 105, 107 | T001 |
| [109 · Installed appliance proof](specs/109-mvp-proof/tasks.md) | Waiting | 108 | T001 |
| [110 · Inventory and execution trust](specs/110-inventory/tasks.md) | After MVP | 109 | T001 |
| [111 · Access, audit and recovery assurance](specs/111-assurance/tasks.md) | After MVP | 110 | T001 |
| [112 · Maintenance and release eligibility](specs/112-maintenance/tasks.md) | After MVP | 110 | T001 |
| [113 · Rule lifecycle and transport parity](specs/113-rules/tasks.md) | After MVP | 111, 112 | T001 |
| [114 · Operator portal, guides and dashboards](specs/114-portal/tasks.md) | After MVP | 113 | T001 |
| [115 · Installation variants and migration](specs/115-distribution/tasks.md) | After MVP | 114 | T001 |
| [116 · Independent integration and control evidence](specs/116-integration/tasks.md) | After MVP | 115 | T001 |
| [117 · Final candidate and promotion](specs/117-release/tasks.md) | After MVP | 116 | T001 |

## Evidence and exceptions

Record owner, revision, command, result, open dependency and next action in the feature handoff. Add its link here when started. Calculate eligibility from [the feature register](specs/features.json) and actual outputs. Update the rows after each checkpoint.

| Scope | What to check before crediting prior work |
| --- | --- |
| 100 | Check for local changes since the source revision. Preserve the six existing source projects and three solution test projects. Compare target frameworks, lock files and real CLI startup. |
| 102, 108, 116 | Reopen 009 T007 for its invalid build fixture and T017–T020 for observation gaps. Existence checks and the historical all-success equivalence result cannot prove protection. |
| 106, 107 | Force the result-before-status interleaving. Verify current grants, signed limits, connection, certificate and validation operations and a single effective activation. |
| 108, 109 | Existing Core and draft-stack runs are inputs. Demonstrate installed setup, compiled timer targets and producer installation, then repeat proof after a clean restore. |
| 110–117 | Preserve licence and SBOM review for pilot, source fingerprint approval, fresh site evidence, current revocations, deadlines and signed release inputs. Keep topology holds separate. |

## Outstanding integration work

Use [the feature map](specs/README.md) to identify the live join. Record the exact missing observation and responsible feature here, then proceed with unrelated eligible work. Do not reintroduce a feature-wide reciprocal dependency.
