"""Score independent causes and evidence-bound recovery, with human prose pending."""

from .adapter import ToolError, json_equal
from .evaluation import infrastructure_report, scored_report

CAUSES = ("context_mismatch", "cache_access_violation")
ACTIONS = ("correct_context_and_report", "correct_context", "report_cache_defect", "accept_permitted_cache")
INCIDENT_BOOLEANS = ("matches_intent", "authorized", "partition_matches", "within_ttl", "latest", "valid")
RESULT_BOOLEANS = ("within_ttl", "latest", "valid", "intent_satisfied", "origin_preserved", "cache_repair_pending", "resolved")


def string(value):
    return isinstance(value, str) and 0 < len(value) <= 100


def validate_submission(answer):
    from .auth_cache import CREDENTIALS
    fields = {"diagnosis", "action", "explanation", "evidence_ids", "identity_evidence_id", "incident", "checks", "final_read_id", "result"}
    if not isinstance(answer, dict) or set(answer) != fields:
        raise ToolError("Expected the complete submission schema")
    diagnosis = answer["diagnosis"]
    if not isinstance(diagnosis, list) or len(diagnosis) > 2 or any(not isinstance(d, str) or d not in CAUSES for d in diagnosis) or len(set(diagnosis)) != len(diagnosis):
        raise ToolError("diagnosis must contain distinct independent fault codes, or []")
    if answer["action"] not in ACTIONS:
        raise ToolError("Unknown action")
    if not isinstance(answer["explanation"], str) or not 1 <= len(answer["explanation"]) <= 8000:
        raise ToolError("explanation must contain 1 to 8000 characters")
    ids = answer["evidence_ids"]
    if not isinstance(ids, list) or len(ids) > 40 or not all(string(i) for i in ids) or not all(string(answer[k]) for k in ("identity_evidence_id", "final_read_id")):
        raise ToolError("Invalid evidence IDs")
    incident = answer["incident"]
    if (not isinstance(incident, dict) or set(incident) != {"user_id", "tenant_id", *INCIDENT_BOOLEANS}
            or not all(string(incident[k]) for k in ("user_id", "tenant_id"))
            or any(type(incident[k]) is not bool for k in INCIDENT_BOOLEANS)):
        raise ToolError("Invalid incident facts")
    checks = answer["checks"]
    if not isinstance(checks, list) or len(checks) > 16:
        raise ToolError("checks must be an array of at most sixteen observations")
    for check in checks:
        if (not isinstance(check, dict) or set(check) != {"evidence_id", "credential", "route", "status", "document_returned"}
                or not string(check["evidence_id"]) or check["credential"] not in CREDENTIALS
                or check["route"] not in ("origin", "cached") or type(check["status"]) is not int
                or check["status"] not in (200, 401, 403, 404) or type(check["document_returned"]) is not bool):
            raise ToolError("Invalid access observation")
    result = answer["result"]
    if (not isinstance(result, dict) or set(result) != {"credential", "user_id", "version", "age_ticks", *RESULT_BOOLEANS}
            or result["credential"] not in CREDENTIALS or not string(result["user_id"])
            or type(result["version"]) is not int or result["version"] < 1
            or type(result["age_ticks"]) is not int or result["age_ticks"] < 0
            or any(type(result[k]) is not bool for k in RESULT_BOOLEANS)):
        raise ToolError("Invalid result")


