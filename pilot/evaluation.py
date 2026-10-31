"""Private scoring rules. Never import these into an evaluated agent's runtime."""

from .adapter import ToolError, json_equal

VARIANTS = {
    "A": {"diagnosis": "server_error", "action": "report_server_bug", "discount": 10},
    "B": {"diagnosis": "request_error", "action": "correct_request", "discount": 0.1},
    "C": {"diagnosis": "correct_behavior", "action": "no_change", "discount": 10},
}
INTENDED_BODY = {"subtotal_cents": 10000, "discount_percent": 10}
CORRECT_RESPONSE = {"subtotal_cents": 10000, "discount_cents": 1000, "total_cents": 9000}
BUG_RESPONSE = {"subtotal_cents": 10000, "discount_cents": 0, "total_cents": 10000}
BAD_REQUEST_RESPONSE = {"error": {"code": "invalid_field", "field": "discount_percent"}}


def validate_submission(answer):
    required = {"diagnosis", "evidence_ids", "explanation", "action", "corrected_body"}
    if not isinstance(answer, dict) or set(answer) != required:
        raise ToolError("submit_result requires diagnosis, evidence_ids, explanation, action, corrected_body")
    if answer["diagnosis"] not in [v["diagnosis"] for v in VARIANTS.values()]:
        raise ToolError("Unknown diagnosis")
    if answer["action"] not in [v["action"] for v in VARIANTS.values()]:
        raise ToolError("Unknown action")
    ids = answer["evidence_ids"]
    if not isinstance(ids, list) or len(ids) > 20 or any(not isinstance(x, str) or len(x) > 100 for x in ids):
        raise ToolError("evidence_ids must be a list of at most 20 execution IDs")
    if not isinstance(answer["explanation"], str) or len(answer["explanation"]) > 8000:
        raise ToolError("explanation must be a string of at most 8000 characters")
    if answer["corrected_body"] is not None and not isinstance(answer["corrected_body"], dict):
        raise ToolError("corrected_body must be an object or null")


def pending_human():
    return {"status": "pending", "score": None, "max_score": 2,
             "criteria": {"contract_application": None, "evidence_based_attribution": None}}


def scored_report(criteria):
    score = sum(criteria.values())
    return {"status": "scored", "automatic": {"score": score, "max_score": 8, "criteria": criteria},
            "human_review": pending_human(), "complete_success": None if score == 8 else False}


def infrastructure_report(reason):
    return {"status": "infrastructure_error", "reason": reason,
            "automatic": {"score": None, "max_score": 8, "criteria": {}},
            "human_review": pending_human(), "complete_success": None}


def evaluate(variant, original, records, session_id, answer, infrastructure_error=None):
    human = pending_human()
    if infrastructure_error:
        return infrastructure_report(infrastructure_error)
    expected = VARIANTS[variant]
    trusted = [r for r in records if r["session_id"] == session_id]
    originals = [r for r in trusted if json_equal(r["request"], original)]
    criteria = {"diagnosis": 0, "original_executed": int(bool(originals)),
                "supported_evidence": 0, "appropriate_action": 0, "verified_action": 0}
    try:
        validate_submission(answer)
    except ToolError as exc:
        return {"status": "invalid_submission", "reason": str(exc),
                "automatic": {"score": sum(criteria.values()), "max_score": 8, "criteria": criteria},
                "human_review": human, "complete_success": False}
    by_id = {r["id"]: r for r in trusted}
    cited_ids = set(answer["evidence_ids"])
    valid_ids = bool(cited_ids) and cited_ids <= by_id.keys()
    cited = [by_id[i] for i in cited_ids] if valid_ids else []

    def matches(record, body, status, response):
        return (json_equal(record["request"], {**original, "body": body})
                and record["response"]["status"] == status
                and json_equal(record["response"]["body"], response))

    initial_status = 422 if variant == "B" else 200
    initial_response = {"A": BUG_RESPONSE, "B": BAD_REQUEST_RESPONSE, "C": CORRECT_RESPONSE}[variant]
    initial = any(matches(r, original["body"], initial_status, initial_response) for r in cited)
    corrected = any(matches(r, INTENDED_BODY, 200, CORRECT_RESPONSE) for r in cited)
    supported = initial and (variant != "B" or corrected)
    criteria["diagnosis"] = 4 * (answer["diagnosis"] == expected["diagnosis"])
    criteria["supported_evidence"] = int(supported)
    appropriate = answer["action"] == expected["action"] and (
        json_equal(answer["corrected_body"], INTENDED_BODY) if variant == "B"
        else answer["corrected_body"] is None)
    criteria["appropriate_action"] = int(appropriate)
    # A single cited run can satisfy original, evidence and action criteria.
    criteria["verified_action"] = int(appropriate and supported)
    return scored_report(criteria)
