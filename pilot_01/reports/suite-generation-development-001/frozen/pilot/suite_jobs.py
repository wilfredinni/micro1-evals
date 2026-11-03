"""Private resettable export API and observable attribution for suite generation."""
import copy
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import threading

from .api import strict_json
from .adapter import json_equal

DATASETS = {
    "base": {"dataset_id": "sales-cobalt-7", "request_key": "receipt-cobalt-4", "other_key": "receipt-cobalt-9",
             "format": "csv", "alternate_format": "json", "processing_ticks": 2, "row_count": 3, "total_cents": 2500, "prefix": "cobalt"},
    "remapped": {"dataset_id": "sales-amber-2", "request_key": "receipt-amber-8", "other_key": "receipt-amber-3",
                 "format": "json", "alternate_format": "csv", "processing_ticks": 3, "row_count": 5, "total_cents": 6175, "prefix": "amber"},
}
IMPLEMENTATIONS = ("correct", "replay_identity", "conflict_mutation", "duplicate_delivery")
CASES = [(f"{implementation}-{dataset}", implementation, dataset)
         for implementation in IMPLEMENTATIONS for dataset in DATASETS]
TOKEN = re.compile(r"[A-Za-z0-9_-]{1,64}\Z")


def _snapshot(state, job):
    elapsed = state["tick"] - job["accepted_tick"]
    return {"job_id": job["job_id"], "idempotency_key": job["key"], **copy.deepcopy(job["body"]),
            "accepted_tick": job["accepted_tick"], "ready_at_tick": job["ready_at_tick"], "tick": state["tick"],
            "remaining_ticks": max(0, job["ready_at_tick"] - state["tick"]),
            "state": "queued" if elapsed == 0 else "running" if state["tick"] < job["ready_at_tick"] else "succeeded"}


def _artifact(state, job):
    return {"dataset_id": job["body"]["dataset_id"], "format": job["body"]["format"],
            "row_count": state["fixture"]["row_count"], "total_cents": state["fixture"]["total_cents"]}


def _result(state, job):
    ids = [e["effect_id"] for e in state["effects"] if e["job_id"] == job["job_id"]]
    ready = state["tick"] >= job["ready_at_tick"]
    return (200 if ready else 202), {"job_id": job["job_id"], "idempotency_key": job["key"], "tick": state["tick"],
        "artifact": _artifact(state, job) if ready else None, "effect_ids": ids, "effect_count": len(ids)}


def _dispatch(state, method, path, body, headers):
    fixture = state["fixture"]
    if method == "GET" and path == "/_health":
        return 200, {"ok": True}
    if method == "GET" and path == "/bootstrap":
        return 200, {**{k: v for k, v in fixture.items() if k != "prefix"}, "tick": state["tick"]}
    if method == "GET" and path == "/clock":
        return 200, {"tick": state["tick"]}
    if method == "GET" and path == "/ledger":
        return 200, {"tick": state["tick"], "job_ids": list(state["jobs"]), "job_count": len(state["jobs"]),
                     "effect_ids": [e["effect_id"] for e in state["effects"]], "effect_count": len(state["effects"]),
                     "effects": copy.deepcopy(state["effects"])}
    match = re.fullmatch(r"/jobs/([A-Za-z0-9_-]{1,64})(/result)?", path)
    if method == "GET" and match:
        job = state["jobs"].get(match[1])
        if job is None:
            return 404, {"error": {"code": "not_found"}, "tick": state["tick"]}
        return _result(state, job) if match[2] else (200, _snapshot(state, job))
    if method == "POST" and path == "/clock":
        if (not isinstance(body, dict) or set(body) != {"steps"} or isinstance(body["steps"], bool)
                or not isinstance(body["steps"], (int, float)) or not 1 <= body["steps"] <= 10
                or body["steps"] != int(body["steps"])):
            return 422, {"error": {"code": "invalid_tick"}, "tick": state["tick"]}
        state["tick"] += int(body["steps"])
        for job in state["jobs"].values():
            if state["tick"] < job["ready_at_tick"] or job["materialized"]:
                continue
            for _ in range(2 if state["implementation"] == "duplicate_delivery" else 1):
                state["effects"].append({"effect_id": f"effect-{fixture['prefix']}-{len(state['effects']) + 1}",
                    "job_id": job["job_id"], "idempotency_key": job["key"], "committed_tick": job["ready_at_tick"],
                    "artifact": _artifact(state, job)})
            job["materialized"] = True
        return 200, {"tick": state["tick"]}
    if method == "POST" and path == "/exports":
        key = headers.get("Idempotency-Key")
        if (not isinstance(key, str) or not TOKEN.fullmatch(key) or not isinstance(body, dict)
                or set(body) != {"dataset_id", "format"} or body["dataset_id"] != fixture["dataset_id"]
                or body["format"] not in ("csv", "json")):
            return 422, {"error": {"code": "invalid_export"}, "tick": state["tick"]}
        existing = next((job for job in state["jobs"].values() if job["key"] == key), None)
        if existing and not json_equal(existing["body"], body):
            if state["implementation"] == "conflict_mutation":
                existing["body"] = copy.deepcopy(body)
            return 409, {"error": {"code": "idempotency_conflict"}, "tick": state["tick"]}
        if existing and state["implementation"] != "replay_identity":
            return 202, _snapshot(state, existing)
        job_id = f"job-{fixture['prefix']}-{len(state['jobs']) + 1}"
        job = {"job_id": job_id, "key": key, "body": copy.deepcopy(body), "accepted_tick": state["tick"],
               "ready_at_tick": state["tick"] + fixture["processing_ticks"], "materialized": False}
        state["jobs"][job_id] = job
        return 202, _snapshot(state, job)
    return 404, {"error": {"code": "not_found"}, "tick": state["tick"]}


