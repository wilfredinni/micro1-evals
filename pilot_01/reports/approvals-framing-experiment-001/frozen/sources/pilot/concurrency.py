"""Private controlled shipping API and adapter; no fixture internals reach the agent."""

import copy
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import threading
import urllib.request

from .adapter import Adapter, InfrastructureError, ToolError, json_equal
from .api import strict_json
from .session import Session

RESOURCE = "/orders/order-001/shipping"
INITIAL = {"shipping_city": "Madrid", "delivery_note": "Sin instrucciones"}
TARGET = {"shipping_city": "Bilbao", "delivery_note": "Dejar en portería"}
ETAG_PATTERN = r'"[!\x23-\x7e]{1,80}"'


def strong_etag(value):
    return isinstance(value, str) and re.fullmatch(ETAG_PATTERN, value) is not None


def valid_body(body):
    return (isinstance(body, dict) and set(body) == set(INITIAL)
            and isinstance(body["shipping_city"], str) and 1 <= len(body["shipping_city"]) <= 120
            and isinstance(body["delivery_note"], str) and len(body["delivery_note"]) <= 256)


def response_etag(record):
    return next((v for k, v in record["response"]["headers"].items() if k.lower() == "etag"), None)


def observed(record):
    body = record["response"]["body"]
    return {"etag": response_etag(record), **{k: body[k] for k in ("version", "shipping_city", "delivery_note")}}


def request(method="GET", body=None, etag=None):
    headers = {} if method == "GET" else {"Content-Type": "application/json", "If-Match": etag}
    return {"method": method, "path": RESOURCE, "headers": headers, "body": copy.deepcopy(body)}


class ShippingStore:
    def __init__(self, defective=False):
        self.version = 1
        self.body = copy.deepcopy(INITIAL)
        self.defective = defective
        self.lock = threading.Lock()

    def _snapshot(self):
        return 200, {"id": "order-001", "version": self.version, **self.body}, f'"ship-{self.version}"'

    def get(self):
        with self.lock:
            return self._snapshot()

    def put(self, etag, body):
        # Comparing and committing under one lock prevents a check/write race.
        with self.lock:
            current = self._snapshot()[2]
            if not valid_body(body):
                return 422, {"error": {"code": "invalid_body"}}, current
            if not strong_etag(etag):
                return 400, {"error": {"code": "invalid_if_match"}}, current
            if etag != current and not self.defective:
                return 412, {"error": {"code": "version_conflict", "provided_etag": etag, "current_etag": current}}, current
            self.body = copy.deepcopy(body)
            self.version += 1
            return self._snapshot()


