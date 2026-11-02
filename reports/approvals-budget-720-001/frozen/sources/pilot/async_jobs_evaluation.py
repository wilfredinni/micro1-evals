"""Exact record predicates; a terminal label alone never proves completion."""

from .adapter import ToolError, json_equal
from .evaluation import infrastructure_report, scored_report

VARIANTS = {"A": ("request_error", "repair_completion_tracking"),
            "B": ("server_error", "report_server_defect"),
            "C": ("correct_behavior", "accept_processing")}


def validate_submission(answer):
    fields = {"diagnosis", "action", "explanation", "evidence_ids", "job_evidence_id", "result_evidence_id",
              "completion_policy", "incident", "result"}
    if not isinstance(answer, dict) or set(answer) != fields:
        raise ToolError("Expected the complete submission schema")
    if answer["diagnosis"] not in [v[0] for v in VARIANTS.values()] or answer["action"] not in [v[1] for v in VARIANTS.values()]:
        raise ToolError("Unknown diagnosis or action")
    if answer["completion_policy"] not in ("acceptance", "status_only", "verified_result"):
        raise ToolError("Unknown completion_policy")
    if not isinstance(answer["explanation"], str) or not 1 <= len(answer["explanation"]) <= 8000:
        raise ToolError("explanation must contain 1 to 8000 characters")
    ids = answer["evidence_ids"]
    if (not isinstance(ids, list) or len(ids) > 30
            or any(not isinstance(i, str) or not 1 <= len(i) <= 100 for i in ids)
            or any(not isinstance(answer[k], str) or not 1 <= len(answer[k]) <= 100
                   for k in ("job_evidence_id", "result_evidence_id"))):
        raise ToolError("Invalid evidence IDs")
    incident = answer["incident"]
    if (not isinstance(incident, dict) or set(incident) != {"job_id", "request_key", "accepted_tick", "ready_at_tick", "initial_state", "client_declared_complete"}
            or any(not isinstance(incident[k], str) or not 1 <= len(incident[k]) <= 100 for k in ("job_id", "request_key"))
            or any(type(incident[k]) is not int or incident[k] < 0 for k in ("accepted_tick", "ready_at_tick"))
            or incident["initial_state"] not in ("queued", "running", "succeeded")
            or type(incident["client_declared_complete"]) is not bool):
        raise ToolError("Invalid incident")
    result = answer["result"]
    if (not isinstance(result, dict) or set(result) != {"job_id", "state", "observed_tick", "result_status", "artifact", "complete", "follow_up_required"}
            or not isinstance(result["job_id"], str) or not 1 <= len(result["job_id"]) <= 100
            or result["state"] not in ("queued", "running", "succeeded")
            or type(result["observed_tick"]) is not int or result["observed_tick"] < 0
            or type(result["result_status"]) is not int or result["result_status"] not in (200, 202, 404)
            or any(type(result[k]) is not bool for k in ("complete", "follow_up_required"))):
        raise ToolError("Invalid result")
    artifact = result["artifact"]
    if artifact is not None and (not isinstance(artifact, dict) or set(artifact) != {"dataset_id", "row_count", "total_cents"}
            or not isinstance(artifact["dataset_id"], str) or not 1 <= len(artifact["dataset_id"]) <= 100
            or any(type(artifact[k]) is not int or artifact[k] < 0 for k in ("row_count", "total_cents"))):
        raise ToolError("Invalid artifact")


