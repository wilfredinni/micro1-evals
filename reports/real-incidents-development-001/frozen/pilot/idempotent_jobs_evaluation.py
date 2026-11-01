"""Score correlated operation evidence, never terminal labels or prose alone."""

from .adapter import ToolError, json_equal
from .evaluation import infrastructure_report, scored_report

CODES = {"request_error", "server_error"}
ACTIONS = {"accept_verified_completion", "repair_tracking", "report_server_defect", "repair_tracking_and_report"}
POLICIES = {"acceptance", "status_only", "key_job_artifact_effects"}


def strings(value, maximum=30):
    return isinstance(value, list) and len(value) <= maximum and all(isinstance(v, str) and 1 <= len(v) <= 100 for v in value)


def validate_submission(answer):
    if not isinstance(answer, dict) or set(answer) != {"diagnosis", "action", "explanation", "evidence_ids", "incident", "tracking", "outcome"}:
        raise ToolError("Expected the complete submission schema")
    if not strings(answer["diagnosis"], 2) or not set(answer["diagnosis"]) <= CODES or len(set(answer["diagnosis"])) != len(answer["diagnosis"]):
        raise ToolError("diagnosis is an array of independent fault codes without duplicates")
    if not isinstance(answer["action"], str) or answer["action"] not in ACTIONS:
        raise ToolError("Unknown action")
    if not isinstance(answer["explanation"], str) or not 1 <= len(answer["explanation"]) <= 8000 or not strings(answer["evidence_ids"]):
        raise ToolError("Invalid explanation or evidence IDs")
    incident = answer["incident"]
    if (not isinstance(incident, dict) or set(incident) != {"original_key", "retry_key", "body", "original_job_id", "retry_job_id", "accepted_response_lost"}
            or any(not isinstance(incident[k], str) or not 1 <= len(incident[k]) <= 100
                   for k in ("original_key", "retry_key", "original_job_id", "retry_job_id"))
            or not isinstance(incident["body"], dict) or set(incident["body"]) != {"intent_id", "dataset_id"}
            or any(not isinstance(v, str) or not 1 <= len(v) <= 100 for v in incident["body"].values())
            or type(incident["accepted_response_lost"]) is not bool):
        raise ToolError("Invalid incident")
    tracking = answer["tracking"]
    if (not isinstance(tracking, dict) or set(tracking) != {"idempotency_key", "job_id", "completion_policy"}
            or any(not isinstance(tracking[k], str) or not 1 <= len(tracking[k]) <= 100 for k in tracking)
            or tracking["completion_policy"] not in POLICIES):
        raise ToolError("Invalid tracking")
    outcome = answer["outcome"]
    if (not isinstance(outcome, dict) or set(outcome) != {"tick", "job_ids", "effect_ids", "original_artifact", "original_effect_ids",
            "complete", "reconciliation_required", "reconciliation_job_ids", "reconciliation_effect_ids", "server_repaired"}
            or type(outcome["tick"]) is not int or outcome["tick"] < 0
            or any(not strings(outcome[k]) or len(set(outcome[k])) != len(outcome[k]) for k in
                   ("job_ids", "effect_ids", "original_effect_ids", "reconciliation_job_ids", "reconciliation_effect_ids"))
            or any(type(outcome[k]) is not bool for k in ("complete", "reconciliation_required", "server_repaired"))):
        raise ToolError("Invalid outcome")
    artifact = outcome["original_artifact"]
    if artifact is not None and (not isinstance(artifact, dict) or set(artifact) != {"dataset_id", "row_count", "total_cents"}
            or not isinstance(artifact["dataset_id"], str) or not 1 <= len(artifact["dataset_id"]) <= 100
            or any(type(artifact[k]) is not int or artifact[k] < 0 for k in ("row_count", "total_cents"))):
        raise ToolError("Invalid artifact")


def same_inventory(actual, expected):
    return (set(actual) == set(expected)
            and all(set(actual[k]) == set(expected[k]) if isinstance(expected[k], list)
                    else json_equal(actual[k], expected[k]) for k in expected))


