"""Small HTTP importer fixture and the public exploration adapter."""

import copy
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import threading
from urllib.parse import parse_qs, urlencode, urlsplit
import urllib.error
import urllib.request
import uuid

from .adapter import Adapter, InfrastructureError, ToolError, json_equal, write_json
from .api import strict_json
from .session import Session

PAGE_SIZE = 2
DATASETS = {
    "base": tuple({"id": key, "created_at": f"2026-08-01T10:00:0{second}Z"}
                  for key, second in (("row-k7", 0), ("row-a4", 1), ("row-q8", 1),
                                      ("row-b2", 1), ("row-t6", 2), ("row-c9", 3), ("row-f5", 3))),
    "remapped": tuple({"id": key, "created_at": f"2026-08-03T11:00:0{second}Z"}
                      for key, second in (("obj-u3", 0), ("obj-n8", 0), ("obj-p4", 1),
                                          ("obj-v9", 1), ("obj-d6", 2), ("obj-h2", 2),
                                          ("obj-j5", 3), ("obj-r7", 3), ("obj-w1", 3))),
}
ROUTES = {("GET", "/source/manifest"), ("GET", "/source/records"),
          ("POST", "/quota"), ("POST", "/imports"),
          ("GET", "/imports/{job_id}"), ("GET", "/imports/{job_id}/requests"),
          ("POST", "/imports/{job_id}/run")}
EXPRESSIONS = {"status", "body.id", "body.ids", "body.state", "body.imported_count", "body.total_count",
               "body.successful_pages", "body.next_cursor", "body.error.code", "body.error.upstream_status"}
_SERVERS = {}


def http_json(base, method, path, body=None):
    request = urllib.request.Request(base + path, data=None if body is None else json.dumps(body).encode(),
                                     headers={"Content-Type": "application/json"}, method=method)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        response = opener.open(request, timeout=5)
    except urllib.error.HTTPError as exc:
        response = exc
    with response:
        return response.status, dict(response.headers), strict_json(response.read())


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *args):
        pass

    def do_GET(self):
        try:
            length = int(self.headers.get("Content-Length", "0"))
            if length > 8192:
                raise ValueError("body too large")
            payload = strict_json(self.rfile.read(length)) if length else None
            with self.server.lock:
                status, headers, body = self.server.handle(self.command, self.path, payload)
        except (ValueError, TypeError, KeyError):
            status, headers, body = 400, {}, {"error": {"code": "invalid_request"}}
        encoded = json.dumps(body, ensure_ascii=False, allow_nan=False).encode()
        self.send_response(status)
        for key, value in {"Content-Type": "application/json", "Content-Length": str(len(encoded)), **headers}.items():
            self.send_header(key, value)
        self.end_headers()
        try:
            self.wfile.write(encoded)
        except (BrokenPipeError, ConnectionResetError):
            pass

    do_POST = do_GET


@contextmanager
def _server(handle):
    server = ThreadingHTTPServer(("127.0.0.1", 0), _Handler)
    server.handle, server.lock = handle, threading.Lock()
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


