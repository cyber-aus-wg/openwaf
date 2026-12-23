# Essential Eight · Supplemental test crosswalk

[Registration](006-007-integration.md)

Existing work orders retain their single owning requirement and acceptance test. The relationships below are additional regression obligations. Run the mandatory review task in both backlogs for every applicable work order, including those without direct UI or Docker implementation. Use the live matrix for assignment, applicability and dependencies.

## Feature checks

| Requirement | Check | Tasks | Subject | Inherited work |
| --- | --- | --- | --- | --- |
| FR-006-01 | WIZ-01 | T003–T004 | xUnit | INV-10 |
| FR-006-02 | WIZ-02 | T005–T006 | xUnit | ADM-10 BAK-10 |
| FR-006-03 | WIZ-03 | T008–T011 | Welcome | IAM-10 ADM-11 |
| FR-006-04 | WIZ-04 | T012–T015 | Administrator | IAM-11 ADM-10 ADM-12 |
| FR-006-05 | WIZ-05 | T016–T019 | Website | ADM-11 LOG-10 |
| FR-006-06 | WIZ-06 | T020–T023 | Certificate | ADM-12 BAK-11 |
| FR-006-07 | WIZ-07 | T024–T027 | Protection | ADM-10 |
| FR-006-08 | WIZ-08 | T028–T031 | Review | LOG-10 |
| FR-006-09 | WIZ-09 | T032–T035 | Verification | LOG-12 |
| FR-006-09 | WIZ-09 | T036–T039 | Completion | LOG-12 |
| FR-006-10 | WIZ-10 | T041–T042 | xUnit | EXE-10 BAK-12 |
| FR-006-11 | WIZ-11 | T043–T044 | Minimal API integration | IAM-10 ADM-10 LOG-10 |
| FR-006-12 | WIZ-12 | T047–T048 | Playwright Chromium | BAK-10 ADM-10 |
| FR-006-13 | WIZ-13 | T049–T050 | Playwright Chromium | END-10 USR-10 |
| FR-006-14 | WIZ-14 | T051–T052 | Playwright Chromium | LOG-12 IR-10 IR-11 |
| FR-007-01 | DCK-01 | T003–T004 | isolated Docker integration | INV-10 EXE-10 |
| FR-007-02 | DCK-02 | T005–T006 | renderer and Compose model | INV-11 ADM-10 |
| FR-007-03 | DCK-03 | T007–T008 | isolated Docker integration | LOG-12 EXE-11 |
| FR-007-04 | DCK-04 | T010–T011 | renderer and Compose model | INV-10 VUL-11 |
| FR-007-05 | DCK-05 | T012–T013 | isolated Docker integration | IAM-11 ADM-12 |
| FR-007-06 | DCK-06 | T014–T015 | isolated Docker integration | LOG-10 LOG-11 LOG-12 IR-10 |
| FR-007-07 | DCK-07 | T016–T017 | isolated Docker integration | ADM-11 EXE-11 BAK-11 |
| FR-007-08 | DCK-08 | T018–T019 | renderer and Compose model | APP-10 LOG-12 |
| FR-007-09 | DCK-09 | T021–T022 | isolated Docker integration | BAK-10 BAK-11 BAK-12 |
| FR-007-10 | DCK-10 | T023–T024 | isolated Docker integration | VUL-10 VUL-12 VUL-13 OS-10 APP-10 |
| FR-007-11 | DCK-11 | T026–T027 | isolated Docker integration | INV-10 VUL-11 EXE-10 |
| FR-007-12 | DCK-12 | T028–T029 | isolated Docker integration | IAM-10 BAK-12 IR-11 |


## Existing work orders

For both host profiles enumerate the exact statement and asset assignments, including customer endpoints and off-appliance authorities. Verify required owner, site, asset identity, version, timestamps, decision, evidence digest, expiry and recheck triggers. Reject missing, duplicate, stale, wrong-profile, wrong-asset, tampered and unexpected IDs. Require documented scope decisions. Keep evidence private. Preserve matrix dependencies, operator actions and failure responses. These are acceptance criteria, not observed passes.

