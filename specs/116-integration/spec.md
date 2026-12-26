# 116 · Independent integration and control evidence

**Post-MVP · 25 December 2026 · Planned**

**Requires** · [115 · Installation variants and migration](../115-distribution/spec.md)

## Problem and scope

A reviewer needs repeatable observations of the real candidate across application, host, recovery and administration boundaries. No observer can grade itself. A missing mandatory observation prevents a passing verdict. Keep synthetic proof separate from real-policy measurements and customer evidence.

**Information exchanged** · Independent expectation, request and run IDs, origin change, observed version, complete evidence set, exception and control result.

**Limit** · The tested input is a candidate, not a promoted release. 117 uses these results if digests still match.

## User stories and acceptance

P1 establishes the first usable capability. P2 extends that capability. Both are required for feature exit. These story priorities are independent of the P0 and P1 release gates.

### US1 · Verify application equivalence with independent evidence · P1

**OW-116-01** · The reviewer compares normal business operations, measured origin receipts and enforcement against the same controlled reference instance.

**Adverse case** · An all-success response sequence with missing counters or an unmeasured digest cannot pass. A dead origin is not an enforcement success.

**Independent acceptance** · Record operation-specific outcomes, false positives, p50/p95/p99, throughput, errors, CPU, memory and six-hour soak. Compare against the frozen baseline in the adverse direction for each metric. No measure may be more than 10 per cent worse and memory growth must be under 5 per cent during the six-hour soak. Require a genuine 1, 0, 1 control proof. List unsupported cases.

**Inherited obligations** · FR-002-09, FR-002-11, FR-002-12, FR-009-07.

### US2 · Join all operating paths · P2

**OW-116-02** · An operator can install, verify, explain, change, undo and restore the same revision using only the published instructions.

**Adverse case** · A skipped suite, stale revision, administrative outage, contradictory inventory or lost audit source prevents a complete operational verdict.

**Independent acceptance** · Reconcile every applicable case against the same candidate and recorded environment. Require real commissioned observations for site claims. Retain failed and inconclusive results with owners and next checks.

### US3 · Reconcile controls without overclaiming · P2

**OW-116-03** · Release owners see separate engineering, candidate and site results with every missing observation attributable.

**Adverse case** · A missing asset, expired record, stale feed or unrelated application patch cannot become a pass.

**Independent acceptance** · Mutate each evidence category independently. Preserve ownership, original deadlines and failures. Leave unsupported and unverified site claims visible. No deployment-wide maturity claim is inferred from the build.

**Inherited obligations** · FR-009-17.

## Functional requirements

The original requirement numbers remain stable. Historical numbers inside their wording identify component contracts. The prerequisite list above controls the build. Perform local checks in this feature and the full downstream cases at the assigned integration stage.

| ID | Required-outcome | Cases |
| --- | --- | --- |
| FR-002-09 | Bind the comparison to one IIS instance, build and state store. Reconcile run, request, reset and invocation identity and reject mismatches. | RIG-01, RIG-02, WAF-01 |
| FR-002-11 | Test legitimate traffic independently of the marker. Run version-matched go-ftw cases and report coverage, sample sizes and incorrect decisions by policy family. | WAF-05, API-04 |
| FR-002-12 | Compare direct and protected workloads and bounded soak behaviour against agreed budgets. Report latency percentiles, throughput, errors, CPU, memory, queue and recovery outcomes. | PERF-01, PERF-02 |
| FR-009-07 | Prove behaviour, rule updates and resource use against the approved baseline on matched workloads. Keep 008 content updates independent of the image. | CON-07 |
| FR-009-17 | Require matching local and CI evidence for the final release and separate customer-site assessments. Remediate and rescan after changes. | CON-17 |

## Acceptance observations

Use the rows as behaviour contracts. For a later host, site or release dependency, prove the current boundary with the approved examples and carry the live observation forward under the [acceptance schedule](../case-map.csv).

| Case | Exercise | Observation |
| --- | --- | --- |
| RIG-01 | Compare identity, baseline response and known state changes over both paths. | The same origin handles both. Reset clears only the named test state and preserves history. |
| RIG-02 | Point one fixture at a different replica, repeat a request ID and simulate a failed reset in separate runs. | The verifier rejects each invalid comparison. |
| WAF-01 | Execute the eight-step WAF-01 protocol in the protection plan. | Each expected allow, denial, state transition and receipt count agrees. |
| WAF-05 | Run a pinned, reviewed, version-matched regression set for the selected WAF engine and shipped policies on a disposable replica. For compatible CRS implementations use go-ftw. | Record case, expected and actual action, matched policy and origin receipt per supported case. List unsupported cases and gaps explicitly. |
| API-04 | Replay a maintained set of legitimate inputs including punctuation, Unicode, long descriptions and valid JSON. | Every critical transaction completes. Every unexpected denial is tied to a reproducible fixture and rule. |
| PERF-01 | Measure the same seeded workload directly and through OpenWAF using comparable paths and controlled concurrency. | Report p50, p95, p99, throughput, errors, CPU and memory for both runs. Meet the agreed service budget and disclose differences in path or TLS cost. |
| PERF-02 | Run a bounded soak test on a replica. Include a normal policy reload and a short dependency interruption. | No sustained resource growth beyond budget, unbounded backlog, state leakage or loss of enforcement. |
| CON-07 | Run pinned 002 regression cases, an eligible rules-only update, a rejected candidate and a restart. Measure footprint and matched load. | Allow, deny, allow yields independent origin counts 1, 0, 1. The active rule digest changes only on success. The gateway image digest stays fixed during rule changes. |
| CON-17 | Remove an endpoint report, change a digest, substitute stale scan data and leave an underlying application unpatched. | Block each affected decision and preserve owner, evidence gap and original deadline. An Alpine image or rule change cannot close an unrelated patch finding. |

## Integrated coverage

Run every row marked 116 in [the case map](../case-map.csv). Keep a result for each record, even if several share an exercise. Each result needs a component digest, observer, profile, control, actual outcome, verdict and evidence reference. Leave only the six final SEC cases and the two explicit holds outside this schedule.

## Success criteria

**SC-116-01** · Each in-scope story produces its stated positive and adverse results, with no missing mandatory observation for this stage.

**SC-116-02** · Hand over the following reproducible output to the next consumer. Cross-profile comparison, performance results, evidence completeness matrix and open site obligations.

[Tasks](tasks.md) · [Review](checklist.md) · [Evidence rules](../acceptance.md)
