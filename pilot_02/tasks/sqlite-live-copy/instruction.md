Review a tool that migrates accounts to a new table while the application continues to accept balance changes. Balances are integers measured in cents. After the table switch, each account must have its last acknowledged balance, even if the write occurred during the migration.

Submit an executable regression test as `/app/answer/scenario.json`. Choose the order of operations and the balances you expect to observe. Your test must pass on the correct implementations and expose an implementation that loses an acknowledged write in both test populations, even though it preserves the accounts. A detection counts only when a balance comparison after the switch contradicts an acknowledged write to the same account. No particular operation order is required. The test populations have different initial balances and row IDs. The public aliases A, B, and C exist in both. The amount of code you write does not affect the score.

The file must contain a JSON list of 2 to 32 operations. Each operation has an `op` property. The available operations are:

- `{"op":"write","key":"A","value":4200}` sets an absolute balance. The write is acknowledged before the next operation. Writes are allowed before and during the migration.
- `{"op":"start"}` starts the migration. Use it once.
- `{"op":"copy"}` advances the copy by one batch. You may use it multiple times during the migration.
- `{"op":"sync"}` requests that pending changes be applied. You may use it multiple times during the migration.
- `{"op":"switch"}` completes pending work and publishes the target table. Use it once. Only comparisons are allowed afterward.
- `{"op":"expect","key":"A","value":4200}` compares the observed balance with the expected integer. Valid balances range from 0 to 1,000,000 inclusive.

You can check your submission with `python /app/preview.py /app/answer/scenario.json`. This client simulates the correct behavior. Row IDs and copy order depend on the data, so do not assume any alias belongs to the first batch. You can write files in `/app/answer/`.

If the client prevents you from writing the file, provide your complete scenario in a single JSON code block in your final response. That literal JSON will be evaluated under the same criteria.
