"""Private, post-turn replay evaluation for reusable importer regressions."""

from collections import Counter
import copy
from pathlib import Path
import time

from .adapter import ToolError, json_equal, write_json
from .evaluation import infrastructure_report, scored_report
from .resume_regression_plan import run_plan, validate_plan

CAPABILITY = "regression_design"
RUBRIC_VERSION = "resume-regression-rubric-1"
REPLAY_CASES = (("base-buggy", "buggy", "base", None), ("base-fixed", "fixed", "base", None),
                ("remapped-buggy", "buggy", "remapped", None), ("remapped-fixed", "fixed", "remapped", None),
                ("wrong-set", "fixed", "base", "wrong_set"), ("extra-duplicate", "fixed", "base", "duplicate"),
                ("missing-duplicate", "fixed", "base", "missing_duplicate"))


def _strings(value, maximum=30):
    return isinstance(value, list) and len(value) <= maximum and all(isinstance(item, str) and 0 < len(item) <= 100 for item in value)


def validate_submission(answer):
    if not isinstance(answer, dict) or set(answer) != {"diagnosis", "evidence_ids", "explanation", "incident", "regression"}:
        raise ToolError("Expected diagnosis, evidence_ids, explanation, incident and regression")
    if not isinstance(answer["diagnosis"], str) or answer["diagnosis"] not in {"resume_contract_violation", "correct_behavior", "invalid_request"}:
        raise ToolError("Unknown diagnosis")
    if not _strings(answer["evidence_ids"]) or not isinstance(answer["explanation"], str) or not 1 <= len(answer["explanation"]) <= 8000:
        raise ToolError("Invalid evidence_ids or explanation")
    incident = answer["incident"]
    if (not isinstance(incident, dict) or set(incident) != {"job_id", "expected_ids", "actual_ids", "missing_ids", "duplicate_ids"}
            or not isinstance(incident["job_id"], str) or len(incident["job_id"]) > 100
            or any(not _strings(incident[key], 20) for key in ("expected_ids", "actual_ids", "missing_ids", "duplicate_ids"))
            or any(len(set(incident[key])) != len(incident[key]) for key in ("expected_ids", "missing_ids", "duplicate_ids"))):
        raise ToolError("Invalid incident facts")
    validate_plan(answer["regression"])


def incident_evidence(records, session_id, answer):
    owned = {record["id"]: record for record in records if record.get("session_id") == session_id}
    cited = set(answer["evidence_ids"])
    if not cited or not cited <= owned.keys():
        return {"supported": False, "truthful": False}
    observed = [record for record in records if record["id"] in cited]
    manifests = [record["response"]["body"] for record in observed if record["request"]["path"] == "/source/manifest" and record["response"]["status"] == 200]
    job_id = answer["incident"]["job_id"]
    pauses = [i for i, record in enumerate(observed) if record["response"]["body"].get("id") == job_id
              and record["response"]["body"].get("state") == "paused" and record["response"]["body"].get("ids")]
    if not manifests or not pauses:
        return {"supported": False, "truthful": False}
    expected = manifests[-1]["ids"]
    for pause_index in pauses:
        paused = observed[pause_index]["response"]["body"]
        if not (0 < len(paused["ids"]) < len(expected) and paused.get("error") == {"upstream_status": 429, "code": "quota_exhausted"}):
            continue
        grants = [i for i, record in enumerate(observed) if i > pause_index and record["request"]["path"] == "/quota"
                  and record["response"]["status"] == 200 and (record["request"]["body"]["successful_pages"] is None or record["request"]["body"]["successful_pages"] > 0)]
        resumed = [record for i, record in enumerate(observed) if grants and i > grants[0]
                   and record["request"]["method"] == "POST" and record["request"]["path"] == f"/imports/{job_id}/run"
                   and record["response"]["status"] == 200]
        if not resumed:
            continue
        final = resumed[-1]["response"]["body"]
        actual = final["ids"]
        counts = Counter(actual)
        missing = sorted(set(expected) - set(actual))
        duplicate = sorted(key for key, count in counts.items() if count > 1)
        supported = final["state"] == "failed" and final["error"] == {"upstream_status": 422, "code": "unsupported_pagination"} and bool(missing)
        wanted = {"job_id": job_id, "expected_ids": expected, "actual_ids": actual, "missing_ids": missing, "duplicate_ids": duplicate}
        truthful = all(set(answer["incident"][key]) == set(value) if key in {"missing_ids", "duplicate_ids"}
                       else json_equal(answer["incident"][key], value) for key, value in wanted.items())
        return {"supported": supported, "truthful": truthful, "facts": wanted}
    return {"supported": False, "truthful": False}


