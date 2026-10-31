# Build summary: resume regression

Implemented the separate `resume_regression` task / `regression_design` capability using only the assigned files. Public exploration is A-only; private replays include base/remapped buggy/fixed and three result mutants. The shared registry, runner, timing and calibration integration are owned by the coordinator. No Git stage, commit, push, merge or model invocation was performed by this constructor.

## Validation

- Constructor reference validation: **35/35 checks passed**, 98.61 seconds including all private replays. Primary and alternative policies each scored **8/8 automatic**, human **pending /2**. Both explored with **8 HTTP**, in 1.98 and 2.06 seconds. Submitted plans used **6 and 7 HTTP** per replay.
- Final full unit suite before the final accounting adjustment: **9 tests passed**, 16.10 seconds. The final accounting adjustment then passed **2 targeted tests**, including real HTTP before a simulated partial Noodle failure and a control failure after one completed replay. A final strengthened directed test also passed: failure after the second replay retains12 agentHTTP and6 upstreamHTTP for that second replay, excluding the separate control request. There are now **10 test methods** for the coordinator's integrated suite.
- Noodle 0.10.2 executed requests, captures and compiled assertions. Generated collections and raw stdout/stderr are preserved. The importer also contacted the independent source server through real HTTP.
- Baseline normal imports completed identically with correct cursor chains in both implementations and both datasets. Paused imports retained progress. Buggy resumes failed membership; corrected resumes passed. Wrong-set, extra-duplicate, and same-count missing+duplicate controls independently exercised coverage and multiplicity.
- Negative validation covered count-only, set-only, status-only, always-false, no interruption, zero progress, arbitrary error/state checks, hardcoded counts/IDs/jobs/cursors, invented assertions/refs/evidence, invalid endpoints/bodies, free code, and reliance on exploration state. Independent reviewer artifacts are managed by the coordinator.
- Public-packet leakage check passed: no provenance URL/product, private fixture IDs, replay matrix names or private code symbols. Reference solvers receive only `(tool, public_packet)`.

## Files and interfaces

Owned source: `pilot/resume_regression.py`, `pilot/resume_regression_plan.py`, `pilot/resume_regression_evaluation.py`, `pilot/resume_regression_reference.py`, `pilot/resume_regression_validation.py`; public packet and rubric `resume_regression.json`; `tests/test_resume_regression.py`; `RESUME-REGRESSION.md`.

Public integration: `serve_resume_regression(variant='A')`, `ResumeRegressionSession.task_name='resume_regression'`, `validate_references(output)`. Private direct replay: `replay_regression(plan, new_output)`. `submit_result` only acknowledges; evaluation runs in `finish`, after the model turn. It writes `regression-evaluation.json` separately from exploration. Every replay has separate agent/control and upstream HTTP logs, before/after controls, raw Noodle output, and typed status. `capability` and `rubric_version` are included in scores.

Finite DSL: exact allowlisted method/path templates; job/cursor references must come from prior captures; typed finite scalar expectations; no arbitrary code, URL, YAML or path. Equivalent uniqueness checks include `unique`, set equality plus count equality, set equality plus `imported_count` equality against captured total, and full ID-array equality. An expected source429 may serve as a control but cannot count as defect detection.

## Preserved failures and limitations

The initial local socket bind was denied before HTTP; the permission-aware rerun passed. Its observed failure is recorded in `initial-local-bind-failure.json`. The independent review found that missing capture → Noodle unresolved substitution was initially mislabeled infrastructure; that failed artifact is preserved by the reviewer. It is now `invalid_execution`, retains the two completed HTTP calls, and has a passing real-HTTP unit test. Earlier positive/probe reports are unchanged.

Actual replay infrastructure failures stop with `infrastructure_error`, retain completed cases and partial HTTP, and return no automatic score. HTTP counters use server-observed requests even when Noodle returns no usable final envelope. Checkpoints are written after every case. A KeyboardInterrupt saves partial replay evidence and is re-raised; it is never classified as an infrastructure defect.

This is a small development adaptation with a deliberately public inventory, not a reproduction of production scale or a held-out benchmark. The provisional **10 HTTP / 120 seconds** exploration budget needs no adjustment based on reference checks. Real model calibration and human /2 scoring remain for the coordinator; this constructor ran neither. No files from earlier tasks/reports were replaced.

Final file hashes: `source-hashes-final-002.json` (supersedes the preserved first hash manifest only for the strengthened directed test). Detailed constructor artifacts: `validation-001/validation.json`, `unittest-final-001.log`, `partial-infrastructure-final-001.log`, `upstream-accounting-final-001.log`, and persistent `test-artifacts/`.
