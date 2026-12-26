# OpenWAF · Active Spec Kit features

Use [features.json](features.json) as the only scheduler. **100 is the sole initial feature.** The target for `implement` is 109. Only an explicit longer assignment advances into 110–117. The design amendment separates delivery order from runtime communication.

| Feature | Requires | Tasks | Output |
| --- | --- | --- | --- |
| [100 · Compiled foundation](100-foundation/spec.md) | Start | [20](100-foundation/tasks.md) | Versioned example corpus, dependency report, CLI startup transcript, digest inventory and packaged-image observations |
| [101 · Shared operations and durable drafts](101-services/spec.md) | 100 | [12](101-services/tasks.md) | Draft provider contract, operation call traces and restart evidence |
| [102 · Gateway and site validation](102-gateway/spec.md) | 100 | [13](102-gateway/tasks.md) | Reusable C# site validator, known gateway digest, approved fixture and independent decision records |
| [103 · Private sign-in and grants](103-identity/spec.md) | 100 | [11](103-identity/tasks.md) | Identity configuration, revocation watcher contract and private listener fragment |
| [104 · Local evidence and protected delivery](104-events/spec.md) | 100 | [11](104-events/tasks.md) | Compiled telemetry roles, service fragment, sanitised event examples and independent delivery receipts |
| [105 · Backup and restore engine](105-recovery/spec.md) | 100 | [11](105-recovery/tasks.md) | Compiled export and restore operations, isolated repository receipts and recovery instructions |
| [106 · Host isolation and activation](106-host/spec.md) | 101, 102 | [14](106-host/tasks.md) | Compiled host worker, activation mailbox contract, coherent status and unit definitions |
| [107 · Setup API and operator sequence](107-setup/spec.md) | 103, 106 | [16](107-setup/tasks.md) | Private API contract, eight isolated card results and evidence from one connected sequence |
| [108 · Compiled installer and appliance assembly](108-installer/spec.md) | 104, 105, 107 | [11](108-installer/tasks.md) | Published installer, tested runtime-only export, deterministic service manifests and fresh installation transcript |
| [109 · Installed appliance proof](109-mvp-proof/spec.md) | 108 | [10](109-mvp-proof/tasks.md) | Reproducible MVP evidence tied to one installed candidate and a second clean host |
| [110 · Inventory and execution trust](110-inventory/spec.md) | 109 | [28](110-inventory/tasks.md) | Versioned asset register, measured candidate baseline and execution evidence |
| [111 · Access, audit and recovery assurance](111-assurance/spec.md) | 110 | [67](111-assurance/tasks.md) | Evidence collection contracts, operating procedures, recovery exercise and per-site gap list |
| [112 · Maintenance and release eligibility](112-maintenance/spec.md) | 110 | [32](112-maintenance/tasks.md) | Compiled checks, deadline calculations, candidate selection and recovery-tested release coordination |
| [113 · Rule lifecycle and transport parity](113-rules/spec.md) | 111, 112 | [14](113-rules/tasks.md) | Compiled rule workflow, CLI and private HTTP parity report, digest and recovery observations |
| [114 · Operator portal, guides and dashboards](114-portal/spec.md) | 113 | [15](114-portal/tasks.md) | Published accessible portal, offline guides, role observations and complete browser journeys |
| [115 · Installation variants and migration](115-distribution/spec.md) | 114 | [10](115-distribution/tasks.md) | Eight independently checked variant/profile inventories and per-platform migration records |
| [116 · Independent integration and control evidence](116-integration/spec.md) | 115 | [13](116-integration/tasks.md) | Cross-profile comparison, performance results, evidence completeness matrix and open site obligations |
| [117 · Final candidate and promotion](117-release/spec.md) | 116 | [13](117-release/tasks.md) | Final manifest, signed release decision, reproduction instructions and unresolved obligation register |

## How to read the migration

- [Task map](task-map.csv) maps 458 source identifiers to one primary task or a named [hold](deferred.md). Source IDs within a story cover its test, delivery and observation steps together. A many-to-one mapping retains each original behavioural obligation. Earlier language, scheduling and repeated registration instructions are superseded.
- [Requirements](requirement-map.csv) map the 107 product requirements to a story, negative test, delivery and observation. The two deferred alternatives have no release obligation. OW numbers are new story requirements and SC numbers are feature exits. Existing FR identifiers stay stable.
- [Acceptance cases](case-map.csv) retain 121 exercises and expected results. Run the applicable local subset early, then use 116 for complete integrated evidence, 117 for the final SEC decision. The 109 synthetic demonstration is narrower. An earlier feature never waits for the full downstream test.
- [Control owners](control-owners.csv) assign the 30 work orders in the [matrix](control-matrix.json) without changing any control statement, role, trigger or inherited link. Its 107 baseline statements are distinct from the 107 product requirements. Legacy numerical references are provenance.
- [Archive](archive/README.md) contains the original task wording. 001–009, their handoffs, and any earlier `specs/delivery/` proposal are historical. The old dependency lists are void. Use one current handoff per active feature. Review the [extraction notes](../START-OPENWAF-V2.md) before the first migration.

### Completion semantics

Close a provider feature with a tested real implementation of its own boundary and versioned inputs. Use an agreed fixture at an unfinished peer boundary. Never certify a live integration from that fixture. Proof 109, integration 116 and release 117 execute the progressively wider joins. Site decisions remain separately attributable. A missing site value blocks the applicable site verdict and any dependent use, while an independently demonstrated engineering deliverable can still be recorded.
