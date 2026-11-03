PRAGMA foreign_keys = ON;
BEGIN IMMEDIATE;
CREATE TEMP TABLE saved_invoices AS SELECT * FROM invoices;
CREATE TABLE accounts_new (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('active', 'paused'))
);
INSERT INTO accounts_new SELECT * FROM accounts;
DROP TABLE accounts;
ALTER TABLE accounts_new RENAME TO accounts;
INSERT INTO invoices (id, account_id, reference, total_cents)
    SELECT id, account_id, reference, total_cents FROM saved_invoices;
DROP TABLE saved_invoices;
COMMIT;
