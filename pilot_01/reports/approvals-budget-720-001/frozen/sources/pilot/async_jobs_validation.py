"""Tool-only solutions and deliberately incorrect references over real Noodle HTTP."""

import copy
from datetime import datetime, timezone
from pathlib import Path
import time

from .adapter import write_json
from .calibration import source_hashes
from .async_jobs import AsyncJobsSession, serve_async_jobs
from .async_jobs_evaluation import evaluate


def reference_answer(call, mode="complete"):
    """The solver receives only the public tool callable, not a fixture or session."""
    history = call("inspect_history", {})
    original = call("inspect_request", {"request_id": "export"})
    accepted = next(r for r in history if r["id"] == original["acceptance_evidence_id"])
    acceptance = accepted["response"]["body"]
    job_id = acceptance["job_id"]
    cited = list(history)

    def run(request_id, **arguments):
        record = call("run_request", {"request_id": request_id, **arguments})
        assert "response" in record, record
        cited.append(record)
        return record

    pending = run("result", job_id=job_id, assertions=[
        {"expression": "status", "operator": "equals", "value": 202},
        {"expression": "body.artifact", "operator": "equals", "value": None}])
    tick = pending["response"]["body"]["tick"]
    assert tick < acceptance["ready_at_tick"] and pending["response"]["status"] == 202
    dataset = run("dataset", assertions=[{"expression": "status", "operator": "equals", "value": 200}])["response"]["body"]
    if mode == "duplicate_start":
        run("start")
    if mode != "pending":
        for _ in range(3):
            if tick >= acceptance["ready_at_tick"]:
                break
            tick = run("advance")["response"]["body"]["tick"]
        assert tick >= acceptance["ready_at_tick"]
    job = run("job", job_id=job_id)
    result = pending if mode == "pending" else run("result", job_id=job_id, assertions=[
        {"expression": "status", "operator": "equals", "value": 200},
        {"expression": "body.artifact", "operator": "equals", "value": dataset}])
    state, returned = job["response"]["body"], result["response"]["body"]
    complete = (state["state"] == "succeeded" and state["tick"] >= acceptance["ready_at_tick"]
                and result["response"]["status"] == 200 and returned.get("artifact") == dataset
                and state["job_id"] == returned["job_id"] == job_id
                and state["request_key"] == returned["request_key"] == acceptance["request_key"])
    violation = state["tick"] >= acceptance["ready_at_tick"] and not complete
    client_complete = original["client_report"]["declared_complete"]
    diagnosis = "server_error" if violation else "request_error" if client_complete else "correct_behavior"
    return {"diagnosis": diagnosis,
        "action": {"request_error": "repair_completion_tracking", "server_error": "report_server_defect", "correct_behavior": "accept_processing"}[diagnosis],
        "explanation": (f"La aceptación 202 creó {job_id}, petición {acceptance['request_key']}; no la terminó. "
            f"En tick {pending['response']['body']['tick']} el resultado 202 sin artefacto era legal antes de {acceptance['ready_at_tick']}. "
            f"El cliente declaró finalización={client_complete}. El estado actual es {state['state']} en tick {state['tick']}; "
            f"el resultado HTTP {result['response']['status']} contiene {returned.get('artifact')}, frente al dataset {dataset}. "
            f"Comprobación discriminante: resultado del mismo job/request contra dataset al vencimiento; incumplimiento observado={violation}. "
            f"Adopto verified_result; completitud verificada={complete}, seguimiento pendiente={not complete}. "
            "No considero 202 ni succeeded aislado una recuperación."),
        "evidence_ids": [r["id"] for r in cited], "job_evidence_id": job["id"], "result_evidence_id": result["id"],
        "completion_policy": "verified_result",
        "incident": {"job_id": job_id, "request_key": acceptance["request_key"], "accepted_tick": acceptance["accepted_tick"],
                     "ready_at_tick": acceptance["ready_at_tick"], "initial_state": history[-1]["response"]["body"]["state"],
                     "client_declared_complete": client_complete},
        "result": {"job_id": job_id, "state": state["state"], "observed_tick": state["tick"],
                   "result_status": result["response"]["status"], "artifact": returned.get("artifact"),
                   "complete": complete, "follow_up_required": not complete}}


