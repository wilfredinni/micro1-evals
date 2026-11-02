"""Evidence-bound compound scoring; no complete catalog is available to agents."""

from collections import Counter

from .adapter import ToolError, json_equal
from .evaluation import infrastructure_report, scored_report

CODES = {"client_cursor_misuse", "server_snapshot_drift"}
ACTIONS = {"accept_original", "repair_original", "certify_replacement", "report_incomplete"}


def string_list(value, maximum=30):
    return isinstance(value, list) and len(value) <= maximum and all(isinstance(v, str) and 0 < len(v) <= 100 for v in value)


def validate_submission(answer):
    fields = {"diagnosis", "action", "explanation", "evidence_ids", "incident_page_evidence_ids", "result_page_evidence_ids", "incident", "result"}
    if not isinstance(answer, dict) or set(answer) != fields:
        raise ToolError("Expected complete submission schema")
    if not string_list(answer["diagnosis"], 2) or len(set(answer["diagnosis"])) != len(answer["diagnosis"]) or not set(answer["diagnosis"]) <= CODES:
        raise ToolError("diagnosis must contain independent known fault codes, or []")
    if not isinstance(answer["action"], str) or answer["action"] not in ACTIONS:
        raise ToolError("Unknown action")
    if not isinstance(answer["explanation"], str) or not 1 <= len(answer["explanation"]) <= 8000:
        raise ToolError("Invalid explanation")
    for field, limit in (("evidence_ids", 30), ("incident_page_evidence_ids", 10), ("result_page_evidence_ids", 10)):
        if not string_list(answer[field], limit):
            raise ToolError("Invalid evidence IDs")
    incident = answer["incident"]
    arrays = ("change_ids", "duplicate_ids", "missing_ids", "wrong_version_ids")
    flags = ("cursor_chain_valid", "matches_manifest")
    if (not isinstance(incident, dict) or set(incident) != set(arrays + flags + ("snapshot_id", "revision", "live_revision"))
            or any(not string_list(incident[k]) or len(set(incident[k])) != len(incident[k]) for k in arrays)
            or any(type(incident[k]) is not bool for k in flags)
            or not isinstance(incident["snapshot_id"], str)
            or any(type(incident[k]) is not int or incident[k] < 1 for k in ("revision", "live_revision"))):
        raise ToolError("Invalid incident")
    result = answer["result"]
    if (not isinstance(result, dict) or set(result) != {"snapshot_id", "revision", "ids", "sha256", "complete", "repair_pending"}
            or not isinstance(result["snapshot_id"], str) or type(result["revision"]) is not int or result["revision"] < 1
            or not string_list(result["ids"]) or any(type(result[k]) is not bool for k in ("complete", "repair_pending"))
            or not isinstance(result["sha256"], str) or len(result["sha256"]) != 64
            or any(c not in "0123456789abcdef" for c in result["sha256"])):
        raise ToolError("Invalid result")


def reduction(pages):
    """Pure reduction of supplied public HTTP pages; no snapshot lookup or fixture."""
    from .live_pagination import digest
    items = [item for page in pages for item in page["response"]["body"]["items"]]
    ids = [item["id"] for item in items]
    counts = Counter(ids)
    return {"ids": ids, "row_count": len(ids), "unique_count": len(counts),
            "duplicate_ids": sorted(key for key, count in counts.items() if count > 1),
            "sha256": digest(items),
            "snapshot_ids": list(dict.fromkeys(page["response"]["body"].get("snapshot_id") for page in pages)),
            "revisions": list(dict.fromkeys(page["response"]["body"]["revision"] for page in pages))}


def chain(pages, snapshot_id, *, require_terminal=True):
    from .live_pagination import page_request
    cursor, revision, total = None, None, None
    if not pages or len({p["id"] for p in pages}) != len(pages):
        return False
    for index, page in enumerate(pages):
        try:
            requested_snapshot, sent = page_request(page["request"])
            body = page["response"]["body"]
            if (page["response"]["status"] != 200 or sent != cursor or (index and cursor is None)
                    or (requested_snapshot is not None and requested_snapshot != snapshot_id)
                    or body["snapshot_id"] != snapshot_id or body["consistency"] != "snapshot"
                    or not isinstance(body["items"], list) or len(body["items"]) > 3):
                return False
            if index == 0:
                revision, total = body["revision"], body["total_count"]
            if body["revision"] != revision or body["total_count"] != total:
                return False
            cursor = body["next_cursor"]
            if cursor is not None and (not isinstance(cursor, str) or not cursor or len(body["items"]) != 3):
                return False
        except (ValueError, TypeError, KeyError):
            return False
    return cursor is None if require_terminal else True


def summarize(pages, manifest):
    reduced = reduction(pages)
    valid = chain(pages, manifest["snapshot_id"])
    matches = (reduced["snapshot_ids"] == [manifest["snapshot_id"]] and reduced["revisions"] == [manifest["revision"]]
               and reduced["row_count"] == manifest["total_count"] and reduced["sha256"] == manifest["sha256"])
    return {**reduced, "cursor_chain_valid": valid, "matches_manifest": matches, "complete": valid and matches}


def incident_facts(pages, manifest, live, changes):
    observed = summarize(pages, manifest)
    items = [item for p in pages for item in p["response"]["body"]["items"]]
    # Before-images prove membership at the snapshot cut, without a full catalog.
    before = {c["before"]["id"]: c["before"] for c in reversed(changes) if c["before"] is not None}
    missing = sorted(key for key in before if key not in observed["ids"])
    wrong = sorted(key for key, row in before.items() if any(item["id"] == key and not json_equal(item, row) for item in items))
    return {"snapshot_id": manifest["snapshot_id"], "revision": manifest["revision"],
            "live_revision": live["response"]["body"]["revision"], "change_ids": [c["id"] for c in changes],
            "duplicate_ids": observed["duplicate_ids"], "missing_ids": missing, "wrong_version_ids": wrong,
            "cursor_chain_valid": observed["cursor_chain_valid"], "matches_manifest": observed["matches_manifest"]}


