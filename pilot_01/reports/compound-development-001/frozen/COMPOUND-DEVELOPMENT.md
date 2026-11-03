# Coordinated exploratory compounds — integration contract

This batch adds three composed cases within the seven existing families, with
exactly two private scenarios A/B per case. It does not create a held-out final
benchmark or replace earlier tasks. The coordinator owns shared files and Git
integration. Builders start from one common commit after the independent
public-first difficulty review has completed.

## Ownership and entry points

| Case | Exclusive files | Public Python entry points |
|---|---|---|
| auth_cache | `pilot/auth_cache*.py`, `public/auth_cache.json`, `rubrics/auth_cache.json`, `tests/test_auth_cache.py`, `AUTH-CACHE.md`, `reports/build-auth-cache-001/**` | `AuthCacheSession`, context manager `serve_auth_cache(variant)` |
| idempotent_jobs | `pilot/idempotent_jobs*.py`, `public/idempotent_jobs.json`, `rubrics/idempotent_jobs.json`, `tests/test_idempotent_jobs.py`, `IDEMPOTENT-JOBS.md`, `reports/build-idempotent-jobs-001/**` | `IdempotentJobsSession`, context manager `serve_idempotent_jobs(variant)` |
| live_pagination | `pilot/live_pagination*.py`, `public/live_pagination.json`, `rubrics/live_pagination.json`, `tests/test_live_pagination.py`, `LIVE-PAGINATION.md`, `reports/build-live-pagination-001/**` | `LivePaginationSession`, context manager `serve_live_pagination(variant)` |

Coordinator owns existing task modules, runner, adapter, session, CLI, calibration,
review rendering, shared tests, requirements, README and aggregate reports. Request
shared edits instead of making them. Do not edit another builder's files.

Use the existing Session/Adapter and evaluator signatures. Validation exports
`validate_references(output)` with passed/checks/model_calls:0/duration_seconds/
source_sha256 and preserves real HTTP evidence with exclusive creation. Public
files use spec_version/prompt/contract/budgets/human_rubric/tools as before.

Private A is the defective scenario and B its comparable correct control. The
same public contract and prompt must serve both. No exposed variant names,
private expected answers, filenames, server code, or fields that merely announce
fault status. Context, cache provenance, job/effect identifiers, clocks and
snapshot semantics must be factual observable properties that need comparison.
All business data and credentials are synthetic. At least one discriminating
observation must be absent from the initial history and accessible to public tools.

`diagnosis` is an array of independent fault codes, empty for correct behavior;
all applicable causes can coexist. Define every code and action publicly. Do not
force one cause when several exist. Keep the public `evidence_ids` and `explanation`
fields for the existing review packet. Grade /8 with explicit conditions on real
records, separating contract application and evidence-based attribution /2 pending.
Reusing one sufficient HTTP record for several criteria must remain valid. Select
records by proven meaning and session, not a required recipe/order/count. Reject
fabricated/foreign IDs, wrong types and unsupported recovery claims; do not reject
valid alternative investigation paths solely because a reference used other tools.

Use one local resettable API per session at 127.0.0.1:0; task-specific synthetic
data, no shared servers/fixed ports. Every agent HTTP including logical advances
passes through Noodle 0.10.2 and counts toward ten. Original incident setup is
logged separately. Simulated response loss is exercise evidence, not automatically
infrastructure. No real-time sleeps for business progression. Tools are allowlisted
and cannot accept arbitrary URLs, file paths, shell or scripts.

A public-only reference solver receives ONLY a tool callable and public packet;
no variant, session object, fixture or private oracle. Resolve both cases within
ten HTTP and report actual timings against the provisional 120 seconds. Confirm
with real HTTP controls, positive references and negative/adversarial submissions.
Explain how the composition relates to a realistic incident and how independent
review findings informed it. Preserve all failed validation artifacts.

Run commands with explicit assigned cwd and
`/Users/carlos_montecinos/.pyenv/versions/3.14.3/bin/python3`; the system python3 may
be 3.9. Temporary data go in `runs/tmp-TASK`, results in the owned report directory.
No dependencies, external services or model calls by builders/reviewer. The
coordinator alone runs six evaluated sessions sequentially after integration,
independent technical review, full tests and freeze. Codex CLI 0.166.0,
gpt-6-astra/xhigh, 10 HTTP, 120 seconds provisional remain fixed.

The user explicitly requests local integration into main and a final commit.
Builders deliver files/reports to the coordinator; the coordinator performs scoped
local commits and sequential merges. No push, rewriting history or unrelated edits.
Worktree isolation alone is insufficient: the runtime sandbox must deny every
registered checkout, common Git, references and construction/review records.
