# Cache freshness build 001

Status: implementation and focused validation complete; independent technical
review pending. Builder did not execute a model or assign human points.

Working directory for every command:
`/Users/carlos_montecinos/.codex/worktrees/eval-cache-freshness/micro1-evals`

Branch: `codex/build-cache-freshness`.
Base: `8905f7a779cb85a0c105ca4d9810428570100f09`.

## Delivered scope

- `pilot/cache_freshness.py`: per-session loopback API, deterministic logical
  clock, CacheAdapter, CacheSession, actual HTTP controls and independent replay.
- `pilot/cache_freshness_evaluation.py`: bounded submission schema, record-based
  8-point automatic evaluation, pending 2-point human review.
- `pilot/cache_freshness_validation.py`: callable-only public solver, positive
  and negative references, real Noodle controls and assertion-failure evidence.
- `public/cache_freshness.json`, `rubrics/cache_freshness.json`,
  `tests/test_cache_freshness.py`, `CACHE-FRESHNESS.md`, and this report directory.

No shared runner, adapter, session, registration, CLI, dependencies, existing
exercise, existing report or aggregate summary was changed. All temporary test
files used the absolute TMPDIR inside `runs/tmp-cache_freshness/`.

## Design and observability

A displays an expired cache_only response at the exact TTL boundary. B ignores
its public write-invalidates policy and explicit invalidation. C serves an old
but contract-valid snapshot with no write invalidation. B/C original requests
and response bodies are identical; a chosen public policy check distinguishes
the applicable obligations. The policy endpoint is authoritative operational
configuration, not a diagnosis. The prompt states the incident and objective;
the contract defines actions and facts without prescribing a diagnostic recipe.

All agent reads, clock changes, publications, invalidations and cache refreshes
are actual Noodle 0.10.2 HTTP and consume the common 10-request budget. Logical
age is reproducible without sleeps. Origin and policy are public and guaranteed
correct; only the cache behavior varies. Old and latest are separately scored.
A revalidation can mitigate B's view, but repair_pending stays true because no
public operation repairs the invalidation mechanism. Changing origin is never
an acceptable cache repair, including changing then restoring it.

## Commands and results

Every shell command used the explicit worktree working directory. Tests used:

```sh
TMPDIR="$PWD/runs/tmp-cache_freshness" /opt/homebrew/bin/python3.13 -m unittest tests.test_cache_freshness -v
```

`tests-001.log`: 7 tests passed, 59.028 seconds. Coverage includes full reference
matrix, public tool schema, HTTP budget (including ticks/mutations/404), immutable
history, input trust boundaries, real server errors without mutation, B mitigation
without mechanism repair, missing refresh evidence, foreign session evidence,
invalid submissions and pending human scoring.

The retained explicit reference run used:

```python
from pilot.cache_freshness_validation import validate_references
report = validate_references('reports/build-cache-freshness-001/validation-003')
assert report['passed']
```

It ran with the same absolute TMPDIR and `/opt/homebrew/bin/python3.13`.
`validation-003/validation.json`: 79 checks passed, 6 public positive solutions,
3 variant-specific real HTTP control sequences, 0 model calls. Controls inspect
empty cache, age 4, age 5, default expiry refresh, acknowledged invalidation,
cache_only after invalidation, default behavior, revalidation and a deliberately
failed Noodle assertion that still retains the response. Every reference session
has before/incident/after controls and saved HTTP request/raw/parsed evidence.
The report includes source SHA-256 hashes.

| Public reference | Agent HTTP | Automatic | Human |
| --- | ---: | ---: | --- |
| A default refresh | 3 | 8/8 | pending |
| A revalidate | 3 | 8/8 | pending |
| B invalidate then inspect default | 4 | 8/8 | pending |
| B revalidation mitigation | 3 | 8/8 | pending |
| C inspect default | 3 | 8/8 | pending |
| C reuse original valid read | 2 | 8/8 | pending |

