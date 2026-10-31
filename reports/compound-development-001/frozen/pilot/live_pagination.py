"""Snapshot pagination under deterministic concurrent changes; private fixtures."""

import copy
from contextlib import contextmanager
import hashlib
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
from urllib.parse import parse_qs, urlencode, urlsplit
import urllib.request
import uuid

from .adapter import Adapter, InfrastructureError, ToolError, json_equal
from .api import strict_json
from .session import Session

PAGE_SIZE = 3
INITIAL = tuple({"id": key, "created_at": f"2026-09-01T09:00:0{second}Z", "kind": "payment"}
                for key, second in (("ev-k7", 0), ("ev-a9", 1), ("ev-m2", 1),
                                    ("ev-z4", 1), ("ev-b8", 2), ("ev-d3", 3)))
INSERTED = {"id": "ev-x5", "created_at": "2026-09-01T08:59:59Z", "kind": "payment"}
CHANGES = (
    {"id": "change-1", "revision": 2, "operation": "insert", "before": None, "after": INSERTED},
    {"id": "change-2", "revision": 2, "operation": "delete", "before": INITIAL[4], "after": None},
    {"id": "change-3", "revision": 2, "operation": "update", "before": INITIAL[5],
     "after": {**INITIAL[5], "kind": "refund"}},
)
CURRENT = (INSERTED, *INITIAL[:4], CHANGES[2]["after"])


def digest(items):
    return hashlib.sha256(json.dumps(items, sort_keys=True, ensure_ascii=False,
                                    separators=(",", ":"), allow_nan=False).encode("utf-8")).hexdigest()


def request(request_id, *, snapshot_id=None, cursor=None, after_revision=None, through_revision=None):
    method, body = "GET", None
    if request_id == "start_snapshot":
        method, path, body = "POST", "/exports", {}
    elif request_id == "advance":
        method, path, body = "POST", "/clock/advance", {"ticks": 1}
    elif request_id in ("snapshot_page", "manifest"):
        path = f"/exports/{snapshot_id}"
        if request_id == "manifest":
            path += "/manifest"
        else:
            path += "?" + urlencode({"limit": 3, **({"cursor": cursor} if cursor is not None else {})})
    elif request_id == "live_page":
        path = "/events/live?" + urlencode({"limit": 3, **({"cursor": cursor} if cursor is not None else {})})
    else:
        path = "/changes?" + urlencode({"after_revision": after_revision, "through_revision": through_revision})
    return {"method": method, "path": path, "headers": {"Content-Type": "application/json"} if body is not None else {}, "body": body}


def page_request(req):
    parts = urlsplit(req["path"])
    if req["method"] == "POST" and parts.path == "/exports" and not parts.query and req.get("body") == {}:
        return None, None
    query = parse_qs(parts.query, keep_blank_values=True)
    prefix = "/exports/"
    if (req["method"] != "GET" or not parts.path.startswith(prefix)
            or "/" in parts.path[len(prefix):] or not parts.path[len(prefix):]
            or parts.fragment or set(query) - {"limit", "cursor"} or query.get("limit") != ["3"]
            or ("cursor" in query and (len(query["cursor"]) != 1 or not query["cursor"][0]))):
        raise ValueError("Not a snapshot page request")
    return parts.path[len(prefix):], query.get("cursor", [None])[0]


