# Suite generation: pagination and resumable import

This family is a new suite-generation task. It neither edits nor regrades regression-design v1/v2/v3. The evaluated agent explores a correct implementation and chooses its own contract checks. The builder's reference has 20 public HTTP steps; it is private and is never included in the evaluated environment.

## Public behavior

Two stable catalogs are available: `main` has six records and `empty` has none. Ordering is `(created_at,id)`, with timestamp ties crossing a two-record page boundary. The independent catalog inventories IDs and returns an opaque first cursor. Each page preserves identities, order and values; its opaque continuation is copied unchanged. Cursor replay is stable while quota permits it.

The importer performs real HTTP reads of that source. It persists progress at page boundaries, pauses predictably on quota exhaustion, resumes the same job without duplicating accepted IDs, and leaves completed jobs unchanged on another run. Read-only job queries expose persisted IDs, state, errors and source request telemetry. The full public rules and route schemas are in `public/suite_pagination.json`. `/_health` is private, absent from allowed routes, and changes no state other than its private HTTP audit entry.

There is no wall-clock race, secret trigger or private prerequisite. UUID jobs/cursors are fresh per environment; all logical behavior and data values are deterministic given the private case. Ports are allocated independently by the OS. A source call made inside `/run` is logged as upstream traffic, separate from the one public request.

## Private implementations and attribution

Each implementation runs with both `base` and `remapped` data. Both datasets have six records, but IDs, timestamps and integer values differ. Each has a tie at a page boundary; the precise tie positions may differ. Empty catalogs are also exercised within both environments.

| Implementation | Plausible fault | Observable witness | Relevant failed assertion |
|---|---|---|---|
| `correct` | No defect | Stable complete identity sequence, exactly once | All reference checks pass |
| `boundary_identity` | Inclusive timestamp handling replaces the first identity of a continuation page with the last identity of the previous page while advancing the offset | A paused or completed job repeats an identity in its accepted progress; real source telemetry shows that repetition at a tied timestamp boundary. Completed results preserve quantity while omitting/repeating identities | Affected IDs or telemetry, passing in the paired correct control; unchanged counts alone do not detect this |
| `resume_restart` | Resume path forgets its persisted cursor and starts again at the first page | Same job was observed paused with nonzero progress, then successfully rereads an already accepted cursor; the resumed job may still be paused | Affected IDs, imported count, request telemetry, state or error, passing in the paired correct control |
| `completed_reapply` | A completed job reapplies the last processed page on another run | A previous completed result was observed for the same job; later persisted IDs change and repeat | ID equality/multiplicity or imported count |

`attribute` requires the observable lifecycle witness and a relevant failed assertion. The shared evaluator independently requires that same named assertion to pass in the correct control for the same dataset, and rejects invalid preparation/execution, format and transport failures as detections. A later GET may verify a violation after the triggering run: witnesses persist across rows within one replay. Pagination identity is an invariant of accepted progress, so a pertinent unique check on a paused job is eligible; completion is not required. The evaluator corroborates the observed repeated identity with the actual cursor boundary and timestamp tie. Correct controls must pass completely for full success, regardless of mutant rejection.

Unknown syntactically valid cursors return documented 400; unknown jobs return documented 404. They are useful public rejection checks and are explicitly included in `allowed_statuses`. They never count as mutant detection without the pertinent witness. API-level rejection does not imply transport failure.

## Reference and negatives

The public-only reference checks manifest capture, three pages, repeated cursor stability including values, empty page/import, a normal full import, idempotency of completed run, quota pause after one page, same-job resume, persisted final result, unknown cursor and unknown job. All runtime IDs/cursors and expected catalog identities come from public captures.

- `count_only` cannot observe the cardinality-preserving identity fault.
- `unrelated_status` drives the behavior but checks only the initial manifest HTTP status; it detects no mutant.
- `always_fail` adds a false assertion on the correct manifest status. Even if relevant later assertions detect mutants, the suite has false positives and cannot achieve full success.
- `no_resume_or_completed_retry` omits those lifecycle boundaries, so it cannot detect either corresponding defect.

The 20-step reference fits the proposed 24-step replay limit and can be explored within 20 public HTTP requests. Proposed 360 seconds for exploration and 180 seconds per post-agent replay are provisional; the coordinator owns the final frozen budgets.

## Incident relevance and limits

These defects model common import bugs: timestamp-only or inclusive pagination boundaries, retries that restart after a durable checkpoint, and at-least-once workers that reapply their last batch after completion. Identity sets, multiplicity and persisted state distinguish them without source-code access.

This is a bounded stable-snapshot fixture, not an exact reproduction of a production vendor. Six records deliberately avoid requiring loops or a large data volume; concurrency, real outages and performance at scale are outside this family. Historical importer tasks remain untouched.

## Independent-review corrections before models

The first attribution version required completion and missed a valid three-request suite that sets quota=2, creates a main import and asserts unique IDs while the job is paused. The correction admits paused progress only when HTTP telemetry and the actual cursor map demonstrate repetition at a tied timestamp boundary, and still requires a relevant failed assertion that passes its paired correct control. The original reviewer evidence is retained separately; no model attempt was affected.

The page-size wording was also made exact: every nonfinal page contains page_size=2 rows, the final page contains the remaining one or two, and only empty has a zero-row page. This states the already-implemented/reference guarantee instead of the ambiguous phrase “up to two”; it does not change fixtures, difficulty, or execution behavior.

A further review identified resumption checks on accumulated source requests and affected state/error as valid witnesses. The attribution now recognizes a successful reread of an already accepted cursor after an observed nonempty pause, even when the resumed job is still paused and the count has not exceeded the catalog. It considers assertions on the affected public IDs/count/requests/state/error without restricting the operator; execution validity, an actual failed assertion, the real violation, and the paired correct-control assertion still gate every credited detection. A five-request public collection (quota 1, create, run, quota 2, resume) checks unique requests, request count, completion, error:null and unique IDs against both datasets. Historical validation artifacts are preserved.