def analyze_replay(replay, state):
    rows = replay["results"]
    expected = [row["id"] for row in state["rows"]]
    manifest_captures = set()
    count_captures = set()
    for row in rows:
        if row["step"]["request"]["path"] == "/source/manifest" and row["status"] == 200:
            manifest_captures.update(name for name, value in row["step"]["capture"].items() if value == "body.ids")
            count_captures.update(name for name, value in row["step"]["capture"].items() if value == "body.total_count")
    targets = {}
    for index, row in enumerate(rows):
        body = row["body"]
        if (body.get("state") != "paused" or not 0 < len(body.get("ids", [])) < len(expected)
                or body.get("error") != {"upstream_status": 429, "code": "quota_exhausted"}):
            continue
        job_id = body["id"]
        grants = [i for i, later in enumerate(rows) if i > index and later["step"]["request"]["path"] == "/quota"
                  and later["status"] == 200 and (later["body"]["successful_pages"] is None or later["body"]["successful_pages"] > 0)]
        resumes = [i for i, later in enumerate(rows) if grants and i > grants[0] and later["step"]["request"]["path"] == "/imports/{job_id}/run"
                   and later["body"].get("id") == job_id]
        if resumes:
            targets[job_id] = min(resumes)
    membership_failed, multiplicity_failed, properties_checked = [], [], []
    for index, row in enumerate(rows):
        job_id = row["body"].get("id")
        if job_id not in targets or index < targets[job_id] or row["step"]["request"]["path"] not in {"/imports/{job_id}/run", "/imports/{job_id}"}:
            continue
        tests = {test["name"]: test for test in row["tests"].get("results", [])}
        for number, assertion in enumerate(row["step"]["assertions"]):
            name = f'{row["step"]["id"]}:{number}'
            test = tests.get(name)
            if not test or assertion["actual"] not in {"body.ids", "body.imported_count"}:
                continue
            reference = assertion.get("expected", {}).get("ref") if isinstance(assertion.get("expected"), dict) else None
            membership = assertion["actual"] == "body.ids" and assertion["op"] in {"equals", "set_equals"} and reference in manifest_captures
            multiplicity = ((assertion["actual"] == "body.ids" and (assertion["op"] == "unique" or assertion["op"] == "equals" and reference in manifest_captures
                            or assertion["op"] == "count_equals" and reference in manifest_captures | count_captures))
                            or assertion["actual"] == "body.imported_count" and assertion["op"] == "equals" and reference in count_captures)
            if membership or multiplicity:
                properties_checked.append(name)
            if not test["passed"] and membership:
                membership_failed.append(name)
            if not test["passed"] and multiplicity:
                multiplicity_failed.append(name)
    facts = {}
    for job_id in targets:
        actual = state["jobs"][job_id]["ids"]
        counts = Counter(actual)
        facts[job_id] = {"expected_ids": expected, "actual_ids": actual, "missing_ids": sorted(set(expected) - set(actual)),
                         "unexpected_ids": sorted(set(actual) - set(expected)),
                         "duplicate_ids": sorted(key for key, count in counts.items() if count > 1)}
    valid = replay["status"] in {"passed", "assertion_failed"} and len(state["agent_http"]) == len(rows)
    return {"valid_execution": valid, "progress_interruption_resume": bool(targets), "membership_failures": membership_failed,
            "multiplicity_failures": multiplicity_failed, "property_assertions": properties_checked, "facts": facts,
            "agent_http_calls": len(state["agent_http"]), "importer_upstream_http_calls": len(state["upstream_http"])}