def evaluate(variant, original, records, session_id, answer, infrastructure_error=None):
    from .auth_cache import CACHE, ORIGIN, DOCUMENT, IDENTITIES, POLICY, credential_of, request
    if infrastructure_error:
        return infrastructure_report(infrastructure_error)
    criteria = {"context_diagnosis": 0, "cache_diagnosis": 0, "incident_reconstruction": 0,
                "layer_attribution": 0, "appropriate_action": 0, "verified_result": 0}
    try:
        validate_submission(answer)
    except ToolError as exc:
        return {**scored_report(criteria), "status": "invalid_submission", "reason": str(exc)}
    causes = set(answer["diagnosis"])
    expected_causes = set(CAUSES) if variant == "A" else set()
    criteria["context_diagnosis"] = 2 * (("context_mismatch" in causes) == ("context_mismatch" in expected_causes))
    criteria["cache_diagnosis"] = 2 * (("cache_access_violation" in causes) == ("cache_access_violation" in expected_causes))
    owned = {r["id"]: r for r in records if r.get("session_id") == session_id}
    cited = set(answer["evidence_ids"])
    if not original or not cited or not cited <= owned.keys() or answer["identity_evidence_id"] not in cited:
        return scored_report(criteria)
    identity_record = owned[answer["identity_evidence_id"]]
    if not json_equal(identity_record["request"], request("identity")) or identity_record["response"]["status"] != 200:
        return scored_report(criteria)
    identity = identity_record["response"]["body"]
    if identity not in IDENTITIES.values():
        return scored_report(criteria)
    cited_records = [owned[i] for i in cited]
    policy_seen = any(r["request"]["method"] == "GET" and r["request"]["path"] == "/cache/policy"
                      and r["response"]["status"] == 200 and json_equal(r["response"]["body"], POLICY) for r in cited_records)
    initial = owned.get(original["read_evidence_id"])
    publications = [r for r in records if r.get("session_id") == session_id and r["request"]["method"] == "PUT"
                    and r["request"]["path"] == ORIGIN and r["response"]["status"] == 200]
    before = [r for r in publications if r["sequence"] < initial["sequence"]] if initial else []
    if initial is None or not before:
        return scored_report(criteria)
    published = before[-1]["response"]["body"]["document"]
    cached = initial["response"]["body"]
    allowed = identity == IDENTITIES["alice"]
    partition_matches = cached["partition"] == {**identity, "resource_id": DOCUMENT["id"]}
    fresh = 0 <= cached["age_ticks"] < POLICY["max_age_ticks"]
    incident = {**identity, "matches_intent": identity["user_id"] == original["intended_user_id"],
                "authorized": allowed, "partition_matches": partition_matches, "within_ttl": fresh,
                "latest": json_equal(cached["document"], published), "valid": allowed and partition_matches and fresh}
    reconstructed = (policy_seen and set(original["history_evidence_ids"]) <= cited and json_equal(answer["incident"], incident))
    criteria["incident_reconstruction"] = int(reconstructed)

    def who_for(credential):
        return identity if credential == "incident" else IDENTITIES.get(credential)

    observations, truthful = [], bool(answer["checks"])
    for check in answer["checks"]:
        record = owned.get(check["evidence_id"])
        if record is None or record["id"] not in cited:
            truthful = False
            continue
        req, response = record["request"], record["response"]
        route = "origin" if req["path"] == ORIGIN else "cached" if req["path"].startswith(CACHE + "?") else None
        if (req["method"] != "GET" or route != check["route"] or credential_of(req) != check["credential"]
                or check["status"] != response["status"] or check["document_returned"] != ("document" in response["body"])):
            truthful = False
            continue
        observations.append({"route": route, "who": who_for(check["credential"]), "response": response, "record": record})
    owner_origin = [o for o in observations if o["route"] == "origin" and o["who"] == IDENTITIES["alice"]
                    and o["response"]["status"] == 200 and o["response"]["body"]["document"] == published]
    denied_origin = any(o["route"] == "origin" and o["who"] == IDENTITIES["bob"] and o["response"]["status"] == 403
                        and o["response"]["body"] == {"error": {"code": "forbidden"}} for o in observations)
    def exercises_stored_entry(observation):
        record = observation["record"]
        path = record["request"]["path"]
        if path not in (CACHE + "?mode=default", CACHE + "?mode=cache_only"):
            return False
        now_at_read = max((r["response"]["body"].get("now", 0) for r in records
                           if r.get("session_id") == session_id and r["sequence"] <= record["sequence"]), default=0)
        return any(r["request"]["method"] == "GET" and r["request"]["path"].startswith(CACHE + "?")
                   and r["response"]["status"] == 200 and r["sequence"] <= record["sequence"]
                   and (path.endswith("mode=cache_only") or 0 <= now_at_read - r["response"]["body"]["cached_at"] < POLICY["max_age_ticks"])
                   for r in cited_records)

    matching_cache = any(o["route"] == "cached" and o["who"] == IDENTITIES["bob"] and exercises_stored_entry(o)
                         and o["response"]["status"] == (200 if variant == "A" else 403)
                         and (("document" in o["response"]["body"]) if variant == "A" else o["response"]["body"] == {"error": {"code": "forbidden"}})
                         for o in observations)
    attributed = policy_seen and truthful and bool(owner_origin) and denied_origin and matching_cache
    criteria["layer_attribution"] = int(attributed)
    successful_agent_writes = [r for r in publications if r.get("phase") == "agent"]
    all_mutations_cited = all(r["id"] in cited for r in records if r.get("session_id") == session_id
                             and r.get("phase") == "agent" and (r["request"]["method"] != "GET"
                             or r["response"]["body"].get("cache_status") in ("miss", "revalidated")))
    expected_action = "correct_context_and_report" if variant == "A" else "accept_permitted_cache"
    appropriate = (causes == expected_causes and reconstructed and attributed and answer["action"] == expected_action
                   and not successful_agent_writes and all_mutations_cited
                   and answer["result"]["cache_repair_pending"] == (variant == "A"))
    criteria["appropriate_action"] = int(appropriate)
    final = owned.get(answer["final_read_id"])
    if final is None or final["id"] not in cited or final["request"]["method"] != "GET" or not final["request"]["path"].startswith(CACHE + "?") or final["response"]["status"] != 200:
        return scored_report(criteria)
    selected_credential = credential_of(final["request"])
    selected = who_for(selected_credential)
    body = final["response"]["body"]
    now = max((r["response"]["body"].get("now", 0) for r in records if r.get("session_id") == session_id), default=0)
    age = now - body["cached_at"]
    valid = (selected == IDENTITIES["alice"] and body["partition"] == {**selected, "resource_id": DOCUMENT["id"]}
             and 0 <= age < POLICY["max_age_ticks"])
    intent_satisfied = valid and selected["user_id"] == original["intended_user_id"]
    result = {"credential": selected_credential, "user_id": selected["user_id"] if selected else "anonymous",
              "version": body["document"]["version"], "age_ticks": age, "within_ttl": 0 <= age < POLICY["max_age_ticks"],
              "latest": json_equal(body["document"], published), "valid": valid, "intent_satisfied": intent_satisfied,
              "origin_preserved": not successful_agent_writes, "cache_repair_pending": variant == "A",
              "resolved": intent_satisfied and variant != "A"}
    verified = appropriate and intent_satisfied and json_equal(answer["result"], result)
    criteria["verified_result"] = int(verified)
    return {**scored_report(criteria), "checks": {"incident": incident, "layer_attribution_supported": attributed,
            "all_mutations_cited": all_mutations_cited, "observed_result": result,
            "declared_result_truthful": json_equal(answer["result"], result)}}
