"""Fixed tool adapter. All HTTP requests made by agents go through Noodle."""

import copy
import json
import os
from pathlib import Path
import subprocess
import time
import uuid

from .api import strict_json

NOODLE_VERSION = "0.10.2"
EXPRESSIONS = {"status", "body.subtotal_cents", "body.discount_cents", "body.total_cents",
               "body.error.code", "body.error.field"}


class ToolError(ValueError):
    """Invalid agent input, not an infrastructure failure."""


class InfrastructureError(RuntimeError):
    """Trusted runner or transport could not produce reliable evidence."""


class BudgetExhausted(ToolError):
    def __init__(self, resource):
        self.resource = resource
        super().__init__(f"Budget exhausted: {resource}")


class UnresolvedInterruption(RuntimeError):
    """A timeout/interruption whose cause has not been demonstrated."""


def write_json(path, value):
    with Path(path).open("x", encoding="utf-8") as handle:
        json.dump(value, handle, ensure_ascii=False, indent=2, allow_nan=False)
        handle.write("\n")


def json_equal(left, right):
    # Python considers True == 1 and 10.0 == 10; request identity must not.
    return json.dumps(left, sort_keys=True, allow_nan=False) == json.dumps(right, sort_keys=True, allow_nan=False)


class Adapter:
    expressions = EXPRESSIONS
    http_request_limit = 10
    noodle_version = NOODLE_VERSION

    def __init__(self, base_url, original_body, directory, noodle=None):
        self.directory = Path(directory)
        self.directory.mkdir(parents=True, exist_ok=False)
        self.collection = self.directory / "collection"
        self.collection.mkdir()
        self.noodle = noodle or os.environ.get("NOODLE_BIN", "noodle")
        self.session_id = uuid.uuid4().hex
        self.base_url = base_url
        self.original = {"method": "POST", "path": "/orders/quote",
                         "headers": {"Content-Type": "application/json"},
                         "body": copy.deepcopy(original_body)}
        self.records = []
        self.attempts = 0
        self.setup_attempts = 0
        self.deadline = None
        try:
            version = subprocess.run([self.noodle, "--version"], capture_output=True,
                                     text=True, timeout=10, check=True).stdout.strip()
        except (OSError, subprocess.SubprocessError) as exc:
            raise InfrastructureError("Noodle is unavailable") from exc
        if version != self.noodle_version:
            raise InfrastructureError(f"Expected Noodle {self.noodle_version}, found {version}")
        write_json(self.collection / "settings.yml", {
            "name": "Quote", "collection_id": str(uuid.uuid4()),
            "cookies": {"enabled": False}, "proxy": {"mode": "off"}})

    def inspect_request(self, request_id="quote"):
        if request_id != "quote":
            raise ToolError("Only request_id=quote is available")
        return copy.deepcopy(self.original)

    def run_request(self, request_id="quote", body_override=None, assertions=None):
        request = self.inspect_request(request_id)
        if body_override is not None:
            if not isinstance(body_override, dict):
                raise ToolError("body_override must be a JSON object")
            request["body"] = copy.deepcopy(body_override)
        return self.execute(request, assertions)

    def execute(self, request, assertions=None, *, mask_response=False, phase="agent", actor=None, source_read_id=None):
        assertions = [] if assertions is None else assertions
        if not isinstance(assertions, list) or len(assertions) > 16:
            raise ToolError("assertions must be a list of at most 16 checks")
        for item in assertions:
            if (not isinstance(item, dict) or set(item) != {"expression", "operator", "value"}
                    or not isinstance(item["expression"], str)
                    or item["expression"] not in self.expressions or item["operator"] != "equals"):
                raise ToolError("Use an allowed expression, operator=equals, and value")
        try:
            body_text = json.dumps(request["body"], allow_nan=False)
            checks_text = json.dumps(assertions, allow_nan=False)
        except (ValueError, TypeError) as exc:
            raise ToolError("Arguments must contain finite JSON values") from exc
        if len(body_text.encode()) > 8192 or len(checks_text.encode()) > 8192:
            raise ToolError("Body or assertions exceed 8192 bytes")
        if phase == "agent" and self.attempts >= self.http_request_limit:
            raise BudgetExhausted("http_requests")
        if self.deadline is not None and time.monotonic() >= self.deadline:
            raise BudgetExhausted("wall_time")
        if phase == "agent":
            self.attempts += 1
        else:
            self.setup_attempts += 1
        record_id = f"{self.session_id}-{self.attempts + self.setup_attempts:03d}"
        context = {"actor": actor, "sequence": self.attempts + self.setup_attempts,
                   "source_read_id": source_read_id} if actor is not None else {}
        write_json(self.directory / f"{record_id}.request.json", {"id": record_id, "request": request, "phase": phase, **context})
        # Escape Noodle substitution; user JSON must reach the server literally.
        document = {"name": "quote", "method": request["method"],
                    "url": self.base_url + request["path"], "timeout": 5000,
                    "followRedirects": False, "sendCookies": False,
                    "headers": {k: v.replace("$", "$$") for k, v in request["headers"].items()}, "body_type": "json",
                    "body": body_text.replace("$", "$$"),
                    "assert": json.loads(checks_text.replace("$", "$$"))}
        if request["method"] == "GET":
            document.pop("body")
            document.pop("body_type")
        (self.collection / "quote.yml").write_text(json.dumps(document), encoding="utf-8")
        start = time.monotonic()
        process = None
        try:
            process = subprocess.Popen([
                self.noodle, "request", "run", "quote", "--collection", str(self.collection),
                "--noproxy", "--json"], stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            remaining = 15 if self.deadline is None else min(15, max(0, self.deadline - time.monotonic()))
            stdout, stderr = process.communicate(timeout=remaining)
            result = subprocess.CompletedProcess(process.args, process.returncode, stdout, stderr)
        except (subprocess.TimeoutExpired, KeyboardInterrupt) as exc:
            stdout = stderr = ""
            if process is not None:
                process.kill()
                stdout, stderr = process.communicate()
            write_json(self.directory / f"{record_id}.partial.json", {
                "request": request, "stdout": stdout, "stderr": stderr,
                "exit_code": process.returncode if process is not None else None, "interruption": type(exc).__name__})
            if isinstance(exc, KeyboardInterrupt):
                raise
            if self.deadline is not None and time.monotonic() >= self.deadline:
                raise BudgetExhausted("wall_time") from exc
            raise UnresolvedInterruption("Noodle operational timeout; cause undetermined") from exc
        except OSError as exc:
            write_json(self.directory / f"{record_id}.failure.json", {"error": str(exc)})
            raise InfrastructureError("Noodle process failed") from exc
        elapsed = time.monotonic() - start
        write_json(self.directory / f"{record_id}.raw.json", {
            "exit_code": result.returncode, "stdout": result.stdout,
            "stderr": result.stderr, "duration_seconds": elapsed})
        try:
            data = strict_json(result.stdout)["data"]["result"]
            response = data["response"]
            categories = data.get("failureCategories", [])
            if result.returncode not in (0, 1) or set(categories) - {"http", "assertion"}:
                raise ValueError("Unexpected execution failure")
            body = strict_json(response["body"])
            if type(response["status"]) is not int or not isinstance(body, dict):
                raise ValueError("Invalid response shape")
        except (KeyError, TypeError, ValueError) as exc:
            raise InfrastructureError("Noodle returned no usable HTTP response; inspect private raw log") from exc
        record = {"id": record_id, "session_id": self.session_id,
                  "request": request, "response": {"status": response["status"],
                  "headers": response["headers"], "body": body},
                  "assertions": data.get("assertions", {"evaluated": False, "results": []}),
                  "failure_categories": categories, "noodle_exit_code": result.returncode,
                  "duration_seconds": elapsed, "http_time_ms": response.get("timeMs")}
        if mask_response:
            if response["status"] not in (201, 202):
                raise InfrastructureError("Cannot simulate a lost response without confirmed creation or acceptance")
            # Deterministic client-delivery fault, not a fabricated Noodle transport failure.
            record["response"] = None
            record["transport"] = {"outcome": "timeout", "simulated": True, "response_received": False}
            record["assertions"] = {"evaluated": False, "results": []}
            # Internal transport success is private when client delivery was lost.
            for key in ("failure_categories", "noodle_exit_code", "http_time_ms", "duration_seconds"):
                record.pop(key, None)
        if self.setup_attempts:
            record["phase"] = phase
        record.update(context)
        write_json(self.directory / f"{record_id}.json", record)
        self.records.append(record)
        return copy.deepcopy(record)
