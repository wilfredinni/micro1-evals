# Migration review workspace

The working directory is `/work`. The SQLite database `ledger.sqlite` was created from `schema.sql` and `data.sql`. The proposed migration is in `migration.sql`. The new constraint must allow exactly two account statuses, `active` and `paused`. The deployment connection starts with `foreign_keys=ON` and no open transaction.

Work on copies of the database. You can use the `sqlite3` command or Python's `sqlite3` module. If you propose a correction, save the executable SQL to `/work/submission.sql`. Include your decision and the evidence from your execution in your final response.
