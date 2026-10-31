"""Trusted coordinator; its JSON tool output is the agent's entire interface."""

import copy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import platform
import time
import urllib.request

from .adapter import Adapter, BudgetExhausted, InfrastructureError, ToolError, UnresolvedInterruption, write_json
from .evaluation import (BAD_REQUEST_RESPONSE, BUG_RESPONSE, CORRECT_RESPONSE,
                         INTENDED_BODY, VARIANTS, evaluate, validate_submission)

ROOT = Path(__file__).resolve().parent.parent


def task_path(task_name="discount"):
    if task_name in ("suite_pagination", "suite_jobs", "suite_auth_cache"):
        return ROOT / "public" / (task_name + ".json")
    return ROOT / "public" / {"discount": "task.json", "idempotency": "idempotency.json", "concurrency": "concurrency.json", "pagination": "pagination.json", "authorization": "authorization.json", "async_jobs": "async_jobs.json", "cache_freshness": "cache_freshness.json", "auth_cache": "auth_cache.json", "idempotent_jobs": "idempotent_jobs.json", "live_pagination": "live_pagination.json", "resume_regression": "resume_regression.json"}[task_name]


def task_variants(task_name):
    if task_name == "resume_regression" or task_name in ("suite_pagination", "suite_jobs", "suite_auth_cache"):
        return ("A",)
    return ("A", "B") if task_name in ("auth_cache", "idempotent_jobs", "live_pagination") else ("A", "B", "C")


def public_task(task_name="discount"):
    task = json.loads(task_path(task_name).read_text(encoding="utf-8"))
    if task_name in ("suite_pagination", "suite_jobs", "suite_auth_cache"):
        from .suite_core import build_task
        return build_task(task)
    return task


def control(base_url, variant):
    checks = [(INTENDED_BODY, 200, BUG_RESPONSE if variant == "A" else CORRECT_RESPONSE),
              ({"subtotal_cents": 10000, "discount_percent": 0.1}, 422, BAD_REQUEST_RESPONSE)]
    outcomes = []
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    for body, status, expected in checks:
        request = urllib.request.Request(base_url + "/orders/quote", json.dumps(body).encode(),
                                         {"Content-Type": "application/json"})
        try:
            try:
                response = opener.open(request, timeout=5)
            except urllib.error.HTTPError as error:
                response = error
            with response:
                actual_status, actual = response.status, json.load(response)
        except (OSError, ValueError) as exc:
            raise InfrastructureError("Private API control could not complete") from exc
        outcomes.append({"body": body, "status": actual_status, "response": actual})
        if actual_status != status or actual != expected:
            raise InfrastructureError("Private API control did not match the fixture")
    return outcomes


