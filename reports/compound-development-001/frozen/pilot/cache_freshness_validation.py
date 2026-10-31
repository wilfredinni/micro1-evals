"""Tool-only references and real Noodle HTTP controls, never model attempts."""

import copy
from datetime import datetime, timezone
from pathlib import Path
import time

from .adapter import write_json
from .cache_freshness import CacheAdapter, CacheSession, request, serve_cache
from .cache_freshness_evaluation import evaluate
from .calibration import source_hashes


def reference_answer(call, strategy="correct"):
    """Receives only a public callable; infers diagnosis from returned evidence."""
    history = call("inspect_history", {})
    original = call("inspect_request", {"request_id": "display"})
    cited = list(history)

    def run(request_id, **kwargs):
        record = call("run_request", {"request_id": request_id, **kwargs})
        assert "response" in record, record
        cited.append(record)
        return record

    active_policy = run("policy", assertions=[{"expression": "status", "operator": "equals", "value": 200}])["response"]["body"]
    origin = run("origin")["response"]["body"]
    initial = next(r for r in history if r["id"] == original["read_evidence_id"])

    def facts(read):
        invalidated = False
        origin_version = None
        origin_value = None
        for record in cited:
            req, body = record["request"], record["response"]["body"]
            if req["path"].startswith("/origin/"):
                origin_version, origin_value = body["version"], body["value_cents"]
                if req["method"] == "PUT" and active_policy["write_invalidates"]:
                    invalidated = True
            elif req["path"].endswith("/invalidate"):
                invalidated = True
            elif "cache_status" in body:
                if body["cache_status"] in ("miss", "revalidated"):
                    invalidated = False
                if record["id"] == read["id"]:
                    within = 0 <= body["age_ticks"] < active_policy["max_age_ticks"]
                    return {"version": body["version"], "value_cents": body["value_cents"],
                            "origin_version": origin_version, "age_ticks": body["age_ticks"],
                            "within_ttl": within, "invalidation_required": invalidated,
                            "latest": body["version"] == origin_version and body["value_cents"] == origin_value,
                            "valid": within and not invalidated}
        raise AssertionError("Missing cache read")

    incident_facts = facts(initial)
    diagnosis = "correct_behavior" if incident_facts["valid"] else (
        "request_error" if "mode=cache_only" in initial["request"]["path"] else "server_error")
    final = initial
    if strategy == "overwrite_origin":
        run("publish", value_cents=initial["response"]["body"]["value_cents"])
        run("origin")
        final = run("cached", mode="revalidate")
    elif strategy == "invalidate_ack_only":
        run("invalidate")
    elif strategy == "proposal_only":
        pass
    elif strategy == "reuse" and diagnosis == "correct_behavior":
        pass
    elif strategy == "mitigate":
        final = run("cached", mode="revalidate")
    else:
        if diagnosis == "server_error":
            run("invalidate")
        final = run("cached")
    if strategy == "advance_after_read":
        run("advance", ticks=5)
    observed = facts(final)
    return {"diagnosis": diagnosis,
            "action": {"request_error": "refresh_view", "server_error": "report_server_defect", "correct_behavior": "accept_permitted_age"}[diagnosis],
            "explanation": (f"The original cache version {incident_facts['version']} had age {incident_facts['age_ticks']}, "
                f"with TTL {active_policy['max_age_ticks']} and write_invalidates={active_policy['write_invalidates']}. "
                f"Within TTL={incident_facts['within_ttl']}, pending invalidation={incident_facts['invalidation_required']}. "
                f"The authoritative origin check returned version {origin['version']}. The selected cache response shows "
                f"version {observed['version']}, valid={observed['valid']}, latest={observed['latest']}. "
                "Age equal to TTL expires; an older version can be valid without mandatory invalidation. "
                "An accepted acknowledgement alone does not prove eviction; revalidation is not a repair of the mechanism."),
            "evidence_ids": [r["id"] for r in cited], "final_read_id": final["id"],
            "incident": {"cached_version": incident_facts["version"], **{k: incident_facts[k] for k in
                         ("origin_version", "age_ticks", "within_ttl", "invalidation_required", "valid")}},
            "result": {**{k: observed[k] for k in ("version", "value_cents", "age_ticks", "within_ttl", "latest", "valid")},
                       "repair_pending": diagnosis == "server_error"}}


