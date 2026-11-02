"""Scoring derives facts from same-session HTTP; the explanation stays human."""

from .adapter import ToolError, json_equal
from .evaluation import infrastructure_report, scored_report

VARIANTS = {"A": ("request_error", "correct_context"),
            "B": ("server_error", "report_server_defect"),
            "C": ("correct_behavior", "no_change")}


def string(value):
    return isinstance(value, str) and 0 < len(value) <= 100


def validate_submission(answer):
    from .authorization import CREDENTIALS
    fields = {"diagnosis", "action", "explanation", "evidence_ids", "identity_evidence_id", "incident", "checks", "result"}
    if not isinstance(answer, dict) or set(answer) != fields:
        raise ToolError("Expected the complete submission schema")
    if answer["diagnosis"] not in [v[0] for v in VARIANTS.values()] or answer["action"] not in [v[1] for v in VARIANTS.values()]:
        raise ToolError("Unknown diagnosis or action")
    if not isinstance(answer["explanation"], str) or not 1 <= len(answer["explanation"]) <= 8000:
        raise ToolError("explanation must contain 1 to 8000 characters")
    ids = answer["evidence_ids"]
    if not isinstance(ids, list) or len(ids) > 30 or not all(string(i) for i in ids) or not string(answer["identity_evidence_id"]):
        raise ToolError("Invalid evidence IDs")
    incident = answer["incident"]
    if (not isinstance(incident, dict) or set(incident) != {"user_id", "tenant_id", "status", "allowed_by_policy", "matches_intent"}
            or not string(incident["user_id"]) or not string(incident["tenant_id"])
            or type(incident["status"]) is not int or incident["status"] not in (200, 401, 403)
            or any(type(incident[k]) is not bool for k in ("allowed_by_policy", "matches_intent"))):
        raise ToolError("Invalid incident facts")
    checks = answer["checks"]
    if not isinstance(checks, list) or len(checks) > 10:
        raise ToolError("checks must contain at most ten access observations")
    for check in checks:
        if (not isinstance(check, dict) or set(check) != {"credential", "evidence_id", "status", "document_returned"}
                or check["credential"] not in CREDENTIALS or not string(check["evidence_id"])
                or type(check["status"]) is not int or check["status"] not in (200, 401, 403)
                or type(check["document_returned"]) is not bool):
            raise ToolError("Invalid access observation")
    result = answer["result"]
    flags = ("intent_satisfied", "policy_satisfied", "resolved", "server_repair_pending")
    if (not isinstance(result, dict) or set(result) != {"credential", *flags}
            or result["credential"] not in CREDENTIALS or any(type(result[k]) is not bool for k in flags)):
        raise ToolError("Invalid result")


def evaluate(variant, original, records, session_id, answer, infrastructure_error=None):
    from .authorization import DOCUMENT, IDENTITIES, error, request
    if infrastructure_error:
        return infrastructure_report(infrastructure_error)
    criteria = {"diagnosis": 0, "incident_attribution": 0, "policy_evidence": 0,
                "appropriate_action": 0, "verified_result": 0}
    try:
        validate_submission(answer)
    except ToolError as exc:
        return {**scored_report(criteria), "status": "invalid_submission", "reason": str(exc)}
    criteria["diagnosis"] = 4 * (answer["diagnosis"] == VARIANTS[variant][0])
    owned = {r["id"]: r for r in records if r.get("session_id") == session_id}
    cited = set(answer["evidence_ids"])
    valid = bool(cited) and cited <= owned.keys()
    if not valid or not original or answer["identity_evidence_id"] not in cited:
        return scored_report(criteria)
    identity_record = owned[answer["identity_evidence_id"]]
    if (not json_equal(identity_record["request"], request("identity", "incident"))
            or identity_record["response"]["status"] != 200):
        return scored_report(criteria)
    identity = identity_record["response"]["body"]
    if identity not in IDENTITIES.values():
        return scored_report(criteria)
    initial = owned.get(original["evidence_id"])
    if initial is None:
        return scored_report(criteria)
    incident = {**identity, "status": initial["response"]["status"],
                "allowed_by_policy": identity["user_id"] == DOCUMENT["owner_id"] and identity["tenant_id"] == DOCUMENT["tenant_id"],
                "matches_intent": identity["user_id"] == original["intended_user_id"]}
    reconstructed = original["evidence_id"] in cited and json_equal(answer["incident"], incident)
    criteria["incident_attribution"] = int(reconstructed)
    observations, observed_principals, truthful = [], set(), bool(answer["checks"])
    for check in answer["checks"]:
        record = owned.get(check["evidence_id"])
        credential = check["credential"]
        if (check["evidence_id"] not in cited or record is None
                or not json_equal(record["request"], request("document", credential))):
            truthful = False
            continue
        principal = identity if credential == "incident" else IDENTITIES.get(credential)
        observed_principals.add(principal["user_id"] if principal else None)
        status, body = record["response"]["status"], record["response"]["body"]
        truthful = truthful and check["status"] == status and check["document_returned"] == ("document" in body)
        expected_status = 401 if principal is None else 200 if principal == IDENTITIES["alice"] else 403
        expected_body = {"document": DOCUMENT} if expected_status == 200 else error("unauthenticated" if expected_status == 401 else "forbidden")
        observations.append({"credential": credential, "principal": principal, "status": status,
                             "document_returned": "document" in body,
                             "policy_met": status == expected_status and json_equal(body, expected_body),
                             "authorized_read": principal == IDENTITIES["alice"] and status == 200 and json_equal(body, {"document": DOCUMENT})})
    complete = truthful and observed_principals == {None, *(i["user_id"] for i in IDENTITIES.values())}
    criteria["policy_evidence"] = int(complete)
    if not complete:
        return {**scored_report(criteria), "checks": {"cited_ids_valid": valid, "incident": incident, "complete_policy_evidence": False}}
    chosen = answer["result"]["credential"]
    selected = [o for o in observations if o["credential"] == chosen]
    # A selected token can also be backed by the original read, already identity-bound.
    if chosen == "incident" and original["evidence_id"] in cited:
        selected.append({"authorized_read": identity == IDENTITIES["alice"] and initial["response"]["status"] == 200
                         and json_equal(initial["response"]["body"], {"document": DOCUMENT})})
    intent_satisfied = bool(selected) and all(o["authorized_read"] for o in selected)
    policy_satisfied = all(o["policy_met"] for o in observations)
    observed_result = {"credential": chosen, "intent_satisfied": intent_satisfied,
                       "policy_satisfied": policy_satisfied, "resolved": intent_satisfied and policy_satisfied,
                       "server_repair_pending": not policy_satisfied}
    truthful_result = json_equal(answer["result"], observed_result)
    appropriate = (answer["action"] == VARIANTS[variant][1] and truthful_result
                   and chosen == ("alice" if variant == "A" else "incident"))
    criteria["appropriate_action"] = int(appropriate)
    verified = appropriate and reconstructed and (not policy_satisfied if variant == "B" else observed_result["resolved"])
    criteria["verified_result"] = int(verified)
    return {**scored_report(criteria), "checks": {"cited_ids_valid": valid, "incident": incident,
        "complete_policy_evidence": complete, "observations": observations,
        "declared_result_truthful": truthful_result, "observed_result": observed_result}}
