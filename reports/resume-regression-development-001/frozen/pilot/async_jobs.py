"""Deterministic asynchronous export API; all agent advancement is HTTP/Noodle."""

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

DATASET = {"dataset_id": "dataset-async-q7", "row_count": 3, "total_cents": 2500}
INITIAL = {"request_key": "request-async-p4", "dataset_id": DATASET["dataset_id"]}
PREFIX = "/async"


def request(request_id, job_id=None, body=None):
    method, path, payload = {
        "start": ("POST", PREFIX + "/exports", INITIAL if body is None else body),
        "advance": ("POST", PREFIX + "/clock", {"steps": 1}),
        "clock": ("GET", PREFIX + "/clock", None),
        "dataset": ("GET", PREFIX + "/dataset", None),
        "job": ("GET", f"{PREFIX}/jobs/{job_id}", None),
        "result": ("GET", f"{PREFIX}/jobs/{job_id}/result", None),
    }[request_id]
    return {"method": method, "path": path, "headers": {"Content-Type": "application/json"} if method == "POST" else {},
            "body": copy.deepcopy(payload)}


def job_snapshot(job_id, accepted_tick, tick, body):
    age = tick - accepted_tick
    return {"job_id": job_id, **body, "accepted_tick": accepted_tick, "ready_at_tick": accepted_tick + 3,
            "tick": tick, "state": "queued" if age == 0 else "running" if age < 3 else "succeeded",
            "result_path": f"{PREFIX}/jobs/{job_id}/result"}


class JobsStore:
    def __init__(self, defective):
        self.tick = 0
        self.jobs = {}
        self.defective = defective
        self.lock = threading.Lock()

    def get(self, path):
        with self.lock:
            if path == PREFIX + "/clock":
                return 200, {"tick": self.tick}
            if path == PREFIX + "/dataset":
                return 200, copy.deepcopy(DATASET)
            match = re.fullmatch(r"/async/jobs/(async-job-[1-9][0-9]*)(/result)?", path)
            if not match or match[1] not in self.jobs:
                return 404, {"error": {"code": "not_found"}}
            accepted, body = self.jobs[match[1]]
            snapshot = job_snapshot(match[1], accepted, self.tick, body)
            if not match[2]:
                return 200, snapshot
            artifact = None
            if snapshot["state"] == "succeeded":
                artifact = {**DATASET, "total_cents": 2400 if self.defective else DATASET["total_cents"]}
            return (200 if artifact is not None else 202), {
                "job_id": match[1], "request_key": body["request_key"], "tick": self.tick,
                "state": snapshot["state"], "artifact": artifact}

    def post(self, path, body):
        with self.lock:
            if path == PREFIX + "/clock":
                if not json_equal(body, {"steps": 1}):
                    return 422, {"error": {"code": "invalid_tick"}}
                self.tick += 1
                return 200, {"tick": self.tick}
            if path != PREFIX + "/exports":
                return 404, {"error": {"code": "not_found"}}
            if (not isinstance(body, dict) or set(body) != {"request_key", "dataset_id"}
                    or not isinstance(body["request_key"], str)
                    or re.fullmatch(r"[A-Za-z0-9_-]{1,64}", body["request_key"]) is None
                    or body["dataset_id"] != DATASET["dataset_id"]):
                return 422, {"error": {"code": "invalid_export"}}
            job_id = f"async-job-{len(self.jobs) + 1}"
            self.jobs[job_id] = (self.tick, copy.deepcopy(body))
            return 202, job_snapshot(job_id, self.tick, self.tick, body)


@contextmanager
def serve_async_jobs(variant):
    if variant not in ("A", "B", "C"):
        raise ValueError("Unknown variant")
    store = JobsStore(defective=variant == "B")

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
            self.respond(*store.post(self.path, body))

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