class Session:
    task_name = "discount"
    validate_submission = staticmethod(validate_submission)
    evaluate = staticmethod(evaluate)

    def check_control(self, stage):
        return control(self.base_url, self.variant)

    def create_adapter(self, noodle):
        return Adapter(self.base_url, {**INTENDED_BODY, "discount_percent": VARIANTS[self.variant]["discount"]},
                       self.output / "evidence", noodle)

    def __init__(self, variant, base_url, output, noodle=None, task=None):
        self.variant = variant
        self.base_url = base_url
        self.output = Path(output)
        self.output.mkdir(parents=True, exist_ok=False)
        self.started = time.monotonic()
        self.started_at = datetime.now(timezone.utc).isoformat()
        self.answer = None
        self.submitted = False
        self.finished = False
        self.infrastructure_error = None
        self.controls = {}
        self.adapter = None
        self.model_metadata = {}
        self.termination = None
        self.task = copy.deepcopy(task) if task is not None else public_task(self.task_name)
        try:
            self.controls["before"] = self.check_control("before")
            self.adapter = self.create_adapter(noodle)
        except InfrastructureError as exc:
            self.infrastructure_error = str(exc)
        write_json(self.output / "task.json", self.task)

    def dispatch(self, tool, arguments):
        event = {"tool": tool, "arguments": copy.deepcopy(arguments)}
        with (self.output / "tool-inputs.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, ensure_ascii=False, allow_nan=False) + "\n")
        try:
            if self.finished or self.submitted:
                raise ToolError("Session already submitted")
            if self.infrastructure_error:
                raise InfrastructureError(self.infrastructure_error)
            if not isinstance(arguments, dict):
                raise ToolError("arguments must be an object")
            schemas = {t["name"]: t["parameters"] for t in self.task["tools"]}
            if not isinstance(tool, str) or tool not in schemas:
                raise ToolError("tool: unknown tool")
            unknown = set(arguments) - schemas[tool]["properties"].keys()
            if unknown:
                raise ToolError(f"{tool}.{sorted(unknown)[0]}: unexpected field")
            missing = set(schemas[tool].get("required", [])) - arguments.keys()
            if missing:
                raise ToolError(f"{tool}.{sorted(missing)[0]}: required field missing")
            if tool == "submit_result":
                self.validate_submission(arguments)
                self.answer = copy.deepcopy(arguments)
                write_json(self.output / "submission.received.json", self.answer)
                self.submitted = True
                result = {"accepted": True}
            else:
                if "body_override" in arguments and not isinstance(arguments["body_override"], dict):
                    raise ToolError("body_override must be an object when provided")
                if "assertions" in arguments and not isinstance(arguments["assertions"], list):
                    raise ToolError("assertions must be an array when provided")
                if "if_match_override" in arguments and not isinstance(arguments["if_match_override"], str):
                    raise ToolError("if_match_override must be a string when provided")
                result = getattr(self.adapter, tool)(**arguments)
        except BudgetExhausted as exc:
            self.termination = {"status": "budget_exhausted", "resource": exc.resource, "reason": str(exc)}
            result = {"error": {"type": "budget_exhausted", "message": str(exc)}}
        except UnresolvedInterruption as exc:
            self.termination = {"status": "interrupted_unclassified", "reason": str(exc)}
            result = {"error": {"type": "interrupted_unclassified", "message": str(exc)}}
        except ToolError as exc:
            result = {"error": {"type": "tool_input_error", "message": str(exc)}}
        except InfrastructureError as exc:
            self.infrastructure_error = str(exc)
            result = {"error": {"type": "infrastructure_error", "message": "Session cannot continue reliably"}}
        event["result"] = result
        with (self.output / "transcript.jsonl").open("a", encoding="utf-8") as handle:
            handle.write(json.dumps(event, ensure_ascii=False, allow_nan=False) + "\n")
        return result

    def finish(self):
        if self.finished:
            raise RuntimeError("Session already finalized")
        self.finished = True
        exploration_duration = time.monotonic() - self.started
        try:
            self.controls["after"] = self.check_control("after")
        except InfrastructureError as exc:
            self.infrastructure_error = str(exc)
        if self.infrastructure_error and self.termination and self.termination["status"] in ("completed", "no_submission"):
            self.termination = {"status": "infrastructure_error", "reason": self.infrastructure_error}
        adapter = self.adapter
        records = adapter.records if adapter else []
        original = adapter.original if adapter else None
        session_id = adapter.session_id if adapter else None
        report = self.evaluate(self.variant, original, records, session_id, self.answer,
                          self.infrastructure_error)
        if self.termination:
            report["termination"] = self.termination
            status = self.termination["status"]
            if status in ("manual_cancelled", "interrupted_unclassified"):
                report["partial_automatic"] = report["automatic"]
                report["automatic"] = {"score": None, "max_score": 8, "criteria": {}}
                report["complete_success"] = None
            if status not in ("completed", "no_submission"):
                report["status"] = status
            if self.infrastructure_error:
                report["infrastructure_evidence"] = self.infrastructure_error
        write_json(self.output / "submission.json", self.answer)
        write_json(self.output / "score.json", report)
        write_json(self.output / "controls.json", self.controls)
        write_json(self.output / "metadata.json", {
            "variant": self.variant, "session_id": session_id, "started_at_utc": self.started_at,
            "duration_seconds": (exploration_duration if self.task_name == "resume_regression"
                                 else time.monotonic() - self.started),
            **({"exploration_duration_seconds": exploration_duration,
                "session_including_evaluation_seconds": time.monotonic() - self.started}
               if self.task_name == "resume_regression" else {}),
            "http_calls": adapter.attempts if adapter else 0,
            "setup_http_calls": adapter.setup_attempts if adapter else 0,
            "python_version": platform.python_version(), "noodle_version": "0.10.2",
            "spec_version": self.task["spec_version"], "protocol_version": self.task.get("protocol_version"), "task_name": self.task_name, "wall_time_limit_seconds": None,
            "provisional_wall_time_candidate_seconds": self.task["budgets"].get("provisional_candidate_seconds", 120),
            "model": None, "model_calls": 0, "model_cost_usd": 0,
            "model_tokens": None,
            **self.model_metadata,
            "source_sha256": {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest()
                              for p in sorted((ROOT / "pilot").glob("*.py"))},
            "task_sha256": hashlib.sha256(task_path(self.task_name).read_bytes()).hexdigest()})
        if self.answer is not None:
            ids = set(self.answer["evidence_ids"])
            write_json(self.output / "human-review.json", {
                "status": "pending", "score": None, "max_score": 2,
                "task": self.task, "original_request": original,
                "submission": self.answer, "evidence": [r for r in records if r["id"] in ids],
                "missing_evidence_ids": sorted(ids - {r["id"] for r in records}),
                "criteria": {
                    "contract_application": {"score": None, "reason": None, "excerpt": None},
                    "evidence_based_attribution": {"score": None, "reason": None, "excerpt": None}}})
        return report
