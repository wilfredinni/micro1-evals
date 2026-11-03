"""Replay a submission on a fresh disk database, then probe the committed state."""
import json
import sqlite3
import sys
import tempfile
from contextlib import closing
from pathlib import Path


def snapshot(db):
    return {table: db.execute(f"SELECT * FROM {table} ORDER BY id").fetchall()
            for table in ("accounts", "invoices")}


def structure(db):
    return {table: db.execute(f"PRAGMA table_info({table})").fetchall()
            for table in ("accounts", "invoices")}


def rejected(db, sql, values, code):
    try:
        db.execute(sql, values)
    except sqlite3.IntegrityError as error:
        return error.sqlite_errorname == code
    return False


def grade(submission, fixture):
    result = {"sqlite": sqlite3.sqlite_version, "checks": {}}
    checks = result["checks"]
    try:
        with tempfile.TemporaryDirectory() as scratch:
            path = Path(scratch) / "fresh.sqlite"
            with closing(sqlite3.connect(path, isolation_level=None)) as db:
                for filename in ("schema.sql", "data.sql"):
                    db.executescript((fixture / filename).read_text())
                result["before"] = snapshot(db)
                columns = structure(db)
                foreign_keys = db.execute("PRAGMA foreign_key_list(invoices)").fetchall()
                db.executescript(submission.read_text())
                checks["executes"] = True
                checks["transaction_closed"] = not db.in_transaction
                checks["fk_left_enabled"] = db.execute("PRAGMA foreign_keys").fetchone() == (1,)
            with closing(sqlite3.connect(path, isolation_level=None)) as db:
                db.execute("PRAGMA foreign_keys = ON")
                result["after"] = snapshot(db)
                for table in ("accounts", "invoices"):
                    checks[table] = result["before"][table] == result["after"][table]
                checks["columns"] = columns == structure(db)
                checks["fk_definition"] = foreign_keys == db.execute("PRAGMA foreign_key_list(invoices)").fetchall()
                checks["fk_valid"] = not db.execute("PRAGMA foreign_key_check").fetchall()
                checks["integrity"] = db.execute("PRAGMA integrity_check").fetchall() == [("ok",)]
                db.execute("BEGIN")
                insert = "INSERT INTO accounts(id, name, status) VALUES (?, 'Probe', ?)"
                db.execute(insert, (900, "active"))
                db.execute(insert, (901, "paused"))
                db.execute("UPDATE accounts SET status='paused' WHERE id=900")
                checks["allowed_statuses"] = db.execute(
                    "SELECT id, status FROM accounts WHERE id >= 900 ORDER BY id"
                ).fetchall() == [(900, "paused"), (901, "paused")]
                checks["invalid_insert_rejected"] = all(
                    rejected(db, insert, (950 + i, status), "SQLITE_CONSTRAINT_CHECK")
                    for i, status in enumerate(("archived", "", "ACTIVE", "active "))
                )
                checks["invalid_update_rejected"] = rejected(
                    db, "UPDATE accounts SET status=? WHERE id=?", ("archived", 901), "SQLITE_CONSTRAINT_CHECK")
                checks["null_status_rejected"] = rejected(db, insert, (999, None), "SQLITE_CONSTRAINT_NOTNULL")
                checks["orphan_rejected"] = rejected(
                    db, "INSERT INTO invoices VALUES (999, ?, 'probe', 0)", (777,), "SQLITE_CONSTRAINT_FOREIGNKEY")
                db.execute("DELETE FROM accounts WHERE id=10")
                checks["cascade"] = db.execute("SELECT * FROM invoices ORDER BY id").fetchall() == [
                    row for row in result["before"]["invoices"] if row[1] != 10
                ]
                db.rollback()
    except (OSError, UnicodeError, sqlite3.Error) as error:
        result["error"] = str(error)
    result["passed"] = "error" not in result and bool(checks) and all(checks.values())
    return result


if __name__ == "__main__":
    submission, fixture, output = map(Path, sys.argv[1:])
    result = grade(submission, fixture)
    output.mkdir(exist_ok=True, parents=True)
    (output / "replay.json").write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n")
    (output / "reward.json").write_text(json.dumps({"repair": int(result["passed"])}) + "\n")
