# Independent technical review — initial findings

What this change does: Adds three independent API collection-generation tasks. Each explores a correct API and evaluates the submitted reusable collection against two correct datasets and six defective cases, reporting collection validity, execution, false positives, attributed detections, misses, and resources separately from historical diagnosis scores.

Review status: changes required before freeze. This report is an initial finding record; later verification will determine the final verdict.

## Must fix

1. **Valid detections during paused pagination are silently omitted** (`pilot/suite_pagination.py`, `attribute`).
   - What this is: Pagination preserves accepted progress at every page and exposes that progress while paused.
   - Problem: Set quota to 2, create main import, run it, and assert `unique(body.ids)`. This passes both correct datasets and fails both boundary-identity cases through real HTTP, yet the evaluator reports no detection because attribution only inspects completed jobs.
   - Fix: Attribute an observed identity violation in accepted partial progress, using the same paired correct assertion gate. Preserve lifecycle requirements for replay/resume-specific defects.
   - If skipped: A valid shorter collection is incorrectly marked as missing a defect.
   - Evidence: `adversarial-http-001/pagination_paused_unique/evaluation.json`; 24 replay HTTP calls, no infrastructure cases.

2. **Whole-artifact and full-ledger checks are excluded from jobs attribution** (`pilot/suite_jobs.py`, `attribute`).
   - What this is: The public contract exposes complete artifacts and a complete `effects` array; both can be captured or checked with the documented DSL.
   - Problem: `count_equals(body.effects, 1)` on the ledger catches both duplicate-delivery cases, but attribution only accepts `effect_ids`/`effect_count`. Capturing a completed artifact before a 409 conflict and comparing the complete artifact afterward catches both conflict-mutation cases, but attribution only accepts the format leaf. Both collections pass both correct controls.
   - Fix: Include the affected aggregate fields when an observed witness supports the corresponding assertion; retain same-assertion paired passing.
   - If skipped: The metric depends on how an equivalent public obligation is written.
   - Evidence: `adversarial-http-001/jobs_ledger_effects_count/evaluation.json` and `jobs_whole_artifact_conflict/evaluation.json`; 32 and 48 HTTP calls respectively, no infrastructure cases.

3. **The first-read cache obligation is excluded from resource attribution** (`pilot/suite_auth_cache.py`, `attribute`).
   - What this is: A clean cache has no entry for a resource until that principal reads that resource; its first cache read must be a miss.
   - Problem: Capture fixture, warm A, then first-read B with `cache_status == miss`. Correct controls pass; both resource-partition defects return hit and fail. Attribution accepts only document fields, so neither failure counts.
   - Fix: Include cache metadata actually affected by the demonstrated wrong-resource cache hit, keeping the paired passing assertion check.
   - If skipped: An explicit public cache obligation can detect the defect without receiving credit.
   - Evidence: `adversarial-http-001/auth_first_resource_miss/evaluation.json`; 24 HTTP calls, no infrastructure cases.

## Should fix before publishing the contract

4. **Pagination page fullness is weaker in prose than in the reference** (`public/suite_pagination.json`, `pilot/suite_pagination_reference.py`).
   - What this is: `page_size=2` and pages contain “up to two” consecutive records.
   - Problem: The reference demands two records in the first two pages and termination on the third page. A conforming interpretation of the prose allows shorter non-final pages.
   - Fix: State the intended exact non-final page fullness, or remove the stronger reference assumption. This can be fixed with a sentence; no new API is needed.
   - If skipped: The public task quietly narrows allowed correct behavior.

5. **Describe the structured-input coverage boundary and collection-generation role** (`pilot/suite_core.py`, `pilot/codex_runner.py`).
   - What this is: Jobs describes invalid-JSON HTTP 400, while tools accept only structured valid JSON; the common runner still introduces the agent as an API diagnostician.
   - Problem: The evaluated solver cannot send malformed bytes, and its assigned task is collection generation, not diagnosis.
   - Fix: Explicitly limit required coverage to expressible structured inputs and use a suite-specific base instruction. Existing operators are sufficient for the current defects; no new existence or arithmetic operator is required.
   - If skipped: Full-obligation wording overstates what the interface permits, and inherited role wording distracts from the intended capability.

## Confirmed controls and cleared suspicions

- Public phase was recorded before reading private source, references, or builder evidence (`public-phase.md`, `public-phase-input.json`).
- All three families contain two datasets and three distinct private defective implementations, with every defect crossed with both datasets.
- The evaluator requires a family witness and the exact same step/assertion to pass on its paired correct dataset. Always-failing and unrelated checks in builder evidence do not produce full success; the cache always-latest negative produces correct-control false positives.
- A missing final selector fails even with not_equals in actual Noodle0.10.2. Existing null capture/equals-null succeeds. Wrong-type greater-than fails. Failed capture is invalid execution. Literal dollar strings arrive unchanged.
- Malformed structured tool arguments and malformed assertion objects are tool_input_error, use no HTTP, and can be followed by a corrected successful submission. Submit returns only `{accepted:true}`.
- Real filesystem probes denied 210 reads across 10 linked checkouts, including 31 probes in each of the three new suite worktrees. No model was started (`isolation-review-001.json`).
- Historical regression criteria/modules were not changed by the reviewed tracked diff; only bounded dispatch, budget, and isolation plumbing were added to legacy files.

Verdict: Fix 1–5 and reverify before freezing or starting evaluated models.
Not checked: No evaluated model calls, provider turn execution, human grading, commits, or remote publication were performed. Later source changes require the final verification record.