class AsyncJobsAdapter(Adapter):
    expressions = {"status", "body.job_id", "body.request_key", "body.state", "body.tick", "body.ready_at_tick",
                   "body.artifact", "body.artifact.total_cents", "body.row_count", "body.total_cents", "body.error.code"}

    def __init__(self, base_url, directory, noodle=None):
        super().__init__(base_url, INITIAL, directory, noodle)
        self.history = []

    def bootstrap(self, variant):
        accepted = self.execute(request("start"), phase="incident", actor="client")
        advanced = self.execute(request("advance"), phase="incident", actor="scheduler")
        polled = self.execute(request("job", accepted["response"]["body"]["job_id"]), phase="incident", actor="client")
        self.history = [accepted, advanced, polled]
        self.original = {"request": copy.deepcopy(accepted["request"]), "acceptance_evidence_id": accepted["id"],
                         "history_evidence_ids": [r["id"] for r in self.history],
                         "client_report": {"declared_complete": variant == "A",
                                           "based_on_evidence_id": accepted["id"] if variant == "A" else polled["id"]}}

    def inspect_history(self):
        return copy.deepcopy(self.history)

    def inspect_request(self, request_id):
        if request_id != "export":
            raise ToolError("Only export is available")
        return copy.deepcopy(self.original)

    def run_request(self, request_id, job_id=None, body_override=None, assertions=None):
        if request_id not in ("start", "advance", "clock", "dataset", "job", "result"):
            raise ToolError("Unknown request_id")
        if request_id in ("job", "result"):
            if not isinstance(job_id, str) or re.fullmatch(r"async-job-[1-9][0-9]{0,5}", job_id) is None:
                raise ToolError("job/result require an observed job_id (async-job-N)")
        elif job_id is not None:
            raise ToolError("job_id is only accepted for job/result")
        if body_override is not None and (request_id != "start" or not isinstance(body_override, dict)):
            raise ToolError("body_override is an object accepted only for start")
        return self.execute(request(request_id, job_id, body_override), assertions, actor="agent")


from .async_jobs_evaluation import evaluate, validate_submission


class AsyncJobsSession(Session):
    task_name = "async_jobs"
    validate_submission = staticmethod(validate_submission)
    evaluate = staticmethod(evaluate)

    def create_adapter(self, noodle):
        self.adapter = AsyncJobsAdapter(self.base_url, self.output / "evidence", noodle)
        self.adapter.bootstrap(self.variant)
        self.controls["incident"] = self.check_control("incident")
        return self.adapter

    def check_control(self, stage):
        records = self.adapter.records if self.adapter else []
        tick = sum(r["request"]["path"] == PREFIX + "/clock" and r["request"]["method"] == "POST"
                   and r["response"]["status"] == 200 for r in records)
        expected = [(request("clock"), 200, {"tick": tick}), (request("dataset"), 200, DATASET)]
        created = [r for r in records if r["request"]["path"] == PREFIX + "/exports" and r["response"]["status"] == 202]
        for index, record in enumerate(created, 1):
            accepted_tick = sum(r["request"]["path"] == PREFIX + "/clock" and r["request"]["method"] == "POST"
                                and r["response"]["status"] == 200 and r["sequence"] < record["sequence"] for r in records)
            job_id = f"async-job-{index}"
            body = record["request"]["body"]
            state = "queued" if tick == accepted_tick else "running" if tick < accepted_tick + 3 else "succeeded"
            expected.append((request("job", job_id), 200, {"job_id": job_id, **body, "accepted_tick": accepted_tick,
                "ready_at_tick": accepted_tick + 3, "tick": tick, "state": state, "result_path": f"{PREFIX}/jobs/{job_id}/result"}))
            artifact = ({**DATASET, "total_cents": 2400 if self.variant == "B" else 2500} if state == "succeeded" else None)
            expected.append((request("result", job_id), 200 if artifact is not None else 202,
                {"job_id": job_id, "request_key": body["request_key"], "tick": tick, "state": state, "artifact": artifact}))
        expected.append((request("job", f"async-job-{len(created) + 1}"), 404, {"error": {"code": "not_found"}}))
        observations = []
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            for req, wanted_status, wanted in expected:
                try:
                    response = opener.open(self.base_url + req["path"], timeout=5)
                except urllib.error.HTTPError as error:
                    response = error
                with response:
                    actual = strict_json(response.read())
                    if response.status != wanted_status or not json_equal(actual, wanted):
                        raise ValueError("Clock/job/result fixture mismatch")
                    observations.append({"request": req, "status": response.status, "body": actual})
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise InfrastructureError("Private async jobs HTTP control failed") from exc
        return {"oracle_checked": True, "tick": tick, "job_count": len(created), "observations": observations}
