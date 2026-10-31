"""Idempotent asynchronous exports with an append-only delivery ledger."""

import copy
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import threading
import urllib.error
import urllib.request

from .adapter import Adapter, InfrastructureError, ToolError, json_equal
from .api import strict_json
from .session import Session

PREFIX = "/idempotent"
DATASET = {"dataset_id": "dataset-sales-q7", "row_count": 3, "total_cents": 2500}
INITIAL = {"intent_id": "export-invoice-p4", "dataset_id": DATASET["dataset_id"]}
KEY = "export-delivery-k8"
RETRY_KEY = "export-delivery-k9"
TOKEN = r"[A-Za-z0-9_-]{1,64}"


def request(request_id, job_id=None, key=None, body=None):
    method, path, payload = {
        "start": ("POST", PREFIX + "/exports", INITIAL if body is None else body),
        "advance": ("POST", PREFIX + "/clock", {"steps": 1}),
        "clock": ("GET", PREFIX + "/clock", None),
        "audit": ("GET", PREFIX + "/operations/" + INITIAL["intent_id"], None),
        "job": ("GET", f"{PREFIX}/jobs/{job_id}", None),
        "result": ("GET", f"{PREFIX}/jobs/{job_id}/result", None),
    }[request_id]
    headers = {"Content-Type": "application/json"} if method == "POST" else {}
    if request_id == "start":
        headers["Idempotency-Key"] = KEY if key is None else key
    return {"method": method, "path": path, "headers": headers, "body": copy.deepcopy(payload)}


def snapshot(job, tick):
    age = tick - job["accepted_tick"]
    return {**copy.deepcopy(job), "tick": tick,
            "state": "queued" if age == 0 else "running" if age < 3 else "succeeded"}


class JobsStore:
    def __init__(self, defective):
        self.tick = 0
        self.jobs = {}
        self.effects = []
        self.defective = defective
        self.lock = threading.Lock()

    def result(self, job):
        ready = self.tick >= job["ready_at_tick"]
        return {"job_id": job["job_id"], "idempotency_key": job["idempotency_key"],
                "intent_id": job["body"]["intent_id"], "tick": self.tick,
                "artifact": copy.deepcopy(DATASET) if ready else None,
                "effect_ids": [e["effect_id"] for e in self.effects if e["job_id"] == job["job_id"]]}

    def get(self, path):
        with self.lock:
            if path == PREFIX + "/clock":
                return 200, {"tick": self.tick}
            if path == PREFIX + "/operations/" + INITIAL["intent_id"]:
                jobs = [j for j in self.jobs.values() if j["body"]["intent_id"] == INITIAL["intent_id"]]
                return 200, {"intent_id": INITIAL["intent_id"], "tick": self.tick,
                    "operations": [{**snapshot(j, self.tick), "result": self.result(j)} for j in jobs],
                    "effects": [copy.deepcopy(e) for e in self.effects if e["intent_id"] == INITIAL["intent_id"]]}
            match = re.fullmatch(r"/idempotent/jobs/(export-job-[1-9][0-9]*)(/result)?", path)
            if not match or match[1] not in self.jobs:
                return 404, {"error": {"code": "not_found"}}
            job = self.jobs[match[1]]
            if match[2]:
                return (200 if self.tick >= job["ready_at_tick"] else 202), self.result(job)
            return 200, snapshot(job, self.tick)

    def post(self, path, body, key=None):
        with self.lock:
            if path == PREFIX + "/clock":
                if not json_equal(body, {"steps": 1}):
                    return 422, {"error": {"code": "invalid_tick"}}
                self.tick += 1
                for job in self.jobs.values():
                    if self.tick != job["ready_at_tick"]:
                        continue
                    # The defective worker commits twice; job identity still deduplicates correctly.
                    copies = 2 if self.defective and job["job_id"] == "export-job-1" else 1
                    for _ in range(copies):
                        self.effects.append({"effect_id": f"delivery-{len(self.effects) + 1}",
                            "job_id": job["job_id"], "idempotency_key": job["idempotency_key"],
                            "intent_id": job["body"]["intent_id"], "committed_tick": self.tick,
                            "artifact": copy.deepcopy(DATASET)})
                return 200, {"tick": self.tick}
            if path != PREFIX + "/exports":
                return 404, {"error": {"code": "not_found"}}
            if (not isinstance(body, dict) or set(body) != {"intent_id", "dataset_id"}
                    or not isinstance(body["intent_id"], str) or re.fullmatch(TOKEN, body["intent_id"]) is None
                    or body["dataset_id"] != DATASET["dataset_id"]
                    or not isinstance(key, str) or re.fullmatch(TOKEN, key) is None):
                return 422, {"error": {"code": "invalid_export"}}
            existing = next((j for j in self.jobs.values() if j["idempotency_key"] == key), None)
            if existing:
                if not json_equal(existing["body"], body):
                    return 409, {"error": {"code": "idempotency_conflict"}}
                return 202, snapshot(existing, self.tick)
            job_id = f"export-job-{len(self.jobs) + 1}"
            job = {"job_id": job_id, "idempotency_key": key, "body": copy.deepcopy(body),
                   "accepted_tick": self.tick, "ready_at_tick": self.tick + 3}
            self.jobs[job_id] = job
            return 202, snapshot(job, self.tick)


