"""Finite JSON regression language compiled to trusted Noodle collections."""

import copy
import json
import math
import os
from pathlib import Path
import re
import subprocess
import time
import uuid

from .adapter import InfrastructureError, ToolError, write_json
from .api import strict_json
from .resume_regression import EXPRESSIONS, ROUTES

NAME = re.compile(r"[a-z][a-z0-9_]{0,39}")
OPS = {"equals", "not_equals", "gt", "count_equals", "set_equals", "unique", "nonempty"}
ROOT = Path(__file__).resolve().parent.parent


def _name(value):
    return isinstance(value, str) and NAME.fullmatch(value) and value not in {"constructor", "prototype"}


def _reference(value, captures):
    return isinstance(value, dict) and set(value) == {"ref"} and isinstance(value["ref"], str) and value["ref"] in captures


def validate_plan(plan):
    try:
        if len(json.dumps(plan, allow_nan=False).encode()) > 32000:
            raise ToolError("Plan exceeds 32000 bytes")
    except (ValueError, TypeError, RecursionError) as exc:
        raise ToolError("Plan must contain finite JSON values") from exc
    if (not isinstance(plan, dict) or set(plan) != {"version", "steps"} or type(plan["version"]) is not int or plan["version"] != 1
            or not isinstance(plan["steps"], list) or not 1 <= len(plan["steps"]) <= 10):
        raise ToolError("Expected regression version=1 and 1..10 steps")
    captures, names = {}, set()
    for step in plan["steps"]:
        if not isinstance(step, dict) or set(step) != {"id", "request", "capture", "assertions"} or not _name(step["id"]) or step["id"] in names:
            raise ToolError("Invalid or repeated step id / fields")
        names.add(step["id"])
        request = step["request"]
        if (not isinstance(request, dict) or set(request) - {"method", "path", "body", "job_id", "cursor"}
                or not isinstance(request.get("method"), str) or not isinstance(request.get("path"), str)
                or (request["method"], request["path"]) not in ROUTES):
            raise ToolError("Invalid request method/path/fields")
        path = request["path"]
        if "{job_id}" in path:
            value = request.get("job_id")
            if not _reference(value, captures) or captures[value["ref"]] != ("/imports", "body.id"):
                raise ToolError("job_id must reference a previous POST /imports body.id capture")
        elif "job_id" in request:
            raise ToolError("Unexpected job_id")
        if "cursor" in request:
            value = request["cursor"]
            if path != "/source/records" or not _reference(value, captures) or captures[value["ref"]] != ("/source/records", "body.next_cursor"):
                raise ToolError("cursor must reference a previous source next_cursor capture")
        if request["method"] == "POST":
            body = request.get("body")
            if path == "/quota":
                if (not isinstance(body, dict) or set(body) != {"successful_pages"}
                        or body["successful_pages"] is not None and (type(body["successful_pages"]) is not int or not 0 <= body["successful_pages"] <= 20)):
                    raise ToolError("Invalid quota body")
            elif body != {}:
                raise ToolError("POST requires body={}")
        elif "body" in request:
            raise ToolError("GET must omit body")
        assertions = step["assertions"]
        if not isinstance(assertions, list) or len(assertions) > 12:
            raise ToolError("At most 12 assertions per step")
        for assertion in assertions:
            if (not isinstance(assertion, dict) or not isinstance(assertion.get("op"), str) or assertion["op"] not in OPS
                    or not isinstance(assertion.get("actual"), str) or assertion["actual"] not in EXPRESSIONS):
                raise ToolError("Unknown assertion operator or actual expression")
            no_expected = assertion["op"] in {"unique", "nonempty"}
            if set(assertion) != ({"op", "actual"} if no_expected else {"op", "actual", "expected"}):
                raise ToolError("Invalid assertion fields")
            if no_expected:
                continue
            expected = assertion["expected"]
            reference = _reference(expected, captures)
            if assertion["op"] == "set_equals" and not reference:
                raise ToolError("set_equals requires an earlier array capture reference")
            if not reference and not (expected is None or type(expected) is bool or type(expected) is int and abs(expected) <= 9007199254740991 or type(expected) is float and math.isfinite(expected)
                                      or isinstance(expected, str) and len(expected) <= 160):
                raise ToolError("Expected literal scalar or a valid earlier capture ref")
        capture = step["capture"]
        if (not isinstance(capture, dict) or len(capture) > 8 or any(not _name(name) or name in captures or not isinstance(expr, str) or expr not in EXPRESSIONS
                                                                  for name, expr in capture.items())):
            raise ToolError("Invalid capture name/expression or overwritten capture")
        captures.update({name: (path, expr) for name, expr in capture.items()})
    return plan


def _reader(expression):
    if expression == "status":
        return "noodle.response.status"
    return "noodle.response.json()" + "".join("[" + json.dumps(part) + "]" for part in expression.split(".")[1:])


