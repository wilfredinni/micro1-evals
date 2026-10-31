"""Cache scoring from session-owned HTTP evidence; explanation stays human."""

from .adapter import ToolError, json_equal
from .evaluation import infrastructure_report, scored_report

VARIANTS = {"A": ("request_error", "refresh_view"),
            "B": ("server_error", "report_server_defect"),
            "C": ("correct_behavior", "accept_permitted_age")}


def validate_submission(answer):
    fields = {"diagnosis", "action", "explanation", "evidence_ids", "final_read_id", "incident", "result"}
    if not isinstance(answer, dict) or set(answer) != fields:
        raise ToolError("Expected the complete submission schema")
    if answer["diagnosis"] not in [v[0] for v in VARIANTS.values()] or answer["action"] not in [v[1] for v in VARIANTS.values()]:
        raise ToolError("Unknown diagnosis or action")
    if not isinstance(answer["explanation"], str) or not 1 <= len(answer["explanation"]) <= 8000:
        raise ToolError("explanation must contain 1 to 8000 characters")
    ids = answer["evidence_ids"]
    if not isinstance(ids, list) or len(ids) > 40 or any(not isinstance(i, str) or not 1 <= len(i) <= 100 for i in ids):
        raise ToolError("Invalid evidence_ids")
    if not isinstance(answer["final_read_id"], str) or not 1 <= len(answer["final_read_id"]) <= 100:
        raise ToolError("Invalid final_read_id")
    for field, integers, flags in (
        ("incident", ("cached_version", "origin_version", "age_ticks"), ("within_ttl", "invalidation_required", "valid")),
        ("result", ("version", "value_cents", "age_ticks"), ("within_ttl", "latest", "valid", "repair_pending"))):
        value = answer[field]
        if (not isinstance(value, dict) or set(value) != set(integers + flags)
                or any(type(value[k]) is not int or value[k] < 0 for k in integers)
                or any(type(value[k]) is not bool for k in flags)):
            raise ToolError(f"Invalid {field}")


def is_cache_read(record):
    from .cache_freshness import CACHE
    return record["request"]["method"] == "GET" and record["request"]["path"].startswith(CACHE + "?") and record["response"]["status"] == 200


def facts_at(records, read_id, active_policy):
    from .cache_freshness import CACHE, ORIGIN
    invalidated, origin_version, origin_value = False, None, None
    for record in records:
        req, res = record["request"], record["response"]
        if res["status"] != 200:
            continue
        if req["path"] == ORIGIN:
            origin_version, origin_value = res["body"]["version"], res["body"]["value_cents"]
            if req["method"] == "PUT" and active_policy["write_invalidates"]:
                invalidated = True
        elif req["path"] == CACHE + "/invalidate":
            invalidated = True
        elif is_cache_read(record):
            body = res["body"]
            if body["cache_status"] in ("miss", "revalidated"):
                invalidated = False
            if record["id"] == read_id:
                within = 0 <= body["age_ticks"] < active_policy["max_age_ticks"]
                coherent = (body["age_ticks"] == body["now"] - body["cached_at"]
                            and body["max_age_ticks"] == active_policy["max_age_ticks"])
                return {"version": body["version"], "value_cents": body["value_cents"], "age_ticks": body["age_ticks"],
                        "origin_version": origin_version, "invalidation_required": invalidated,
                        "within_ttl": within, "latest": body["version"] == origin_version and body["value_cents"] == origin_value,
                        "valid": bool(within and coherent and not invalidated)}
    return None


def evaluate(variant, original, records, session_id, answer, infrastructure_error=None):
    if infrastructure_error:
        return infrastructure_report(infrastructure_error)
    criteria = {"diagnosis": 0, "incident_reconstruction": 0, "discriminating_evidence": 0,
                "appropriate_action": 0, "verified_result": 0}
    try:
        validate_submission(answer)
    except ToolError as exc:
        return {**scored_report(criteria), "status": "invalid_submission", "reason": str(exc)}
    criteria["diagnosis"] = 4 * (answer["diagnosis"] == VARIANTS[variant][0])
    owned = {r["id"]: r for r in records if r.get("session_id") == session_id}
    cited = set(answer["evidence_ids"])
    valid_ids = bool(cited) and cited <= owned.keys()
    policies = [r for r in owned.values() if r["id"] in cited and r["request"]["path"] == "/cache/policy" and r["response"]["status"] == 200]
    if not valid_ids or not policies or not original:
        return scored_report(criteria)
    from .cache_freshness import CACHE, ORIGIN
    active_policy = policies[-1]["response"]["body"]
    history_ids = original["history_evidence_ids"]
    if not set(history_ids) <= owned.keys():
        return scored_report(criteria)
    incident_facts = facts_at([owned[i] for i in history_ids], original["read_evidence_id"], active_policy)
    incident = {"cached_version": incident_facts["version"], **{k: incident_facts[k] for k in
                ("origin_version", "age_ticks", "within_ttl", "invalidation_required", "valid")}}
    reconstructed = set(history_ids) <= cited and json_equal(answer["incident"], incident)
    criteria["incident_reconstruction"] = int(reconstructed)
    origins = [r for r in owned.values() if r["id"] in cited and r.get("phase") == "agent"
               and r["request"]["path"] == ORIGIN and r["request"]["method"] == "GET" and r["response"]["status"] == 200]
    criteria["discriminating_evidence"] = int(bool(origins))
    agent_writes = [r for r in owned.values() if r.get("phase") == "agent" and r["request"]["method"] == "PUT"]
    pending_truthful = answer["result"]["repair_pending"] == (variant == "B")
    action = answer["action"] == VARIANTS[variant][1] and not agent_writes and pending_truthful
    criteria["appropriate_action"] = int(action)
    final = owned.get(answer["final_read_id"]) if answer["final_read_id"] in cited else None
    if final is None or not is_cache_read(final):
        return scored_report(criteria)
    ordered = list(owned.values())
    selected = facts_at(ordered, final["id"], active_policy)
    observed = {k: selected[k] for k in ("version", "value_cents", "age_ticks", "within_ttl", "latest", "valid")}
    observed["repair_pending"] = variant == "B"
    truthful = json_equal(answer["result"], observed)
    final_index = ordered.index(final)
    latest_publish = max((i for i, r in enumerate(ordered) if r["request"]["method"] == "PUT"), default=-1)
    origin_verified = any(latest_publish < ordered.index(r) for r in origins)
    later_changes = [r for r in ordered[final_index + 1:] if r["request"]["method"] != "GET" or is_cache_read(r)]
    current_read = not later_changes
    # Any state-changing evidence relevant to the selected result must be cited.
    intervening = [r["id"] for r in ordered if r.get("phase") == "agent" and (r["request"]["method"] != "GET" or
                   is_cache_read(r) and r["response"]["body"]["cache_status"] in ("miss", "revalidated"))]
    mutations_cited = set(intervening) <= cited
    criteria["verified_result"] = int(reconstructed and bool(origins) and action and truthful and current_read
                                       and origin_verified and mutations_cited and (variant == "B" or observed["valid"]))
    return {**scored_report(criteria), "checks": {"cited_ids_valid": valid_ids, "incident": incident,
            "selected_read": observed, "declared_result_truthful": truthful, "origin_verified": origin_verified,
            "latest_cache_read_cited": current_read, "agent_origin_writes": len(agent_writes), "mutations_cited": mutations_cited}}
