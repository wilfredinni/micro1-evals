"""Restartable, stateless fixture API; never expose this source to an agent."""

import json
import threading
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer


def strict_json(text):
    def reject_constant(value):
        raise ValueError(f"Invalid JSON constant: {value}")

    def unique_keys(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("Duplicate JSON key")
            result[key] = value
        return result

    return json.loads(text, parse_constant=reject_constant, object_pairs_hook=unique_keys)


def quote(body, defective=False):
    if not isinstance(body, dict):
        return 422, {"error": {"code": "invalid_field", "field": "body"}}
    fields = {"subtotal_cents": 1_000_000, "discount_percent": 100}
    unknown = sorted(body.keys() - fields.keys())
    if unknown:
        return 422, {"error": {"code": "unknown_field", "field": unknown[0]}}
    for field, maximum in fields.items():
        value = body.get(field)
        # JSON booleans are not amounts, even though bool subclasses int in Python.
        if type(value) is not int or not 0 <= value <= maximum:
            return 422, {"error": {"code": "invalid_field", "field": field}}
    subtotal = body["subtotal_cents"]
    discount = 0 if defective else subtotal * body["discount_percent"] // 100
    return 200, {"subtotal_cents": subtotal, "discount_cents": discount,
                 "total_cents": subtotal - discount}


@contextmanager
def serve(defective=False):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def respond(self, status, body):
            data = json.dumps(body, allow_nan=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            self.wfile.write(data)

        def do_POST(self):
            if self.path != "/orders/quote":
                return self.respond(404, {"error": {"code": "not_found", "field": "path"}})
            if self.headers.get_content_type() != "application/json":
                return self.respond(415, {"error": {"code": "unsupported_media_type", "field": "content_type"}})
            try:
                length = int(self.headers.get("Content-Length", "0"))
                if not 0 < length <= 8192:
                    return self.respond(413, {"error": {"code": "body_size", "field": "body"}})
                self.connection.settimeout(5)
                body = strict_json(self.rfile.read(length))
            except (ValueError, UnicodeError, OSError):
                return self.respond(400, {"error": {"code": "invalid_json", "field": "body"}})
            self.respond(*quote(body, defective))

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()