def _tests(step):
    tests = []
    for index, assertion in enumerate(step["assertions"]):
        name = f'{step["id"]}:{index}'
        actual = _reader(assertion["actual"])
        expected = assertion.get("expected")
        expected_js = "noodle.run.get(" + json.dumps(expected["ref"]) + ")" if isinstance(expected, dict) else json.dumps(expected)
        op = assertion["op"]
        prelude = f"const a={actual}; const e={expected_js}; "
        expression = {"equals": "expect(a).toEqual(e);", "not_equals": "expect(a).not.toEqual(e);",
                      "gt": "expect(a).toBeGreaterThan(e);", "count_equals": "expect(Array.isArray(a)).toBe(true); expect(a).toHaveLength(Array.isArray(e)?e.length:e);",
                      "set_equals": "expect(Array.isArray(a)).toBe(true); expect(Array.isArray(e)).toBe(true); expect([...new Set(a)].sort()).toEqual([...new Set(e)].sort());",
                      "unique": "expect(Array.isArray(a)).toBe(true); expect(new Set(a).size).toBe(a.length);",
                      "nonempty": "expect(Array.isArray(a)).toBe(true); expect(a.length).toBeGreaterThan(0);"}[op]
        tests.append(f"test({json.dumps(name)},()=>{{{prelude}{expression}}});")
    return "\n".join(tests)


def compile_plan(plan, base_url, directory):
    validate_plan(plan)
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    write_json(directory / "settings.yml", {"name": "Resume regression replay", "collection_id": str(uuid.uuid4()),
                                            "cookies": {"enabled": False}, "proxy": {"mode": "off"}})
    for index, step in enumerate(plan["steps"]):
        request = step["request"]
        path = request["path"]
        if "job_id" in request:
            path = path.replace("{job_id}", "$" + request["job_id"]["ref"])
        if path == "/source/records":
            path += "?limit=2"
            if "cursor" in request:
                path += "&cursor=$" + request["cursor"]["ref"]
        document = {"name": step["id"], "method": request["method"], "url": base_url + path,
                    "timeout": 5000, "followRedirects": False, "sendCookies": False,
                    "capture": {name: {"value": value} for name, value in step["capture"].items()}, "tests": _tests(step)}
        if "body" in request:
            document.update({"headers": {"Content-Type": "application/json"}, "body_type": "json", "body": json.dumps(request["body"])})
        write_json(directory / f'{index:02d}_{step["id"]}.yml', document)


def run_plan(plan, base_url, directory, noodle=None):
    directory = Path(directory)
    directory.mkdir(parents=True, exist_ok=False)
    write_json(directory / "submitted-plan.json", plan)
    try:
        compile_plan(plan, base_url, directory / "collection")
    except ToolError as exc:
        report = {"status": "invalid_plan", "reason": str(exc), "http_calls": 0, "results": []}
        write_json(directory / "result.json", report)
        return report
    temp = directory.resolve() / "tmp"
    temp.mkdir(parents=True, exist_ok=True)
    started = time.monotonic()
    command = [noodle or os.environ.get("NOODLE_BIN", "noodle"), "collection", "run", str(directory / "collection"), "--noproxy", "--json"]
    try:
        result = subprocess.run(command, capture_output=True, text=True, timeout=120, env={**os.environ, "TMPDIR": str(temp)})
        raw = {"command": command, "exit_code": result.returncode, "stdout": result.stdout, "stderr": result.stderr}
    except (OSError, subprocess.TimeoutExpired) as exc:
        raw = {"command": command, "error": str(exc), "stdout": str(getattr(exc, "stdout", "")), "stderr": str(getattr(exc, "stderr", ""))}
        write_json(directory / "noodle.raw.json", raw)
        report = {"status": "infrastructure_error", "reason": "Noodle replay could not complete", "results": [], "http_calls": 0,
                  "duration_seconds": time.monotonic() - started}
        write_json(directory / "result.json", report)
        return report
    raw["duration_seconds"] = time.monotonic() - started
    write_json(directory / "noodle.raw.json", raw)
    try:
        envelope = strict_json(result.stdout)
        data = envelope["data"]
        rows = data["results"]
        if result.returncode not in (0, 1, 2) or len(rows) != len(plan["steps"]):
            raise ValueError("Noodle replay did not execute every request")
        observations = []
        infrastructure_failure = False
        for step, row in zip(plan["steps"], rows):
            response = row.get("response")
            body = strict_json(response["body"]) if response else {}
            categories = row.get("failureCategories", [])
            substitution_error = "requests.substitute:" in str(row.get("error", ""))
            if "transport" in categories or "execution" in categories and not substitution_error:
                infrastructure_failure = True
            observations.append({"step": copy.deepcopy(step), "status": response["status"] if response else None, "body": body,
                                 "headers": response["headers"] if response else {}, "captures": row.get("captures", {}),
                                 "tests": row.get("tests", {}), "failure_categories": categories, "error": row.get("error")})
        invalid = any(set(row["failure_categories"]) - {"http", "test"} or row["tests"].get("errors") or row["tests"].get("error")
                      or row["status"] is None or (row["status"] >= 400 and not (row["status"] == 429
                      and row["step"]["request"]["path"] == "/source/records" and row["body"].get("error", {}).get("code") == "quota_exhausted"))
                      for row in observations)
        passed = all(all(test["passed"] for test in row["tests"].get("results", [])) for row in observations)
        report = {"status": "infrastructure_error" if infrastructure_failure else "invalid_execution" if invalid else "passed" if passed else "assertion_failed", "results": observations,
                  "http_calls": sum(row["status"] is not None for row in observations), "exit_code": result.returncode, "duration_seconds": raw["duration_seconds"], "noodle_summary": data.get("summary")}
    except (KeyError, TypeError, ValueError) as exc:
        report = {"status": "infrastructure_error", "reason": str(exc), "results": [], "http_calls": 0,
                  "duration_seconds": raw["duration_seconds"]}
    write_json(directory / "result.json", report)
    return report
