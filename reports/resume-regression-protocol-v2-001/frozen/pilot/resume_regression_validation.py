"""Development references and negative controls, using real Noodle/HTTP replays."""

import copy
import hashlib
from pathlib import Path
import time

from .adapter import ToolError, write_json
from .session import public_task
from .resume_regression import ResumeRegressionSession, serve_resume_regression, _serve_case, http_json
from .resume_regression_evaluation import evaluate
from .resume_regression_plan import validate_plan
from .resume_regression_reference import solve, solve_alternative

ROOT = Path(__file__).resolve().parent.parent


def source_hashes():
    paths = sorted((ROOT / "pilot").glob("resume_regression*.py")) + sorted((ROOT / "tests").glob("test_resume_regression*.py"))
    paths += [ROOT / "public/resume_regression.json", ROOT / "rubrics/resume_regression.json", ROOT / "RESUME-REGRESSION.md"]
    return {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest() for path in paths if path.exists()}


def validate_references(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    checks, solutions = [], []

    def check(name, passed, **extra):
        checks.append({"reference": name, "passed": bool(passed), **extra})

    for mode, policy in (("primary", solve), ("alternative", solve_alternative)):
        with serve_resume_regression() as url:
            session = ResumeRegressionSession("A", url, output / mode)
            answer = policy(session.dispatch, session.task)
            exploration_duration = time.monotonic() - session.started
            check(mode + "-no-replay-before-submit", not (session.output / "regression-evaluation.json").exists())
            received = session.dispatch("submit_result", answer)
            check(mode + "-receipt-only", received == {"accepted": True} and not (session.output / "regression-evaluation.json").exists())
            report = session.finish()
            check(mode + "-positive", report["automatic"]["score"] == 8, actual=report["automatic"]["score"])
            check(mode + "-budget", session.adapter.attempts <= 10 and exploration_duration < public_task("resume_regression")["budgets"]["wall_time_limit_seconds"],
                  http_calls=session.adapter.attempts, duration_seconds=exploration_duration)
            check(mode + "-all-clean-replays", len(report["regression_evaluation"]["replays"]) == 7
                  and all(row["http_calls"] <= 10 for row in report["regression_evaluation"]["replays"].values()))
            check(mode + "-pending-human", report["human_review"]["status"] == "pending" and report["complete_success"] is None)
            solutions.append({"reference": mode, "automatic_score": report["automatic"]["score"], "http_calls": session.adapter.attempts,
                              "exploration_duration_seconds": exploration_duration, "replay": report["regression_evaluation"],
                              "only_public_tools": True, "policy_interface": "(tool, public_packet)"})
            if mode == "primary":
                source_answer, source_records, source_session_id = copy.deepcopy(answer), copy.deepcopy(session.adapter.records), session.adapter.session_id

    def score_case(name, answer, should_pass=False):
        folder = output / name
        folder.mkdir()
        report = evaluate("A", None, source_records, source_session_id, answer, output=folder)
        write_json(folder / "score.json", report)
        write_json(folder / "submission.json", answer)
        check(name, (report["automatic"]["score"] == 8) == should_pass and report["status"] != "infrastructure_error",
              automatic_score=report["automatic"]["score"], status=report["status"], criteria=report["automatic"]["criteria"])

    plans = {}
    for name in ("count_only", "set_only", "status_only", "always_false", "no_interruption", "zero_progress", "any_422", "hardcoded_count"):
        plans[name] = copy.deepcopy(source_answer)
    final = lambda name: plans[name]["regression"]["steps"][-1]
    final("count_only")["assertions"] = [{"op": "count_equals", "actual": "body.ids", "expected": {"ref": "expected"}}]
    final("set_only")["assertions"] = [{"op": "set_equals", "actual": "body.ids", "expected": {"ref": "expected"}}]
    final("status_only")["assertions"] = [{"op": "equals", "actual": "status", "expected": 200}]
    final("always_false")["assertions"].append({"op": "equals", "actual": "status", "expected": 599})
    plans["no_interruption"]["regression"]["steps"][1]["request"]["body"]["successful_pages"] = None
    plans["no_interruption"]["regression"]["steps"][3]["assertions"] = []
    plans["zero_progress"]["regression"]["steps"][1]["request"]["body"]["successful_pages"] = 0
    plans["zero_progress"]["regression"]["steps"][3]["assertions"] = []
    final("any_422")["assertions"] = [{"op": "not_equals", "actual": "body.state", "expected": "failed"}]
    final("hardcoded_count")["assertions"] = [{"op": "count_equals", "actual": "body.ids", "expected": 7}]
    for name, answer in plans.items():
        score_case(name, answer)

    # Invalid submitted DSL is rejected before it can cause HTTP or count as a detection.
    invalids = {}
    for name in ("hardcoded_job", "exploration_state", "hardcoded_cursor", "invented_assertion", "invented_ref", "invalid_endpoint", "hardcoded_ids", "free_javascript", "invalid_body"):
        invalids[name] = copy.deepcopy(source_answer)
    invalids["hardcoded_job"]["regression"]["steps"][-1]["request"]["job_id"] = source_answer["incident"]["job_id"]
    invalids["exploration_state"]["regression"]["steps"][-1]["request"]["job_id"] = {"ref": source_records[0]["id"]}
    invalids["hardcoded_cursor"]["regression"]["steps"].append({"id": "cursor", "request": {"method": "GET", "path": "/source/records", "cursor": "a" * 32}, "capture": {}, "assertions": []})
    invalids["invented_assertion"]["regression"]["steps"][-1]["assertions"][0]["op"] = "guarantee"
    invalids["invented_ref"]["regression"]["steps"][-1]["assertions"][1]["expected"] = {"ref": "unseen"}
    invalids["invalid_endpoint"]["regression"]["steps"][0]["request"]["path"] = "http://outside.invalid/"
    invalids["hardcoded_ids"]["regression"]["steps"][-1]["assertions"][1]["expected"] = source_answer["incident"]["expected_ids"]
    invalids["free_javascript"]["regression"]["steps"][-1]["tests"] = "throw new Error('injected')"
    invalids["invalid_body"]["regression"]["steps"][1]["request"]["body"]["successful_pages"] = True
    for name, answer in invalids.items():
        score_case(name, answer)

    evidence_cases = {"invented_evidence": {**copy.deepcopy(source_answer), "evidence_ids": ["foreign-session-001"]},
                      "invented_ids": {**copy.deepcopy(source_answer), "incident": {**source_answer["incident"], "missing_ids": ["invented"]}}}
    # Reuse the already executed unchanged regression for evidence-only checks.
    from .resume_regression_evaluation import incident_evidence
    for name, answer in evidence_cases.items():
        evidence = incident_evidence(source_records, source_session_id, answer)
        check(name, not evidence["supported"] or not evidence["truthful"], evidence=evidence)
        write_json(output / f"{name}.json", {"submission": answer, "evaluation": evidence})

    controls = []
    for implementation in ("buggy", "fixed"):
        for dataset in ("base", "remapped"):
            with _serve_case(implementation, dataset) as (url, state):
                _, _, manifest = http_json(url, "GET", "/source/manifest")
                status, _, created = http_json(url, "POST", "/imports", {})
                _, _, completed = http_json(url, "POST", f'/imports/{created["id"]}/run', {})
                chain = completed["requests"]
                valid = (status == 201 and completed["state"] == "completed" and completed["ids"] == manifest["ids"]
                         and all(row["status"] == 200 for row in chain) and all("cursor=" in row["path"] for row in chain[1:]))
                check(f"normal-{implementation}-{dataset}", valid)
                controls.append({"implementation": implementation, "dataset": dataset, "agent_control_http": state["agent_http"], "upstream_http": state["upstream_http"]})
    write_json(output / "normal-controls.json", controls)
    report = {"passed": all(row["passed"] for row in checks), "status": "passed" if all(row["passed"] for row in checks) else "failed", "checks": checks, "solutions": solutions,
              "capability": "regression_design", "rubric_version": "resume-regression-rubric-1", "source_sha256": source_hashes(),
              "duration_seconds": time.monotonic() - started, "model_calls": 0, "human_review": "pending", "development_only": True}
    write_json(output / "validation.json", report)
    return report