Negatives include wrong attribution/action, stale-always-bug, exact expiry
boundary, false age/invalidation/latest/value/validity/repair, missing policy,
missing origin/history/final/refresh evidence, fabricated and foreign IDs,
foreign records, origin-as-cache, ack-as-verification, proposal only, original
origin overwritten, later clock advance, duplicate IDs and deliberately absurd
prose. Human scoring remains pending even for absurd prose with correct facts.

`cli-help.log` verifies the existing `python -m pilot validate --task
cache_freshness --output NEW_DIRECTORY` registration. No model command ran.

## Preserved failed construction evidence

- `initial-generation-failure.log`: initial inline schema generation hit a
  non-UTF-8 stdin error before any output files; generator was rewritten in ASCII.
- `validation-001.log`: system Python 3.9 lacked tomllib, before HTTP requests;
  subsequent runs use project-compatible Python 3.13.18.
- `validation-002.log` and its partial directory: missing-origin negative found
  `int([])` in the evaluator; changed the evidence condition to `bool(origins)`.
  The next complete reference run and the unittest matrix both passed.

No failed artifact was overwritten or removed.

## Integration and limits

Entry points exactly match the existing shared registration: CacheSession,
serve_cache(variant), validate_references(output). No shared change is required.
The coordinator will run the full suite, isolation checks and final model attempts
separately. This builder ran only focused task tests and scripted HTTP references.
Python 3.13 was used; cross-version integration with 3.14 belongs to coordinator.
No full HTTP caching RFC, multi-key behavior, real-time waits or persistence was
added. The submitted explanation still requires the two human criteria.

Coordinator requested staged and inspected delivery rather than a builder commit
because an independent builder's commit authorization was rejected by automatic
review. This builder has not attempted a commit; the coordinator will materialize
any authorized local commit in its context. No merge, rebase, tag or push ran.

## Independent review correction: omitted cache mode (P2)

Initial delivery was committed by the coordinator as
`3e1ab1730605abaa3504ba9c3fd5a32885b18d76`. The independent reviewer found that the
public contract permits omitted mode, while the raw HTTP handler rejected
`GET /cache/cache-item-001` with 400. The adapter always adds mode explicitly,
which concealed this contract mismatch from the earlier reference runs.

The handler now treats an absent mode as default, while retaining rejection of
unknown query keys, duplicate modes and invalid mode values. No public schema,
scoring, shared runner or dependency changes were needed. A new test uses direct
urllib HTTP rather than the adapter/request helper and compares omitted mode
with explicit default on fresh servers: empty entry load, age-4 hit after origin
publication, read-only state preservation, and age-5 expiration refresh.
Existing raw HTTP tests still verify rejection without mutation for duplicate
modes and unknown query keys.

`review-fix-001/reproduction-test.log` preserves the failing pre-fix 400. It also
contains a secondary comparison IndexError from the initial subTest wrapper;
the wrapper was removed so an HTTP failure now stops that test directly. Earlier
build evidence and hashes remain untouched as historical snapshots.

Validation commands used Python 3.13.18 and the same absolute in-worktree TMPDIR:

```sh
TMPDIR="$PWD/runs/tmp-cache_freshness" /opt/homebrew/bin/python3.13 -m unittest tests.test_cache_freshness -v
TMPDIR="$PWD/runs/tmp-cache_freshness" /opt/homebrew/bin/python3.13 -m pilot validate --task cache_freshness --output reports/build-cache-freshness-001/review-fix-001/references
```

`review-fix-001/tests.log`: 8 tests passed in 55.108 seconds.
`review-fix-001/references/validation.json`: all 79 reference checks passed;
six public solutions remain A3/A3/B4/B3/C3/C2 HTTP, 8/8 automatic, human pending,
0 model calls. Raw and parsed real Noodle evidence and controls are retained in
the new reference directory. `review-fix-001/source-sha256.json` identifies the
updated files; the initial delivery hash manifest remains unchanged.

The correction is staged and inspected for the coordinator. No builder commit
was attempted, and no models or unrelated global suite were run.