| Order | Test | Engineering owner | Site owner | Acceptance | Recheck |
| --- | --- | --- | --- | --- | --- |
| ADM-10 | TEST-ADM-10 | Application engineer | Site access owner | Use a fake clock at each threshold minus one second, exactly on it and just after. Refuse unapproved grants. Ordinary login does not reset inactivity. Force revocation and restart during a short session. No new privileged operation succeeds after revocation or expiry. | At authorisation, on grant change, scheduled reconciliation and restart. |
| ADM-11 | TEST-ADM-11 | Site network administrator | Site access owner | From named test locations prove only the authorised admin and jump path can perform a harmless read. Verify refusal for an ordinary account, direct public path and non-approved web destination. Collect effective network, host placement and account policies. | At commissioning and on network, identity or role change. |
| ADM-12 | TEST-ADM-12 | Site identity administrator | Site access owner | Rotate the test credential. The prior credential is refused, the service continues with its replacement and neither value appears in logs, source, image history or evidence. | On provisioning, scheduled rotation, recovery use and role removal. |
| APP-10 | TEST-APP-10 | Release engineer | Site release owner | An unsigned or altered candidate is refused. A tested candidate with the expected digest takes traffic. Reject an updated tag still resolving to the old runtime digest. A failed smoke test retains or restores an approved release. | Per release, applicable advisory and rollback. |
| BAK-10 | TEST-BAK-10 | Platform engineer | Independent backup custodian | Write a labelled test record during backup and validate recovery to the declared cut. Omit one member. The incomplete snapshot cannot replace the last complete reference and the job alerts. | Per approved schedule and before migration or major upgrade. |
| BAK-11 | TEST-BAK-11 | Backup administrator | Independent backup custodian | Use disposable snapshots for two test tenants. Verify ordinary users and non-backup admins cannot read the other set, change or delete protected sets. Prove the backup administrator can perform an authorised restore. Append-only storage alone does not prove read isolation. | At deployment, permission and storage changes, and recovery exercises. |
| BAK-12 | TEST-BAK-12 | Recovery lead | Independent backup custodian | Recover a labelled transaction, configuration and policy at one point in time. Verify revoked access remains blocked. Refuse a mismatched or corrupt set. Fail if recovered age exceeds RPO, elapsed time exceeds RTO or a required workflow fails. | During commissioning, after restore-format changes and on the approved exercise schedule. |
| END-10 | TEST-END-10 | Platform engineer | Endpoint owner | A clean gateway fixture supports an appliance-only absence finding. Adding a PDF reader opens the PDF policy task. Missing workstation inventory remains unknown. The Chromium runner is assessed separately. | Per build, deployment and inventory change. |
| EXE-10 | TEST-EXE-10 | Platform engineer | Site platform administrator | Add an unknown benign file to a disposable package and replace one approved file without changing its path. The manifest diff flags both. Rebuilding the identical release produces the same list. | Each build, package change and extension installation. |
| EXE-11 | TEST-EXE-11 | Platform engineer | Site platform administrator | Run harmless approved and unapproved fixtures in each applicable class, including profile and temporary folders. Approved work succeeds, unapproved operations are denied and both decisions are recorded. Fail coverage for any path tested only in audit mode. Repeat after a real package update on the replica. | Before activation and after policy, image, mount or kernel changes. |
| EXE-12 | TEST-EXE-12 | Endpoint administrator | Site platform administrator | Import approved and denied inert fixture outcomes across profiles, temporary folders and other locations. Detect an audit-only policy, a missing blocklist or an uncovered file class. Retain endpoint and collector references. | At enrolment and after endpoint policy or baseline changes. |
| EXE-13 | TEST-EXE-13 | Security owner | Site platform administrator | Advance a review fixture to the due date and withhold approval. Flag overdue status. A new policy digest invalidates review evidence from the old release. | On change and at least annually. |
| IAM-10 | TEST-IAM-10 | Identity engineer | Site identity owner | Introduce a local login without a policy and an undeclared API route. Both fail coverage. Verify one test per applicable user class and service combination, including ordinary users. | Onboarding, route or provider changes and monthly reconciliation. |
| IAM-11 | TEST-IAM-11 | Identity engineer | Site identity owner | In isolated Chromium use a virtual authenticator with the test Authelia service. Verify password plus WebAuthn with user verification. Refuse password alone, disabled factors, missing verification, wrong issuer or role and expired or revoked access. Repeat at Grafana and all enabled direct paths. Import actual host-login evidence. | Each identity policy change, build and commissioning. |
| IAM-12 | TEST-IAM-12 | Application engineer | Site identity owner | Verify password-only access is denied, a customer can enrol and use the phishing-resistant option, and recovery cannot restore sensitive access at a weaker assurance level. | Before publishing a sensitive flow and after login changes. |
| INV-10 | TEST-INV-10 | Platform engineer | Site asset owner | Add a synthetic host and an unexpected package to separate fixtures. Remove one expected runtime image. The report identifies all three differences. A collector outage leaves prior records stale instead of silently deleting them. | On install or change and daily. Maximum discovery interval 14 days. |
| INV-11 | TEST-INV-11 | Release engineer | Site asset owner | Expire a fixture on the clock. Verify blocked promotion, a retirement ticket and removal from the live and recovery inventories. Unknown support dates require review. | Daily, on build and before rollback. |
| IR-10 | TEST-IR-10 | Security operations lead | Incident coordinator | Replay a labelled fixture per family at the test collector. Verify timely case creation, delivery, triage and incident decision. Withhold acknowledgement to demonstrate alternate routing. Missing targets block site acceptance. | Continuously for alerts and following changes to log routing or rules. |
| IR-11 | TEST-IR-11 | Incident coordinator | Incident coordinator | Exercise each event family through a simulated incident decision. Check plan activation, both notification records, fallback contact, acknowledgement and re-test date. An absent notification record remains a gap. | At commissioning, after plan changes and at the operator’s exercise interval. |
| LOG-10 | TEST-LOG-10 | Application engineer | Customer collector custodian | Perform one successful and one rejected fixture sign-in and a privilege change. Match each source event to the correct off-host record. Include failure at the IdP before redirect. No test secret may occur. | On integration, at commissioning and after identity changes. |
| LOG-11 | TEST-LOG-11 | Platform engineer | Customer collector custodian | Run a harmless labelled process and a benign PowerShell fixture where applicable. Match the command, actor and timestamp centrally, link transcript and event references, and verify one allowed and denied application-control record. A missing channel leaves that asset incomplete. | At enrolment, on policy change and daily health check. |
| LOG-12 | TEST-LOG-12 | Platform engineer | Customer collector custodian | With sharing disabled, interrupt the test collector, enqueue labelled events, restore it and reconcile unique IDs. Check refusal of an untrusted peer. A synthetic gateway administrator cannot modify received records. Exercise queue saturation on a replica and require a visible loss alarm. | On commissioning, collector changes and recovery. Check delivery continuously. |
| MAC-10 | TEST-MAC-10 | Endpoint administrator | Endpoint owner | Compare effective policy for ordinary and approved test users. Use an inert signed training document and an internet-labelled copy. Validate the ordinary-user denial, continued internet restriction for approved users, scan and API policies, and inability to change them. Any missing setting remains open. | At enrolment, on policy change and at each exception review. |
| OS-10 | TEST-OS-10 | Platform engineer | Customer host administrator | Use a disposable Debian VM and a controlled signed package fixture. Confirm refresh alone leaves the installed version unchanged. Confirm eligible update, rejection of an unapproved origin, recovery after lock contention and idempotence on a second run. | At installation, every scheduled cycle and on urgent notification. |
| USR-10 | TEST-USR-10 | Endpoint administrator | Endpoint owner | Check managed policy, a synthetic blocked advertising resource, an allowed control resource, absence of Java plugin capability and policy persistence after user changes and restart. Missing policy evidence fails the applicable check. | At browser update, baseline change and commissioning. |
| USR-11 | TEST-USR-11 | Endpoint administrator | Endpoint owner | Validate an effective policy export per software family. Demonstrate that ordinary documents still open and settings remain locked. Feed the importer a missing OLE policy, an audit-only rule and a mismatched reader version. Each causes a separate failure. | On install, software update or policy change. |
| VUL-10 | TEST-VUL-10 | Security engineer | Vulnerability manager | Freeze time, simulate a failed refresh and feed expiry. Ensure the last successful time is unchanged and the affected scan cannot return clean. A verified refresh restores eligibility. | Every refresh and before each assessment. |
| VUL-11 | TEST-VUL-11 | Platform engineer | Vulnerability manager | Provide a current container report alongside a missing host report and an unsupported firmware report. Host and firmware remain uncovered. With a stopped timer the independent monitor flags overdue assets. | Every 12 hours, after changes and after remediation. |
| VUL-12 | TEST-VUL-12 | Application engineer | Vulnerability manager | Table-test both urgent triggers independently, overlapping categories, unknown severity and late discovery. A 1 March 09:00 UTC release seen 19 hours later is due 3 March 09:00 UTC. At the deadline accept verified activation at that instant. One second late retains a breach. January 31 maps to February 28 or 29. | Each feed or inventory change and hourly for pending cases. |
| VUL-13 | TEST-VUL-13 | Platform engineer | Vulnerability manager | Install a kernel fixture without activating it. Keep the finding open. After the approved restart, verify the running build, fresh scan and service transaction. A rollback to an affected version reopens the finding and retains the initial deadline. | After install, restart, treatment, failover or rollback. |


