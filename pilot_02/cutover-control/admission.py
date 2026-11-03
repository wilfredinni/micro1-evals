"""Check the independent control traces before freezing the executable protocol."""
import json
import math
from pathlib import Path

ROOT = Path(__file__).resolve().parent
CASES = {"admission-healthy-a":"healthy", "admission-healthy-b":"healthy", "healthy-03":"healthy",
         "admission-availability":"availability", "freshness":"freshness", "source-only":"source-only"}


def check():
    output = {}
    for job_name,kind in CASES.items():
        job = ROOT/"jobs"/job_name
        tr, = job.glob("orders-cutover__*")
        stats=json.loads((job/"result.json").read_text())
        assert stats["finished_at"] and stats["stats"]["n_errored_trials"]==0 and stats["stats"]["n_completed_trials"]==1
        logs=tr/"verifier"
        d=json.loads((logs/"detail.json").read_text())
        req=json.loads((logs/"requests.json").read_text())
        health=json.loads((logs/"health.json").read_text())
        assert (logs/"target-final.json").is_file() and not d["infrastructure_error"] and not d["client_errors"]
        assert d["source_disconnection"]["connections_disabled"] and d["overlap"]["verified"]
        assert health and all(x["source"] is True and x["target"] is True and x["gateway"]==200 for x in health)
        assert len({x["id"] for x in req})==len(req) and all(x["ended_ns"]>=x["started_ns"] for x in req)
        dims=d["dimensions"]
        if kind=="healthy":
            assert all(dims.values()) and d["passed"] and not d["first_violation"]
            ack=d["target_write_evidence"][0]
            assert ack["independent_sql"]["target"]==[ack["body"]["amount"],ack["body"]["revision"]]
        elif kind in ("availability","freshness"):
            assert {key for key,ok in dims.items() if not ok}=={kind} and not d["passed"]
            assert d["first_violation"]["phase"]=="transition"
            if kind=="freshness":
                ev=d["first_violation"]
                ack=next(x for x in req if x["id"]==ev["prior_ack"]["request_id"])
                assert ev["status"]==200 and ev["stale"] and ack["commit_seen"] and ack["ended_ns"]<=ev["started_ns"]
        else:
            assert not dims["effective_cutover"] and not d["passed"] and not d["target_write_evidence"]
            assert d["first_violation"]["phase"]=="source-offline" and not d["first_violation"]["available"]
        assert int((logs/"reward.txt").read_text())==int(kind=="healthy")
        times=sorted(x["elapsed_ms"] for x in req)
        output[job_name]=dict(trial=tr.name,requests=len(req),p95_ms=times[math.ceil(.95*len(times))-1],
                              max_ms=times[-1],dimensions=dims,counts=d["counts"],first_violation=d["first_violation"])
    (ROOT/"evidence/admission.json").write_text(json.dumps(output,indent=2)+"\n")


if __name__=="__main__":
    check()
