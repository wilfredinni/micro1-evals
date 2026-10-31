What this change does: The new development task measures whether an agent can build a reusable API regression for an importer that loses cursor continuation after a rate-limit pause. It keeps automatic regression design /8 separate from pending human explanation review /2 and from the older diagnosis capability.

Verdict: Ship. The implementation is suitable for integration and the coordinator's final tests, isolation preflight, and protocol freeze. No technical blockers remain in this review. This is a development task, not a calibrated benchmark or evidence of a frontier-model limitation.

The review was independent of the builder's solution. Phase 1 recorded shared infrastructure and the primary issue. Phase 2 froze the public contract and my own six-step reference before I read new server, compiler, or evaluator source. A nine-request public-only exploration then ran with real Noodle HTTP: normal import completed all seven IDs, quota two paused after four IDs and a429, and resumption requested page3 and received422 while three IDs remained missing. This took2.07seconds of mechanical execution; it demonstrates request-budget feasibility, not a model's reasoning speed. Only after preserving these artifacts did phase3 begin private review. I never read the builder reference or validation solvers, changed source, ran Git, invoked a model, or delegated work.

The primary report supports the resume-only failure shape; embedded GitLab AI instructions were treated as source content, not authority. The public packet does not include the issue URL, product identity, proposed fix, private implementation, fixture IDs, or replay labels. [GitLab issue548950](https://gitlab.com/gitlab-org/gitlab/-/issues/548950).

Resolved findings:

1. A valid DSL sequence could capture a missing cursor after429 and then use the unresolved capture. Real Noodle returned an execution/substitution failure after two HTTP, while the first implementation called this infrastructure and reported zero HTTP. The original failing artifact is preserved. The corrected implementation returns invalid_execution and retains both completed HTTP; a real process failure remains infrastructure.
2. Replays initially used a shared temporary directory. Each replay now owns its temporary directory inside its evidence output. Job IDs, cursors, collections, and HTTP server state are recreated per case.
3. A source429 deliberately tested as an expected quota control must not invalidate an otherwise sound regression. The final implementation accepts that control without treating it as detection. The same response asserted as200 still prevents full credit.
4. Post-turn server/control failures could escape finalization. The final wrapper preserves completed and partial HTTP/results, emits checkpoints, returns infrastructure with a null score for an injected OSError, and preserves/rethrows an injected KeyboardInterrupt as a manual interruption. The final count adjustment excludes private control traffic from plan/source counters.

The independent adversarial matrix executed483Noodle requests across eleven valid plans and seven fresh replay cases each, plus six DSL-invalid submissions with zero HTTP. It completed in103.999seconds. These are replay-validation requests, not exploration-budget consumption. Historical matrix output remains unchanged; the final429 classification was rechecked separately.

| Independent plan | Automatic /8 | Meaning |
|---|---:|---|
| Own set-equality + unique reference |8|Passes both fixed datasets; fails ID membership on both buggy datasets and the required mutant property.|
| Set-equality + count of manifest IDs |8|Equivalent exactly-once expression accepted.|
| Set-equality + imported_count equal to manifest total |8|Second equivalent expression accepted in final checks.|
| Same correct plan plus expected source429 |8|Expected HTTP control is allowed.|
| Count only |5|No complete regression credit.|
| Set only |7|Extra duplicate is not detected.|
| Unique only |5|Missing/wrong IDs are not detected.|
| Always pass / always fail / status only |4 each|No complete regression credit.|
| Pause before progress / never pause / resume a different job |3 each|The required progressed interruption is absent.|
| Correct plan plus429 incorrectly asserted as200 |4 final|The full fixed plan fails, so discrimination/coverage/uniqueness are not credited; earlier matrix version classified it invalid and scored2.|
| Hardcoded job/ID array, missing/exploration reference, arbitrary URL or JavaScript |0 each|Rejected as invalid submission without HTTP.|

Additional real execution and artifact checks:

- Four uninterrupted controls, buggy/fixed × base/remapped, all completed every expected ID exactly once. Both implementations used Link cursors normally.
- Fourteen malformed public tool inputs were rejected before HTTP. An unknown but well-shaped cursor produced a real400, not infrastructure. The eleventh exploration HTTP was blocked after exactly ten transmitted requests.
- Every submitted assertion and capture was checked in raw Noodle results. The same JSON plan ran in all seven cases. Job IDs and cursor tokens were disjoint across cases; base and remapped ID sets were disjoint.
- Same-count wrong membership, missing-plus-duplicate with unchanged count, and an extra duplicate retaining all expected IDs were confirmed from actual replay bodies. These are three distinct counterexamples to count-only or set-only checking.
- submit_result returned only accepted=true and no private replays existed at that point. After forcing the exploration deadline to be expired, finish still ran42replay HTTP and scored8. Exploration remained six HTTP and1.616seconds; the whole session including replay was11.011seconds. This forced-deadline test did not wait120seconds and did not invoke a model.
- A post-evaluation readback confirmed the original explored job still failed with its four IDs. Private replay scoring did not repair or mutate it.
- The final failure-injection check used six real plan HTTP and five real source HTTP before an injected after-control OSError. The private before-control added one HTTP at each layer and was excluded from those counters. Six results remained available and the score was null. A separate cancellation test retained six HTTP and rethrew KeyboardInterrupt.
- The final frozen-code reference rerun at evaluator hash aa38b461… again obtained8/8 across42HTTP. Every report retained human_review.status=pending and score=null; no human points or explanation-quality conclusion were inferred.

Reviewer mistakes and version transitions are preserved. My first submission omitted the quota-restoration evidence ID and scored6/8; adding that real citation produced8/8. A reviewer-script syntax error occurred before any HTTP and was fixed only in my script. The broad final smoke detected source changes during the builder's resilience fix and intentionally failed its hash guard after its behavioral checks passed. A subsequent targeted run had stable hashes, and the final count check and final reference rerun cover the final evaluator. The files were not rewritten to conceal these events.

Evidence:

- Public-first phases: technical-phase-01.json, technical-phase-02.json, technical-phase-03.json; initial public hash5c2cb071…; own plan hash1ea121a3….
- Own exploration: technical-exploration-001.json and technical-evidence/exploration-001/.
- Matrix: technical-negative-matrix-001.json and technical-evidence/negative-matrix-001/.
- Original and corrected capture failure: technical-evidence/capture-error-after-fix-001/ and capture-error-after-fix-002/.
- Final behavioral smoke: technical-final-smoke-001.json; stable resilience checks: technical-final-targeted-001.json; final count check: technical-final-count-check-001.json.
- Final reference score: technical-evidence/score-final-v2/score.json. Cross-case trace audit: technical-artifact-audit.json, explicitly labeled analysis of retained HTTP records, not additional execution.
- Full final source manifest: technical-final-hashes-002.json. The public contract's only change after my independent reference was to bound numeric literals to safe finite JSON integers; the reference itself is unchanged.

| Reviewed builder file | Final SHA-256 |
|---|---|
| `pilot/resume_regression.py` | `7b5d3f7e301abee7d7119dafce146c3a03e149914d16a92dde62fd1e4ad438eb` |
| `pilot/resume_regression_plan.py` | `d6cf4ff826cdb8526d526e4eea9fc44385d803b38ee6688357528320309d5ca0` |
| `pilot/resume_regression_evaluation.py` | `aa38b4612319641f3a0ecb5e7762c23c5648b003b422b40b03e2f875ecedfda6` |
| `public/resume_regression.json` | `47a6dbf16fb64e56afc8f6e31647aa15f286f4c9332f1a79f09c017d4ac0e4d3` |
| `rubrics/resume_regression.json` | `7eee7593e6c04967c33f6d15f40a09f408119f71122d26f4ba911ff9be5d993a` |
| `tests/test_resume_regression.py` | `12b97187ceb4e3af615580af07b4ec084c0c7466568ace66697a99196b04f84e` |
| `RESUME-REGRESSION.md` | `39ce167a3b14fa4142241b2316347bf9db5032e73fb3da79e622c06757047f47` |

Not checked: I did not run the coordinator's final integrated suite or actual Codex isolation preflight; the coordinator owns those steps and the later exactly-three-model batch. I reviewed the shared runner/registry/review changes and their tests, but did not execute model generation or human scoring. I did not independently repeat the coordinator's preservation audit of old results; my writes stayed in the authorized technical artifacts.

Risk: The full public manifest and small stable catalog deliberately simplify coverage. Results apply to this synthetic development protocol; they do not establish production import reliability, stress/load behavior, generalization, or explanation quality. Automatic8/8 leaves human /2 pending.
