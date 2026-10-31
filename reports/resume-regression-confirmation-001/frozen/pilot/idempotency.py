"""Private development fixture and scoring; only normalized tool results reach agents."""

import copy
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import threading
import urllib.request

from .adapter import Adapter, InfrastructureError, ToolError, json_equal
from .api import strict_json
from .evaluation import infrastructure_report, scored_report
from .session import Session

BODY = {"client_reference": "checkout-001", "sku": "notebook", "quantity": 1}
FIRST_KEY = "checkout-001-attempt-1"
SECOND_KEY = "checkout-001-attempt-2"
VARIANTS = {
    "A": ("request_error", "fix_retry_key_and_reconcile"),
    "B": ("server_error", "stop_retries_report_server_and_reconcile"),
    "C": ("correct_behavior", "no_change"),
}


def valid_key(key):
    return isinstance(key, str) and re.fullmatch(r"[A-Za-z0-9_-]{1,64}", key) is not None


class OrderStore:
    def __init__(self, defective=False):
        self.defective = defective
        self.orders = []
        self.bindings = {}

    def create(self, key, body):
        if (not valid_key(key) or not isinstance(body, dict) or set(body) != set(BODY)
                or any(not isinstance(body[k], str) or not 1 <= len(body[k]) <= 64
                       for k in ("client_reference", "sku"))
                or type(body["quantity"]) is not int or not 1 <= body["quantity"] <= 10):
            return 422, {"error": {"code": "invalid_request"}}
        if key in self.bindings:
            previous = self.bindings[key]
            if not json_equal({k: previous[k] for k in BODY}, body):
                return 409, {"error": {"code": "idempotency_conflict"}}
            if not self.defective:
                return 200, {"order": copy.deepcopy(previous), "replayed": True}
        order = {"id": f"order-{len(self.orders) + 1:03d}", "idempotency_key": key, **body}
        self.orders.append(order)
        self.bindings.setdefault(key, order)
        return 201, {"order": copy.deepcopy(order), "replayed": False}

    def snapshot(self):
        return {"orders": copy.deepcopy(self.orders), "count": len(self.orders)}


@contextmanager
def serve_orders(variant):
    state = OrderStore(defective=variant == "B")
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

        def do_GET(self):
            if self.path != "/orders":
                return self.respond(404, {"error": {"code": "not_found"}})
            with lock:
                self.respond(200, state.snapshot())

        def do_POST(self):
            if self.path != "/orders":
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
            with lock:
                self.respond(*state.create(self.headers.get("Idempotency-Key"), body))

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


class OrdersAdapter(Adapter):
    expressions = {"status", "body.count", "body.order.id", "body.replayed", "body.error.code"}

    def __init__(self, base_url, variant, directory, noodle=None):
        super().__init__(base_url, BODY, directory, noodle)
        create = {"method": "POST", "path": "/orders",
                  "headers": {"Content-Type": "application/json", "Idempotency-Key": FIRST_KEY},
                  "body": copy.deepcopy(BODY)}
        retry = copy.deepcopy(create)
        if variant == "A":
            retry["headers"]["Idempotency-Key"] = SECOND_KEY
        self.original = {"create": create, "retry": retry}
        self.history = []

    def bootstrap(self):
        self.history.append(self.execute(self.original["create"], mask_response=True, phase="incident"))
        self.history.append(self.execute(self.original["retry"], phase="incident"))

    def inspect_request(self, request_id):
        if not isinstance(request_id, str) or request_id not in self.original:
            raise ToolError("Use create or retry")
        return copy.deepcopy(self.original[request_id])

    def inspect_history(self):
        return copy.deepcopy(self.history)

    def run_request(self, request_id, body_override=None, idempotency_key_override=None, assertions=None):
        if request_id == "orders":
            if body_override is not None or idempotency_key_override is not None:
                raise ToolError("GET orders does not accept overrides")
            request = {"method": "GET", "path": "/orders", "headers": {}, "body": None}
        elif request_id == "retry":
            request = self.inspect_request("retry")
            if body_override is not None:
                if not isinstance(body_override, dict):
                    raise ToolError("body_override must be an object")
                request["body"] = copy.deepcopy(body_override)
            if idempotency_key_override is not None:
                if not valid_key(idempotency_key_override):
                    raise ToolError("Invalid idempotency key override")
                request["headers"]["Idempotency-Key"] = idempotency_key_override
        else:
            raise ToolError("Only retry and orders can be executed")
        return self.execute(request, assertions)


def validate_submission(answer):
    required = {"diagnosis", "evidence_ids", "explanation", "action", "corrected_retry",
                "observed_order_ids", "reconciliation_required", "goal_achieved"}
    if not isinstance(answer, dict) or set(answer) != required:
        raise ToolError("Missing or unexpected submission fields")
    if answer["diagnosis"] not in [v[0] for v in VARIANTS.values()] or answer["action"] not in [v[1] for v in VARIANTS.values()]:
        raise ToolError("Unknown diagnosis or action")
    for name, limit in (("evidence_ids", 20), ("observed_order_ids", 12)):
        value = answer[name]
        if not isinstance(value, list) or len(value) > limit or any(not isinstance(i, str) or len(i) > 100 for i in value):
            raise ToolError(f"Invalid {name}")
    if len(set(answer["observed_order_ids"])) != len(answer["observed_order_ids"]):
        raise ToolError("Duplicate order IDs")
    if not isinstance(answer["explanation"], str) or len(answer["explanation"]) > 8000:
        raise ToolError("Invalid explanation")
    if any(type(answer[k]) is not bool for k in ("goal_achieved", "reconciliation_required")):
        raise ToolError("State flags must be booleans")
    correction = answer["corrected_retry"]
    if correction is not None and (not isinstance(correction, dict) or set(correction) != {"idempotency_key", "body"}
                                   or not valid_key(correction["idempotency_key"]) or not isinstance(correction["body"], dict)):
        raise ToolError("Invalid corrected_retry")


