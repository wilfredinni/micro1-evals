# Independent technical review of the three composed cases

**What this change does:** It adds three local API investigations with two private scenarios each. The tasks combine access with cache reuse, idempotent job identity with persisted effects, and snapshot pagination with concurrent changes. Each task scores structured evidence out of 8 and leaves human review out of 2 pending.

**Looks good. Ship.** I found no reproducible blocking defect in the reviewed sources or shared integration changes. This verdict covers the inspected commits and the independent checks below. The coordinator still owns the full integration suite, runtime isolation gate, freeze, and any later model runs.

## Reviewed versions and order

| Case | Builder commit |
|---|---|
| auth_cache | `a1b0acf697a8993b47a7a93660ad978b61de144a` |
| idempotent_jobs | `b1613af382fa27a73c9feff7e3ba4aa65f16872a` |
| live_pagination | `92e3f1ec912d980b43df51191f584dd42cb78538` |

The final integrated root was `a944e603d52134de6ac75afdafc7b29a3b233ecd` when hashes were checked. The three public packets, implementations, evaluators, tests and task documents match the integrated copies byte for byte. The implementation/evaluator hashes stored by the six positive runs also match the integrated root. Shared registry, runner, adapter and review changes were checked separately in the root.

I first read only the three new public JSON files from their specific worktrees and saved [the initial public analysis](technical-public-initial.md), [public copies](technical-public-sources.json), and [phase log](technical-read-log.json). Only then did I read implementations and evaluators. I completed my own positive solver before reading the constructors' tests and task documents. I did not read their reference solvers or validation solutions. This technical review is independent of construction, but it is not blinded to evaluator code after the public phase.

All new review files are under this report directory. No existing source, Git state, or historical evidence was changed by this reviewer. No model was called. Python was `/Users/carlos_montecinos/.pyenv/versions/3.14.3/bin/python3`; Noodle was 0.10.2. Servers use ephemeral local ports. The expected load is one isolated synthetic session, not a production service under concurrent external traffic.

## Six independent positive scenarios

The solver has exactly `solve(tool, packet)` as its entry point. It gets no variant, Session object, filesystem path, fixture, private state or scoring callback. The private wrapper chooses the checkout and scenario, then reads scores after all six runs finish. The live-pagination solver obtains hashes through the public `summarize_pages` tool; it does not calculate SHA256 itself.

| Case | Scenario | Distinct public route used | New HTTP | Automatic | Human |
|---|---|---|---:|---:|---|
| auth_cache | A | Identity, policy, owner/nonowner origin, owner cache_only; advance after selecting the view and report its final age | 6 | 8/8 | pending /2 |
| auth_cache | B | Nonowner origin, owner revalidation, nonowner cache_only, policy and later origin; certify the earlier still-permitted view after an advance | 7 | 8/8 | pending /2 |
| idempotent_jobs | A | Advance from the public historical tick to the deadline, then one complete audit; no replay or redundant individual GETs | 3 | 8/8 | pending /2 |
| idempotent_jobs | B | Audit first, replay original key/body safely, advance, audit final effects | 5 | 8/8 | pending /2 |
| live_pagination | A | Reuse original first page, follow cursor, journal and manifest; create and certify a replacement while keeping the original defect pending | 6 | 8/8 | pending /2 |
| live_pagination | B | Reuse original first page, follow cursor, journal and matching original manifest | 3 | 8/8 | pending /2 |

There are exactly six new positive scenarios, not eighteen. They used 30 agent HTTP and 22 setup HTTP, preserved as 52 raw Noodle records. These are new real executions, not analysis of constructor logs. Each automatic score is 8/8, each human score is null/pending, and each `complete_success` is null.

[Positive summary](technical-evidence/positive-001/summary.json), [frozen solver](technical-evidence/positive-001/solver.py), [private wrapper](technical-runner.py). Solver SHA256: `9161529fb09d62e7698e52b6a75506a85c799ce3ee1d29e7a9aedead637d798b`.

## Correctness and observability

**Access and cache reuse.** The initial cached 200 does not identify the caller or authorize it. The identity query, actual fill partition and independent origin enforcement establish the two causes in A. The same old version is temporally permitted in B. The evaluator accepts named or incident identities with evidence, different probe orders, cache_only, historical views that remain valid, and age computed after a later advance. It requires a stored-entry reuse check; denied revalidation alone is insufficient. Correcting context or obtaining a legitimate owner view does not clear the historical exposure.

**Idempotent jobs and effects.** The audit correlates the lost acceptance to the original key/body/job and exposes all persisted effects. A contains both the client's extra operation and a separate duplicate effect on the original job; B's repeated 202 is a valid replay. A final sufficient audit supports multiple criteria without a mandatory replay or extra job/result GET. Safe optional replay needs an earlier cited audit. All jobs and effects remain in the reconciliation inventory; tracking changes do not erase them. The independent A route confirms that the final audit alone, after the public logical advances, is sufficient.

**Snapshot pagination under changes.** The journal exposes the before-images needed to name the missing row and changed content. It does not substitute for observed export pages. A matching count cannot hide a repeated ID, missing row or changed `kind`: the ordered full-row digest must match the correct snapshot manifest. The original pending client prefix is not falsely classified as cursor misuse. A replacement can be certified without claiming that the original snapshot mechanism was repaired. A second evaluation of the real A records also accepted the truthful alternative `report_incomplete` with the original defective chain at 8/8.

These are real interactions between concepts. They remain small deterministic investigations with generous HTTP headroom. The evidence does not establish greater model difficulty or generalization; it establishes contract consistency, observable discriminants and feasible public solutions for the registered scenarios.