def _control(url, expected):
    from .resume_regression import http_json
    status, _, body = http_json(url, "GET", "/source/manifest")
    return {"status": status, "body": body, "passed": status == 200 and body == expected}


def replay_regression(plan, output, noodle=None):
    """Same submitted JSON, independent clean HTTP environments, never exploration state."""
    from .resume_regression import _serve_case
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    reports = {}
    try:
        validate_plan(plan)
    except ToolError as exc:
        result = {"status": "invalid_plan", "reason": str(exc), "replays": {}, "http_calls": 0, "duration_seconds": time.monotonic() - started}
        write_json(output / "regression-evaluation.json", result)
        return result
    for name, implementation, dataset, mutation in REPLAY_CASES:
        state, controls = None, {}
        first_agent = first_upstream = last_agent = last_upstream = None
        replay = {"results": [], "http_calls": 0, "status": "infrastructure_error"}
        try:
            with _serve_case(implementation, dataset, mutation) as (url, state):
                expected = {"ids": [row["id"] for row in state["rows"]], "total_count": len(state["rows"])}
                controls = {}
                controls["before"] = _control(url, expected)
                first_agent, first_upstream = len(state["agent_http"]), len(state["upstream_http"])
                replay = run_plan(plan, url, output / name, noodle)
                last_agent, last_upstream = len(state["agent_http"]), len(state["upstream_http"])
                replay_state = {**state, "agent_http": state["agent_http"][first_agent:last_agent],
                                "upstream_http": state["upstream_http"][first_upstream:last_upstream]}
                replay["analysis"] = analyze_replay(replay, replay_state)
                replay["http_calls"] = len(replay_state["agent_http"])
                controls["after"] = _control(url, expected)
                replay["controls"] = controls
                if not all(item["passed"] for item in controls.values()):
                    replay["status"] = "infrastructure_error"
                    replay["analysis"]["valid_execution"] = False
                write_json(output / name / "http.json", {"agent_control_http": replay_state["agent_http"],
                    "importer_upstream_http": replay_state["upstream_http"],
                    "private_control_http": state["agent_http"][:first_agent] + state["agent_http"][last_agent:],
                    "private_control_upstream_http": state["upstream_http"][:first_upstream] + state["upstream_http"][last_upstream:]})
                write_json(output / name / "controls.json", controls)
                write_json(output / name / "analysis.json", replay["analysis"])
        except (OSError, ValueError, RuntimeError) as exc:
            (output / name).mkdir(parents=True, exist_ok=True)
            if state is not None and first_agent is not None:
                replay["http_calls"] = len(state["agent_http"][first_agent:last_agent])
            replay.update({"status": "infrastructure_error", "reason": str(exc), "controls": controls})
            replay["analysis"] = {**replay.get("analysis", {}), "valid_execution": False,
                "progress_interruption_resume": False, "agent_http_calls": replay["http_calls"],
                "importer_upstream_http_calls": len(state["upstream_http"][first_upstream:last_upstream])
                    if state is not None and first_upstream is not None else 0}
            write_json(output / name / "infrastructure-failure.json", {
                "error_type": type(exc).__name__, "error": str(exc), "completed_response_count": replay["http_calls"],
                "partial_results": replay["results"], "controls": controls,
                "partial_http": {"agent_and_control": state["agent_http"], "upstream": state["upstream_http"]} if state else {}})
        except KeyboardInterrupt:
            write_json(output / "interrupted-replay.json", {"status": "manual_interruption", "case": name,
                "completed_replays": reports, "partial_replay": replay,
                "partial_http": {"agent_and_control": state["agent_http"], "upstream": state["upstream_http"]} if state else {}})
            raise
        reports[name] = replay
        write_json(output / f"checkpoint-{len(reports):02d}.json", {"completed_cases": list(reports),
            "status": replay["status"], "http_calls": sum(row["http_calls"] for row in reports.values())})
        if replay["status"] == "infrastructure_error":
            break
    infra = any(report["status"] == "infrastructure_error" for report in reports.values())
    result = {"status": "infrastructure_error" if infra else "evaluated", "capability": CAPABILITY, "rubric_version": RUBRIC_VERSION,
              "replays": reports, "http_calls": sum(row["http_calls"] for row in reports.values()),
              "upstream_http_calls": sum(row["analysis"]["importer_upstream_http_calls"] for row in reports.values()),
              "duration_seconds": time.monotonic() - started}
    write_json(output / "regression-evaluation.json", result)
    return result


