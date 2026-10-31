# Coordinated development interface — authorization, async jobs, cache

All three builders start from the same local base commit. The coordinator owns
shared files: `pilot/adapter.py`, `pilot/session.py`, `pilot/codex_runner.py`,
`pilot/__main__.py`, `pilot/calibration.py`, dependency files, existing tasks,
README and aggregate reports. Builders request shared changes by message.

## Exclusive ownership and entry points

| Task | Owned files | Public entry points |
|---|---|---|
| authorization | `pilot/authorization*.py`, `public/authorization.json`, `rubrics/authorization.json`, `tests/test_authorization.py`, `AUTHORIZATION.md`, `reports/build-authorization-001/**` | `AuthorizationSession`, contextmanager `serve_authorization(variant)` |
| async_jobs | `pilot/async_jobs*.py`, `public/async_jobs.json`, `rubrics/async_jobs.json`, `tests/test_async_jobs.py`, `ASYNC-JOBS.md`, `reports/build-async-jobs-001/**` | `AsyncJobsSession`, contextmanager `serve_async_jobs(variant)` |
| cache_freshness | `pilot/cache_freshness*.py`, `public/cache_freshness.json`, `rubrics/cache_freshness.json`, `tests/test_cache_freshness.py`, `CACHE-FRESHNESS.md`, `reports/build-cache-freshness-001/**` | `CacheSession`, contextmanager `serve_cache(variant)` |

Each task module subclasses existing `Session` and `Adapter`; server yields a
loopback base URL. Use OS-assigned ephemeral port `127.0.0.1:0`, per-session state
and task-specific synthetic IDs. No shared persistent server or fixed port.
Each validation module exports `validate_references(output)`, returning at least
`passed`, `checks`, `model_calls: 0`, `duration_seconds`, `source_sha256` and writes
its report/evidence with exclusive creation. Public task files use the existing
spec_version/prompt/contract/budgets/human_rubric/tools format. The common runner
already registers the task names; builder modules must match this table.

Evaluator interface: `validate_submission(answer)` raises `ToolError`; static
`evaluate(variant, original, records, session_id, answer, infrastructure_error=None)`
returns existing automatic /8 and pending human /2 report conventions. Evidence
comes only from actual Noodle requests and is scoped to its session. Reuse the
current JSON-lines dispatch and dynamic-tool schemas. Tools are allowlisted,
bounded and never expose a shell, filesystem, arbitrary URL or private oracle.

The API is reset per session. HTTP-changing operations—including logical-time
advance—must pass through Noodle and count against ten agent HTTP. Incident
setup HTTP is logged separately. Use no real sleeps for business progression.
The explanation remains a human criterion, never automatically approved.
Actions and output semantics must be public; the prompt describes the problem
and intent without prescribing a diagnostic recipe.

At least one initial incident per family must support multiple hypotheses that
require a chosen public check. Demonstrate distinguishability through a reference
solver that receives ONLY a public tool callable, not a session, variant, fixture,
private answer, or server memory. It must solve each variant within ten HTTP.
Save positive/negative references and real HTTP controls, including unsafe fixes,
unsupported claims of resolution, missing/invented evidence and wrong attribution.

## Workflow and data boundaries

Each builder runs every command with its assigned worktree as explicit cwd,
creates its own `runs/tmp-TASK/` and sets TMPDIR to that directory for tests.
All construction logs and meaningful evidence remain inside its worktree under
its assigned report directory. No model calls by builders or reviewer.
Noodle 0.10.2 and Codex CLI 0.166.0 remain pinned; Python stdlib only.

The user's attached instruction explicitly authorizes the base commit and a
commit per builder. Each builder stages ONLY its owned files, inspects the staged
diff and commits its finished delivery locally. Do not push, change another
branch, modify shared files, merge, or touch existing artifacts. Report the
commit, tests, reference budgets, ambiguities and any integration needs.

A separate reviewer checks contracts, observability, leaks, scoring false
positives/negatives and budget feasibility. The coordinator integrates sequentially
on `codex/integration-development-005-007`, fixes shared isolation to block all
worktrees and shared Git storage, runs the full suite, freezes files/hashes, and
executes nine evaluated attempts sequentially. Those new human scores remain
pending. The validated integration is brought into `main` locally with no push.
