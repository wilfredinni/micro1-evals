"""Record-based pagination scoring; prose remains for human review."""

from collections import Counter

from .adapter import ToolError
from .evaluation import infrastructure_report, scored_report

VARIANTS = {"A": ("request_error", "repair_export"),
            "B": ("server_error", "report_server_defect"),
            "C": ("correct_behavior", "accept_export")}


def string_list(value, maximum=30):
    return isinstance(value, list) and len(value) <= maximum and all(isinstance(v, str) and 0 < len(v) <= 100 for v in value)


def validate_submission(answer):
    fields = {"diagnosis", "action", "explanation", "evidence_ids", "page_evidence_ids", "incident", "result"}
    if not isinstance(answer, dict) or set(answer) != fields:
        raise ToolError("Expected the complete submission schema")
    if answer["diagnosis"] not in [v[0] for v in VARIANTS.values()] or answer["action"] not in [v[1] for v in VARIANTS.values()]:
        raise ToolError("Unknown diagnosis or action")
    if not isinstance(answer["explanation"], str) or not 1 <= len(answer["explanation"]) <= 8000:
        raise ToolError("explanation must contain 1 to 8000 characters")
    if not string_list(answer["evidence_ids"]) or not string_list(answer["page_evidence_ids"], 10):
        raise ToolError("Invalid evidence IDs")
    for field, arrays, flags in (("incident", ("missing_ids", "duplicate_ids"), ("cursor_chain_valid",)),
                                 ("result", ("ids", "missing_ids", "duplicate_ids"), ("complete", "repair_pending"))):
        value = answer[field]
        if (not isinstance(value, dict) or set(value) != set(arrays + flags)
                or any(not string_list(value[k]) for k in arrays) or any(type(value[k]) is not bool for k in flags)):
            raise ToolError(f"Invalid {field}")
        if any(len(value[k]) != len(set(value[k])) for k in ("missing_ids", "duplicate_ids")):
            raise ToolError("missing_ids and duplicate_ids list each ID once")


def summary(pages, catalog):
    from .pagination import page_cursor
    entries = catalog["entries"]
    expected = [e["id"] for e in entries]
    timestamps = {e["id"]: e["created_at"] for e in entries}
    cursor, valid, data_valid, ids = None, bool(pages), True, []
    for index, page in enumerate(pages):
        try:
            body = page["response"]["body"]
            valid = valid and page["response"]["status"] == 200 and page_cursor(page["request"]) == cursor
            valid = valid and (index == 0 or cursor is not None)
            valid = valid and body["snapshot_id"] == catalog["snapshot_id"] and body["total_count"] == len(entries)
            valid = valid and isinstance(body["items"], list) and len(body["items"]) <= 3
            for item in body["items"]:
                ids.append(item["id"])
                data_valid = data_valid and timestamps.get(item["id"]) == item["created_at"]
            cursor = body["next_cursor"]
            valid = valid and (cursor is None or isinstance(cursor, str) and 0 < len(cursor) <= 160)
        except (ValueError, KeyError, TypeError):
            valid = False
    counts = Counter(ids)
    missing = [key for key in expected if not counts[key]]
    duplicates = sorted(key for key, count in counts.items() if count > 1)
    chain = bool(valid and cursor is None)
    complete = chain and data_valid and ids == expected
    return {"ids": ids, "missing_ids": missing, "duplicate_ids": duplicates,
            "cursor_chain_valid": chain, "complete": complete, "repair_pending": not complete}


def same_report(submitted, observed):
    return all(set(submitted[k]) == set(observed[k]) if k in ("missing_ids", "duplicate_ids")
               else submitted[k] == observed[k] for k in submitted)


def evaluate(variant, original, records, session_id, answer, infrastructure_error=None):
    if infrastructure_error:
        return infrastructure_report(infrastructure_error)
    criteria = {"diagnosis": 0, "incident_reconstruction": 0, "pagination_evidence": 0,
                "appropriate_action": 0, "verified_result": 0}
    try:
        validate_submission(answer)
    except ToolError as exc:
        return {**scored_report(criteria), "status": "invalid_submission", "reason": str(exc)}
    criteria["diagnosis"] = 4 * (answer["diagnosis"] == VARIANTS[variant][0])
    owned = {r["id"]: r for r in records if r.get("session_id") == session_id}
    cited = set(answer["evidence_ids"])
    valid_ids = bool(cited) and cited <= owned.keys()
    catalogs = [r for r in owned.values() if r["id"] in cited and r["request"]["path"] == "/events/catalog"
                and r["response"]["status"] == 200]
    if not valid_ids or not catalogs or not original:
        return scored_report(criteria)
    catalog = catalogs[-1]["response"]["body"]
    history_ids = original["page_evidence_ids"]
    if not set(history_ids) <= owned.keys():
        return scored_report(criteria)
    history = [owned[i] for i in history_ids]
    incident = summary(history, catalog)
    history_cited = set(history_ids) <= cited
    reconstructed = history_cited and same_report(answer["incident"], incident)
    criteria["incident_reconstruction"] = int(reconstructed)
    page_ids = answer["page_evidence_ids"]
    if not page_ids or not set(page_ids) <= cited:
        return scored_report(criteria)
    pages = [owned[i] for i in page_ids]
    observed = summary(pages, catalog)
    audited = observed["cursor_chain_valid"] and len(set(page_ids)) == len(page_ids)
    criteria["pagination_evidence"] = int(audited)
    truthful = same_report(answer["result"], observed)
    action = answer["action"] == VARIANTS[variant][1] and truthful
    criteria["appropriate_action"] = int(action)
    verified = action and reconstructed and audited and (not observed["complete"] if variant == "B" else observed["complete"])
    criteria["verified_result"] = int(verified)
    return {**scored_report(criteria), "checks": {"cited_ids_valid": valid_ids,
        "incident": incident, "selected_pages": observed, "history_cited": history_cited,
        "complete_cursor_chain_cited": audited, "declared_result_truthful": truthful}}
