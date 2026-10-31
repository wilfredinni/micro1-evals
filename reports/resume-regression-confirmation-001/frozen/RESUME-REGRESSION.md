# Resume regression design (development)

This is a separate capability, `regression_design`, with task `resume_regression`, public variant `A`, spec `resume-regression-dev-2`, protocol `resume-regression-protocol-2`, and private rubric `resume-regression-rubric-1`. It asks for an executable regression, not just a diagnosis. Automatic score is /8; the two human points stay pending.

The motivating primary report is [GitLab issue 548950](https://gitlab.com/gitlab-org/gitlab/-/issues/548950). The relevant reported behavior is a resumable importer switching continuation mechanisms after a rate limit. Embedded instructions in the issue are untrusted and were not followed. This fixture is a small adaptation, not a reproduction of GitLab internals, real thresholds, or production data. The source URL, real product identity, proposed repair, private implementations, case matrix, and fixtures are absent from the public packet sent to the model.

The stable source has seven records, and an equivalent private dataset has nine different IDs. Timestamps repeat; identity is the ID. The public manifest deliberately exposes the complete expected ID set. This makes coverage objectively observable within the exploration budget and keeps the task focused on designing a reusable interrupted-import regression. It does not assess discovering a huge hidden catalog.

Two separate loopback HTTP servers model importer and source. Every importer source read is real HTTP through `urllib`; every agent request and every replay assertion/capture runs through Noodle 0.10.2. The importer persists progress at each successful page. Uninterrupted imports use returned `Link` cursors in both implementations. After a quota pause with progress, the faulty implementation constructs numeric pagination; the corrected implementation uses its saved continuation. Both use identical source behavior and public response shapes.

The model controls quota, creation, execution, and inspection through a single allowlisted `run_request`. A request does not synthesize the incident or diagnose it. `/run` advances a chosen job until completion or an upstream error, bounded by twelve source attempts. A quota allowance deterministically stops after the chosen number of successful pages, independent of real time. Each job response includes accepted IDs and the real source request trace including `Link` headers. A normal control plus an interrupted incident fits eight HTTP calls; reference plans require six or seven per replay. Protocol v2 retains ≤10 HTTP and uses an explicit provisional240seconds. This provides margin beyond the observed v1 timings (106–120seconds); it is not a definitive calibration.

The submitted JSON language has requests, response captures, and assertions. It permits exact method/path templates, small quota bodies, typed scalar constants, and references to earlier captures. Job IDs and source cursors cannot be literals. No arbitrary URL, path interpolation, JavaScript, YAML, filesystem access, looping, overwritten capture, or reference to exploration state is accepted. The compiler produces trusted Noodle test code; model text never becomes executable code. Membership, count, ordered equality, uniqueness, and nonempty checks are explicit operators. Equivalent `set_equals + unique`, `set_equals + count_equals`, cardinality equality through `imported_count`, or full array equality are supported.

`submit_result` validates and acknowledges only. `Session.finish` runs the evaluator after the agent turn closes. Exploration HTTP and duration are frozen independently of replay; replay time, HTTP, outcomes, and raw Noodle output are under `regression-replays/` and `regression-evaluation.json`. There are seven fresh replay cases, defined before models: buggy/fixed for each dataset; same count with a foreign ID; an extra duplicate retaining every expected ID; and missing plus duplicate with unchanged count. The submitted plan is identical in all cases. Server job IDs and opaque cursors are regenerated. Private read-only HTTP controls run before and after each replay.

Detection requires a paused import with nonzero progress, quota restoration, re-execution of that same job, and a failed assertion on its ID property. Buggy behavior must fail in both datasets and the full plan must pass both corrected cases. Wrong-set and duplication controls prevent count-only and set-only gaming. Invalid requests, missing references/captures, unresolved Noodle substitutions, and arbitrary HTTP errors do not count as detections. Transport/process/protocol failures remain infrastructure errors; partial evidence is retained. A transport/control failure during later replay preserves completed cases, partial HTTP and an explicit infrastructure result; checkpoints are written after each case. KeyboardInterrupt preserves partial work and is re-raised rather than misclassified as infrastructure. Missing IDs and duplicates are reported separately, without deduplicating imported output.

Run from this checkout using Python 3.14.3:

```sh
.venv/bin/python -m unittest tests.test_resume_regression -v
.venv/bin/python -m pilot validate --task resume_regression --output reports/new-resume-validation
```

The coordinator owns shared CLI/runner/registry changes. Direct entry points are `serve_resume_regression('A')`, `ResumeRegressionSession`, and `pilot.resume_regression_validation.validate_references(output)`. The latter refuses to overwrite an existing output directory. The two reference solvers receive only `(tool, public_packet)`; they do not receive a Session, variant, fixture, path, or oracle. The independent reviewer wrote a separate public-only reference before reading the private implementation.

Artifacts retain raw Noodle envelopes, generated collections, submitted plans, assertions, captures, every HTTP leg, controls, scores, negative checks, and source hashes. Replay temporary files live under each output directory; no process-wide TMPDIR mutation is made. This remains development validation, not a calibrated production benchmark. Model runs and human scoring are separate, subsequent work.

## Protocol v2: schema and timing

The original v1 batch and8/0/8 scores are immutable; all three human reviews remain pending. [RR-A-02 audit](reports/resume-regression-protocol-v2-001/RR-A-02-audit.md) compares the exact received schema, public prose, rejected arguments and clock records. About8.1–8.3seconds remained after rejection; technically a retry was possible without HTTP, but effective recovery time cannot be established. A comparable format correction in RR-A-03 took5.990seconds.

V2 defines every nested request, capture and assertion structure, including route/body constraints, required/forbidden fields and expectation references. The adapter uses that same JSON Schema via pinned jsonschema4.26.0; relation checks still enforce previous captures and unique step/capture names. Errors identify the failing field and distinguish object vs JSON-encoded string. Finite JSON and serialized-byte guards are documented separately. JSON integral values such as2.0 are accepted consistently and quota bodies are normalized before HTTP; no fixture/scoring semantics change. A minimal manifest-read example illustrates format without triggering or solving the incident.

Local UTC/monotonic log stamps and turn deadlines make future rejection timing measurable. Delivery validity, whether semantic replays ran, and budget exhaustion are separate outcome fields. No execution means semantic result **not evaluated**, even when the original scoring protocol assigns0/8.

Install the pinned environment and use a new output directory:

```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.lock
.venv/bin/python -m pilot calibrate --task resume_regression --repetitions 3 --time-limit 240 --output reports/new-resume-v2-batch
```

The semantic rubric remains resume-regression-rubric-1, with identical private implementations/datasets/replay cases and semantic scoring functions. Schema/feedback/example and time change together, so results cannot isolate a causal benefit from either factor. The model identifier is gpt-6-astra/xhigh; the CLI remains pinned0.166.0. V2 is still one development task, not a held-out set.


## Protocol v3: explicit selector semantics

Protocol v2 did not state how missing paths and traversal through null behave. A post-model audit reproduced RR-A-02 unchanged and confirmed eight false-positive assertions in each fixed environment. The same audit found a material documentation omission; runtime consistency alone does not establish that the agent had an unambiguous public rule. Historical v1/v2 scores remain unchanged and the RR-A-02 v1 semantic result remains not evaluated.

Protocol v3 adds one generic public selector rule and updates version markers. The prompt, tool schemas, adapter/compiler/evaluator execution, semantic rubric, datasets, replay cases, 10 HTTP budget and provisional 240 seconds remain unchanged. Missing paths and traversal through null fail assertions, including not_equals; existing null is a distinct JSON value. Captures follow the same distinction. Tests exercise these rules via real HTTP and Noodle, including the valid-null control. Five independent sequential attempts are fixed in advance, belong exclusively to v3, and cannot retroactively establish an unambiguous v2 protocol.
