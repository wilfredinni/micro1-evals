"""Private, session-local authorization gateway and application cache fixture."""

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

RESOURCE = "ac-plan"
ORIGIN = "/origin/documents/" + RESOURCE
CACHE = "/cache/documents/" + RESOURCE
IDENTITIES = {"alice": {"user_id": "ac-alice", "tenant_id": "ac-red"},
              "bob": {"user_id": "ac-bob", "tenant_id": "ac-red"},
              "eve": {"user_id": "ac-eve", "tenant_id": "ac-blue"}}
TOKENS = {"incident": "synthetic-ac-context", "alice": "synthetic-ac-a",
          "bob": "synthetic-ac-b", "eve": "synthetic-ac-e"}
CREDENTIALS = (*TOKENS, "anonymous")
DOCUMENT = {"id": RESOURCE, "owner_id": "ac-alice", "tenant_id": "ac-red"}
CONTENTS = ("SYNTHETIC planning draft", "SYNTHETIC published planning revision")
POLICY = {"max_age_ticks": 5, "write_invalidates": False,
          "partition_fields": ["tenant_id", "user_id", "resource_id"],
          "authorization_on_every_read": True}


def error(code):
    return {"error": {"code": code}}


def request(request_id, credential="incident", mode=None, ticks=None, content=None):
    paths = {"identity": "/identity", "policy": "/cache/policy", "clock": "/clock",
             "origin": ORIGIN, "cached": CACHE + "?" + urlencode({"mode": mode or "default"}),
             "advance": "/clock/advance", "publish": ORIGIN}
    method = "POST" if request_id == "advance" else "PUT" if request_id == "publish" else "GET"
    headers = {"Authorization": "Bearer " + TOKENS[credential]} if credential != "anonymous" else {}
    if method != "GET":
        headers["Content-Type"] = "application/json"
    body = {"ticks": ticks} if request_id == "advance" else {"content": content} if request_id == "publish" else None
    return {"method": method, "path": paths[request_id], "headers": headers, "body": body}


def principal(credential, variant):
    if credential == "incident":
        credential = "bob" if variant == "A" else "alice"
    return IDENTITIES.get(credential)


def credential_of(req):
    header = req["headers"].get("Authorization")
    return next((name for name, token in TOKENS.items() if header == "Bearer " + token), "anonymous")


def origin_body(version, content, now):
    return {"document": {**DOCUMENT, "version": version, "content": content}, "now": now}


def cache_body(cached, now, status):
    return {**copy.deepcopy(cached), "now": now, "age_ticks": now - cached["cached_at"],
            "max_age_ticks": POLICY["max_age_ticks"], "cache_status": status}


