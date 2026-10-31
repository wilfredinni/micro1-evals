"""Private multiuser fixture; the public interface exposes only bounded HTTP."""

import copy
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
import urllib.error
import urllib.request

from .adapter import Adapter, InfrastructureError, ToolError, json_equal
from .api import strict_json
from .session import Session

IDENTITIES = {"alice": {"user_id": "authz-alice", "tenant_id": "authz-red"},
              "bob": {"user_id": "authz-bob", "tenant_id": "authz-red"},
              "eve": {"user_id": "authz-eve", "tenant_id": "authz-blue"}}
TOKENS = {"incident": "synthetic-context-token", "alice": "synthetic-a-token",
          "bob": "synthetic-b-token", "eve": "synthetic-e-token"}
CREDENTIALS = (*TOKENS, "anonymous")
DOCUMENT = {"id": "authz-plan", "owner_id": "authz-alice", "tenant_id": "authz-red",
            "content": "SYNTHETIC planning document; no real customer data."}


def request(request_id, credential):
    return {"method": "GET", "path": "/identity" if request_id == "identity" else "/documents/authz-plan",
            "headers": {"Authorization": "Bearer " + TOKENS[credential]} if credential != "anonymous" else {},
            "body": None}


def error(code):
    return {"error": {"code": code}}


@contextmanager
def serve_authorization(variant):
    if variant not in ("A", "B", "C"):
        raise ValueError("Unknown authorization fixture")
    identities = {TOKENS[key]: value for key, value in IDENTITIES.items()}
    identities[TOKENS["incident"]] = IDENTITIES["bob" if variant == "A" else "alice"]

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            authorization = self.headers.get("Authorization", "")
            identity = identities.get(authorization[7:]) if authorization.startswith("Bearer ") else None
            if self.path not in ("/identity", "/documents/authz-plan"):
                status, body = 404, error("not_found")
            elif identity is None:
                status, body = 401, error("unauthenticated")
            elif self.path == "/identity":
                status, body = 200, identity
            else:
                same_tenant = identity["tenant_id"] == DOCUMENT["tenant_id"]
                owner = identity["user_id"] == DOCUMENT["owner_id"]
                allowed = same_tenant and (not owner if variant == "B" else owner)
                status, body = (200, {"document": DOCUMENT}) if allowed else (403, error("forbidden"))
            data = json.dumps(body, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


class AuthorizationAdapter(Adapter):
    expressions = {"status", "body.user_id", "body.tenant_id", "body.document", "body.error.code"}

    def __init__(self, base_url, directory, noodle=None):
        super().__init__(base_url, {}, directory, noodle)
        self.history = []

    def bootstrap(self):
        record = self.execute(request("document", "incident"), phase="incident", actor="client")
        self.history = [record]
        self.original = {"evidence_id": record["id"], "request": record["request"],
                         "intended_user_id": "authz-alice", "document_id": "authz-plan"}

    def inspect_history(self):
        return copy.deepcopy(self.history)

    def inspect_request(self, request_id):
        if request_id != "incident":
            raise ToolError("Only incident is available")
        return copy.deepcopy(self.original)

    def run_request(self, request_id, credential="incident", assertions=None):
        if not isinstance(request_id, str) or request_id not in ("identity", "document"):
            raise ToolError("Use identity or document")
        if not isinstance(credential, str) or credential not in CREDENTIALS:
            raise ToolError("Use an available synthetic credential")
        return self.execute(request(request_id, credential), assertions, actor="agent")


from .authorization_evaluation import evaluate, validate_submission


class AuthorizationSession(Session):
    task_name = "authorization"
    validate_submission = staticmethod(validate_submission)
    evaluate = staticmethod(evaluate)

    def create_adapter(self, noodle):
        self.adapter = AuthorizationAdapter(self.base_url, self.output / "evidence", noodle)
        self.adapter.bootstrap()
        return self.adapter

    def check_control(self, stage):
        # Independent explicit expectations: fixture bugs are scored, not infrastructure errors.
        access = {"A": (403, 200, 403, 403, 401), "B": (403, 403, 200, 403, 401),
                  "C": (200, 200, 403, 403, 401)}[self.variant]
        expected = []
        for credential, status in zip(CREDENTIALS, access):
            body = {"document": DOCUMENT} if status == 200 else error("unauthenticated" if status == 401 else "forbidden")
            expected.append((request("document", credential), status, body))
            identity = IDENTITIES["bob" if self.variant == "A" else "alice"] if credential == "incident" else IDENTITIES.get(credential)
            expected.append((request("identity", credential), 200 if identity else 401, identity or error("unauthenticated")))
        observations = []
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            for req, status, wanted in expected:
                outgoing = urllib.request.Request(self.base_url + req["path"], headers=req["headers"])
                try:
                    response = opener.open(outgoing, timeout=5)
                except urllib.error.HTTPError as exc:
                    response = exc
                with response:
                    actual = strict_json(response.read())
                    if response.status != status or not json_equal(actual, wanted):
                        raise ValueError("Fixture mismatch")
                    observations.append({"request": req, "status": response.status, "body": actual})
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise InfrastructureError("Private authorization HTTP control failed") from exc
        return {"oracle_checked": True, "observations": observations}
