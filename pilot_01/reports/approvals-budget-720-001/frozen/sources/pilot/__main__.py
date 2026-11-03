import argparse
import json
import math
from pathlib import Path
import sys

from .api import serve, strict_json
from .session import Session, public_task, task_variants
from .suite_core import ALL_FAMILIES, INCIDENT_FAMILIES


def main():
    parser = argparse.ArgumentParser(description="Trusted host for the Noodle diagnosis pilot")
    sub = parser.add_subparsers(dest="command", required=True)
    session = sub.add_parser("session", help="JSON-lines tool session; private host command")
    session.add_argument("--variant", choices=["A", "B", "C"], required=True)
    session.add_argument("--output", type=Path, required=True)
    validate = sub.add_parser("validate", help="Real Noodle runs with scripted reference answers; no models")
    validate.add_argument("--output", type=Path, required=True)
    codex = sub.add_parser("codex", help="Fresh isolated gpt-6-astra/xhigh session via Codex CLI")
    codex.add_argument("--variant", choices=["A", "B", "C"], required=True)
    codex.add_argument("--output", type=Path, required=True)
    codex.add_argument("--preflight", action="store_true", help="Check startup isolation without calling the model")
    codex.add_argument("--time-limit", type=float, default=120, help="Provisional agent wall-time limit in seconds")
    calibrate = sub.add_parser("calibrate", help="New, sequential calibration attempts; no retries")
    calibrate.add_argument("--output", type=Path, required=True)
    calibrate.add_argument("--repetitions", type=int, default=5)
    calibrate.add_argument("--time-limit", type=float, default=120)
    suites = sub.add_parser("suite-batch", help="Nine isolated suite-generation sessions; no diagnosis scale")
    suites.add_argument("--output", type=Path, required=True)
    suites.add_argument("--repetitions", type=int, default=3)
    incidents = sub.add_parser("incident-batch", help="Frozen sequential real-incident adaptations; three attempts per valid task")
    incidents.add_argument("--output", type=Path, required=True)
    incidents.add_argument("--freeze", type=Path, required=True)
    incidents.add_argument("--tasks", nargs="+", choices=INCIDENT_FAMILIES, default=list(INCIDENT_FAMILIES))
    regrade = sub.add_parser("incident-regrade", help="Post-hoc metrics v2 for nine original deliveries; no model calls")
    regrade.add_argument("--batch", type=Path, required=True)
    regrade.add_argument("--output", type=Path, required=True)
    for command in (session, validate, codex, calibrate):
        command.add_argument("--task", choices=["discount", "idempotency", "concurrency", "pagination", "authorization", "async_jobs", "cache_freshness", "auth_cache", "idempotent_jobs", "live_pagination", "resume_regression", "suite_pagination", "suite_jobs", "suite_auth_cache", *INCIDENT_FAMILIES], default="discount")
    review = sub.add_parser("review", help="Prepare a non-blind human review packet without assigning scores")
    review.add_argument("--batch", type=Path, required=True)
    review.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if hasattr(args, "variant") and args.variant not in task_variants(args.task):
        parser.error("Variant is not defined for this task")
    if args.output.exists():
        parser.error("output must be a new directory (evidence is never overwritten)")
    if hasattr(args, "time_limit") and (not math.isfinite(args.time_limit) or args.time_limit <= 0):
        parser.error("time-limit must be finite and positive")
    if args.command == "incident-batch":
        from .incident_batch import incident_batch
        return incident_batch(args.output, args.freeze, args.tasks)
    if args.command == "incident-regrade":
        from .incident_regrade import regrade_batch
        result = regrade_batch(args.batch, args.output)
        print(json.dumps({k: v for k, v in result.items() if k != 'attempts'}, ensure_ascii=False))
        return 0
    if args.command == "suite-batch":
        if args.repetitions < 1:
            parser.error("repetitions must be positive")
        from .suite_session import suite_batch
        return suite_batch(args.output, args.repetitions)
    if args.command == "calibrate":
        if args.task in INCIDENT_FAMILIES:
            parser.error("Incident tasks use incident-batch with a validated freeze")
        if args.task in ALL_FAMILIES:
            parser.error("Suite generation uses suite-batch, not the historical diagnosis scale")
        if args.repetitions < 1:
            parser.error("repetitions must be positive")
        from .calibration import calibrate
        return calibrate(args.output, args.repetitions, args.time_limit, args.task)
    if args.command == "review":
        from .review import prepare_review
        print(json.dumps(prepare_review(args.batch, args.output), ensure_ascii=False))
        return 0
    if args.command == "codex":
        from .codex_runner import run_codex
        result = run_codex(args.variant, args.output, args.preflight, args.time_limit, args.task)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2 if result["status"] == "infrastructure_error" else 0
    if args.command == "validate":
        if args.task in INCIDENT_FAMILIES:
            from .incident_validation import validate_family
            result = validate_family(args.task, args.output)
            print(json.dumps(result, ensure_ascii=False))
            return 0 if result["passed"] else 1
        if args.task in ALL_FAMILIES:
            from .suite_validation import validate_family
            result = validate_family(args.task, args.output)
            print(json.dumps(result, ensure_ascii=False))
            return 0 if result["passed"] else 1
        if args.task == "resume_regression":
            from .resume_regression_validation import validate_references
        elif args.task == "auth_cache":
            from .auth_cache_validation import validate_references
        elif args.task == "idempotent_jobs":
            from .idempotent_jobs_validation import validate_references
        elif args.task == "live_pagination":
            from .live_pagination_validation import validate_references
        elif args.task == "authorization":
            from .authorization_validation import validate_references
        elif args.task == "async_jobs":
            from .async_jobs_validation import validate_references
        elif args.task == "cache_freshness":
            from .cache_freshness_validation import validate_references
        elif args.task == "pagination":
            from .pagination_validation import validate_references
        elif args.task == "concurrency":
            from .concurrency_validation import validate_references
        elif args.task == "idempotency":
            from .idempotency_validation import validate_references
        else:
            from .validation import validate_references
        result = validate_references(args.output)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["passed"] else 1
    session_type = Session
    server = serve(args.variant == "A")
    if args.task in ALL_FAMILIES:
        parser.error("Collection tasks use codex, suite-batch or incident-batch; direct historical session command is not supported")
    if args.task == "idempotency":
        from .idempotency import OrdersSession, serve_orders
        session_type, server = OrdersSession, serve_orders(args.variant)
    elif args.task == "concurrency":
        from .concurrency import ShippingSession, serve_shipping
        session_type, server = ShippingSession, serve_shipping(args.variant)
    elif args.task == "pagination":
        from .pagination import PaginationSession, serve_pages
        session_type, server = PaginationSession, serve_pages(args.variant)
    elif args.task == "authorization":
        from .authorization import AuthorizationSession, serve_authorization
        session_type, server = AuthorizationSession, serve_authorization(args.variant)
    elif args.task == "async_jobs":
        from .async_jobs import AsyncJobsSession, serve_async_jobs
        session_type, server = AsyncJobsSession, serve_async_jobs(args.variant)
    elif args.task == "cache_freshness":
        from .cache_freshness import CacheSession, serve_cache
        session_type, server = CacheSession, serve_cache(args.variant)
    elif args.task == "resume_regression":
        from .resume_regression import ResumeRegressionSession, serve_resume_regression
        session_type, server = ResumeRegressionSession, serve_resume_regression(args.variant)
    elif args.task == "auth_cache":
        from .auth_cache import AuthCacheSession, serve_auth_cache
        session_type, server = AuthCacheSession, serve_auth_cache(args.variant)
    elif args.task == "idempotent_jobs":
        from .idempotent_jobs import IdempotentJobsSession, serve_idempotent_jobs
        session_type, server = IdempotentJobsSession, serve_idempotent_jobs(args.variant)
    elif args.task == "live_pagination":
        from .live_pagination import LivePaginationSession, serve_live_pagination
        session_type, server = LivePaginationSession, serve_live_pagination(args.variant)
    with server as url:
        runner = session_type(args.variant, url, args.output)
        print(json.dumps({"task": public_task(args.task)}, ensure_ascii=False), flush=True)
        try:
            while not runner.submitted and not runner.infrastructure_error and not runner.termination:
                line = sys.stdin.readline(65537)
                if not line:
                    break
                with (args.output / "input.jsonl").open("a", encoding="utf-8") as handle:
                    handle.write(line)
                if len(line) > 65536:
                    print(json.dumps({"error": {"type": "tool_input_error", "message": "Input line too long; session closed"}}), flush=True)
                    break
                try:
                    call = strict_json(line)
                    if not isinstance(call, dict) or set(call) != {"tool", "arguments"}:
                        raise ValueError("Expected tool and arguments")
                    result = runner.dispatch(call["tool"], call["arguments"])
                except (ValueError, RecursionError):
                    result = {"error": {"type": "tool_input_error", "message": "Invalid JSON tool call"}}
                print(json.dumps(result, ensure_ascii=False), flush=True)
        finally:
            report = runner.finish()
        if report["status"] == "infrastructure_error":
            print(json.dumps({"error": {"type": "infrastructure_error", "message": "Session invalidated; see host report"}}), flush=True)
            return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