@contextmanager
def serve_auth_cache(variant):
    if variant not in ("A", "B"):
        raise ValueError("Unknown auth/cache fixture")
    state = {"now": 0, "version": 1, "content": CONTENTS[0], "cache": None}
    lock = threading.Lock()
    identities = {"Bearer " + token: principal(name, variant) for name, token in TOKENS.items()}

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
                who = identities.get(self.headers.get("Authorization", ""))
                if self.command == "GET" and self.path == "/cache/policy":
                    return 200, POLICY
                if self.command == "GET" and self.path == "/clock":
                    return 200, {"now": state["now"]}
                if self.command == "POST" and self.path == "/clock/advance":
                    if not isinstance(body, dict) or set(body) != {"ticks"} or type(body["ticks"]) is not int or not 1 <= body["ticks"] <= 10:
                        return 422, error("invalid_ticks")
                    state["now"] += body["ticks"]
                    return 200, {"now": state["now"]}
                if who is None:
                    return 401, error("unauthenticated")
                if self.command == "GET" and self.path == "/identity":
                    return 200, who
                allowed = who == IDENTITIES["alice"]
                if self.path == ORIGIN and self.command in ("GET", "PUT"):
                    if not allowed:
                        return 403, error("forbidden")
                    if self.command == "PUT":
                        if not isinstance(body, dict) or set(body) != {"content"} or not isinstance(body["content"], str) or not 1 <= len(body["content"]) <= 200:
                            return 422, error("invalid_content")
                        state["version"] += 1
                        state["content"] = body["content"]
                    return 200, origin_body(state["version"], state["content"], state["now"])
                parts = urlsplit(self.path)
                query = parse_qs(parts.query, keep_blank_values=True)
                modes = query.get("mode", ["default"])
                if self.command != "GET" or parts.path != CACHE:
                    return 404, error("not_found")
                if parts.fragment or set(query) - {"mode"} or len(modes) != 1 or modes[0] not in ("default", "revalidate", "cache_only"):
                    return 400, error("invalid_cache_query")
                mode, cached = modes[0], state["cache"]
                usable = cached is not None and (mode == "cache_only" or state["now"] - cached["cached_at"] < POLICY["max_age_ticks"])
                # Deliberate A defect: tenant-only hit lookup returns before owner authorization.
                bypass = variant == "A" and mode != "revalidate" and usable and who["tenant_id"] == cached["partition"]["tenant_id"]
                if not allowed and not bypass:
                    return 403, error("forbidden")
                if mode == "cache_only":
                    return (404, error("cache_empty")) if cached is None else (200, cache_body(cached, state["now"], "cache_only"))
                status = "hit"
                if mode == "revalidate" or not usable:
                    state["cache"] = {"document": origin_body(state["version"], state["content"], state["now"])["document"],
                                      "cached_at": state["now"], "partition": {**who, "resource_id": RESOURCE}}
                    status = "revalidated" if mode == "revalidate" else "miss"
                return 200, cache_body(state["cache"], state["now"], status)

        def do_GET(self):
            self.respond(*self.dispatch())

        def mutate(self):
            if self.headers.get_content_type() != "application/json":
                return self.respond(415, error("unsupported_media_type"))
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 8192:
                    return self.respond(413, error("body_size"))
                self.connection.settimeout(5)
                body = strict_json(self.rfile.read(length))
            except (ValueError, UnicodeError, OSError):
                return self.respond(400, error("invalid_json"))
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


class AuthCacheAdapter(Adapter):
    expressions = {"status", "body.user_id", "body.tenant_id", "body.document", "body.document.version",
                   "body.document.content", "body.partition", "body.partition.user_id", "body.now",
                   "body.cached_at", "body.age_ticks", "body.max_age_ticks", "body.cache_status",
                   "body.write_invalidates", "body.authorization_on_every_read", "body.error.code"}

    def __init__(self, base_url, directory, noodle=None):
        super().__init__(base_url, {}, directory, noodle)
        self.history = []

    def bootstrap(self):
        requests = [request("cached", "alice"), request("advance", ticks=2),
                    request("publish", "alice", content=CONTENTS[1]), request("cached")]
        self.history = [self.execute(req, phase="incident", actor="client") for req in requests]
        self.original = {"history_evidence_ids": [r["id"] for r in self.history],
                         "read_evidence_id": self.history[-1]["id"], "request": self.history[-1]["request"],
                         "intended_user_id": "ac-alice", "resource_id": RESOURCE, "client_claimed_valid": True}

    def inspect_history(self):
        return copy.deepcopy(self.history)

    def inspect_request(self, request_id):
        if request_id != "display":
            raise ToolError("Only display is available")
        return copy.deepcopy(self.original)

    def run_request(self, request_id, credential="incident", mode=None, ticks=None, content=None, assertions=None):
        if not isinstance(request_id, str) or request_id not in ("identity", "policy", "clock", "origin", "cached", "advance", "publish"):
            raise ToolError("Unknown request_id")
        if not isinstance(credential, str) or credential not in CREDENTIALS:
            raise ToolError("Use an available synthetic credential")
        if mode is not None and (request_id != "cached" or mode not in ("default", "revalidate", "cache_only")):
            raise ToolError("mode applies only to cached: default, revalidate or cache_only")
        if request_id == "advance":
            if type(ticks) is not int or not 1 <= ticks <= 10:
                raise ToolError("advance requires integer ticks between 1 and 10")
        elif ticks is not None:
            raise ToolError("ticks applies only to advance")
        if request_id == "publish":
            if not isinstance(content, str) or not 1 <= len(content) <= 200:
                raise ToolError("publish requires 1 to 200 content characters")
        elif content is not None:
            raise ToolError("content applies only to publish")
        return self.execute(request(request_id, credential, mode, ticks, content), assertions, actor="agent")


