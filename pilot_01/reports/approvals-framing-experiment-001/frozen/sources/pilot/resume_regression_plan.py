"""Finite JSON regression language compiled to trusted Noodle collections."""

import copy
import json
import os
from pathlib import Path
import subprocess
import time
import uuid

from .adapter import InfrastructureError, ToolError, write_json
from .api import strict_json
from .resume_regression import EXPRESSIONS, ROUTES

OPS = {"equals", "not_equals", "gt", "count_equals", "set_equals", "unique", "nonempty"}
ROOT = Path(__file__).resolve().parent.parent


def validate_plan(plan):
    from .resume_regression_schema import tool_schema, validate_format
    validate_format(plan, tool_schema("submit_result")["properties"]["regression"], "regression")
    if len(json.dumps(plan, allow_nan=False).encode()) > 32000:
        raise ToolError("regression: serialized plan exceeds 32000 bytes")
    captures, names = {}, set()
    for index, step in enumerate(plan["steps"]):
        path = f"regression.steps[{index}]"
        if step["id"] in names:
            raise ToolError(f"{path}.id: duplicate step id")
        names.add(step["id"])
        request = step["request"]
        for key, origin in (("job_id", ("/imports", "body.id")), ("cursor", ("/source/records", "body.next_cursor"))):
            if key in request and captures.get(request[key]["ref"]) != origin:
                raise ToolError(f"{path}.request.{key}.ref: must name an earlier {origin[0]} {origin[1]} capture")
        for offset, assertion in enumerate(step["assertions"]):
            expected = assertion.get("expected")
            if isinstance(expected, dict) and expected["ref"] not in captures:
                raise ToolError(f"{path}.assertions[{offset}].expected.ref: capture not defined in an earlier step")
        for name, expression in step["capture"].items():
            if name in captures:
                raise ToolError(f"{path}.capture.{name}: capture already defined")
        captures.update({name: (request["path"], expression) for name, expression in step["capture"].items()})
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
            body = copy.deepcopy(request["body"])
            if path == "/quota" and body["successful_pages"] is not None:
                body["successful_pages"] = int(body["successful_pages"])
            document.update({"headers": {"Content-Type": "application/json"}, "body_type": "json", "body": json.dumps(body)})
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
