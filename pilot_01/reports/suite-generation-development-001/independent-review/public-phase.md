# Independent review — public phase

Recorded before reading any suite private source, references, tests, or builder evidence.

Scope read: public/suite_pagination.json, public/suite_jobs.json, public/suite_auth_cache.json, and outputs of pilot.session.public_task(name). Public task generation was invoked without inspecting its implementation. No evaluated model was run.

## Decisions available to a solver

- Pagination: capture the independent main catalog, check direct cursor replay, create a job, pause through public quota after partial progress, restore unlimited quota, compare final ordered IDs/count/uniqueness to the catalog, re-run completed work, and separately test empty scope and an unknown valid-format cursor/job ID. Opaque cursor values must always come from the API, except deliberately unknown-token negative tests.
- Jobs: capture bootstrap values, create and replay the same key/body, conflict with alternate format, observe queued/running/pending result, advance the logical clock by captured processing_ticks, compare completed artifact to bootstrap, then replay/read again and compare effect identity/count and ledger. A different key is a legitimate separate job.
- Auth/cache: capture fixture values, warm owner A, reject known other principal against warm A, distinguish owner B, update A at origin, accept the old cached copy before TTL, then advance exactly captured TTL and require refresh. Repeated hits cannot refresh cached_at; denied writes cannot mutate state.

## Format and permissions

The exact route templates, required params/headers/body, capture names, backward-only refs, 24-step bound, and seven assertion operators are disclosed. Every step requires id/request/capture/assertions, even when the last two are empty. Captures cannot feed an assertion in the same step. Expected literal values are scalar JSON; arrays/objects require a previous capture. Missing selectors fail rather than becoming null, even for not_equals. Error HTTP statuses are observable domain responses. The exploration API only exposes run_request and submit_result, no free URL, file, code, reset, or evaluator tools. A 24 HTTP / 360-second provisional exploration budget is separate from replay's 24 steps / 180 seconds per implementation.

## Public ambiguities / coverage limits to check privately

1. Jobs describes invalid JSON 400 and malformed body/key 422, while the generated request schema only accepts well-typed JSON body/keys. Invalid JSON therefore cannot be submitted; most malformed-body 422 cases are intentionally unreachable. Valid-format unknown dataset IDs can reach a 422. Either explicitly describe unsupported negative-input tests or avoid claiming complete coverage of all prose obligations. Pagination's unknown cursor 400, jobs' 404/409, and auth's known-principal 403 are expressible.
2. Pagination permits pages of up to two records; it does not literally promise exactly two on non-final pages. A reference that assumes exactly three requests rather than observing continuation would narrow the prose contract. Check private controls and attribution for such assumptions.
3. No arithmetic, array indexing/concatenation, property-existence operator, or literal object expected is exposed. Thus exact version increment from arbitrary initial versions, per-item page invariants/concatenated direct pagination, and absence of document on 403 cannot each be completely expressed. Existing whole-object capture equality, ordered catalog comparison through imports, count/unique, and precise TTL advance still allow meaningful reusable tests. Do not claim universal API conformance from these probes.
4. Collection-language wording says any value of params/headers/body can be replaced by ref; generated schema appears to permit individual param/header values and whole body, but not a whole params/headers map. Interpret the public schema as authoritative, and check accepted/rejected forms are consistent.

Public contract is sufficient to design nontrivial tests of the three intended domains without private defect names. Sufficiency to detect every private defect and fairness of scoring remain unreviewed at this phase.