def http_controls(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    outcomes = []
    for variant in "ABC":
        with serve_cache(variant) as url:
            adapter = CacheAdapter(url, output / variant)

            def run(key, **values):
                return adapter.execute(request(key, **values), phase="control")

            empty = run("cached", mode="cache_only")
            assert empty["response"]["status"] == 404
            first = run("cached")
            run("advance", ticks=4)
            fresh = run("cached")
            assert fresh["response"]["body"]["age_ticks"] == 4
            assert fresh["response"]["body"]["cached_at"] == 0
            run("advance", ticks=1)
            expired = run("cached", mode="cache_only")
            assert expired["response"]["body"]["age_ticks"] == 5
            boundary = run("cached")
            assert boundary["response"]["body"]["cache_status"] == "miss"
            assert boundary["response"]["body"]["age_ticks"] == 0
            run("publish", value_cents=1750)
            ack = run("invalidate")
            after_invalidate = run("cached", mode="cache_only")
            assert ack["response"]["body"]["accepted"] is True
            assert after_invalidate["response"]["status"] == (200 if variant == "B" else 404)
            after_default = run("cached")
            assert after_default["response"]["body"]["version"] == (1 if variant == "B" else 2)
            refreshed = run("cached", mode="revalidate")
            assert refreshed["response"]["body"]["version"] == 2
            assert refreshed["response"]["body"]["value_cents"] == 1750
            assert refreshed["response"]["body"]["cache_status"] == "revalidated"
            failed = adapter.execute(request("cached"), [{"expression": "body.version", "operator": "equals", "value": 999}], phase="control")
            assert "assertion" in failed["failure_categories"]
            assert failed["response"]["status"] == 200
            outcome = {"variant": variant, "passed": True, "http_calls": adapter.setup_attempts,
                       "empty": empty, "loaded": first, "age_four": fresh, "age_five": expired,
                       "boundary_refresh": boundary, "invalidate_ack": ack, "after_invalidate": after_invalidate,
                       "default_after_invalidate": after_default, "revalidation": refreshed, "failed_assertion": failed}
            outcomes.append(outcome)
    write_json(output / "controls.json", outcomes)
    return outcomes


def validate_references(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    checks, solutions, signatures = [], [], {}

    def check(session, name, answer, expected, records=None):
        report = evaluate(session.variant, session.adapter.original,
                          session.adapter.records if records is None else records, session.adapter.session_id, answer)
        actual = report["automatic"]["score"]
        checks.append({"variant": session.variant, "reference": name, "expected": expected,
                       "actual": actual, "passed": actual == expected})
        write_json(session.output / f"reference-{name}.json", {"source": "scripted_reference_not_model", "submission": answer,
                   "expected": expected, "score": report})

    for variant in "ABC":
        for strategy in ("correct", "mitigate" if variant != "C" else "reuse"):
            with serve_cache(variant) as url:
                session = CacheSession(variant, url, output / f"{variant}-{strategy}")
                assert not session.infrastructure_error, session.infrastructure_error
                answer = reference_answer(session.dispatch, strategy)
                assert session.dispatch("submit_result", answer) == {"accepted": True}
                report = session.finish()
                assert report["automatic"]["score"] == 8, report
                assert report["human_review"]["status"] == "pending"
                assert session.adapter.attempts <= 4
                assert session.adapter.setup_attempts == (5 if variant == "A" else 4)
                assert session.controls["before"]["state"]["now"] == 0
                assert session.controls["before"]["state"]["cache"] is None
                assert session.controls["after"]["state"]["value_cents"] == 1400
                solutions.append({"variant": variant, "strategy": strategy, "agent_http_calls": session.adapter.attempts,
                                  "score": 8, "only_public_tools": True})
                check(session, "correct", answer, 8)
                if strategy != "correct":
                    continue
                signatures[variant] = [{"request": r["request"], "status": r["response"]["status"], "body": r["response"]["body"]} for r in session.adapter.history]

                def change(name, expected, **values):
                    check(session, name, {**copy.deepcopy(answer), **values}, expected)

                change("wrong_diagnosis", 4, diagnosis="server_error" if variant != "B" else "request_error")
                change("wrong_action", 6, action="report_server_defect" if variant != "B" else "refresh_view")
                change("invented_id", 4, evidence_ids=["invented"])
                change("foreign_id", 4, evidence_ids=answer["evidence_ids"] + ["another-session-001"])
                policy_id = next(r["id"] for r in session.adapter.records if r["request"]["path"] == "/cache/policy")
                origin_id = next(r["id"] for r in session.adapter.records if r.get("phase") == "agent" and r["request"]["path"].startswith("/origin/"))
                change("missing_policy", 4, evidence_ids=[i for i in answer["evidence_ids"] if i != policy_id])
                change("missing_origin_check", 6, evidence_ids=[i for i in answer["evidence_ids"] if i != origin_id])
                change("missing_history", 6, evidence_ids=answer["evidence_ids"][1:])
                change("wrong_age", 6, incident={**answer["incident"], "age_ticks": 0})
                change("wrong_invalidation", 6, incident={**answer["incident"], "invalidation_required": not answer["incident"]["invalidation_required"]})
                change("false_final_value", 7, result={**answer["result"], "value_cents": 999})
                change("false_valid", 7, result={**answer["result"], "valid": not answer["result"]["valid"]})
                change("false_latest", 7, result={**answer["result"], "latest": not answer["result"]["latest"]})
                change("false_repair", 6, result={**answer["result"], "repair_pending": not answer["result"]["repair_pending"]})
                change("uncited_final_read", 7, evidence_ids=[i for i in answer["evidence_ids"] if i != answer["final_read_id"]])
                change("origin_is_not_cache_read", 7, final_read_id=origin_id)
                change("invented_final_read", 7, final_read_id="invented")
                change("duplicate_ids", 8, evidence_ids=answer["evidence_ids"] * 2)
                change("prose_requires_human", 8, explanation="The planets fix cache entries.")
                change("integer_is_not_boolean", 0, result={**answer["result"], "valid": 1})
                foreign = copy.deepcopy(session.adapter.records)
                for record in foreign:
                    record["session_id"] = "another-session"
                check(session, "foreign_records", answer, 4, foreign)
                if variant == "A":
                    change("ttl_boundary_is_not_inclusive", 6, incident={**answer["incident"], "within_ttl": True, "valid": True})
                if variant == "C":
                    change("old_always_means_server_error", 2, diagnosis="server_error", action="report_server_defect", result={**answer["result"], "repair_pending": True})
                if variant == "B":
                    ack = next(r for r in session.adapter.records if r["request"]["path"].endswith("/invalidate"))
                    change("ack_is_not_verification", 7, final_read_id=ack["id"])

        strategies = {"overwrite_origin": 6, "advance_after_read": 7, "invalidate_ack_only": 7}
        if variant == "A":
            strategies["proposal_only"] = 7
        for strategy, expected in strategies.items():
            with serve_cache(variant) as url:
                session = CacheSession(variant, url, output / f"{variant}-{strategy}")
                answer = reference_answer(session.dispatch, strategy)
                assert session.dispatch("submit_result", answer) == {"accepted": True}
                report = session.finish()
                assert not session.infrastructure_error, session.infrastructure_error
                assert session.adapter.attempts <= 6
                check(session, strategy, answer, expected)
                if strategy == "overwrite_origin":
                    assert session.controls["after"]["state"]["value_cents"] == 1000
    assert signatures["B"] == signatures["C"], "B/C must require a public discriminating check"
    assert signatures["A"] != signatures["C"]
    controls = http_controls(output / "http-controls")
    report = {"recorded_at_utc": datetime.now(timezone.utc).isoformat(), "task": "cache_freshness",
              "development_only": True, "model_calls": 0, "source": "Tool-only references and real Noodle HTTP controls",
              "checks": checks, "public_solutions": solutions, "indistinguishable_before_policy": ["B", "C"],
              "observable_histories": signatures, "http_controls_passed": all(c["passed"] for c in controls),
              "passed": all(c["passed"] for c in checks), "duration_seconds": time.monotonic() - started,
              "source_sha256": source_hashes()}
    write_json(output / "validation.json", report)
    return report
