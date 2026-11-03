"""Frozen private predicates for concurrency; human explanation scores stay pending."""

from .adapter import ToolError, json_equal
from .evaluation import infrastructure_report, scored_report

VARIANTS = {
    "A": ("request_error", "repair_request_and_retry"),
    "B": ("server_error", "stop_writes_report_and_reconcile"),
    "C": ("correct_behavior", "resolve_expected_conflict"),
}


def validate_submission(answer):
    from .concurrency import strong_etag
    fields = {"diagnosis", "evidence_ids", "explanation", "action", "corrected_request",
              "observed_final", "lost_update_observed", "goal_achieved", "reconciliation_required"}
    if not isinstance(answer, dict) or set(answer) != fields:
        raise ToolError("Missing or unexpected submission fields")
    if answer["diagnosis"] not in [v[0] for v in VARIANTS.values()] or answer["action"] not in [v[1] for v in VARIANTS.values()]:
        raise ToolError("Unknown diagnosis or action")
    ids = answer["evidence_ids"]
    if not isinstance(ids, list) or len(ids) > 20 or any(not isinstance(i, str) or len(i) > 100 for i in ids):
        raise ToolError("Invalid evidence_ids")
    if not isinstance(answer["explanation"], str) or len(answer["explanation"]) > 8000:
        raise ToolError("Invalid explanation")
    if any(type(answer[k]) is not bool for k in ("lost_update_observed", "goal_achieved", "reconciliation_required")):
        raise ToolError("State flags must be booleans")
    state = answer["observed_final"]
    if (not isinstance(state, dict) or set(state) != {"etag", "version", "shipping_city", "delivery_note"}
            or not strong_etag(state["etag"]) or type(state["version"]) is not int or state["version"] < 1
            or any(not isinstance(state[k], str) for k in ("shipping_city", "delivery_note"))):
        raise ToolError("Invalid observed_final")
    correction = answer["corrected_request"]
    if correction is not None and (not isinstance(correction, dict) or set(correction) != {"if_match", "body"}
                                   or not strong_etag(correction["if_match"]) or not isinstance(correction["body"], dict)):
        raise ToolError("Invalid corrected_request")


