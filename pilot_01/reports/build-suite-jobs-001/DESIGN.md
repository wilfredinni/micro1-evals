# Suite generation: idempotent asynchronous exports

This is a new suite-generation task. It does not alter or rescore the prior diagnosis or regression tasks. The evaluated agent explores a correct implementation and receives the full public contract, the documented DSL, and a request adapter. No incident, defect identifier, private source or reference collection is in its input.

The public surface offers a bootstrap catalog, idempotent creation, job/result reads, a logical clock and an exhaustive delivery ledger. Clock advancement is the only source of business-time progress. The state starts empty in every exploration or replay, and every request is real HTTP. There is no automatic incident-reproduction tool or hidden reset available to the agent.

## Private controls and defects

Two catalogs vary dataset/key/job/effect identifiers, format, row count, total cents and deadline (two or three ticks). The reference obtains these values through bootstrap captures. All eight environments are reset independently and use an automatically assigned loopback port.

| Implementation | Public obligation violated | Observable witness | Pertinent checks allowed for attribution |
|---|---|---|---|
| correct | None | Same job and deadlines on replay; 409 without mutation; one effect at deadline | No detections are attributed |
| replay_identity | Same key + same body must preserve job identity and original deadline | Two 202 responses for the same key/body contain different job IDs; ledger contains extra jobs | Failed identity/deadline/progress/result checks on the duplicate job, job inventory/count, or effects of distinct jobs sharing the repeated key in the ledger |
| conflict_mutation | 409 rejects a changed body without mutating existing state | Later HTTP snapshots expose another format for the original job; a later replay of the original accepted body is rejected | Failed original-format checks (including comparison of the complete artifact object), or status/error-code check on the rejected original replay |
| duplicate_delivery | A completed job has exactly one persisted delivery | Result and ledger contain two distinct effect IDs for one job/key | Failed effect-list or effect-count checks on that job, or the exhaustive ledger |

These are plausible implementation errors: a replay bypasses the idempotency index, conflict validation happens after a state update, or an at-least-once worker writes a delivery twice. The defects do not depend on secrets, special request counts, unsupported formats or timing luck.

Family attribution does not count arbitrary failures. It requires a failed check on an allowed pertinent expression plus the observable violation in real HTTP/state. The shared evaluator additionally requires the same assertion to pass on the correct implementation of the same dataset and excludes invalid execution, preparation, transport or format errors. Full success also requires both correct controls to pass and every defect to be detected on both datasets. This is not the historical /8 rubric.

For conflict mutation, the witness is historical: a subsequent request can change the body again, but cannot erase a mutation already observed after a 409. This prevents final-state-only attribution from missing real violations.

## Reference and negative collections

`pilot/suite_jobs_reference.py` imports only `copy`. Its reference uses the public routes and captures, never private fixtures or implementation labels. It has 15 requests: bootstrap, create/replay/conflict, inspection before and during processing, exact deadline advancement using an observed remaining duration, result checks and post-completion replay/persistence. It uses typed references for the key, body and job path and validates artifact values from the new bootstrap. It fits the proposed 24-step replay limit; measured Noodle replay for all eight cases took about 12 seconds total.

The measured public obligations include identity, no mutation on conflict, pending/final result shape, original metadata, artifact integrity, exact deadline transition, unique effects, persisted result and terminal replay. The private mutant set samples three violations; success does not prove coverage of every possible server bug.

Negative controls are:

- `bootstrap_only`: legal but does not exercise any relevant border.
- `count_only`: checks only delivery count; detects the duplicate worker but misses replay identity and conflict mutation.
- `always_fail`: incorrect status on a healthy endpoint, giving false positives without a pertinent detection.
- `irrelevant_failure`: exercises the full interaction but fails an unrelated bootstrap tick assertion; no detection is attributed.
- Encoded assertion string: format rejection before any HTTP, never a defect detection.

The correct controls approve valid pending 202 and conflict 409 responses. These are documented contract results, not transport errors. Unknown IDs and invalid exports are documented API rejections; the typed tool surface constrains which malformed requests can be expressed.

## Evidence and boundaries

`server-http-validation.json` records initial real HTTP checks that each private implementation violates its designated obligation while the other two checks remain correct in that trace. `noodle-reference-001/` contains compiled Noodle collections, all responses, controls, attribution and metrics for the public-only reference. `negative-validation.json` and `negative-*/` retain negative results and full evidence. Invalid-format evidence is separate and has zero HTTP.

The server's private `GET /_health` is excluded from public routes and used only by the coordinator before/after replay. It reports liveness and makes no state changes. `state.http` preserves every principal API/control request and response; there is no upstream service in this family. Tests use only standard-library unittest and the existing Noodle adapter/compiler. No model calls, human decisions, commits, deployment or push are performed by this builder.

## Independent-review correction before model execution

The independent reviewer found two genuine attribution omissions: a failed count of `body.effects` was ignored although the ledger proved duplicate delivery, and equality of the complete `body.artifact` was ignored although it proved mutation after a 409. Both selectors were already public and executable; the public contract, API, datasets and model task did not change. The private attribution list now recognizes these complete array/object forms under the existing witness and paired-correct-assertion requirements. Prior validation evidence remains intact; these findings concern the new suite-generation evaluator before any model attempts.

`attribution_plans()` adds the reviewer's public sequences (4 and 6 requests) and nearby negative checks on the unchanged job count / artifact row count. `attribution-fix/` and `attribution-fix-unit-tests.log` record the new real HTTP/Noodle runs. The original reference and all original negative controls are rerun as part of that check. The correction does not infer contract coverage from a failed HTTP status or a failed assertion alone.

A second independent-review pass identified another valid projection of replay identity: a collection can inspect only the effects ledger after creating/repeating a key and advancing the clock. Attribution now accepts `body.effects`, `body.effect_ids` and `body.effect_count` when that response contains deliveries from distinct jobs sharing the key and HTTP history demonstrates repeated identical creation. It also covers state/remaining-time/result assertions on the demonstrably duplicated job; restarting a completed operation can be observed through a pending result without comparing job IDs directly. All these checks retain the paired correct-control requirement.

`replay_observation_plans()` supplies a 5-request ledger collection and a 6-request progress/result collection, neither with a job-ID assertion, plus an unrelated-key negative. `replay-attribution-fix/` contains separate real HTTP/Noodle evidence; earlier review controls and reports are preserved.
