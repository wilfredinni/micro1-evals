import argparse
import json
from pathlib import Path
import sys

from .api import serve, strict_json
from .session import Session, public_task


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
    args = parser.parse_args()
    if args.output.exists():
        parser.error("output must be a new directory (evidence is never overwritten)")
    if args.command == "codex":
        from .codex_runner import run_codex
        result = run_codex(args.variant, args.output, args.preflight)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 2 if result["status"] == "infrastructure_error" else 0
    if args.command == "validate":
        from .validation import validate_references
        result = validate_references(args.output)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["passed"] else 1
    with serve(args.variant == "A") as url:
        runner = Session(args.variant, url, args.output)
        print(json.dumps({"task": public_task()}, ensure_ascii=False), flush=True)
        try:
            while not runner.submitted and not runner.infrastructure_error:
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
