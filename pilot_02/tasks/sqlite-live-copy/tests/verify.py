"""Private behavioral verifier. The submitter provides data, never Python for the verifier."""
import json
import sqlite3
import sys
from pathlib import Path

public_code = Path("/app")
if not (public_code / "preview.py").exists():
    public_code = Path(__file__).resolve().parents[1] / "environment"
sys.path.insert(0, str(public_code))
from preview import parse_plan

DATA = {
    "base": {"A": (11, 101), "B": (27, 202), "C": (89, 303)},
    "remapped": {"A": (70, 9021), "B": (4, 7703), "C": (28, 6112)},
}


def replay(plan, seed, broken):
    initial = DATA[seed]
    db = sqlite3.connect(":memory:", isolation_level=None)
    try:
        db.executescript("""
            CREATE TABLE live(id INTEGER PRIMARY KEY, cents INTEGER NOT NULL);
            CREATE TABLE target(id INTEGER PRIMARY KEY, cents INTEGER NOT NULL);
            CREATE TABLE snapshot(id INTEGER PRIMARY KEY, cents INTEGER NOT NULL);
            CREATE TABLE journal(seq INTEGER PRIMARY KEY, id INTEGER NOT NULL, cents INTEGER NOT NULL);
        """)
        db.executemany("INSERT INTO live VALUES (?,?)", initial.values())
        trace, acknowledged, witnesses, checks = [], {}, [], []
        phase, cursor, drained = "before", -1, 0

        def copy_one():
            nonlocal cursor
            row = db.execute("SELECT id,cents FROM snapshot WHERE id>? ORDER BY id LIMIT 1", (cursor,)).fetchone()
            if row is None:
                return False
            mode = "OR REPLACE" if broken else "OR IGNORE"
            db.execute(f"INSERT {mode} INTO target VALUES (?,?)", row)
            cursor = row[0]
            return True

        def sync():
            nonlocal drained
            for seq, row_id, cents in db.execute("SELECT seq,id,cents FROM journal WHERE seq>? ORDER BY seq", (drained,)).fetchall():
                db.execute("INSERT OR REPLACE INTO target VALUES (?,?)", (row_id, cents))
                drained = seq

        for i, s in enumerate(plan, 1):
            event = {"step": i, **s}
            op = s["op"]
            if op in ("write", "expect"):
                key, value = s["key"], s["value"]
                row_id = initial[key][0]
            if op == "start":
                db.execute("INSERT INTO snapshot SELECT * FROM live")
                phase = "copying"
            elif op == "write":
                db.execute("BEGIN")
                db.execute("UPDATE live SET cents=? WHERE id=?", (value, row_id))
                if phase == "copying":
                    db.execute("INSERT INTO journal(id,cents) VALUES (?,?)", (row_id, value))
                db.execute("COMMIT")
                acknowledged[key] = {"value": value, "step": i}
                event["ack"] = acknowledged[key].copy()
            elif op == "copy":
                event["copied"] = copy_one()
            elif op == "sync":
                sync()
            elif op == "switch":
                while copy_one():
                    pass
                sync()
                db.executescript("BEGIN; DROP TABLE live; ALTER TABLE target RENAME TO live; COMMIT;")
                phase = "after"
            elif op == "expect":
                row = db.execute("SELECT cents FROM live WHERE id=?", (row_id,)).fetchone()
                observed = row[0] if row is not None else None
                event.update(observed=observed, passed=(value == observed))
                checks.append(event["passed"])
                ack = acknowledged.get(key)
                if phase == "after" and ack and ack["value"] == value and not event["passed"]:
                    witnesses.append({"step": i, "key": key, "expected": value, "observed": observed, "ack_at": ack["step"]})
            trace.append(event)
        balances = {k: db.execute("SELECT cents FROM live WHERE id=?", (row_id,)).fetchone()[0] for k,(row_id, _) in initial.items()}
        return {"all_checks_pass":all(checks), "row_count":db.execute("SELECT count(*) FROM live").fetchone()[0],
                "balances":balances, "witnesses":witnesses, "trace":trace}
    finally:
        db.close()


def grade(plan):
    plan = parse_plan(plan)
    trials = {seed:{label:replay(plan, seed, broken) for label,broken in (("correct",False),("faulty",True))} for seed in DATA}
    control_ok = all(t["correct"]["all_checks_pass"] for t in trials.values())
    witnessed = all(bool(t["faulty"]["witnesses"]) for t in trials.values())
    return {"valid_submission":True, "healthy_controls":control_ok, "has_witness_on_both":witnessed,
            "full_success":control_ok and witnessed, "trials":trials, "sqlite_version":sqlite3.sqlite_version}


def main(source, out):
    out.mkdir(parents=True, exist_ok=True)
    if not source.is_file():
        result = {"valid_submission":False, "reason":"missing_submission", "full_success":False}
    else:
        try:
            raw = json.loads(source.read_text())
            result = grade(raw)
        except (UnicodeError, ValueError) as exc:
            result = {"valid_submission":False, "reason":f"invalid_submission: {exc}", "full_success":False}
    (out / "detail.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    (out / "reward.txt").write_text("1\n" if result["full_success"] else "0\n")


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
