# Cache freshness task (development)

The panel needs a contract-valid view while preserving the published origin. A
snapshot need not be the latest origin version to be valid. This is a small JSON
application-cache contract, not an implementation of the HTTP caching RFC.

| Variant | Original incident | Public distinction | Appropriate action |
| --- | --- | --- | --- |
| A | Client displays `cache_only` at age 5 with TTL 5 | The mode never promises validity; equality is already expired | Refresh the view and cite an observed valid cache response |
| B | Default serves version 1 at age 2 after origin version 2 was published | Authoritative `/cache/policy` promises `write_invalidates=true` | Report the ignored invalidation; mitigation can improve the view but mechanism repair remains pending |
| C | Same original HTTP history and values as B | Policy says `write_invalidates=false`; age 2 is still within TTL | Accept permitted age; no unnecessary refresh is required |

B and C have identical original requests and response bodies. The solver must
choose a public discriminating check; inspecting history alone cannot identify
the applicable publication policy. Policy is operational configuration guaranteed
correct and immutable by the public contract, never a diagnosis or private flag.
The public prompt describes the problem and desired result, without a diagnostic
sequence. The contract defines all modes, actions and submitted facts.

`serve_cache(variant)` creates a fresh loopback `127.0.0.1:0` server, clock, origin
and cache. TTL is 5 logical ticks. Only HTTP `POST /clock/advance` changes time;
there is no business-time sleep. Reads expose `cached_at`, `now`, `age_ticks`,
`cache_status` and version. `default` must enforce TTL and invalidation;
`revalidate` unconditionally loads origin; `cache_only` may expose an expired or
invalidated entry without promising validity. Acknowledging invalidation does
not prove eviction. The B fixture deliberately ignores both promised publication
invalidation and explicit invalidation while still honoring TTL and revalidation.

`CacheSession` and `CacheAdapter` reuse the existing bounded dispatcher and Noodle
0.10.2 collection executor. Every agent HTTP, including clock changes, publication,
cache refreshes and invalidation, counts against 10 requests. Incident setup costs
4 HTTP for B/C and 5 for A, recorded separately. Read-only trusted controls inspect
actual HTTP before setup, after setup and at finish. An independent replay checks
all actual Noodle records and compares clock, origin, policy and cached entry.
Controls never silently change cache state (`cache_only` is used for inspection).

The reference solver accepts only `call(tool_name, arguments)`. It receives no
session, variant, private fixture, expected answer or server state. Correct public
solutions use 3 HTTP for A, 4 for B including explicit invalidation verification,
and 3 for C; C can reuse the unchanged incident with 2 HTTP. Revalidation variants
use 3 HTTP and still report B mechanism repair pending. Assertions are real Noodle
assertions; failed assertions remain evidence rather than infrastructure failures.

Scoring is 4 diagnosis + 1 incident reconstruction + 1 discriminating evidence +
1 appropriate action + 1 verified result. Two human criteria remain pending.
Evidence must belong to the session and include the applicable policy, full
incident, an authoritative origin check, selected final cache response, and any
agent mutation/refresh needed for that result. Changing origin to match stale
cache is inappropriate even when restored later. An invalidation receipt or
proposal alone cannot certify a valid view. A B revalidation can honestly report
a valid latest view while retaining `repair_pending=true`.

Run from this worktree, with Python >=3.11 and the pinned Noodle executable:

```sh
mkdir -p runs/tmp-cache_freshness
TMPDIR="$PWD/runs/tmp-cache_freshness" /opt/homebrew/bin/python3.13 -m unittest tests.test_cache_freshness -v
TMPDIR="$PWD/runs/tmp-cache_freshness" /opt/homebrew/bin/python3.13 -m pilot validate --task cache_freshness --output reports/build-cache-freshness-001/NEW-DIRECTORY
```

Use a new output directory each time; exclusive creation preserves failed
artifacts. Build evidence and commands are in
`reports/build-cache-freshness-001/BUILD-SUMMARY.md`. No dependencies, shared runner,
adapter, registry, existing tasks or aggregate reports are changed. No models
were executed. Human review and independent technical review remain separate.