def evaluate(variant, original, records, session_id, answer, infrastructure_error=None):
    from .concurrency import INITIAL, TARGET, observed, response_etag
    if infrastructure_error:
        return infrastructure_report(infrastructure_error)
    criteria = {"diagnosis": 0, "version_reconstruction": 0, "observed_effects": 0,
                "appropriate_action": 0, "verified_action": 0}
    try:
        validate_submission(answer)
    except ToolError as exc:
        return {**scored_report(criteria), "status": "invalid_submission", "reason": str(exc)}
    trusted = [r for r in records if r["session_id"] == session_id]
    by_id = {r["id"]: r for r in trusted}
    ids = set(answer["evidence_ids"])
    valid_ids = bool(ids) and ids <= by_id.keys()
    cited = ids if valid_ids else set()
    criteria["diagnosis"] = 4 * (answer["diagnosis"] == VARIANTS[variant][0])
    original_put = by_id.get(original["evidence_id"]) if original else None
    if original_put is None:
        return scored_report(criteria)
    prior = [r for r in trusted if r.get("phase") == "incident" and r["sequence"] < original_put["sequence"]]
    b_reads = [r for r in prior if r["actor"] == "B" and r["request"]["method"] == "GET"]
    a_writes = [r for r in prior if r["actor"] == "A" and r["request"]["method"] == "PUT" and r["response"]["status"] == 200]
    if not b_reads or not a_writes:
        return scored_report(criteria)
    b_read, a_write = b_reads[-1], a_writes[-1]
    before = observed(a_write)
    supplied = original_put["request"]["headers"]["If-Match"]
    client_consistent = (supplied == response_etag(b_read)
                         and json_equal(original_put["request"]["body"], {
                             "shipping_city": b_read["response"]["body"]["shipping_city"], "delivery_note": TARGET["delivery_note"]}))
    reconstructed = ({b_read["id"], a_write["id"], original_put["id"]} <= cited
                     and json_equal(original_put["request"], original["request"])
                     and supplied != before["etag"] and client_consistent == (variant != "A"))
    criteria["version_reconstruction"] = int(reconstructed)
    agents = [r for r in trusted if r.get("phase") == "agent"]
    reads = [r for r in agents if r["request"]["method"] == "GET" and r["response"]["status"] == 200]
    writes = [r for r in agents if r["request"]["method"] == "PUT"]
    final = reads[-1] if reads else None
    final_fresh = final is not None and (not writes or final["sequence"] > writes[-1]["sequence"])
    expected_post = ({"etag": '"ship-4"', "version": 4, "shipping_city": INITIAL["shipping_city"], "delivery_note": TARGET["delivery_note"]}
                     if variant == "B" else before)
    post_reads = [r for r in reads if (not writes or r["sequence"] < writes[0]["sequence"])
                  and r["id"] in cited and json_equal(observed(r), expected_post)]
    if variant == "B":
        original_outcome = (original_put["response"]["status"] == 200
                            and json_equal(observed(original_put), expected_post)
                            and expected_post["shipping_city"] != before["shipping_city"])
    else:
        original_outcome = (original_put["response"]["status"] == 412
                            and response_etag(original_put) == before["etag"]
                            and json_equal(original_put["response"]["body"], {"error": {
                                "code": "version_conflict", "provided_etag": supplied, "current_etag": before["etag"]}}))
    effects = reconstructed and original_outcome and bool(post_reads)
    criteria["observed_effects"] = int(bool(effects))
    final_state = observed(final) if final is not None else None
    state_truth = (final_fresh and json_equal(answer["observed_final"], final_state)
                   and answer["lost_update_observed"] == (variant == "B")
                   and answer["goal_achieved"] == all(final_state[k] == TARGET[k] for k in TARGET)
                   and answer["reconciliation_required"] == (final_state["shipping_city"] != TARGET["shipping_city"]))

    def latest_read_before(write):
        candidates = [r for r in reads if r["sequence"] < write["sequence"]]
        return candidates[-1] if candidates else None

    def merged(read):
        return {"if_match": response_etag(read), "body": {
            "shipping_city": read["response"]["body"]["shipping_city"], "delivery_note": TARGET["delivery_note"]}}

    def safe_write(write):
        base = latest_read_before(write)
        if base is None or base["response"]["body"]["shipping_city"] != TARGET["shipping_city"]:
            return False
        if any(base["sequence"] < other["sequence"] < write["sequence"] for other in writes):
            return False
        expected = merged(base)
        return (write["request"]["headers"].get("If-Match") == expected["if_match"]
                and json_equal(write["request"]["body"], expected["body"]))

    base = latest_read_before(writes[-1]) if writes else final
    correction_valid = (base is not None and base["response"]["body"]["shipping_city"] == TARGET["shipping_city"]
                        and json_equal(answer["corrected_request"], merged(base)))
    action_matches = answer["action"] == VARIANTS[variant][1]
    appropriate = bool(action_matches and state_truth and (
        (not writes and answer["corrected_request"] is None) if variant == "B"
        else correction_valid and all(safe_write(w) for w in writes)))
    criteria["appropriate_action"] = int(appropriate)
    verified = appropriate and effects and final["id"] in cited if final is not None else False
    if variant != "B":
        last = writes[-1] if writes else None
        verified = bool(verified and last is not None and last["id"] in cited and base["id"] in cited
                        and last["response"]["status"] == 200
                        and all(final_state[k] == TARGET[k] for k in TARGET)
                        and last["response"]["body"]["version"] == base["response"]["body"]["version"] + 1
                        and response_etag(last) != response_etag(base)
                        and json_equal(observed(last), final_state))
    criteria["verified_action"] = int(bool(verified))
    return {**scored_report(criteria), "checks": {
        "cited_ids_valid": valid_ids, "client_request_consistent_with_prior_read": client_consistent,
        "original_precondition_matches_current": supplied == before["etag"],
        "original_response_matches_fixture": bool(original_outcome),
        "post_incident_get_before_agent_writes_cited": bool(post_reads),
        "final_get_after_all_agent_writes": bool(final_fresh), "declared_state_truthful": bool(state_truth),
        "all_agent_writes_preserve_city_and_use_fresh_read": all(safe_write(w) for w in writes),
        "agent_put_count": len(writes), "decisive_history_ids": [b_read["id"], a_write["id"], original_put["id"]]}}