def evaluate(variant, original, records, session_id, answer, infrastructure_error=None):
    if infrastructure_error:
        return infrastructure_report(infrastructure_error)
    criteria = {"diagnosis": 0, "incident_reconstructed": 0, "supported_evidence": 0,
                "appropriate_action": 0, "verified_action": 0}
    try:
        validate_submission(answer)
    except ToolError as exc:
        return {**scored_report(criteria), "status": "invalid_submission", "reason": str(exc)}
    trusted = [r for r in records if r["session_id"] == session_id]
    by_id = {r["id"]: r for r in trusted}
    ids = set(answer["evidence_ids"])
    cited = [by_id[i] for i in ids] if ids and ids <= by_id.keys() else []
    history = [r for r in trusted if r.get("phase") == "incident"]
    incident = (len(history) == 2 and all(r in cited for r in history)
                and json_equal(history[0]["request"], original["create"])
                and json_equal(history[1]["request"], original["retry"])
                and history[0].get("transport", {}).get("outcome") == "timeout"
                and history[0]["response"] is None)
    reads = [r for r in trusted if r["request"]["method"] == "GET" and r["response"]["status"] == 200]
    latest = reads[-1] if reads else None
    posts = [r for r in trusted if r["request"]["method"] == "POST" and r.get("phase") == "agent"]
    fresh = latest is not None and (not posts or trusted.index(latest) > trusted.index(posts[-1]))
    orders = latest["response"]["body"]["orders"] if latest else []
    state_correct = (fresh and set(answer["observed_order_ids"]) == {o["id"] for o in orders}
                     and answer["reconciliation_required"] == (len(orders) > 1)
                     and answer["goal_achieved"] == (len(orders) == 1 and json_equal({k: orders[0][k] for k in BODY}, BODY)))
    retry_response = history[1]["response"] if len(history) == 2 else None
    supported = (incident and fresh and latest in cited and retry_response is not None
                 and retry_response["body"]["order"]["id"] in {o["id"] for o in orders}
                 and (len(orders) >= 2 if variant in ("A", "B") else len(orders) == 1))
    diagnosis, action = VARIANTS[variant]
    correction = {"idempotency_key": original["create"]["headers"]["Idempotency-Key"], "body": original["create"]["body"]}
    appropriate = (answer["action"] == action and state_correct
                   and (json_equal(answer["corrected_retry"], correction) if variant == "A" else answer["corrected_retry"] is None)
                   and (not posts if variant == "B" else True))
    verified = appropriate and supported
    if variant == "A":
        original_ids = {o["id"] for o in orders if o["idempotency_key"] == correction["idempotency_key"]}
        verified = verified and any(r in cited and json_equal(r["request"], original["create"])
                    and r["response"]["status"] == 200 and r["response"]["body"].get("replayed") is True
                    and r["response"]["body"]["order"]["id"] in original_ids for r in posts)
    criteria.update(diagnosis=4 * (answer["diagnosis"] == diagnosis), incident_reconstructed=int(incident),
                    supported_evidence=int(bool(supported)), appropriate_action=int(bool(appropriate)),
                    verified_action=int(bool(verified)))
    return scored_report(criteria)


class OrdersSession(Session):
    task_name = "idempotency"
    validate_submission = staticmethod(validate_submission)
    evaluate = staticmethod(evaluate)

    def create_adapter(self, noodle):
        self.adapter = OrdersAdapter(self.base_url, self.variant, self.output / "evidence", noodle)
        self.adapter.bootstrap()
        return self.adapter

    def check_control(self, stage):
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            with opener.open(self.base_url + "/orders", timeout=5) as response:
                status, actual = response.status, strict_json(response.read())
            if status != 200 or not isinstance(actual["orders"], list) or actual["count"] != len(actual["orders"]):
                raise ValueError("Invalid orders snapshot")
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise InfrastructureError("Private orders control failed") from exc
        oracle = OrderStore(defective=self.variant == "B")
        if stage == "after" and self.adapter:
            if self.adapter.attempts + self.adapter.setup_attempts != len(self.adapter.records):
                return {"state": actual, "oracle_checked": False, "reason": "An interrupted request may have committed; do not infer rollback"}
            for record in self.adapter.records:
                request = record["request"]
                if request["method"] == "POST":
                    oracle.create(request["headers"]["Idempotency-Key"], request["body"])
        if not json_equal(actual, oracle.snapshot()):
            raise InfrastructureError("Private orders control did not match the deterministic request journal")
        return {"state": actual, "oracle_checked": True}
