"""Reference and negative controls. Runs without a model or Harbor."""
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

TASK = Path(__file__).resolve().parents[1] / "tasks" / "sqlite-live-copy"
sys.path.insert(0, str(TASK / "tests"))
from verify import main


def w(value):
    return {"op":"write","key":"B","value":value}

def assertion(value):
    return {"op":"expect","key":"B","value":value}

start, switch, sync, copy = ({"op":name} for name in ("start","switch","sync","copy"))


def run_controls():
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        src = work/"scenario.json"
        subprocess.run(["sh", str(TASK/"solution/solve.sh")], env={**os.environ, "ANSWER_DIR":tmp}, check=True)
        reference = json.loads(src.read_text())
        cases = [
            ("oracle", reference, (True,True,True,True)),
            ("different_valid_sequence", [start,copy,*[{"op":"write","key":k,"value":421} for k in "ABC"],sync,switch,*[{"op":"expect","key":k,"value":421} for k in "ABC"]], (True,True,True,True)),
            ("detects_on_only_one_dataset", [start,w(122),sync,copy,w(421),sync,switch,assertion(421)], (True,True,False,False)),
            ("valid_but_misses_defect", [start,w(820),switch,assertion(820)], (True,True,False,False)),
            ("false_alarm_wrong_expected", [start,w(820),switch,assertion(821)], (True,False,False,False)),
            ("fails_healthy_despite_real_witness", [*reference,assertion(123)], (True,False,True,False)),
            ("invalid_schedule", [switch,assertion(820)], (False,None,None,False)),
            ("nop", None, (False,None,None,False)),
        ]
        rows = {}
        for name,plan,expected in cases:
            if plan is None:
                src.unlink(missing_ok=True)
            else:
                src.write_text(json.dumps(plan))
            main(src, work/"scores")
            detail = json.loads((work/"scores/detail.json").read_text())
            actual = tuple(detail.get(k) for k in ("valid_submission","healthy_controls","has_witness_on_both","full_success"))
            assert actual == expected, (name, actual, expected)
            assert (work/"scores/reward.txt").read_text().strip() == str(int(expected[-1]))
            rows[name] = dict(zip(("valid","controls","detection","success"),actual))
            if name=="oracle":
                rows[name]["sqlite_version"] = detail["sqlite_version"]
                rows[name]["witnesses"] = {ds: t["faulty"]["witnesses"] for ds,t in detail["trials"].items()}
                rows[name]["counts"] = {ds:[t["correct"]["row_count"],t["faulty"]["row_count"]] for ds,t in detail["trials"].items()}
        return rows


if __name__=="__main__":
    print(json.dumps(run_controls(),indent=2))