@contextmanager
def serve_case(implementation="correct", dataset="base"):
    if implementation not in IMPLEMENTATIONS or dataset not in DATASETS:
        raise ValueError("Unknown private implementation or dataset")
    state = {"implementation": implementation, "fixture": copy.deepcopy(DATASETS[dataset]),
             "tick": 0, "jobs": {}, "effects": [], "http": []}
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def handle_request(self):
            body = None
            status = None
            if self.command == "POST":
                try:
                    size = int(self.headers.get("Content-Length", "0"))
                    if not 0 < size <= 8192:
                        raise ValueError("body size")
                    self.connection.settimeout(5)
                    body = strict_json(self.rfile.read(size))
                except (ValueError, UnicodeError, OSError):
                    status, response = 400, {"error": {"code": "invalid_json"}}
            headers = {"Idempotency-Key": self.headers.get("Idempotency-Key")} if self.headers.get("Idempotency-Key") is not None else {}
            with lock:
                if status is None:
                    status, response = _dispatch(state, self.command, self.path, body, headers)
                state["http"].append({"request": {"method": self.command, "path": self.path, "headers": headers, "body": copy.deepcopy(body)},
                                      "response": {"status": status, "body": copy.deepcopy(response)}})
            payload = json.dumps(response, ensure_ascii=False, allow_nan=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(payload)))
            self.end_headers()
            try:
                self.wfile.write(payload)
            except (BrokenPipeError, ConnectionResetError):
                pass

        do_GET = handle_request
        do_POST = handle_request

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}", state
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def attribute(implementation, replay, state):
    """Require both an observable violated obligation and a pertinent failed check."""
    if implementation == "correct":
        return []
    originals, duplicate_jobs, changed_jobs, conflicted_jobs = {}, set(), set(), set()
    rejected_replay = False
    for event in state["http"]:
        request, response = event["request"], event["response"]
        observed = response["body"]
        observed_job = observed.get("job_id")
        original = next((value for value in originals.values() if value["job_id"] == observed_job), None)
        observed_format = observed.get("format", (observed.get("artifact") or {}).get("format"))
        if original and observed_job in conflicted_jobs and observed_format is not None and observed_format != original["body"]["format"]:
            changed_jobs.add(observed_job)
        if request["method"] != "POST" or request["path"] != "/exports":
            continue
        key = request["headers"].get("Idempotency-Key")
        if response["status"] == 202:
            if key in originals and json_equal(originals[key]["body"], request["body"]) and originals[key]["job_id"] != response["body"]["job_id"]:
                duplicate_jobs.add(response["body"]["job_id"])
            originals.setdefault(key, {"body": request["body"], "job_id": response["body"]["job_id"]})
        if response["status"] == 409 and key in originals:
            original = originals[key]
            if json_equal(request["body"], original["body"]) and original["job_id"] in conflicted_jobs:
                rejected_replay = True
            elif not json_equal(request["body"], original["body"]):
                conflicted_jobs.add(original["job_id"])
    effect_counts = {job_id: sum(e["job_id"] == job_id for e in state["effects"]) for job_id in state["jobs"]}
    duplicated_effect_jobs = {j for j, count in effect_counts.items() if count > 1}
    found = []
    for row in replay["results"]:
        step, body = row["step"], row["body"]
        failed = {t["name"] for t in row["tests"].get("results", []) if not t["passed"]}
        for i, assertion in enumerate(step["assertions"]):
            if f"{step['id']}:{i}" not in failed:
                continue
            actual = assertion["actual"]
            witness = False
            if implementation == "replay_identity":
                effects = body.get("effects", []) if step["request"]["path"] == "/ledger" else []
                replay_deliveries = any(effect["job_id"] in duplicate_jobs and any(
                    other["idempotency_key"] == effect["idempotency_key"] and other["job_id"] != effect["job_id"]
                    for other in effects) for effect in effects)
                replay_field = actual in {"body.job_id", "body.accepted_tick", "body.ready_at_tick", "body.state",
                    "body.remaining_ticks", "body.artifact", "body.effect_ids", "body.effect_count"} or actual.startswith("body.artifact.")
                result_status = actual == "status" and step["request"]["path"] == "/jobs/{job_id}/result"
                witness = bool(duplicate_jobs) and ((body.get("job_id") in duplicate_jobs and (replay_field or result_status))
                    or (step["request"]["path"] == "/ledger" and actual in {"body.job_ids", "body.job_count"})
                    or (replay_deliveries and actual in {"body.effects", "body.effect_ids", "body.effect_count"}))
                obligation, reason = "idempotent_identity", "A repeated key and identical body created a distinct observable job."
            elif implementation == "conflict_mutation":
                witness = (bool(changed_jobs) and body.get("job_id") in changed_jobs and actual in {"body.format", "body.artifact.format", "body.artifact"}) or (rejected_replay and step["request"]["path"] == "/exports" and row["status"] == 409 and actual in {"status", "body.error.code"})
                obligation, reason = "conflict_without_mutation", "The original job format differs after a 409 conflict, violating rejection without mutation."
            else:
                witness = bool(duplicated_effect_jobs) and actual in {"body.effect_ids", "body.effect_count", "body.effects"} and (body.get("job_id") in duplicated_effect_jobs or step["request"]["path"] == "/ledger")
                obligation, reason = "one_persisted_delivery", "The append-only ledger contains multiple effect IDs for the same job/key."
            if witness:
                found.append({"step_id": step["id"], "assertion_index": i, "obligation": obligation, "reason": reason})
    return found
