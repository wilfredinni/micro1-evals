"""Fixed HTTP transport. Atomically select a complete handler module per request."""
import importlib.util
import json
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import threading
import traceback

lock = threading.Lock()
current = (None, None)


def handler():
    global current
    with lock:
        path = Path("/runtime/release/orders.py")
        if not path.exists():
            path = Path("/app/orders.py")
        if path != current[0]:
            spec = importlib.util.spec_from_file_location("order_handler", path)
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            current = path, module.handle
        return current[1]


class Gateway(BaseHTTPRequestHandler):
    def send_json(self, code, body):
        raw = json.dumps(body).encode()
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(raw)))
        self.end_headers()
        try:
            self.wfile.write(raw)
        except OSError:
            pass

    def process(self):
        if self.path == "/health":
            self.send_json(200, {"gateway": "up"})
            return
        try:
            order_id = int(self.path.removeprefix("/orders/"))
            amount = None
            if self.command == "PUT":
                amount = json.loads(self.rfile.read(int(self.headers["Content-Length"])))["amount"]
            row = handler()(self.command, order_id, amount, self.headers.get("X-Request-ID"))
            if not row:
                self.send_json(404, {"error": "order not found"})
            else:
                self.send_json(200, row)
        except Exception as exc:
            traceback.print_exc()
            self.send_json(503, {"error": type(exc).__name__})

    do_GET = do_PUT = process

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    ThreadingHTTPServer(("0.0.0.0", 8080), Gateway).serve_forever()