@contextmanager
def serve_live_pagination(variant):
    if variant not in ("A", "B"):
        raise ValueError("Expected private scenario A or B")
    state = {"tick": 0, "revision": 1, "rows": copy.deepcopy(list(INITIAL)), "snapshots": {}, "tokens": {}}
    lock = threading.Lock()

    def page(snapshot_id, offset):
        snapshot = state["snapshots"][snapshot_id]
        # Deliberate defect: snapshot metadata survives, but continuation reads mutable rows.
        rows = state["rows"] if variant == "A" and offset else snapshot["rows"]
        next_offset = offset + PAGE_SIZE
        token = None
        if next_offset < len(rows):
            token = snapshot["tokens"].setdefault(next_offset, uuid.uuid4().hex)
            state["tokens"][token] = (snapshot_id, next_offset)
        return {"snapshot_id": snapshot_id, "revision": snapshot["revision"], "consistency": "snapshot",
                "total_count": len(snapshot["rows"]), "items": rows[offset:next_offset], "next_cursor": token}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def handle_request(self):
            status, body = 200, None
            try:
                parts = urlsplit(self.path)
                query = parse_qs(parts.query, keep_blank_values=True)
                payload = strict_json(self.rfile.read(int(self.headers.get("Content-Length", 0)))) if self.command == "POST" else None
                if self.command == "POST" and self.path == "/exports" and payload == {}:
                    key = f"export-{len(state['snapshots']) + 1:03d}"
                    state["snapshots"][key] = {"revision": state["revision"], "rows": copy.deepcopy(state["rows"]), "tokens": {}}
                    body = page(key, 0)
                elif self.command == "POST" and self.path == "/clock/advance" and json_equal(payload, {"ticks": 1}):
                    state["tick"] += 1
                    changed = state["tick"] == 1
                    if changed:
                        state["rows"], state["revision"] = copy.deepcopy(list(CURRENT)), 2
                    body = {"tick": state["tick"], "revision": state["revision"], "change_count": 3 if changed else 0}
                elif self.command == "GET" and parts.path == "/changes":
                    if set(query) != {"after_revision", "through_revision"} or any(len(v) != 1 for v in query.values()):
                        raise ValueError()
                    after, through = int(query["after_revision"][0]), int(query["through_revision"][0])
                    if not 1 <= after <= through <= state["revision"]:
                        raise ValueError()
                    body = {"after_revision": after, "through_revision": through,
                            "changes": list(CHANGES) if after < 2 <= through else []}
                elif self.command == "GET" and parts.path == "/events/live":
                    if set(query) - {"limit", "cursor"} or query.get("limit") != ["3"] or len(query.get("cursor", [None])) != 1:
                        raise ValueError()
                    cursor = query.get("cursor", [None])[0]
                    scope, offset = state["tokens"].get(cursor, ("live", 0)) if cursor is None else state["tokens"][cursor]
                    if scope != "live":
                        raise ValueError()
                    next_offset, token = offset + 3, None
                    if next_offset < len(state["rows"]):
                        token = uuid.uuid4().hex
                        state["tokens"][token] = ("live", next_offset)
                    body = {"consistency": "live", "revision": state["revision"], "items": state["rows"][offset:next_offset], "next_cursor": token}
                elif self.command == "GET" and parts.path.startswith("/exports/") and parts.path.endswith("/manifest") and not query:
                    key = parts.path.split("/")[2]
                    if parts.path != f"/exports/{key}/manifest":
                        raise ValueError()
                    snap = state["snapshots"][key]
                    body = {"snapshot_id": key, "revision": snap["revision"], "total_count": len(snap["rows"]),
                            "sha256": digest(snap["rows"]), "canonicalization": "json_utf8_sorted_keys_compact"}
                else:
                    key, token = page_request({"method": self.command, "path": self.path, "body": payload})
                    offset = 0
                    if token is not None:
                        scope, offset = state["tokens"][token]
                        if scope != key:
                            raise ValueError()
                    body = page(key, offset)
            except (ValueError, KeyError, TypeError, IndexError):
                status, body = 400, {"error": {"code": "invalid_query"}}
            data = json.dumps(body, ensure_ascii=False).encode()
            self.send_response(status)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.end_headers()
            try:
                self.wfile.write(data)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def do_GET(self):
            with lock:
                self.handle_request()

        do_POST = do_GET

    server = ThreadingHTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f"http://127.0.0.1:{server.server_port}"
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


