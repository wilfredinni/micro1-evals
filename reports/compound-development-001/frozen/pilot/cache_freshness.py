"""Session-local cache API with an explicit, deterministic logical clock."""

import copy
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import urllib.error
import urllib.request
from urllib.parse import parse_qs, urlencode, urlsplit

from .adapter import Adapter, InfrastructureError, ToolError, json_equal
from .api import strict_json
from .session import Session

ITEM = "cache-item-001"
ORIGIN = "/origin/" + ITEM
CACHE = "/cache/" + ITEM
TTL = 5
INITIAL_VALUE = 1000
PUBLISHED_VALUE = 1400


def request(request_id, mode=None, ticks=None, value_cents=None):
    paths = {"policy": "/cache/policy", "clock": "/clock", "origin": ORIGIN,
             "cached": CACHE + "?" + urlencode({"mode": mode or "default"}),
             "advance": "/clock/advance", "invalidate": CACHE + "/invalidate", "publish": ORIGIN}
    method = "POST" if request_id in ("advance", "invalidate") else "PUT" if request_id == "publish" else "GET"
    body = {"ticks": ticks} if request_id == "advance" else {"value_cents": value_cents} if request_id == "publish" else {} if request_id == "invalidate" else None
    return {"method": method, "path": paths[request_id],
            "headers": {"Content-Type": "application/json"} if method != "GET" else {}, "body": body}


def policy(variant):
    return {"max_age_ticks": TTL, "write_invalidates": variant == "B"}


def cache_body(snapshot, now, status):
    return {"id": ITEM, **snapshot, "now": now, "age_ticks": now - snapshot["cached_at"],
            "max_age_ticks": TTL, "cache_status": status}


