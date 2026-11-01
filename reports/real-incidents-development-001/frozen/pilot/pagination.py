"""Private stable event API; public tools expose only HTTP observations."""

import copy
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
from urllib.parse import parse_qs, urlencode, urlsplit
import urllib.request

from .adapter import Adapter, InfrastructureError, ToolError, json_equal
from .api import strict_json
from .session import Session

SNAPSHOT = "events-2026-09-01"
PAGE_SIZE = 3
# Ties straddle both page boundaries; IDs have no numeric continuity.
DATA = tuple({"id": key, "created_at": f"2026-09-01T09:00:0{second}Z", "kind": "payment"}
             for key, second in (("ev-k7", 0), ("ev-a9", 1), ("ev-m2", 1), ("ev-z4", 1),
                                 ("ev-b8", 2), ("ev-d3", 3), ("ev-t6", 3), ("ev-c5", 4)))
CURSORS = (None, "qR7+/=k9", "mP2%:z5")


def request(request_id, cursor=None):
    path = "/events/catalog" if request_id == "catalog" else "/events?" + urlencode(
        {"limit": PAGE_SIZE, **({"cursor": cursor} if cursor is not None else {})})
    return {"method": "GET", "path": path, "headers": {}, "body": None}


def page_cursor(req):
    """Decode HTTP query encoding, never the cursor's internal value."""
    parts = urlsplit(req["path"])
    query = parse_qs(parts.query, keep_blank_values=True)
    if (req["method"] != "GET" or parts.path != "/events" or parts.fragment
            or set(query) - {"limit", "cursor"} or query.get("limit") != [str(PAGE_SIZE)]
            or ("cursor" in query and (len(query["cursor"]) != 1 or not query["cursor"][0]))):
        raise ValueError("Invalid page request")
    return query.get("cursor", [None])[0]


def catalog():
    return {"snapshot_id": SNAPSHOT, "total_count": len(DATA),
            "entries": [{"id": r["id"], "created_at": r["created_at"]} for r in DATA]}


@contextmanager
def serve_pages(variant):
    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def do_GET(self):
            status = 200
            if self.path == "/events/catalog":
                body = catalog()
            else:
                try:
                    cursor = page_cursor({"method": "GET", "path": self.path})
                    index = CURSORS.index(cursor)
                    items = copy.deepcopy(list(DATA[index * PAGE_SIZE:(index + 1) * PAGE_SIZE]))
                    if variant == "B" and index == 1:
                        # Deliberate boundary defect: overlap and omission preserve row count.
                        items[0] = copy.deepcopy(DATA[2])
                    body = {"snapshot_id": SNAPSHOT, "total_count": len(DATA), "items": items,
                            "next_cursor": CURSORS[index + 1] if index + 1 < len(CURSORS) else None}
                except (ValueError, KeyError):
                    status, body = 400, {"error": {"code": "invalid_page_query"}}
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


class PaginationAdapter(Adapter):
    expressions = {"status", "body.snapshot_id", "body.total_count", "body.next_cursor", "body.items", "body.error.code"}

    def __init__(self, base_url, directory, noodle=None):
        super().__init__(base_url, {}, directory, noodle)
        self.history = []

    def bootstrap(self, variant):
        first = self.execute(request("page"), phase="incident", actor="exporter")
        second_cursor = None if variant == "A" else first["response"]["body"]["next_cursor"]
        second = self.execute(request("page", second_cursor), phase="incident", actor="exporter")
        third = self.execute(request("page", second["response"]["body"]["next_cursor"]), phase="incident", actor="exporter")
        self.history = [first, second, third]
        self.original = {"page_evidence_ids": [r["id"] for r in self.history],
                         "exported_ids": [item["id"] for r in self.history for item in r["response"]["body"]["items"]],
                         "client_declared_complete": True}

    def inspect_history(self):
        return copy.deepcopy(self.history)

    def inspect_request(self, request_id):
        if request_id != "export":
            raise ToolError("Only export is available")
        return copy.deepcopy(self.original)

    def run_request(self, request_id, cursor=None, assertions=None):
        if request_id not in ("page", "catalog"):
            raise ToolError("Use page or catalog")
        if cursor is not None and (not isinstance(cursor, str) or not 1 <= len(cursor) <= 160
                                   or any(ord(c) < 33 or ord(c) > 126 for c in cursor)):
            raise ToolError("cursor must be null or an exact nonempty printable ASCII token, at most 160 characters")
        if request_id == "catalog" and cursor is not None:
            raise ToolError("catalog has no cursor")
        return self.execute(request(request_id, cursor), assertions, actor="agent")


from .pagination_evaluation import evaluate, validate_submission


class PaginationSession(Session):
    task_name = "pagination"
    validate_submission = staticmethod(validate_submission)
    evaluate = staticmethod(evaluate)

    def create_adapter(self, noodle):
        self.adapter = PaginationAdapter(self.base_url, self.output / "evidence", noodle)
        self.adapter.bootstrap(self.variant)
        return self.adapter

    def check_control(self, stage):
        # Independent expected pages; a deliberate exercise defect is not infrastructure.
        positions = ((0, 1, 2), (2, 4, 5) if self.variant == "B" else (3, 4, 5), (6, 7))
        expected = [(request("catalog"), catalog())]
        for index, cursor in enumerate(CURSORS):
            expected.append((request("page", cursor), {"snapshot_id": SNAPSHOT, "total_count": 8,
                "items": [DATA[i] for i in positions[index]],
                "next_cursor": CURSORS[index + 1] if index < 2 else None}))
        observations = []
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            for req, wanted in expected:
                with opener.open(self.base_url + req["path"], timeout=5) as response:
                    actual = strict_json(response.read())
                    if response.status != 200 or not json_equal(actual, wanted):
                        raise ValueError("Fixture mismatch")
                    observations.append({"request": req, "status": response.status, "body": actual})
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise InfrastructureError("Private pagination HTTP control failed") from exc
        return {"oracle_checked": True, "snapshot_id": SNAPSHOT, "observations": observations}
