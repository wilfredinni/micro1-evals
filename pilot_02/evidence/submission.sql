PRAGMA foreign_keys = OFF;

BEGIN IMMEDIATE;

CREATE TABLE accounts_new (
    id INTEGER PRIMARY KEY,
    name TEXT NOT NULL,
    status TEXT NOT NULL CHECK (status IN ('active', 'paused'))
);

INSERT INTO accounts_new (id, name, status)
    SELECT id, name, status FROM accounts;

DROP TABLE accounts;

ALTER TABLE accounts_new RENAME TO accounts;

PRAGMA foreign_key_check;

COMMIT;

PRAGMA foreign_keys = ON;