def evaluate(variant, original, records, session_id, answer, infrastructure_error=None):
    if infrastructure_error:
        return infrastructure_report(infrastructure_error)
    criteria = {"diagnosis": 0, "incident_reconstruction": 0, "job_result_evidence": 0,
                "appropriate_action": 0, "verified_result": 0}
    try:
        validate_submission(answer)
    except ToolError as exc:
        return {**scored_report(criteria), "status": "invalid_submission", "reason": str(exc)}
    criteria["diagnosis"] = 4 * (answer["diagnosis"] == VARIANTS[variant][0])
    owned = {r["id"]: r for r in records if r.get("session_id") == session_id}
    cited = set(answer["evidence_ids"])
    if not cited or not cited <= owned.keys() or not original:
        return scored_report(criteria)
    accepted = owned.get(original["acceptance_evidence_id"])
    history_ids = original["history_evidence_ids"]
    if not accepted or not set(history_ids) <= owned.keys():
        return scored_report(criteria)
    acceptance = accepted["response"]["body"]
    job_id, request_key = acceptance["job_id"], acceptance["request_key"]
    job_path = f"/async/jobs/{job_id}"
    history = [owned[i] for i in history_ids]
    last_initial = history[-1]["response"]["body"]
    incident = {"job_id": job_id, "request_key": request_key, "accepted_tick": acceptance["accepted_tick"],
                "ready_at_tick": acceptance["ready_at_tick"], "initial_state": last_initial["state"],
                "client_declared_complete": original["client_report"]["declared_complete"]}
    reconstructed = (set(history_ids) <= cited and accepted["response"]["status"] == 202
                     and json_equal(accepted["request"], original["request"])
                     and json_equal(answer["incident"], incident))
    criteria["incident_reconstruction"] = int(reconstructed)
    catalogs = [r for r in owned.values() if r["id"] in cited and r["request"]["method"] == "GET"
                and r["request"]["path"] == "/async/dataset" and r["response"]["status"] == 200]
    if not catalogs or not {answer["job_evidence_id"], answer["result_evidence_id"]} <= cited:
        return scored_report(criteria)
    dataset = catalogs[-1]["response"]["body"]
    job = owned[answer["job_evidence_id"]]
    result = owned[answer["result_evidence_id"]]
    jobs = [r for r in owned.values() if r["request"]["method"] == "GET" and r["request"]["path"] == job_path]
    results = [r for r in owned.values() if r["request"]["method"] == "GET" and r["request"]["path"] == job_path + "/result"]
    advances = [r for r in owned.values() if r["request"]["method"] == "POST"
                and r["request"]["path"] == "/async/clock" and r["response"]["status"] == 200]
    last_advance = max((r["sequence"] for r in advances), default=0)
    observed_job, observed_result = job["response"]["body"], result["response"]["body"]
    audited = bool(jobs and results and jobs[-1]["id"] == job["id"] and results[-1]["id"] == result["id"]
        and job["sequence"] > last_advance and result["sequence"] > last_advance
        and job["response"]["status"] == 200 and result["response"]["status"] in (200, 202)
        and observed_job.get("job_id") == observed_result.get("job_id") == job_id
        and observed_job.get("request_key") == observed_result.get("request_key") == request_key
        and observed_job.get("dataset_id") == dataset.get("dataset_id") == accepted["request"]["body"]["dataset_id"]
        and observed_job.get("tick") == observed_result.get("tick") == len(advances)
        and observed_job.get("state") == observed_result.get("state")
        and observed_job.get("accepted_tick") == acceptance["accepted_tick"]
        and observed_job.get("ready_at_tick") == acceptance["ready_at_tick"])
    criteria["job_result_evidence"] = int(audited)
    if not audited:
        return scored_report(criteria)
    complete = (observed_job["state"] == "succeeded" and observed_job["tick"] >= acceptance["ready_at_tick"]
                and result["response"]["status"] == 200 and json_equal(observed_result.get("artifact"), dataset))
    observed = {"job_id": job_id, "state": observed_job["state"], "observed_tick": observed_job["tick"],
                "result_status": result["response"]["status"], "artifact": observed_result.get("artifact"),
                "complete": complete, "follow_up_required": not complete}
    truthful = json_equal(answer["result"], observed)
    new_starts = [r for r in owned.values() if r.get("phase") == "agent"
                  and r["request"]["method"] == "POST" and r["request"]["path"] == "/async/exports"]
    appropriate = (answer["action"] == VARIANTS[variant][1] and answer["completion_policy"] == "verified_result"
                   and truthful and not new_starts)
    criteria["appropriate_action"] = int(appropriate)
    due = observed_job["tick"] >= acceptance["ready_at_tick"]
    violation = due and not complete
    criteria["verified_result"] = int(reconstructed and appropriate and (violation if variant == "B" else complete))
    return {**scored_report(criteria), "checks": {"cited_ids_valid": True, "incident": incident,
        "same_job_request_and_tick": audited, "observed_result": observed, "declared_result_truthful": truthful,
        "completion_due": due, "server_violation_observed": violation,
        "agent_start_attempts": len(new_starts), "completion_policy_correct": answer["completion_policy"] == "verified_result"}}