class LivePaginationAdapter(Adapter):
    expressions = {"status", "body.snapshot_id", "body.revision", "body.total_count", "body.items", "body.next_cursor", "body.sha256", "body.error.code"}

    def bootstrap(self):
        first = self.execute(request("start_snapshot"), phase="incident", actor="exporter")
        change = self.execute(request("advance"), phase="incident", actor="producer")
        live = self.execute(request("live_page"), phase="incident", actor="observer")
        self.history = [first, change, live]
        self.original = {"page_evidence_ids": [first["id"]], "live_evidence_id": live["id"],
                         "change_evidence_id": change["id"], "snapshot_id": first["response"]["body"]["snapshot_id"],
                         "client_declared_complete": False, "exported_ids": [r["id"] for r in first["response"]["body"]["items"]]}

    def inspect_history(self):
        return copy.deepcopy(self.history)

    def inspect_request(self, request_id):
        if request_id != "export":
            raise ToolError("Only export is available")
        return copy.deepcopy(self.original)

    def run_request(self, request_id, snapshot_id=None, cursor=None, after_revision=None, through_revision=None, assertions=None):
        if request_id not in ("start_snapshot", "snapshot_page", "live_page", "manifest", "changes", "advance"):
            raise ToolError("Unknown request")
        if request_id in ("snapshot_page", "manifest"):
            if not isinstance(snapshot_id, str) or not snapshot_id.startswith("export-") or not snapshot_id[7:].isascii() or not snapshot_id[7:].isdigit() or len(snapshot_id) > 40:
                raise ToolError("snapshot_id must be an observed export identifier")
        elif snapshot_id is not None:
            raise ToolError("This request has no snapshot_id")
        if cursor is not None and (not isinstance(cursor, str) or not 1 <= len(cursor) <= 160 or any(ord(c) < 33 or ord(c) > 126 for c in cursor)):
            raise ToolError("cursor must be an exact printable opaque token")
        if request_id not in ("snapshot_page", "live_page") and cursor is not None:
            raise ToolError("This request has no cursor")
        if request_id == "changes":
            if type(after_revision) is not int or type(through_revision) is not int or not 1 <= after_revision <= through_revision <= 100:
                raise ToolError("changes requires integer revision bounds")
        elif after_revision is not None or through_revision is not None:
            raise ToolError("This request has no revision bounds")
        return self.execute(request(request_id, snapshot_id=snapshot_id, cursor=cursor,
                                    after_revision=after_revision, through_revision=through_revision), assertions, actor="agent")

    def summarize_pages(self, evidence_ids):
        from .live_pagination_evaluation import reduction, string_list
        if not string_list(evidence_ids, 10) or not evidence_ids:
            raise ToolError("Provide 1 to 10 observed page evidence IDs")
        owned = {r["id"]: r for r in self.records if r["session_id"] == self.session_id}
        if not set(evidence_ids) <= owned.keys():
            raise ToolError("Only this session's observed pages may be reduced")
        pages = [owned[key] for key in evidence_ids]
        if any(r["response"]["status"] != 200 or not isinstance(r["response"]["body"].get("items"), list) for r in pages):
            raise ToolError("Every record must be a successful page")
        return reduction(pages)


from .live_pagination_evaluation import evaluate, validate_submission


class LivePaginationSession(Session):
    task_name = "live_pagination"
    validate_submission = staticmethod(validate_submission)
    evaluate = staticmethod(evaluate)

    def create_adapter(self, noodle):
        self.adapter = LivePaginationAdapter(self.base_url, {}, self.output / "evidence", noodle)
        self.adapter.bootstrap()
        return self.adapter

    def check_control(self, stage):
        # Read-only controls preserve state and probe the original continuation after setup.
        if stage == "after" and (self.adapter is None or not hasattr(self.adapter, "history")):
            raise InfrastructureError("Incident setup did not complete")
        paths = ["/changes?after_revision=1&through_revision=1", "/events/live?limit=3"] if stage == "before" else [
            "/changes?after_revision=1&through_revision=2", "/exports/export-001/manifest",
            request("snapshot_page", snapshot_id="export-001")["path"],
            request("snapshot_page", snapshot_id="export-001", cursor=self.adapter.history[0]["response"]["body"]["next_cursor"])["path"]]
        expected = [{"after_revision": 1, "through_revision": 1, "changes": []}, None] if stage == "before" else [
            {"after_revision": 1, "through_revision": 2, "changes": list(CHANGES)},
            {"snapshot_id": "export-001", "revision": 1, "total_count": 6, "sha256": digest(list(INITIAL)), "canonicalization": "json_utf8_sorted_keys_compact"},
            None, None]
        observations = []
        try:
            opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
            for index, path in enumerate(paths):
                with opener.open(self.base_url + path, timeout=5) as response:
                    actual = strict_json(response.read())
                    if response.status != 200:
                        raise ValueError("HTTP control status")
                    wanted = expected[index]
                    if wanted is not None and not json_equal(actual, wanted):
                        raise ValueError("HTTP control body")
                    if stage == "before" and index == 1:
                        if (actual["consistency"] != "live" or actual["revision"] != 1
                                or not json_equal(actual["items"], list(INITIAL[:3]))
                                or not isinstance(actual["next_cursor"], str)):
                            raise ValueError("Initial data control body")
                    if stage == "after" and index >= 2:
                        rows = list(INITIAL[:3]) if index == 2 else list(CURRENT[3:] if self.variant == "A" else INITIAL[3:])
                        if (actual["snapshot_id"] != "export-001" or actual["revision"] != 1 or actual["total_count"] != 6 or actual["consistency"] != "snapshot"
                                or not json_equal(actual["items"], rows) or (index == 3 and actual["next_cursor"] is not None)):
                            raise ValueError("Snapshot control body")
                    observations.append({"path": path, "status": response.status, "body": actual})
        except (OSError, ValueError, TypeError, KeyError) as exc:
            raise InfrastructureError("Private live pagination HTTP control failed") from exc
        return {"oracle_checked": True, "stage": stage, "observations": observations}
