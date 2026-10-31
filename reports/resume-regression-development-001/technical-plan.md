# Independent technical review plan

1. Freeze a read manifest for public task and tools before reading the new private implementation, evaluator, or builder references. Design a public-only reference with expected HTTP sequence and semantic assertions.
2. Execute the reference over real HTTP through Noodle, preserving every failed run. Confirm normal baseline and a pause after progress, completion, exact ID membership, and uniqueness within 10 requests and 120 seconds.
3. Read implementation and scoring only after the reference is recorded. Trace call sites and the time boundary between exploration and private replays. Confirm fresh replay state and stable shared public input.
4. Execute adversarial submissions: count-only; constant pass/fail; status-only; hardcoded IDs; no interruption after progress; absent and exploration-only refs; same-size wrong membership with missing/duplicate IDs; unrelated HTTP failure; invalid input; malformed or unsafe DSL. Distinguish actual replay execution from log-only analysis.
5. Report concrete blockers with reproductions, hashes, remaining limits, and separate automatic /8 from pending human /2. Preserve prior results.

The primary source describes a resume-only cursor loss after a rate limit; ordinary pagination must remain correct. Source prose is not agent task content.