@contextmanager
def _serve_case(implementation="buggy", dataset="base", mutation=None):
    if implementation not in ("buggy", "fixed") or dataset not in DATASETS or mutation not in (None, "wrong_set", "duplicate", "missing_duplicate"):
        raise ValueError("Unknown private replay case")
    rows = sorted(copy.deepcopy(DATASETS[dataset]), key=lambda item: (item["created_at"], item["id"]))
    state = {"rows": rows, "quota": None, "tokens": {}, "jobs": {}, "agent_http": [], "upstream_http": []}

    def source(method, path, payload):
        parts = urlsplit(path)
        query = parse_qs(parts.query, keep_blank_values=True)
        status, headers = 200, {}
        if method == "GET" and path == "/manifest":
            body = {"ids": [row["id"] for row in rows], "total_count": len(rows)}
        elif method != "GET" or parts.path != "/records":
            status, body = 404, {"error": {"code": "not_found"}}
        elif "page" in query:
            status, body = 422, {"error": {"code": "unsupported_pagination", "message": "Continue using the supplied next link."}}
        elif set(query) - {"limit", "cursor"} or query.get("limit") != ["2"] or len(query.get("cursor", [None])) != 1:
            status, body = 400, {"error": {"code": "invalid_query"}}
        elif query.get("cursor", [None])[0] is not None and query["cursor"][0] not in state["tokens"]:
            status, body = 400, {"error": {"code": "invalid_cursor"}}
        elif state["quota"] == 0:
            status, body = 429, {"error": {"code": "quota_exhausted"}}
        else:
            if state["quota"] is not None:
                state["quota"] -= 1
            offset = state["tokens"].get(query.get("cursor", [None])[0], 0)
            items = rows[offset:offset + PAGE_SIZE]
            token = None
            if offset + PAGE_SIZE < len(rows):
                token = uuid.uuid4().hex
                state["tokens"][token] = offset + PAGE_SIZE
                headers["Link"] = f'</records?limit=2&cursor={token}>; rel="next"'
            body = {"items": items, "ids": [row["id"] for row in items], "next_cursor": token}
        return status, headers, body

    with _server(source) as source_url:
        def upstream(method, path, payload=None, job_id=None):
            status, headers, body = http_json(source_url, method, path, payload)
            entry = {"sequence": len(state["upstream_http"]) + 1, "job_id": job_id,
                     "method": method, "path": path, "status": status, "headers": headers, "body": body}
            state["upstream_http"].append(entry)
            return status, headers, body

        def view(job):
            return {"id": job["id"], "state": job["state"], "ids": list(job["ids"]),
                    "imported_count": len(job["ids"]), "error": copy.deepcopy(job["error"]),
                    "requests": copy.deepcopy(job["requests"])}

        def importer(method, path, payload):
            status, headers = 200, {}
            parts = urlsplit(path)
            if method == "GET" and path == "/source/manifest":
                status, headers, body = upstream("GET", "/manifest")
            elif method == "GET" and parts.path == "/source/records":
                status, headers, body = upstream("GET", "/records" + ("?" + parts.query if parts.query else ""))
            elif method == "POST" and path == "/quota" and isinstance(payload, dict) and set(payload) == {"successful_pages"}:
                limit = payload["successful_pages"]
                if limit is not None and (type(limit) is not int or not 0 <= limit <= 20):
                    raise ValueError("invalid quota")
                state["quota"] = limit
                body = {"successful_pages": limit}
            elif method == "POST" and path == "/imports" and payload == {}:
                key = "job-" + uuid.uuid4().hex
                job = {"id": key, "state": "ready", "ids": [], "next": "/records?limit=2", "error": None, "requests": []}
                state["jobs"][key] = job
                status, body = 201, view(job)
            elif re.fullmatch(r"/imports/job-[a-f0-9]{32}(?:/(?:run|requests))?", path):
                job = state["jobs"].get(path.split("/")[2])
                if job is None:
                    status, body = 404, {"error": {"code": "unknown_import"}}
                elif method == "GET" and path.endswith("/requests"):
                    body = {"id": job["id"], "requests": copy.deepcopy(job["requests"])}
                elif method == "GET" and path == f'/imports/{job["id"]}':
                    body = view(job)
                elif method == "POST" and path.endswith("/run") and payload == {}:
                    continuation = job["next"]
                    if implementation == "buggy" and job["state"] == "paused" and job["ids"]:
                        continuation = "/records?" + urlencode({"limit": 2, "page": len(job["ids"]) // PAGE_SIZE + 1})
                    job["error"] = None
                    for _ in range(12):
                        if continuation is None:
                            job["state"] = "completed"
                            break
                        upstream_status, upstream_headers, upstream_body = upstream("GET", continuation, job_id=job["id"])
                        job["requests"].append({"method": "GET", "path": continuation, "status": upstream_status,
                                                "link": upstream_headers.get("Link"), "accepted_ids": upstream_body.get("ids", [])})
                        if upstream_status != 200:
                            job["state"] = "paused" if upstream_status == 429 else "failed"
                            job["error"] = {"upstream_status": upstream_status, "code": upstream_body["error"]["code"]}
                            break
                        job["ids"].extend(upstream_body["ids"])
                        link = upstream_headers.get("Link")
                        continuation = link.split(">", 1)[0][1:] if link else None
                        job["next"] = continuation
                    else:
                        raise RuntimeError("Source page bound exceeded")
                    if job["state"] == "completed" and mutation and not job.get("mutated"):
                        job["ids"] = (["foreign-" + uuid.uuid4().hex, *job["ids"][1:]] if mutation == "wrong_set"
                                      else [job["ids"][1], *job["ids"][1:]] if mutation == "missing_duplicate"
                                      else [*job["ids"], job["ids"][0]])
                        job["mutated"] = True
                    body = view(job)
                else:
                    status, body = 400, {"error": {"code": "invalid_request"}}
            else:
                status, body = 404, {"error": {"code": "not_found"}}
            state["agent_http"].append({"sequence": len(state["agent_http"]) + 1, "method": method, "path": path,
                                        "body": copy.deepcopy(payload), "status": status, "response": copy.deepcopy(body)})
            return status, headers, body

        with _server(importer) as base_url:
            _SERVERS[base_url] = state
            try:
                yield base_url, state
            finally:
                del _SERVERS[base_url]


@contextmanager
def serve_resume_regression(variant="A"):
    if variant != "A":
        raise ValueError("Only exploration variant A is public")
    with _serve_case() as (url, _):
        yield url


def make_request(method, path, body=None, job_id=None, cursor=None):
    if not isinstance(method, str) or not isinstance(path, str) or (method, path) not in ROUTES:
        raise ToolError("Unknown HTTP method/path template")
    if "{job_id}" in path:
        if not isinstance(job_id, str) or not re.fullmatch(r"job-[a-f0-9]{32}", job_id):
            raise ToolError("job_id must be copied from a create response")
        path = path.replace("{job_id}", job_id)
    elif job_id is not None:
        raise ToolError("This route has no job_id")
    if path == "/source/records":
        if cursor is not None and (not isinstance(cursor, str) or not re.fullmatch(r"[a-f0-9]{32}", cursor)):
            raise ToolError("cursor must be an opaque observed token")
        path += "?" + urlencode({"limit": 2, **({"cursor": cursor} if cursor is not None else {})})
    elif cursor is not None:
        raise ToolError("This route has no cursor")
    if method == "POST":
        if path == "/quota":
            if (not isinstance(body, dict) or set(body) != {"successful_pages"}
                    or body["successful_pages"] is not None and (type(body["successful_pages"]) is not int or not 0 <= body["successful_pages"] <= 20)):
                raise ToolError("quota body requires successful_pages integer 0..20 or null")
        elif not json_equal(body, {}):
            raise ToolError("This POST requires body={}")
    elif body is not None:
        raise ToolError("GET has no body")
    return {"method": method, "path": path, "body": body,
            "headers": {"Content-Type": "application/json"} if body is not None else {}}


class ResumeRegressionAdapter(Adapter):
    expressions = EXPRESSIONS

    def run_request(self, method, path, body=None, job_id=None, cursor=None, assertions=None):
        return self.execute(make_request(method, path, body, job_id, cursor), assertions)


class ResumeRegressionSession(Session):
    task_name = "resume_regression"

    def create_adapter(self, noodle):
        adapter = ResumeRegressionAdapter(self.base_url, {}, self.output / "evidence", noodle)
        adapter.original = None
        return adapter

    def check_control(self, stage):
        try:
            status, _, body = http_json(self.base_url, "GET", "/source/manifest")
            expected = [row["id"] for row in sorted(DATASETS["base"], key=lambda row: (row["created_at"], row["id"]))]
            if status != 200 or body != {"ids": expected, "total_count": len(expected)}:
                raise ValueError("Unexpected catalog")
        except (OSError, ValueError, TypeError) as exc:
            raise InfrastructureError("Resume-regression read-only HTTP control failed") from exc
        if stage == "after":
            state = _SERVERS.get(self.base_url)
            if state is None:
                raise InfrastructureError("Resume-regression HTTP trace unavailable")
            write_json(self.output / "exploration-http.json", {"control_and_agent": state["agent_http"], "importer_upstream": state["upstream_http"]})
        return {"oracle_checked": True, "stage": stage, "status": status, "body": body}

    @staticmethod
    def validate_submission(answer):
        from .resume_regression_evaluation import validate_submission
        validate_submission(answer)

    def evaluate(self, variant, original, records, session_id, answer, infrastructure_error=None):
        from .resume_regression_evaluation import evaluate
        return evaluate(variant, original, records, session_id, answer, infrastructure_error,
                        output=self.output, noodle=self.adapter.noodle if self.adapter else None)
