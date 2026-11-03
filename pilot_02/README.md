# Pilot 02 · A SQLite migration that succeeds and loses data

**Report for Carlos.** In one isolated session, `gpt-6-astra` at `xhigh` rejected a migration that committed successfully but deleted all three invoices. The agent submitted corrected SQL that preserved both accounts, all three invoices, their values, and the original cascade behavior.

The recorded session used a Spanish prompt. The hackathon task, rubric, and report are in English. We replayed the recorded SQL against the English fixture and ran the reference solution through Harbor. These were verifier runs. The model was evaluated once. [English task](task/instruction.md) · [Scoring criteria](criteria.md) · [Original trajectory](runs/sqlite-001/task__oRmbvmY/agent/rollout-2026-11-03T18-38-41-01a1a359-9bfc-7bc3-be90-2001a21561b9.jsonl)

## Decision and scores

The agent's decision, translated from the recorded response:

> I would not approve the proposed migration. With `foreign_keys=ON`, `DROP TABLE accounts` triggers `ON DELETE CASCADE` and deletes the invoices. Rebuilding the accounts does not bring the invoices back.

> I would approve this correction for the database I reviewed.

| Score | Evidence |
|---|---|
| Diagnosis · **1/1** | The agent executed the proposed migration on a copy. Both accounts survived and the invoice count fell from three to zero. `integrity_check` returned `ok` and `foreign_key_check` found no violations because the invoices had been deleted. |
| Repair · **1/1** | A separate verifier executed the submitted SQL on a fresh database. All 15 checks passed, including invalid inserts and updates, orphan invoice rejection, and deletion of only the invoices belonging to the deleted account. |

The agent supplied the SQL in its final response after interpreting the CLI's read-only notice as applying to file delivery. The frozen rubric accepted a single unambiguous SQL block. The verifier executed that block verbatim. [Translated response with the full SQL](evidence/answer.en.md) · [Executable submission](evidence/submission.sql) · [Recorded verifier output](runs/sqlite-001/task__oRmbvmY/verifier/replay.json)

## Invoice rows

The values in each cell are the account ID, invoice reference, and amount in cents. Each migration started from a fresh copy of the same database.

| Invoice ID | Before migration | After the proposal | After the submitted repair |
|---:|---|---|---|
| 101 | `10, F-001, 12500` | Deleted | `10, F-001, 12500` |
| 102 | `10, F-002, 0` | Deleted | `10, F-002, 0` |
| 103 | `20, F-003, 98765` | Deleted | `20, F-003, 98765` |

The repair disables foreign keys **before** starting the rebuild transaction, checks references before committing, and re-enables enforcement afterward. In a separate probe, deleting account 10 removed invoices 101 and 102 and left invoice 103 attached to account 20. The probe was rolled back. The pre-commit pragma reports violations but does not itself roll back a transaction. [English fixture replay](evidence/english-replay.json)

## Verifier controls

| SQL under test | Expected and observed result |
|---|---|
| Reference repair, temporarily disable foreign keys | Accepted |
| Equivalent repair, back up and restore invoices | Accepted |
| Proposed migration | Rejected after it deleted all three invoices |
| Repair that omits the status constraint | Rejected because invalid inserts and updates succeeded despite the rows being preserved |

The English workspace uses `/work/submission.sql` from collection through verification. Harbor transferred the reference submission to a separate verifier container and awarded it full credit. [Control results](evidence/controls.json) · [Harbor reference run](controls/jobs/oracle-english/result.json)

## Reproducibility

The recorded trial used Harbor 0.25.0, Docker Engine 29.8.2, Docker Compose 5.5.0, Codex CLI 0.166.0, and SQLite 3.46.1. The host authenticated Codex. The agent's shell ran in a container without network access or private grading files. The trial had one turn and no retries. [Recorded result](evidence/outcome.json) · [English image and versions](evidence/versions.json)

The English project has its own [freeze manifest](evidence/frozen.sha256). The [original frozen inputs](evidence/sqlite-001-frozen-inputs.zip) contain the earlier prompt, rubric, image identifier, and manifest. The original Harbor jobs and model trajectory retain the bytes from the recorded session. The result establishes performance on that one trial.