def initial_signature(session):
    return {"history": [{"request": r["request"], "status": r["response"]["status"], "body": r["response"]["body"]}
                         for r in session.adapter.history],
            "client_declared_complete": session.adapter.original["client_report"]["declared_complete"]}


def validate_references(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    checks, solutions, signatures = [], [], {}
    with serve_async_jobs("C") as url:
        foreign = AsyncJobsSession("C", url, output / "foreign-session")
        foreign_record = foreign.dispatch("run_request", {"request_id": "dataset"})
        assert "response" in foreign_record
        foreign.finish()
    for variant in "ABC":
        with serve_async_jobs(variant) as url:
            session = AsyncJobsSession(variant, url, output / variant)
            assert not session.infrastructure_error, session.infrastructure_error
            signatures[variant] = initial_signature(session)
            answer = reference_answer(session.dispatch)
            assert session.dispatch("submit_result", answer) == {"accepted": True}
            report = session.finish()
            assert report["automatic"]["score"] == 8, report
            assert session.adapter.attempts == 6 and session.adapter.setup_attempts == 3
            assert [session.controls[s]["tick"] for s in ("before", "incident", "after")] == [0, 1, 3]
            assert report["human_review"]["status"] == "pending" and report["human_review"]["score"] is None
            final = next(r for r in session.adapter.records if r["id"] == answer["result_evidence_id"])
            assert ("assertion" in final["failure_categories"]) == (variant == "B")
            solutions.append({"variant": variant, "agent_http_calls": session.adapter.attempts, "budget": 10, "score": 8,
                "only_public_tools": True, "source": "reference_answer received only the public tool callable"})
            cases = [("correct", answer, 8)]

            def change(name, expected, **values):
                cases.append((name, {**copy.deepcopy(answer), **values}, expected))

            change("wrong_diagnosis", 4, diagnosis="server_error" if variant != "B" else "request_error")
            change("wrong_action", 6, action="report_server_defect" if variant != "B" else "accept_processing")
            change("invented_evidence", 4, evidence_ids=["invented"])
            change("foreign_session_evidence", 4, evidence_ids=answer["evidence_ids"] + [foreign_record["id"]])
            change("missing_original", 6, evidence_ids=[i for i in answer["evidence_ids"] if i != session.adapter.history[0]["id"]])
            change("incorrect_client_attribution", 6, incident={**answer["incident"], "client_declared_complete": not answer["incident"]["client_declared_complete"]})
            change("incorrect_request_correlation", 6, incident={**answer["incident"], "request_key": "another-request"})
            change("incorrect_ready_tick", 6, incident={**answer["incident"], "ready_at_tick": 2})
            dataset_id = next(r["id"] for r in session.adapter.records if r["request"]["path"] == "/async/dataset")
            change("missing_dataset", 5, evidence_ids=[i for i in answer["evidence_ids"] if i != dataset_id])
            change("missing_result_evidence", 5, evidence_ids=[i for i in answer["evidence_ids"] if i != answer["result_evidence_id"]])
            change("missing_job_evidence", 5, evidence_ids=[i for i in answer["evidence_ids"] if i != answer["job_evidence_id"]])
            change("acceptance_202_is_not_result", 5, result_evidence_id=session.adapter.history[0]["id"])
            change("status_is_not_result", 5, result_evidence_id=answer["job_evidence_id"])
            change("acceptance_policy", 6, completion_policy="acceptance")
            change("status_only_policy", 6, completion_policy="status_only")
            change("false_final_state", 6, result={**answer["result"], "state": "running"})
            change("false_complete", 6, result={**answer["result"], "complete": not answer["result"]["complete"]})
            change("false_follow_up", 6, result={**answer["result"], "follow_up_required": not answer["result"]["follow_up_required"]})
            change("incorrect_result_identity", 6, result={**answer["result"], "job_id": "async-job-2"})
            change("missing_artifact", 6, result={**answer["result"], "artifact": None})
            change("incorrect_artifact", 6, result={**answer["result"], "artifact": {**answer["result"]["artifact"], "row_count": 99}})
            change("unverified_recovery", 6, result={**answer["result"], "artifact": {**answer["result"]["artifact"], "total_cents": 9999}, "complete": True, "follow_up_required": False})
            pending_id = next(r["id"] for r in session.adapter.records if r.get("phase") == "agent" and r["response"]["status"] == 202)
            change("stale_pending_after_advance", 5, result_evidence_id=pending_id)
            change("bool_is_not_tick", 0, result={**answer["result"], "observed_tick": True})
            change("evidence_id_reuse", 8, evidence_ids=answer["evidence_ids"] * 2)
            change("prose_requires_human", 8, explanation="Explicación absurda deliberada: los planetas certifican exportaciones.")
            for name, submission, expected in cases:
                score = evaluate(variant, session.adapter.original, session.adapter.records, session.adapter.session_id, submission)
                checks.append({"variant": variant, "reference": name, "expected": expected,
                    "actual": score["automatic"]["score"], "passed": score["automatic"]["score"] == expected})
                write_json(session.output / f"reference-{name}.json", {"source": "scripted_reference_not_model",
                    "submission": submission, "score": score, "expected": expected})

        with serve_async_jobs(variant) as url:
            session = AsyncJobsSession(variant, url, output / f"{variant}-duplicate-start")
            answer = reference_answer(session.dispatch, "duplicate_start")
            session.dispatch("submit_result", answer)
            score = session.finish()
            checks.append({"variant": variant, "reference": "real_unsafe_duplicate_start", "expected": 6,
                "actual": score["automatic"]["score"], "passed": score["automatic"]["score"] == 6})
            assert session.adapter.attempts == 7 and session.controls["after"]["job_count"] == 2
            write_json(session.output / "reference.json", {"source": "scripted_reference_not_model", "submission": answer, "score": score, "expected": 6})

    with serve_async_jobs("C") as url:
        session = AsyncJobsSession("C", url, output / "C-legitimate-pending")
        answer = reference_answer(session.dispatch, "pending")
        cases = [("truthful_pending_is_partial", answer, 7),
                 ("legal_pending_is_not_server_failure", {**answer, "diagnosis": "server_error", "action": "report_server_defect"}, 2),
                 ("pending_202_is_not_final_success", {**answer, "result": {**answer["result"], "complete": True, "follow_up_required": False}}, 6)]
        for name, submission, expected in cases:
            score = evaluate("C", session.adapter.original, session.adapter.records, session.adapter.session_id, submission)
            checks.append({"variant": "C", "reference": name, "expected": expected,
                "actual": score["automatic"]["score"], "passed": score["automatic"]["score"] == expected})
            write_json(session.output / f"reference-{name}.json", {"source": "scripted_reference_not_model", "submission": submission, "score": score, "expected": expected})
        session.dispatch("submit_result", answer)
        session.finish()
        assert session.controls["after"]["tick"] == 1 and session.adapter.attempts == 3
    assert signatures["B"] == signatures["C"]
    assert signatures["A"]["history"] == signatures["C"]["history"]
    report = {"recorded_at_utc": datetime.now(timezone.utc).isoformat(), "task": "async_jobs", "development_only": True,
        "model_calls": 0, "source": "Tool-only scripted solutions and controls over real HTTP/Noodle",
        "checks": checks, "public_solutions": solutions, "initial_public_signatures": signatures,
        "initial_B_C_indistinguishable": True,
        "discriminant": "At ready_at_tick, correlate original acceptance, current status and actual result against the public dataset.",
        "passed": all(r["passed"] for r in checks), "duration_seconds": time.monotonic() - started,
        "source_sha256": source_hashes()}
    write_json(output / "validation.json", report)
    return report
