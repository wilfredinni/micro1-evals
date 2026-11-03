# Independent technical review — final

What this change does: Adds three development tasks in which an agent explores a correct API and submits a reusable executable collection. Each collection is evaluated in eight fresh environments: two correct datasets and three separate defects crossed with both datasets. Metrics keep validity, execution, false positives, detected/missed/not-evaluated defects, and resources separate from historical scoring.

**Verdict: Ready for the pre-model freeze. No material review finding remains open in the hashes recorded in `final-review.json`.** The coordinator must still finish its integrated-test and frozen-manifest gates before starting evaluated models.

## Review independence and ordering

The public contracts and generated `public_task(name)` interface were reviewed first and recorded in `public-phase.md` and `public-phase-input.json`, before opening private implementations, references, tests, or builder evidence. No evaluated model was called; no human grade, commit, or historical result was changed. Writes were confined to this independent-review directory.

## Findings resolved before models

| Finding | Final result |
|---|---|
| Pagination attribution ignored valid partial-progress, request-telemetry, and resumed-state checks | All three independent reproductions now detect the appropriate defect on both datasets with no false positives. Witnesses demonstrate the repeated accepted identity/cursor and retain paired assertion passing. |
| Jobs attribution ignored whole artifacts and the complete effects ledger | Whole-artifact conflict and ledger-array count checks now receive credit on both datasets, with no false positives. The implementation also accepts relevant replay progress/delivery observations. |
| Resource-cache attribution ignored first-read cache metadata | First-read cache_status, age_ticks, and cached_at checks now receive credit when the wrong-resource witness is present. |
| unique used object identity for JSON objects | It now compares canonical JSON values, ignoring object-key order. The repeated request object is detected. set_equals explicitly enforces scalar elements and sorts serialized typed values. |
| Compiler rewrites corrupted a legal expected string | Assertions are now built from structured inputs. The real HTTP `.sort())` reproduction passes; the shared test also preserves `.sort()) new Set(a).size` in a step containing unique. |
| Reference assumed full pages while prose allowed partial pages | Public pagination text now fixes non-final pages at page_size=2 and states the final-page rule. |
| Scope/role/report ambiguity | Public text limits coverage to expressible structured inputs; suite-specific base instructions describe collection generation; reports distinguish omitted from not evaluated and leave human grading pending. |

Initial red evidence remains in `initial-findings.md`, `unique-object-finding.md`, and `compiler-literal-finding.md` with their original HTTP artifacts. None was overwritten.

## Verification evidence

- **Final real-HTTP matrix:** `final-http-001/summary.json` contains 528 public replay HTTP calls. The three references all achieve full success, with 160/120/104 calls respectively. Both correct controls pass in every reference; all three defects are attributed on both datasets.
- **Adversarial verification:** paused ID uniqueness, JSON request uniqueness after resume, and completion with exactly enough remaining quota now detect the appropriate pagination defect. A deliberately irrelevant failing state assertion produces two correct-control false positives and no defect detections.
- **Jobs/cache fixes:** `reverification-001/summary.json` verifies complete effects arrays, complete artifacts, legal string preservation, and cache age/cached_at. Earlier `core-fix-http-001` records the first-read cache_status check.
- **Semantics:** actual Noodle HTTP probes distinguish missing from null, reject numeric comparison on a string, preserve dollar literals, and permit corrected submission after tool-input errors without consuming HTTP or returning private evaluation. A reviewer-created duplicate-reference probe was rejected before HTTP and then corrected in a separate evidence directory; it was not a product finding.
- **Failure classification:** `classification-001/summary.json` verifies unavailable runtime, deliberately forced replay budget exhaustion, and invalid captures. All produce no detected or missed defects and three not-evaluated defects. Runtime/budget cases are explicit failure injections, not claimed successful collection executions; the capture case made 24 real HTTP calls.
- **Shared tests:** `shared-tests-final-001/summary.json` records 5/5 passing tests. Operator semantics use real HTTP. Nine-session ordering, failed-attempt preservation, and report rendering use clearly marked mocks with zero model calls.
- **Resources:** the final counter check reconciles 16 public and 24 upstream HTTP calls exactly to journals (`resource-counter-final-001/verification.json`).
- **Isolation:** 210 real denied-read probes cover ten discovered linked checkouts, including all three new suite worktrees. Public generated tasks contain none of the private defect names. Suite starts expose only run_request and submit_result and use the suite-generation role.
- **Historical separation:** the reviewed historical tracked changes are dispatch/budget/isolation plumbing. Regression v1/v2/v3 implementation, criteria, and prior human reviews/results remain unchanged.

## Snapshot note

During the final replay run, the coordinator added only the upstream HTTP count reporting and removed unused suite-session imports. The before/after hashes intentionally record this rather than claiming the entire run was byte-identical. Those changes were reviewed separately and the new resource count was tested against real journals. Final source and derived-public-task hashes are recorded in `final-review.json`; the actual freeze must use this approved state or later changes must be reviewed.

The contract is sufficient for reusable tests of the included defects. It does not claim exhaustive conformance over unexpressible byte-level malformed JSON or field-absence predicates, nor detection of every imaginable API defect.

Verdict: Ship to the final pre-model freeze after the coordinator's remaining validation gates.
Not checked: No real evaluated provider turn, model quality, post-model human grading, commit, or remote publication. Approval applies only to the recorded source hashes; future evaluator changes invalidate that approval until reviewed.