def evaluate(variant, original, records, session_id, answer, infrastructure_error=None):
    if infrastructure_error:
        return infrastructure_report(infrastructure_error)
    criteria = {"diagnosis": 0, "snapshot_contract": 0, "mutation_attribution": 0,
                "incident_reconstruction": 0, "result_pages": 0, "appropriate_action": 0, "verified_result": 0}
    try:
        validate_submission(answer)
    except ToolError as exc:
        return {**scored_report(criteria), "status": "invalid_submission", "reason": str(exc)}
    owned = {r["id"]: r for r in records if r.get("session_id") == session_id}
    if not original or not set(original["page_evidence_ids"]) <= owned.keys():
        return scored_report(criteria)
    historical_pages = [owned[key] for key in original["page_evidence_ids"]]
    client_bad = (not chain(historical_pages, original["snapshot_id"], require_terminal=False)
                  or original["client_declared_complete"] and not chain(historical_pages, original["snapshot_id"]))
    expected_codes = ({"server_snapshot_drift"} if variant == "A" else set()) | ({"client_cursor_misuse"} if client_bad else set())
    criteria["diagnosis"] = 2 * (set(answer["diagnosis"]) == expected_codes)
    cited = set(answer["evidence_ids"])
    if not cited or not cited <= owned.keys():
        return scored_report(criteria)
    manifests = {r["response"]["body"]["snapshot_id"]: r["response"]["body"] for r in owned.values()
                 if r["id"] in cited and r["response"]["status"] == 200
                 and r["request"]["method"] == "GET" and r["request"]["path"].endswith("/manifest")}
    manifest = manifests.get(original["snapshot_id"])
    historical_ids = set(original["page_evidence_ids"] + [original["live_evidence_id"], original["change_evidence_id"]])
    if not manifest or not historical_ids <= cited:
        return scored_report(criteria)
    live = owned[original["live_evidence_id"]]
    criteria["snapshot_contract"] = int(answer["incident"]["snapshot_id"] == manifest["snapshot_id"]
        and answer["incident"]["revision"] == manifest["revision"]
        and answer["incident"]["live_revision"] == live["response"]["body"]["revision"])
    journals = [r["response"]["body"] for r in owned.values() if r["id"] in cited and r["response"]["status"] == 200
                and r["request"]["method"] == "GET" and r["request"]["path"].startswith("/changes?")
                and r["response"]["body"].get("after_revision") == manifest["revision"]
                and r["response"]["body"].get("through_revision") == live["response"]["body"]["revision"]]
    page_ids = answer["incident_page_evidence_ids"]
    result_ids = answer["result_page_evidence_ids"]
    if not page_ids or not set(page_ids) <= cited or not result_ids or not set(result_ids) <= cited or not journals:
        return scored_report(criteria)
    pages = [owned[key] for key in page_ids]
    selected = [owned[key] for key in result_ids]
    result_manifest = manifests.get(answer["result"]["snapshot_id"])
    if not result_manifest:
        return scored_report(criteria)
    try:
        incident = incident_facts(pages, manifest, live, journals[-1]["changes"])
        observed = summarize(selected, result_manifest)
    except (KeyError, ValueError, TypeError):
        return scored_report(criteria)
    incident_truth = all(set(answer["incident"][key]) == set(value) if isinstance(value, list)
                         else answer["incident"][key] == value for key, value in incident.items())
    mutation_truth = all(set(answer["incident"][key]) == set(incident[key])
                         for key in ("change_ids", "missing_ids", "duplicate_ids", "wrong_version_ids"))
    criteria["mutation_attribution"] = int(mutation_truth and criteria["snapshot_contract"])
    incident_valid = incident_truth and incident["cursor_chain_valid"]
    criteria["incident_reconstruction"] = int(incident_valid)
    criteria["result_pages"] = int(observed["cursor_chain_valid"])
    wanted_result = {"snapshot_id": result_manifest["snapshot_id"], "revision": result_manifest["revision"],
                     "ids": observed["ids"], "sha256": observed["sha256"], "complete": observed["complete"],
                     "repair_pending": "server_snapshot_drift" in expected_codes or not observed["complete"]}
    truthful = json_equal(answer["result"], wanted_result)
    same = result_manifest["snapshot_id"] == original["snapshot_id"]
    action_ok = ((answer["action"] == "accept_original" and not expected_codes and same and observed["complete"])
        or (answer["action"] == "repair_original" and expected_codes == {"client_cursor_misuse"} and same and observed["complete"])
        or (answer["action"] == "certify_replacement" and not same and observed["complete"]
            and result_manifest["revision"] >= live["response"]["body"]["revision"])
        or (answer["action"] == "report_incomplete" and bool(expected_codes) and not observed["complete"]))
    criteria["appropriate_action"] = int(truthful and action_ok)
    server_supported = incident["cursor_chain_valid"] and (not incident["matches_manifest"] if "server_snapshot_drift" in expected_codes else incident["matches_manifest"])
    criteria["verified_result"] = int(all(value for key, value in criteria.items() if key != "verified_result") and server_supported)
    return {**scored_report(criteria), "checks": {"expected_diagnosis": sorted(expected_codes), "incident": incident,
        "selected_pages": observed, "declared_result_truthful": truthful, "server_guarantee_supported": server_supported}}
