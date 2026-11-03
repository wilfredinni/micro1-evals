"""Public checker: effects visible on a correct migration, independent of its internals."""
import json
import sys
from pathlib import Path


def parse_plan(raw):
    if not isinstance(raw, list) or not 2 <= len(raw) <= 32:
        raise ValueError("expected a list of 2 to 32 operations")
    phase = "before"
    checked = False
    for index, step in enumerate(raw, 1):
        if not isinstance(step, dict) or "op" not in step:
            raise ValueError(f"step {index}: expected an op")
        op = step["op"]
        if op not in ("write", "start", "copy", "sync", "switch", "expect"):
            raise ValueError(f"step {index}: unknown operation")
        if op in ("write", "expect"):
            if step.get("key") not in ("A","B","C") or type(step.get("value")) is not int or not 0 <= step["value"] <= 1_000_000:
                raise ValueError(f"step {index}: invalid account or amount")
        if op == "start":
            if phase != "before":
                raise ValueError("start must occur once")
            phase = "copying"
        elif op in ("copy", "sync", "switch"):
            if phase != "copying":
                raise ValueError(f"step {index}: migration is not in progress")
            if op == "switch":
                phase = "after"
        elif op == "write" and phase == "after":
            raise ValueError(f"step {index}: writes must precede switch")
        if op == "expect" and phase == "after":
            checked = True
    if not checked:
        raise ValueError("need switch followed by at least one comparison")
    return raw


def preview(plan):
    values = {"A":101, "B":202, "C":303}
    passed = True
    for i, s in enumerate(plan, 1):
        if s["op"] == "write":
            values[s["key"]] = s["value"]
            print(i, "acknowledged", s["key"], s["value"])
        if s["op"] == "expect":
            observed = values[s["key"]]
            print(i, "expected", s["value"], "observed", observed)
            passed = passed and s["value"] == observed
    return passed


if __name__ == "__main__":
    try:
        plan = parse_plan(json.loads(Path(sys.argv[1]).read_text()))
        sys.exit(0 if preview(plan) else 1)
    except (OSError, ValueError, IndexError) as exc:
        sys.exit(str(exc))