@contextmanager
def serve_idempotent_jobs(variant):
    if variant not in ("A", "B"):
        raise ValueError("Unknown variant")
    store = JobsStore(defective=variant == "A")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def respond(self, status, body):
            data = json.dumps(body, ensure_ascii=False, allow_nan=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def do_GET(self):
            self.respond(*store.get(self.path))

        def do_POST(self):
            if self.headers.get_content_type() != "application/json":
                return self.respond(415, {"error": {"code": "unsupported_media_type"}})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 8192:
                    return self.respond(413, {"error": {"code": "body_size"}})
                self.connection.settimeout(5)
                body = strict_json(self.rfile.read(length))
            except (ValueError, UnicodeError, OSError):
                return self.respond(400, {"error": {"code": "invalid_json"}})
            self.respond(*store.post(self.path, body, self.headers.get("Idempotency-Key")))

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


class IdempotentJobsAdapter(Adapter):
    expressions = {"status", "body.job_id", "body.idempotency_key", "body.state", "body.tick",
                   "body.ready_at_tick", "body.artifact", "body.effect_ids", "body.error.code"}

    def __init__(self, base_url, directory, noodle=None):
        super().__init__(base_url, INITIAL, directory, noodle)
        self.history = []

    def bootstrap(self, variant):
        lost = self.execute(request("start"), phase="incident", actor="client", mask_response=True)
        retry = self.execute(request("start", key=RETRY_KEY if variant == "A" else KEY), phase="incident", actor="client")
        advance = self.execute(request("advance"), phase="incident", actor="scheduler")
        polled = self.execute(request("job", retry["response"]["body"]["job_id"]), phase="incident", actor="client")
        self.history = [lost, retry, advance, polled]
        self.original = {"request": copy.deepcopy(lost["request"]), "lost_response_evidence_id": lost["id"],
            "retry_evidence_id": retry["id"], "history_evidence_ids": [r["id"] for r in self.history],
            "client_report": {"declared_complete": False, "tracked_job_id": retry["response"]["body"]["job_id"]}}

    def inspect_history(self):
        return copy.deepcopy(self.history)

    def inspect_request(self, request_id):
        if request_id != "export":
            raise ToolError("Only export is available")
        return copy.deepcopy(self.original)

    def run_request(self, request_id, job_id=None, key_override=None, body_override=None, assertions=None):
        if not isinstance(request_id, str) or request_id not in ("start", "advance", "clock", "audit", "job", "result"):
            raise ToolError("Unknown request_id")
        if request_id in ("job", "result"):
            if not isinstance(job_id, str) or re.fullmatch(r"export-job-[1-9][0-9]{0,5}", job_id) is None:
                raise ToolError("job/result require job_id=export-job-N")
        elif job_id is not None:
            raise ToolError("job_id is only accepted for job/result")
        if key_override is not None and (request_id != "start" or not isinstance(key_override, str)
                or re.fullmatch(TOKEN, key_override) is None):
            raise ToolError("key_override is a token accepted only for start")
        if body_override is not None and (request_id != "start" or not isinstance(body_override, dict)):
            raise ToolError("body_override is an object accepted only for start")
        return self.execute(request(request_id, job_id, key_override, body_override), assertions, actor="agent")


from .idempotent_jobs_evaluation import evaluate, validate_submission


class IdempotentJobsSession(Session):
    task_name = "idempotent_jobs"
    validate_submission = staticmethod(validate_submission)
    evaluate = staticmethod(evaluate)

    def create_adapter(self, noodle):
        self.adapter = IdempotentJobsAdapter(self.base_url, self.output / "evidence", noodle)
        self.adapter.bootstrap(self.variant)
        self.controls["incident"] = self.check_control("incident")
        return self.adapter

    def check_control(self, stage):
        # Replay the actual mutation trace, including the confirmed-but-hidden first 202.
        expected = JobsStore(defective=self.variant == "A")
        records = self.adapter.records if self.adapter else []
        for record in records:
            req = record["request"]
            if req["method"] == "POST":
                status, body = expected.post(req["path"], req["body"], req["headers"].get("Idempotency-Key"))
            else:
                status, body = expected.get(req["path"])
            response = record["response"]
            if response is None:
                if status != 202 or record.get("transport") != {"outcome": "timeout", "simulated": True, "response_received": False}:
                    raise InfrastructureError("Invalid simulated acceptance loss")
            elif response["status"] != status or not json_equal(response["body"], body):
                raise InfrastructureError("Recorded export trace diverged from control")
        paths = [request("clock")["path"], request("audit")["path"]]
        for job_id in expected.jobs:
            paths.extend([request("job", job_id)["path"], request("result", job_id)["path"]])
        paths.append(request("job", f"export-job-{len(expected.jobs) + 1}")["path"])
        observed = []
        opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
        try:
            for path in paths:
                wanted_status, wanted = expected.get(path)
                try:
                    response = opener.open(self.base_url + path, timeout=5)
                except urllib.error.HTTPError as error:
                    response = error
                with response:
                    actual = strict_json(response.read())
                    if response.status != wanted_status or not json_equal(actual, wanted):
                        raise ValueError("Clock/operation/effect control mismatch")
                    observed.append({"path": path, "status": response.status, "body": actual})
        except (OSError, ValueError, TypeError, KeyError) as exc:
            raise InfrastructureError("Private idempotent jobs HTTP control failed") from exc
        return {"oracle_checked": True, "tick": expected.tick, "job_count": len(expected.jobs),
                "effect_count": len(expected.effects), "observations": observed}