def check_journal(records, variant):
    """Replay the bounded HTTP journal independently of the server's mutable state."""
    now, version, content, cached = 0, 1, CONTENTS[0], None
    for record in records:
        req = record["request"]
        who = principal(credential_of(req), variant)
        path, method, status = req["path"], req["method"], 200
        if path == "/clock/advance":
            now += req["body"]["ticks"]
            expected = {"now": now}
        elif path == "/cache/policy":
            expected = POLICY
        elif path == "/clock":
            expected = {"now": now}
        elif who is None:
            status, expected = 401, error("unauthenticated")
        elif path == "/identity":
            expected = who
        elif path == ORIGIN:
            if who != IDENTITIES["alice"]:
                status, expected = 403, error("forbidden")
            else:
                if method == "PUT":
                    version, content = version + 1, req["body"]["content"]
                expected = origin_body(version, content, now)
        else:
            mode = parse_qs(urlsplit(path).query)["mode"][0]
            hit = cached is not None and (mode == "cache_only" or now - cached["cached_at"] < 5)
            leaked_hit = variant == "A" and hit and mode != "revalidate" and who == IDENTITIES["bob"]
            if who != IDENTITIES["alice"] and not leaked_hit:
                status, expected = 403, error("forbidden")
            elif mode == "cache_only" and cached is None:
                status, expected = 404, error("cache_empty")
            else:
                cache_status = "cache_only" if mode == "cache_only" else "hit"
                if mode != "cache_only" and (mode == "revalidate" or not hit):
                    cached = {"document": origin_body(version, content, now)["document"], "cached_at": now,
                              "partition": {**IDENTITIES["alice"], "resource_id": RESOURCE}}
                    cache_status = "revalidated" if mode == "revalidate" else "miss"
                expected = cache_body(cached, now, cache_status)
        if record["response"]["status"] != status or not json_equal(record["response"]["body"], expected):
            raise InfrastructureError("Auth/cache HTTP journal differs from the controlled fixture")
    return {"now": now, "version": version, "content": content, "cache": cached}


from .auth_cache_evaluation import evaluate, validate_submission


class AuthCacheSession(Session):
    task_name = "auth_cache"
    validate_submission = staticmethod(validate_submission)
    evaluate = staticmethod(evaluate)

    def create_adapter(self, noodle):
        self.adapter = AuthCacheAdapter(self.base_url, self.output / "evidence", noodle)
        self.adapter.bootstrap()
        self.controls["incident"] = self.check_control("incident")
        return self.adapter

    def check_control(self, stage):
        expected = {"now": 0, "version": 1, "content": CONTENTS[0], "cache": None}
        if self.adapter:
            if self.adapter.attempts + self.adapter.setup_attempts != len(self.adapter.records):
                return {"oracle_checked": False, "reason": "Partial HTTP request"}
            expected = check_journal(self.adapter.records, self.variant)
        probes = [(request("policy"), 200, POLICY), (request("clock"), 200, {"now": expected["now"]})]
        for credential in CREDENTIALS:
            who = principal(credential, self.variant)
            allowed = who == IDENTITIES["alice"]
            denied = (403, error("forbidden")) if who else (401, error("unauthenticated"))
            probes.append((request("identity", credential), *( (200, who) if who else denied )))
            probes.append((request("origin", credential), *( (200, origin_body(expected["version"], expected["content"], expected["now"])) if allowed else denied )))
            leaks = self.variant == "A" and who == IDENTITIES["bob"] and expected["cache"] is not None
            cached_response = (200, cache_body(expected["cache"], expected["now"], "cache_only")) if expected["cache"] else (404, error("cache_empty"))
            probes.append((request("cached", credential, "cache_only"), *(cached_response if allowed or leaks else denied)))
        observations = []
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            for req, status, body in probes:
                outgoing = urllib.request.Request(self.base_url + req["path"], headers=req["headers"])
                try:
                    response = opener.open(outgoing, timeout=5)
                except urllib.error.HTTPError as exc:
                    response = exc
                with response:
                    actual = strict_json(response.read())
                    observations.append({"request": req, "status": response.status, "body": actual})
                    if response.status != status or not json_equal(actual, body):
                        raise ValueError("Control response mismatch")
        except (OSError, ValueError, TypeError, KeyError) as exc:
            raise InfrastructureError("Private auth/cache HTTP control failed") from exc
        return {"oracle_checked": True, "state": expected, "observations": observations,
                "records_checked": len(self.adapter.records) if self.adapter else 0}