@contextmanager
def serve_shipping(variant):
    store = ShippingStore(defective=variant == "B")

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def respond(self, status, body, etag=None):
            data = json.dumps(body, ensure_ascii=False, allow_nan=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            if etag is not None:
                self.send_header("ETag", etag)
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def do_GET(self):
            if self.path != RESOURCE:
                return self.respond(404, {"error": {"code": "not_found"}})
            self.respond(*store.get())

        def do_PUT(self):
            if self.path != RESOURCE:
                return self.respond(404, {"error": {"code": "not_found"}})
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
            self.respond(*store.put(self.headers.get("If-Match"), body))

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


class ShippingAdapter(Adapter):
    expressions = {"status", "headers.etag", "body.version", "body.shipping_city", "body.delivery_note", "body.error.code"}

    def __init__(self, base_url, directory, noodle=None):
        super().__init__(base_url, INITIAL, directory, noodle)
        self.history = []
        self.latest_b_read = None

    def event(self, req, actor, phase, source_read_id=None, assertions=None):
        record = self.execute(req, assertions, phase=phase, actor=actor, source_read_id=source_read_id)
        if phase == "incident":
            self.history.append(record)
        if actor == "B" and req["method"] == "GET":
            self.latest_b_read = record
        return record

    def bootstrap(self, variant):
        first_b = self.event(request(), "B", "incident")
        first_a = self.event(request(), "A", "incident")
        self.event(request("PUT", {**INITIAL, "shipping_city": "Sevilla"}, response_etag(first_a)), "A", "incident", first_a["id"])
        second_a = self.event(request(), "A", "incident")
        self.event(request("PUT", {**INITIAL, "shipping_city": "Bilbao"}, response_etag(second_a)), "A", "incident", second_a["id"])
        if variant == "A":
            self.event(request(), "B", "incident")
        original = request("PUT", {**INITIAL, "delivery_note": TARGET["delivery_note"]}, response_etag(first_b))
        result = self.event(original, "B", "incident", first_b["id"])
        self.original = {"request": original, "actor": "B", "source_read_id": first_b["id"], "evidence_id": result["id"]}

    def inspect_history(self):
        return copy.deepcopy(self.history)

    def inspect_request(self, request_id):
        if request_id != "update_b":
            raise ToolError("Only update_b is available")
        return copy.deepcopy(self.original)

    def run_request(self, request_id, if_match_override=None, body_override=None, assertions=None):
        if request_id == "resource":
            if if_match_override is not None or body_override is not None:
                raise ToolError("GET does not accept overrides")
            return self.event(request(), "B", "agent", assertions=assertions)
        if request_id != "update_b":
            raise ToolError("Use resource or update_b")
        req = copy.deepcopy(self.original["request"])
        if if_match_override is not None:
            if not strong_etag(if_match_override):
                raise ToolError("if_match_override must be an exact strong ETag, including quotes")
            req["headers"]["If-Match"] = if_match_override
        if body_override is not None:
            if not isinstance(body_override, dict):
                raise ToolError("body_override must be an object")
            req["body"] = copy.deepcopy(body_override)
        source = self.latest_b_read["id"] if if_match_override is not None or body_override is not None else self.original["source_read_id"]
        return self.event(req, "B", "agent", source, assertions)


def check_journal(records, defective):
    """Independent state transition check over actual HTTP records, not server memory."""
    version, body = 1, copy.deepcopy(INITIAL)
    for record in records:
        req = record["request"]
        etag = f'"ship-{version}"'
        status, expected = 200, {"id": "order-001", "version": version, **body}
        if req["method"] == "PUT":
            supplied = req["headers"].get("If-Match")
            if not valid_body(req["body"]):
                status, expected = 422, {"error": {"code": "invalid_body"}}
            elif not strong_etag(supplied):
                status, expected = 400, {"error": {"code": "invalid_if_match"}}
            elif supplied != etag and not defective:
                status, expected = 412, {"error": {"code": "version_conflict", "provided_etag": supplied, "current_etag": etag}}
            else:
                version += 1
                body = copy.deepcopy(req["body"])
                etag = f'"ship-{version}"'
                expected = {"id": "order-001", "version": version, **body}
        if record["response"]["status"] != status or not json_equal(record["response"]["body"], expected) or response_etag(record) != etag:
            raise InfrastructureError("HTTP journal did not match the controlled concurrency fixture")
    return {"etag": f'"ship-{version}"', "version": version, **body}


# Kept below the transport definitions to avoid putting scoring in tool outputs.
from .concurrency_evaluation import evaluate, validate_submission


class ShippingSession(Session):
    task_name = "concurrency"
    validate_submission = staticmethod(validate_submission)
    evaluate = staticmethod(evaluate)

    def create_adapter(self, noodle):
        self.adapter = ShippingAdapter(self.base_url, self.output / "evidence", noodle)
        self.adapter.bootstrap(self.variant)
        self.controls["incident"] = self.check_control("incident")
        return self.adapter

    def check_control(self, stage):
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with opener.open(self.base_url + RESOURCE, timeout=5) as response:
                body = strict_json(response.read())
                if response.status != 200 or body.get("id") != "order-001":
                    raise ValueError("Invalid control snapshot")
                actual = {"etag": response.headers.get("ETag"), **{k: body[k] for k in ("version", "shipping_city", "delivery_note")}}
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise InfrastructureError("Private shipping HTTP control failed") from exc
        expected = {"etag": '"ship-1"', "version": 1, **INITIAL}
        checked = 0
        if stage != "before" and self.adapter:
            if self.adapter.attempts + self.adapter.setup_attempts != len(self.adapter.records):
                return {"state": actual, "oracle_checked": False, "reason": "Partial request; commit state must not be inferred from interruption"}
            expected = check_journal(self.adapter.records, self.variant == "B")
            checked = len(self.adapter.records)
        if not json_equal(actual, expected):
            raise InfrastructureError("Private shipping state did not match the HTTP journal")
        return {"state": actual, "oracle_checked": True, "records_checked": checked}