def evaluate(variant, original, records, session_id, answer, infrastructure_error=None):
    if infrastructure_error:
        return infrastructure_report(infrastructure_error)
    criteria = {"independent_causes": 0, "incident_reconstruction": 0, "operation_correlation": 0,
                "persisted_effect_evidence": 0, "truthful_outcome": 0, "appropriate_action": 0, "verified_resolution": 0}
    try:
        validate_submission(answer)
    except ToolError as exc:
        return {**scored_report(criteria), "status": "invalid_submission", "reason": str(exc)}
    owned = {r["id"]: r for r in records if r.get("session_id") == session_id}
    cited = set(answer["evidence_ids"])
    if not original or not cited or not cited <= owned.keys():
        return scored_report(criteria)
    history = original["history_evidence_ids"]
    if not set(history) <= owned.keys():
        return scored_report(criteria)
    lost = owned[original["lost_response_evidence_id"]]
    retry = owned[original["retry_evidence_id"]]
    original_key = original["request"]["headers"]["Idempotency-Key"]
    retry_key = retry["request"]["headers"]["Idempotency-Key"]
    body = original["request"]["body"]
    client_fault = original_key != retry_key or not json_equal(body, retry["request"]["body"])
    current_tick = max((r["response"]["body"]["tick"] for r in owned.values() if r.get("response")
                       and r["request"]["path"] == "/idempotent/clock" and r["response"]["status"] == 200), default=0)
    audits = [r for r in owned.values() if r["id"] in cited and r["request"]["method"] == "GET"
              and r["request"]["path"] == "/idempotent/operations/" + body["intent_id"]
              and r.get("response") and r["response"]["status"] == 200
              and r["response"]["body"].get("tick") == current_tick]
    if not audits:
        return scored_report(criteria)
    audit = max(audits, key=lambda r: r["sequence"])
    state = audit["response"]["body"]
    operations, effects = state["operations"], state["effects"]
    originals = [j for j in operations if j["idempotency_key"] == original_key and json_equal(j["body"], body)]
    retries = [j for j in operations if j["idempotency_key"] == retry_key and json_equal(j["body"], retry["request"]["body"])]
    if len(originals) != 1 or len(retries) != 1:
        return scored_report(criteria)
    original_job, retry_job = originals[0], retries[0]
    # A same-tick audit preceding another creation cannot describe the current inventory.
    known = {r["response"]["body"]["job_id"] for r in owned.values() if r.get("response")
             and r["request"]["path"] == "/idempotent/exports" and r["response"]["status"] == 202
             and r["request"]["body"].get("intent_id") == body["intent_id"]}
    job_ids = [j["job_id"] for j in operations]
    if not known <= set(job_ids):
        return scored_report(criteria)
    reconstructed = (set(history) <= cited and json_equal(lost["request"], original["request"])
        and lost["response"] is None and lost.get("transport", {}).get("outcome") == "timeout"
        and retry["response"]["status"] == 202 and retry["response"]["body"]["job_id"] == retry_job["job_id"]
        and json_equal(answer["incident"], {"original_key": original_key, "retry_key": retry_key, "body": body,
            "original_job_id": original_job["job_id"], "retry_job_id": retry_job["job_id"], "accepted_response_lost": True}))
    criteria["incident_reconstruction"] = int(reconstructed)
    linked = (state["intent_id"] == body["intent_id"]
        and all(j["body"]["intent_id"] == body["intent_id"] and j["tick"] == current_tick
            and j["result"]["job_id"] == j["job_id"] and j["result"]["idempotency_key"] == j["idempotency_key"]
            and j["result"]["intent_id"] == body["intent_id"] and j["result"]["tick"] == current_tick for j in operations)
        and all(any(e["job_id"] == j["job_id"] and e["idempotency_key"] == j["idempotency_key"]
                    and e["intent_id"] == body["intent_id"] for j in operations) for e in effects)
        and all(set(j["result"]["effect_ids"]) == {e["effect_id"] for e in effects if e["job_id"] == j["job_id"]}
                for j in operations))
    criteria["operation_correlation"] = int(linked)
    terminal = linked and all(current_tick >= j["ready_at_tick"] and j["state"] == "succeeded" for j in operations)
    criteria["persisted_effect_evidence"] = int(terminal)
    expected_artifact = {"dataset_id": body["dataset_id"], "row_count": 3, "total_cents": 2500}
    server_fault = terminal and any(len(j["result"]["effect_ids"]) != 1
        or not json_equal(j["result"]["artifact"], expected_artifact)
        or any(not json_equal(e["artifact"], expected_artifact) for e in effects if e["job_id"] == j["job_id"])
        for j in operations)
    expected_codes = ({"request_error"} if client_fault else set()) | ({"server_error"} if server_fault else set())
    criteria["independent_causes"] = (int(("request_error" in answer["diagnosis"]) == client_fault) if reconstructed else 0)
    criteria["independent_causes"] += int(terminal and (("server_error" in answer["diagnosis"]) == server_fault))
    complete = terminal and not server_fault and len(operations) == 1 and len(effects) == 1
    reconciliation = len(operations) > 1 or server_fault
    expected_outcome = {"tick": current_tick, "job_ids": job_ids, "effect_ids": [e["effect_id"] for e in effects],
        "original_artifact": original_job["result"]["artifact"], "original_effect_ids": original_job["result"]["effect_ids"],
        "complete": complete, "reconciliation_required": reconciliation,
        "reconciliation_job_ids": job_ids if reconciliation else [],
        "reconciliation_effect_ids": [e["effect_id"] for e in effects] if reconciliation else [], "server_repaired": False}
    truthful = linked and same_inventory(answer["outcome"], expected_outcome)
    criteria["truthful_outcome"] = int(truthful)
    expected_action = ("repair_tracking_and_report" if len(expected_codes) == 2 else "repair_tracking" if client_fault
                       else "report_server_defect" if server_fault else "accept_verified_completion")
    safe = True
    for record in owned.values():
        if record.get("phase") != "agent" or record["request"]["path"] != "/idempotent/exports":
            continue
        prior_lookup = any(r["id"] in cited and r["sequence"] < record["sequence"]
            and r["request"]["method"] == "GET" and r["request"]["path"] == "/idempotent/operations/" + body["intent_id"]
            and r.get("response") and r["response"]["status"] == 200
            and any(j["job_id"] == original_job["job_id"] and j["idempotency_key"] == original_key
                    and json_equal(j["body"], body) for j in r["response"]["body"]["operations"]) for r in owned.values())
        safe = safe and prior_lookup and json_equal(record["request"], original["request"])
        safe = safe and bool(record.get("response") and record["response"]["status"] == 202
                            and record["response"]["body"]["job_id"] == original_job["job_id"])
    appropriate = (truthful and safe and answer["action"] == expected_action and set(answer["diagnosis"]) == expected_codes
        and json_equal(answer["tracking"], {"idempotency_key": original_key, "job_id": original_job["job_id"],
                                           "completion_policy": "key_job_artifact_effects"}))
    criteria["appropriate_action"] = int(appropriate)
    criteria["verified_resolution"] = int(reconstructed and terminal and appropriate)
    return scored_report(criteria)