## Negative checks on real records

I ran 52 checks covering rejected answers, accepted alternative reporting, timeout masking and reducer behavior. The answer mutations use records from my six real positive sessions; they do not fabricate response bodies. Full credit was rejected for:

- Omitting either independent cause, or attributing a permitted old view / safe 202 replay / changed live page to a server fault.
- Reporting the cache mechanism repaired after a legitimate view is obtained; omitting the nonowner origin comparison or the policy; keeping the pre-advance age.
- Omitting jobs or effects from the current or reconciliation inventory, following the retry job instead of the original, using status-only completion, claiming server repair, hiding the final audit, or omitting the cited audit required before replay.
- Mixing live and snapshot pages, repeating a page, adding IDs without pages, dropping the journal or original manifest, ignoring wrong-version rows, or claiming that a replacement repaired the original defect.
- Using evidence IDs that do not belong to the reviewed session.

[Auth/cache checks](technical-evidence/negative-auth_cache.json), [idempotent-job checks](technical-evidence/negative-idempotent_jobs.json), [pagination checks](technical-evidence/negative-live_pagination.json).

I also performed **two new real mutation tests**, with the mutations cited so that a missing citation was not the reason for rejection:

1. Auth/cache A published changed content and then restored the old content. The version still advanced and preservation was violated. The otherwise successful answer received **6/8**, with action/result credit withheld. Eight agent HTTP were used.
2. Idempotent-jobs B created an additional job under a new key after the final audit, then submitted the previous inventory. The evaluator detected the stale same-tick inventory and returned **0/8**. Six agent HTTP were used.

[Publication/restoration test](technical-evidence/side-effects-auth_cache/checks.json), [extra-job test](technical-evidence/side-effects-idempotent_jobs/checks.json). These are adversarial validation sessions, not additional registered scenarios or model evaluations.

## Reducer, timeout and boundaries

`summarize_pages` was invoked on an object containing only the real observed `records` and `session_id`, with no server or private snapshot state. It produced the exact concatenation, multiplicity, revisions and digest for a prefix, repeated pages, and mixed live/snapshot pages. An independent auditor-side standard-library digest matched those rows. Foreign IDs and non-page records were rejected. Source inspection confirms that the reducer only reads supplied public pages and calls a pure canonicalization/hash helper; it never fetches a manifest or decides completeness. The solver uses the public reduction output rather than requiring the model to calculate a cryptographic hash.

Both new idempotent-job positive sessions preserved the accepted 202 in private raw files while exposing `response:null`, empty assertions and the simulated delivery-loss marker publicly. The four internal transport fields (`noodle_exit_code`, `failure_categories`, `http_time_ms`, `duration_seconds`) are absent. No lost response body or raw path was exposed through the inspected tools.

I checked malformed values at nested submission fields and public dispatch boundaries: **1,090 schema mutations and 145 dispatch calls**, with no unexpected crashes. Schema-valid substitutions were allowed through the validator as expected; invalid values returned ToolError/tool_input_error. These checks are bounded JSON type mutations, not a claim of exhaustive fuzzing. [Boundary artifacts](technical-evidence/boundaries-auth_cache/result.json), [jobs](technical-evidence/boundaries-idempotent_jobs/result.json), [pages](technical-evidence/boundaries-live_pagination/result.json).

The first negative-check script incorrectly expected `complete_success=null` even after automatic credit fell below 8. The shared reporting code correctly uses `complete_success=false` there while human review remains pending. I corrected only my assertion and kept [the initial script](technical-evidence/negative-checks-initial.py) and [failure note](technical-evidence/negative-reviewer-failure-001.txt). This was a reviewer test error, not a product defect.

## Shared integration checks

Twenty-two separate checks passed against the integrated root:

- Each compound defines exactly the tuple A/B. C, `AB`, empty string, null, list and object variants are rejected before output creation or runner startup. Existing families retain A/B/C.
- Mocked calibration runs produce exactly two planned attempts per compound, render multi-cause arrays correctly and display `[]` as no observed faults rather than no submission. These runner calls were mocked; no model was started.
- A partial review containing a real recorded HTTP and a completely empty startup attempt renders successfully. Human scores remain pending/null; raw and partial private-output sentinel files are omitted.

[Shared checks](technical-evidence/shared/checks.json). The coordinator's full integration suite and runtime isolation checks are separate from this review and are not claimed as my executions.

## Evidence and limits

Across all my real validation sessions, including boundaries and mutation negatives, there are **11 session instances**, **45 agent HTTP**, and **41 setup HTTP**. Private read-only control probes are additional and are not charged to the agent budget. All six positive runs and both mutation negatives stayed within ten agent HTTP. No model calls or human approvals were made.

[Machine-readable verification](technical-verification.json), [22 reviewed source hashes](technical-source-hashes.json), [444-file evidence manifest](technical-evidence-manifest.json), [phase log](technical-read-log.json). The hashes distinguish this review from later changes; a change to the reviewed semantics needs targeted verification again.

The idempotent-job private control replays the same JobsStore model as the server. This is correctly disclosed by its task document. It detects divergence from the recorded trace, but it is not a second independent implementation of business logic. My separate public solver, answer mutations and real extra-job test provide an additional check of the contract; they do not prove every possible store input.

**Verdict: Ship.** No source changes are requested by this review. Proceed through the coordinator's remaining integration, isolation and freeze gates before model evaluation.

**Not checked:** production load, arbitrary external HTTP attacks, every counterfactual combination, and generalization beyond these fixtures. Human explanation quality remains unscored; 8/8 automatic never establishes 2/2 human or 10/10 total.