@contextmanager
def serve_cache(variant):
    if variant not in "ABC" or len(variant) != 1:
        raise ValueError("Unknown cache variant")
    state = {"now": 0, "version": 1, "value_cents": INITIAL_VALUE, "cache": None}
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def respond(self, status, body):
            data = json.dumps(body, allow_nan=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def dispatch(self, body=None):
            with lock:
                if self.command == "GET":
                    if self.path == "/cache/policy":
                        return 200, policy(variant)
                    if self.path == "/clock":
                        return 200, {"now": state["now"]}
                    if self.path == ORIGIN:
                        return 200, {"id": ITEM, **{k: state[k] for k in ("version", "value_cents", "now")}}
                    parts = urlsplit(self.path)
                    query = parse_qs(parts.query, keep_blank_values=True)
                    modes = query.get("mode", ["default"])
                    if parts.path != CACHE or parts.fragment or set(query) - {"mode"} or len(modes) != 1 or modes[0] not in ("default", "revalidate", "cache_only"):
                        return 400, {"error": {"code": "invalid_cache_query"}}
                    mode = modes[0]
                    cached = state["cache"]
                    if mode == "cache_only":
                        return (404, {"error": {"code": "cache_empty"}}) if cached is None else (200, cache_body(cached, state["now"], "cache_only"))
                    status = "hit"
                    if mode == "revalidate" or cached is None or state["now"] - cached["cached_at"] >= TTL:
                        state["cache"] = {"version": state["version"], "value_cents": state["value_cents"], "cached_at": state["now"]}
                        status = "revalidated" if mode == "revalidate" else "miss"
                    return 200, cache_body(state["cache"], state["now"], status)
                if self.command == "POST" and self.path == "/clock/advance":
                    if not isinstance(body, dict) or set(body) != {"ticks"} or type(body["ticks"]) is not int or not 1 <= body["ticks"] <= 10:
                        return 422, {"error": {"code": "invalid_ticks"}}
                    state["now"] += body["ticks"]
                    return 200, {"now": state["now"]}
                if self.command == "PUT" and self.path == ORIGIN:
                    if not isinstance(body, dict) or set(body) != {"value_cents"} or type(body["value_cents"]) is not int or not 0 <= body["value_cents"] <= 100000:
                        return 422, {"error": {"code": "invalid_value"}}
                    state["version"] += 1
                    state["value_cents"] = body["value_cents"]
                    # Deliberate B defect: the advertised write invalidation is ignored.
                    return 200, {"id": ITEM, **{k: state[k] for k in ("version", "value_cents", "now")}}
                if self.command == "POST" and self.path == CACHE + "/invalidate":
                    if body != {}:
                        return 422, {"error": {"code": "invalid_body"}}
                    if variant != "B":
                        state["cache"] = None
                    return 200, {"accepted": True, "now": state["now"]}
                return 404, {"error": {"code": "not_found"}}

        def do_GET(self):
            self.respond(*self.dispatch())

        def mutate(self):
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
            self.respond(*self.dispatch(body))

        do_POST = mutate
        do_PUT = mutate

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


class CacheAdapter(Adapter):
    expressions = {"status", "body.version", "body.value_cents", "body.cached_at", "body.now", "body.age_ticks",
                   "body.max_age_ticks", "body.cache_status", "body.write_invalidates", "body.accepted", "body.error.code"}

    def __init__(self, base_url, directory, noodle=None):
        super().__init__(base_url, {}, directory, noodle)
        self.history = []

    def bootstrap(self, variant):
        requests = [request("cached"), request("advance", ticks=2), request("publish", value_cents=PUBLISHED_VALUE)]
        if variant == "A":
            requests.append(request("advance", ticks=3))
        requests.append(request("cached", mode="cache_only" if variant == "A" else "default"))
        self.history = [self.execute(req, phase="incident", actor="client") for req in requests]
        self.original = {"history_evidence_ids": [r["id"] for r in self.history],
                         "read_evidence_id": self.history[-1]["id"], "client_claimed_valid": True}

    def inspect_history(self):
        return copy.deepcopy(self.history)

    def inspect_request(self, request_id):
        if request_id != "display":
            raise ToolError("Only display is available")
        return copy.deepcopy(self.original)

    def run_request(self, request_id, mode=None, ticks=None, value_cents=None, assertions=None):
        if request_id not in ("policy", "clock", "origin", "cached", "advance", "invalidate", "publish"):
            raise ToolError("Unknown request_id")
        if mode is not None and (request_id != "cached" or mode not in ("default", "revalidate", "cache_only")):
            raise ToolError("mode applies only to cached and must be default, revalidate or cache_only")
        if request_id == "advance":
            if type(ticks) is not int or not 1 <= ticks <= 10:
                raise ToolError("advance requires integer ticks between 1 and 10")
        elif ticks is not None:
            raise ToolError("ticks applies only to advance")
        if request_id == "publish":
            if type(value_cents) is not int or not 0 <= value_cents <= 100000:
                raise ToolError("publish requires integer value_cents between 0 and 100000")
        elif value_cents is not None:
            raise ToolError("value_cents applies only to publish")
        return self.execute(request(request_id, mode, ticks, value_cents), assertions, actor="agent")


def check_journal(records, variant):
    """Replay actual HTTP independently of the handler, including deliberate defects."""
    now, version, value, cached = 0, 1, INITIAL_VALUE, None
    for record in records:
        req, status = record["request"], 200
        path, method = req["path"], req["method"]
        if method == "POST" and path == "/clock/advance":
            now += req["body"]["ticks"]
            expected = {"now": now}
        elif method == "PUT" and path == ORIGIN:
            version, value = version + 1, req["body"]["value_cents"]
            expected = {"id": ITEM, "version": version, "value_cents": value, "now": now}
        elif method == "POST" and path == CACHE + "/invalidate":
            if variant != "B":
                cached = None
            expected = {"accepted": True, "now": now}
        elif path == "/cache/policy":
            expected = policy(variant)
        elif path == "/clock":
            expected = {"now": now}
        elif path == ORIGIN:
            expected = {"id": ITEM, "version": version, "value_cents": value, "now": now}
        else:
            mode = parse_qs(urlsplit(path).query)["mode"][0]
            cache_status = "cache_only" if mode == "cache_only" else "hit"
            if mode != "cache_only" and (mode == "revalidate" or cached is None or now - cached["cached_at"] >= TTL):
                cached = {"version": version, "value_cents": value, "cached_at": now}
                cache_status = "revalidated" if mode == "revalidate" else "miss"
            if cached is None:
                status, expected = 404, {"error": {"code": "cache_empty"}}
            else:
                expected = cache_body(cached, now, cache_status)
        if record["response"]["status"] != status or not json_equal(record["response"]["body"], expected):
            raise InfrastructureError("Cache HTTP journal does not match the controlled fixture")
    return {"now": now, "version": version, "value_cents": value, "cache": cached}


from .cache_freshness_evaluation import evaluate, validate_submission


class CacheSession(Session):
    task_name = "cache_freshness"
    validate_submission = staticmethod(validate_submission)
    evaluate = staticmethod(evaluate)

    def create_adapter(self, noodle):
        self.adapter = CacheAdapter(self.base_url, self.output / "evidence", noodle)
        self.adapter.bootstrap(self.variant)
        self.controls["incident"] = self.check_control("incident")
        return self.adapter

    def check_control(self, stage):
        observations = {}
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            for key in ("policy", "clock", "origin", "cached"):
                req = request(key, mode="cache_only" if key == "cached" else None)
                try:
                    response = opener.open(self.base_url + req["path"], timeout=5)
                except urllib.error.HTTPError as exc:
                    response = exc
                with response:
                    observations[key] = {"status": response.status, "body": strict_json(response.read())}
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise InfrastructureError("Private cache HTTP control failed") from exc
        checked = 0
        expected = {"now": 0, "version": 1, "value_cents": INITIAL_VALUE, "cache": None}
        if stage != "before" and self.adapter:
            if self.adapter.attempts + self.adapter.setup_attempts != len(self.adapter.records):
                return {"observations": observations, "oracle_checked": False, "reason": "Partial HTTP request"}
            expected = check_journal(self.adapter.records, self.variant)
            checked = len(self.adapter.records)
        wanted = {"policy": {"status": 200, "body": policy(self.variant)},
                  "clock": {"status": 200, "body": {"now": expected["now"]}},
                  "origin": {"status": 200, "body": {"id": ITEM, **{k: expected[k] for k in ("now", "version", "value_cents")}}},
                  "cached": {"status": 404, "body": {"error": {"code": "cache_empty"}}} if expected["cache"] is None else
                  {"status": 200, "body": cache_body(expected["cache"], expected["now"], "cache_only")}}
        if not json_equal(observations, wanted):
            raise InfrastructureError("Cache controls disagree with the actual HTTP journal")
        return {"observations": observations, "state": expected, "oracle_checked": True, "records_checked": checked}