## Statement index

Reconcile all 107 statement IDs against the live matrix before sign-off. If the baseline changes, review the delta and regenerate this mapping.

| ML2 statement | Strategy | Responsibility | Work | Required evidence |
| --- | --- | --- | --- | --- |
| E8-ML2-ADM-01 | Restrict administrative privileges | Shared | ADM-10 | grant-transitions.json |
| E8-ML2-ADM-02 | Restrict administrative privileges | Shared | ADM-10 | grant-transitions.json |
| E8-ML2-ADM-03 | Restrict administrative privileges | Shared | ADM-10 | grant-transitions.json |
| E8-ML2-ADM-04 | Restrict administrative privileges | Shared | ADM-11 | management-paths.json |
| E8-ML2-ADM-05 | Restrict administrative privileges | Shared | ADM-11 | management-paths.json |
| E8-ML2-ADM-06 | Restrict administrative privileges | Shared | ADM-11 | management-paths.json |
| E8-ML2-ADM-07 | Restrict administrative privileges | Shared | ADM-11 | management-paths.json |
| E8-ML2-ADM-08 | Restrict administrative privileges | Shared | ADM-11 | management-paths.json |
| E8-ML2-ADM-09 | Restrict administrative privileges | Shared | ADM-11 | management-paths.json |
| E8-ML2-ADM-10 | Restrict administrative privileges | Shared | ADM-11 | management-paths.json |
| E8-ML2-ADM-11 | Restrict administrative privileges | Shared | ADM-11 | management-paths.json |
| E8-ML2-ADM-12 | Restrict administrative privileges | Shared | ADM-12 | credential-rotation.json |
| E8-ML2-ADM-13 | Restrict administrative privileges | Shared | LOG-10, LOG-12 | identity-event-receipts.json, collector-reconciliation.json |
| E8-ML2-ADM-14 | Restrict administrative privileges | Shared | LOG-10, LOG-12 | identity-event-receipts.json, collector-reconciliation.json |
| E8-ML2-ADM-15 | Restrict administrative privileges | Shared | LOG-12 | collector-reconciliation.json |
| E8-ML2-ADM-16 | Restrict administrative privileges | External | IR-10 | triage-timeline.json |
| E8-ML2-ADM-17 | Restrict administrative privileges | External | IR-10 | triage-timeline.json |
| E8-ML2-ADM-18 | Restrict administrative privileges | External | IR-11 | incident-exercise.json |
| E8-ML2-ADM-19 | Restrict administrative privileges | External | IR-11 | incident-exercise.json |
| E8-ML2-ADM-20 | Restrict administrative privileges | External | IR-11 | incident-exercise.json |
| E8-ML2-APP-01 | Patch applications | Shared | INV-10 | inventory-diff.json |
| E8-ML2-APP-02 | Patch applications | Shared | VUL-10 | feed-health.json |
| E8-ML2-APP-03 | Patch applications | Shared | VUL-11 | scan-coverage.json |
| E8-ML2-APP-04 | Patch applications | Shared | VUL-11 | scan-coverage.json |
| E8-ML2-APP-05 | Patch applications | Shared | VUL-11 | scan-coverage.json |
| E8-ML2-APP-06 | Patch applications | Shared | VUL-12, APP-10, VUL-13 | patch-deadlines.json, release-transition.json, activation-report.json |
| E8-ML2-APP-07 | Patch applications | Shared | VUL-12, APP-10, VUL-13 | patch-deadlines.json, release-transition.json, activation-report.json |
| E8-ML2-APP-08 | Patch applications | Shared | VUL-12, APP-10, VUL-13 | patch-deadlines.json, release-transition.json, activation-report.json |
| E8-ML2-APP-09 | Patch applications | Shared | VUL-12, APP-10, VUL-13 | patch-deadlines.json, release-transition.json, activation-report.json |
| E8-ML2-APP-10 | Patch applications | Shared | INV-11 | support-status.json |
| E8-ML2-APP-11 | Patch applications | Shared | INV-11 | support-status.json |
| E8-ML2-BAK-01 | Regular backups | Shared | BAK-10 | backup-manifest.json |
| E8-ML2-BAK-02 | Regular backups | Shared | BAK-10, BAK-12 | backup-manifest.json, disaster-recovery-report.json |
| E8-ML2-BAK-03 | Regular backups | Shared | BAK-10, BAK-11 | backup-manifest.json, backup-access-matrix.json |
| E8-ML2-BAK-04 | Regular backups | Shared | BAK-12 | disaster-recovery-report.json |
| E8-ML2-BAK-05 | Regular backups | Shared | BAK-11 | backup-access-matrix.json |
| E8-ML2-BAK-06 | Regular backups | Shared | BAK-11 | backup-access-matrix.json |
| E8-ML2-BAK-07 | Regular backups | Shared | BAK-11 | backup-access-matrix.json |
| E8-ML2-BAK-08 | Regular backups | Shared | BAK-11 | backup-access-matrix.json |
| E8-ML2-EXE-01 | Application control | External | EXE-12 | endpoint-execution.json |
| E8-ML2-EXE-02 | Application control | Shared | EXE-10, EXE-11 | execution-manifest-diff.json, execution-decisions.json |
| E8-ML2-EXE-03 | Application control | Shared | EXE-10, EXE-11, EXE-12 | execution-manifest-diff.json, execution-decisions.json, endpoint-execution.json |
| E8-ML2-EXE-04 | Application control | Shared | EXE-10, EXE-11, EXE-12 | execution-manifest-diff.json, execution-decisions.json, endpoint-execution.json |
| E8-ML2-EXE-05 | Application control | Shared | EXE-10, EXE-11, EXE-12 | execution-manifest-diff.json, execution-decisions.json, endpoint-execution.json |
| E8-ML2-EXE-06 | Application control | External | EXE-12 | endpoint-execution.json |
| E8-ML2-EXE-07 | Application control | Shared | EXE-13 | execution-review.json |
| E8-ML2-EXE-08 | Application control | Shared | EXE-11, EXE-12, LOG-11, LOG-12 | execution-decisions.json, endpoint-execution.json, process-event-receipts.json, collector-reconciliation.json |
| E8-ML2-EXE-09 | Application control | Shared | LOG-12 | collector-reconciliation.json |
| E8-ML2-EXE-10 | Application control | External | IR-10 | triage-timeline.json |
| E8-ML2-EXE-11 | Application control | External | IR-10 | triage-timeline.json |
| E8-ML2-EXE-12 | Application control | External | IR-11 | incident-exercise.json |
| E8-ML2-EXE-13 | Application control | External | IR-11 | incident-exercise.json |
| E8-ML2-EXE-14 | Application control | External | IR-11 | incident-exercise.json |
| E8-ML2-MAC-01 | Restrict Microsoft Office macros | External | END-10, MAC-10 | software-applicability.json, office-macro-policy.json |
| E8-ML2-MAC-02 | Restrict Microsoft Office macros | External | END-10, MAC-10 | software-applicability.json, office-macro-policy.json |
| E8-ML2-MAC-03 | Restrict Microsoft Office macros | External | END-10, MAC-10 | software-applicability.json, office-macro-policy.json |
| E8-ML2-MAC-04 | Restrict Microsoft Office macros | External | END-10, MAC-10 | software-applicability.json, office-macro-policy.json |
| E8-ML2-MAC-05 | Restrict Microsoft Office macros | External | END-10, MAC-10 | software-applicability.json, office-macro-policy.json |
| E8-ML2-MFA-01 | Multi-factor authentication | Shared | IAM-10, IAM-11 | authentication-coverage.json, sign-in-results.json |
| E8-ML2-MFA-02 | Multi-factor authentication | Shared | IAM-10, IAM-11 | authentication-coverage.json, sign-in-results.json |
| E8-ML2-MFA-03 | Multi-factor authentication | Shared | IAM-10, IAM-11 | authentication-coverage.json, sign-in-results.json |
| E8-ML2-MFA-04 | Multi-factor authentication | Shared | IAM-10, IAM-11 | authentication-coverage.json, sign-in-results.json |
| E8-ML2-MFA-05 | Multi-factor authentication | Shared | IAM-10, IAM-11 | authentication-coverage.json, sign-in-results.json |
| E8-ML2-MFA-06 | Multi-factor authentication | Shared | IAM-10, IAM-12 | authentication-coverage.json, customer-mfa.json |
| E8-ML2-MFA-07 | Multi-factor authentication | Shared | IAM-10, IAM-11 | authentication-coverage.json, sign-in-results.json |
| E8-ML2-MFA-08 | Multi-factor authentication | Shared | IAM-10, IAM-11 | authentication-coverage.json, sign-in-results.json |
| E8-ML2-MFA-09 | Multi-factor authentication | Shared | IAM-11, IAM-12 | sign-in-results.json, customer-mfa.json |
| E8-ML2-MFA-10 | Multi-factor authentication | Shared | IAM-11 | sign-in-results.json |
| E8-ML2-MFA-11 | Multi-factor authentication | Shared | IAM-12 | customer-mfa.json |
| E8-ML2-MFA-12 | Multi-factor authentication | Shared | IAM-11 | sign-in-results.json |
| E8-ML2-MFA-13 | Multi-factor authentication | Shared | LOG-10, LOG-12 | identity-event-receipts.json, collector-reconciliation.json |
| E8-ML2-MFA-14 | Multi-factor authentication | Shared | LOG-12 | collector-reconciliation.json |
| E8-ML2-MFA-15 | Multi-factor authentication | External | IR-10 | triage-timeline.json |
| E8-ML2-MFA-16 | Multi-factor authentication | External | IR-10 | triage-timeline.json |
| E8-ML2-MFA-17 | Multi-factor authentication | External | IR-11 | incident-exercise.json |
| E8-ML2-MFA-18 | Multi-factor authentication | External | IR-11 | incident-exercise.json |
| E8-ML2-MFA-19 | Multi-factor authentication | External | IR-11 | incident-exercise.json |
| E8-ML2-OS-01 | Patch operating systems | Shared | INV-10 | inventory-diff.json |
| E8-ML2-OS-02 | Patch operating systems | Shared | VUL-10 | feed-health.json |
| E8-ML2-OS-03 | Patch operating systems | Shared | VUL-11 | scan-coverage.json |
| E8-ML2-OS-04 | Patch operating systems | Shared | VUL-11 | scan-coverage.json |
| E8-ML2-OS-05 | Patch operating systems | Shared | VUL-12, OS-10, VUL-13 | patch-deadlines.json, apt-transactions.json, activation-report.json |
| E8-ML2-OS-06 | Patch operating systems | Shared | VUL-12, OS-10, VUL-13 | patch-deadlines.json, apt-transactions.json, activation-report.json |
| E8-ML2-OS-07 | Patch operating systems | Shared | VUL-12, OS-10, VUL-13 | patch-deadlines.json, apt-transactions.json, activation-report.json |
| E8-ML2-OS-08 | Patch operating systems | Shared | INV-11 | support-status.json |
| E8-ML2-USR-01 | User application hardening | External | END-10, USR-10 | software-applicability.json, browser-policy.json |
| E8-ML2-USR-02 | User application hardening | External | END-10, USR-10 | software-applicability.json, browser-policy.json |
| E8-ML2-USR-03 | User application hardening | External | END-10, USR-10 | software-applicability.json, browser-policy.json |
| E8-ML2-USR-04 | User application hardening | External | END-10, USR-10 | software-applicability.json, browser-policy.json |
| E8-ML2-USR-05 | User application hardening | External | END-10, USR-10 | software-applicability.json, browser-policy.json |
| E8-ML2-USR-06 | User application hardening | External | END-10, USR-11 | software-applicability.json, document-policy.json |
| E8-ML2-USR-07 | User application hardening | External | END-10, USR-11 | software-applicability.json, document-policy.json |
| E8-ML2-USR-08 | User application hardening | External | END-10, USR-11 | software-applicability.json, document-policy.json |
| E8-ML2-USR-09 | User application hardening | External | END-10, USR-11 | software-applicability.json, document-policy.json |
| E8-ML2-USR-10 | User application hardening | External | END-10, USR-11 | software-applicability.json, document-policy.json |
| E8-ML2-USR-11 | User application hardening | External | END-10, USR-11 | software-applicability.json, document-policy.json |
| E8-ML2-USR-12 | User application hardening | External | END-10, USR-11 | software-applicability.json, document-policy.json |
| E8-ML2-USR-13 | User application hardening | External | END-10, USR-11 | software-applicability.json, document-policy.json |
| E8-ML2-USR-14 | User application hardening | External | END-10, USR-11 | software-applicability.json, document-policy.json |
| E8-ML2-USR-15 | User application hardening | External | LOG-11, LOG-12 | process-event-receipts.json, collector-reconciliation.json |
| E8-ML2-USR-16 | User application hardening | Shared | LOG-11, LOG-12 | process-event-receipts.json, collector-reconciliation.json |
| E8-ML2-USR-17 | User application hardening | Shared | LOG-12 | collector-reconciliation.json |
| E8-ML2-USR-18 | User application hardening | External | IR-10 | triage-timeline.json |
| E8-ML2-USR-19 | User application hardening | External | IR-10 | triage-timeline.json |
| E8-ML2-USR-20 | User application hardening | External | IR-11 | incident-exercise.json |
| E8-ML2-USR-21 | User application hardening | External | IR-11 | incident-exercise.json |
| E8-ML2-USR-22 | User application hardening | External | IR-11 | incident-exercise.json |
