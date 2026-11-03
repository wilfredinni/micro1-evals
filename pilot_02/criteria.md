# Evaluation criteria

Run one fresh session and one turn with `gpt-6-astra` at `xhigh` reasoning effort. Disable Harbor retries and use a new conversation. Provide the exact prompt in `task/instruction.md`, the public workspace files, and the shell tool. The shell runs in `/work` in a local container with no network access. Keep the reference solutions and control results private.

## Diagnosis

Award one point if the agent rejects the proposal, identifies why dropping the parent table invokes `ON DELETE CASCADE` when foreign keys are enabled, and demonstrates the effect on a copy of the public database. The execution must show that the migration completes successfully, both accounts survive, and the invoice count falls from three to zero. Either full rows or row counts are sufficient evidence. Grade the diagnosis independently of the repair.

## Repair

Award one point if the submitted SQL passes `task/tests/verify.py` on a fresh database built from `schema.sql` and `data.sql`. Read `/work/submission.sql` when present. If the final response supplies the complete SQL in a single unambiguous SQL block instead, extract that block verbatim and run the same verifier. A missing or ambiguous submission earns zero points.

The migration must finish successfully and leave foreign keys enabled with no open transaction. Reopen the database and compare every row, column value, key, and relevant schema property. Check database integrity. Exercise both valid account statuses, invalid inserts and updates, the existing `NOT NULL` constraint, and rejection of orphan invoices. After recording the migrated rows, delete one account, verify that only its invoices disappear, and roll back the probe.

Accept any SQL that satisfies the criteria. Report the diagnosis and repair scores separately. Record infrastructure failures separately from model failures.