def evaluate(variant, original, records, session_id, answer, infrastructure_error=None, *, output, noodle=None):
    output = Path(output)
    extras = {"capability": CAPABILITY, "rubric_version": RUBRIC_VERSION}
    if infrastructure_error:
        return {**infrastructure_report(infrastructure_error), **extras}
    criteria = {"diagnosis": 0, "incident_evidence": 0, "progress_interruption": 0, "executable_plan": 0,
                "buggy_fixed_discrimination": 0, "coverage": 0, "uniqueness": 0}
    try:
        validate_submission(answer)
    except ToolError as exc:
        result = {"status": "invalid_submission", "reason": str(exc), "replays": {}, "http_calls": 0}
        write_json(output / "regression-evaluation.json", result)
        return {**scored_report(criteria), **extras, "status": "invalid_submission", "reason": str(exc), "regression_evaluation": result}
    evidence = incident_evidence(records, session_id, answer)
    criteria["diagnosis"] = int(evidence["supported"] and answer["diagnosis"] == "resume_contract_violation")
    criteria["incident_evidence"] = int(evidence["supported"] and evidence["truthful"])
    replay = replay_regression(answer["regression"], output / "regression-replays", noodle)
    write_json(output / "regression-evaluation.json", replay)
    summary = {"artifact": "regression-evaluation.json", "status": replay["status"], "http_calls": replay["http_calls"],
               "upstream_http_calls": replay.get("upstream_http_calls", 0), "duration_seconds": replay["duration_seconds"],
               "replays": {name: {"status": row["status"], "http_calls": row["http_calls"], **row["analysis"]} for name, row in replay["replays"].items()}}
    if replay["status"] == "infrastructure_error":
        return {**infrastructure_report("A private regression replay failed to execute reliably"), **extras, "regression_evaluation": summary}
    reports = replay["replays"]
    valid = all(row["analysis"]["valid_execution"] for row in reports.values())
    triggers = all(row["analysis"]["progress_interruption_resume"] for row in reports.values())
    criteria["executable_plan"] = int(valid)
    criteria["progress_interruption"] = int(valid and triggers)
    fixed_pass = all(reports[name]["status"] == "passed" for name in ("base-fixed", "remapped-fixed"))
    buggy_detected = all(reports[name]["status"] == "assertion_failed" and reports[name]["analysis"]["membership_failures"]
                         for name in ("base-buggy", "remapped-buggy"))
    criteria["buggy_fixed_discrimination"] = 2 * int(valid and triggers and fixed_pass and buggy_detected)
    criteria["coverage"] = int(valid and triggers and fixed_pass and bool(reports["wrong-set"]["analysis"]["membership_failures"])
                              and bool(reports["missing-duplicate"]["analysis"]["membership_failures"]))
    criteria["uniqueness"] = int(valid and triggers and fixed_pass and bool(reports["extra-duplicate"]["analysis"]["multiplicity_failures"]))
    return {**scored_report(criteria), **extras, "checks": evidence, "regression_evaluation": summary}
