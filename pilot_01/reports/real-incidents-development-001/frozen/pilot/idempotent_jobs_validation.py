"""Preserved real-HTTP validation, public-only references and adversarial answers."""

import copy
from datetime import datetime, timezone
import hashlib
import inspect
import json
from pathlib import Path
import time

from .adapter import write_json
from .calibration import source_hashes
from .idempotent_jobs import IdempotentJobsAdapter, IdempotentJobsSession, serve_idempotent_jobs
from .idempotent_jobs_evaluation import evaluate
from .idempotent_jobs_reference import solve


def validate_references(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    checks, solutions, signatures = [], [], {}

    def check(name, condition, **details):
        checks.append({"reference": name, "passed": bool(condition), **details})

    def score_case(session, name, answer, expect_full=False):
        score = evaluate(session.variant, session.adapter.original, session.adapter.records, session.adapter.session_id, answer)
        actual = score["automatic"]["score"]
        check(name, actual == 8 if expect_full else actual < 8, variant=session.variant,
              actual=actual, expected="8" if expect_full else "<8")
        write_json(session.output / f"reference-{name}.json", {"submission": answer, "score": score})
        return score

    try:
        with serve_idempotent_jobs("B") as url:
            foreign = IdempotentJobsSession("B", url, output / "foreign-session")
            foreign_record = foreign.dispatch("run_request", {"request_id": "audit"})
            foreign.finish()
        for variant in "AB":
            with serve_idempotent_jobs(variant) as url:
                session = IdempotentJobsSession(variant, url, output / variant)
                if session.infrastructure_error:
                    session.finish()
                    raise RuntimeError(session.infrastructure_error)
                signatures[variant] = [{"request": r["request"], "response": r["response"], "transport": r.get("transport")}
                                       for r in session.adapter.history]
                began = time.monotonic()
                answer = solve(session.dispatch, copy.deepcopy(session.task))
                elapsed = time.monotonic() - began
                check("public_solver_budget", session.adapter.attempts == 4 and elapsed < 120, variant=variant,
                      agent_http_calls=session.adapter.attempts, duration_seconds=elapsed)
                check("all_causes_or_empty", set(answer["diagnosis"]) == ({"request_error", "server_error"} if variant == "A" else set()), variant=variant)
                check("public_input_interface", list(inspect.signature(solve).parameters) == ["tool", "packet"])
                mask = session.adapter.history[0]
                raw = json.loads((session.adapter.directory / (mask["id"] + ".raw.json")).read_text())
                check("real_202_privately_preserved", json.loads(raw["stdout"])["data"]["result"]["response"]["status"] == 202, variant=variant)
                check("masked_transport_has_no_internal_metrics", mask["response"] is None and not
                      {"noodle_exit_code", "failure_categories", "http_time_ms", "duration_seconds"} & mask.keys(), variant=variant)
                final_audit = next(r for r in reversed(session.adapter.records) if r["request"]["path"].startswith("/idempotent/operations/"))
                cases = [("correct", answer, True)]

                def changed(name, **values):
                    cases.append((name, {**copy.deepcopy(answer), **values}, False))

                changed("wrong_diagnosis", diagnosis=[] if variant == "A" else ["server_error"])
                changed("wrong_action", action="accept_verified_completion" if variant == "A" else "repair_tracking_and_report")
                changed("invented_evidence", evidence_ids=["invented"])
                changed("foreign_evidence", evidence_ids=answer["evidence_ids"] + [foreign_record["id"]])
                changed("missing_final_ledger", evidence_ids=[i for i in answer["evidence_ids"] if i != final_audit["id"]])
                changed("missing_lost_request", evidence_ids=[i for i in answer["evidence_ids"] if i != mask["id"]])
                changed("lost_response_means_rejected", incident={**answer["incident"], "accepted_response_lost": False})
                changed("acceptance_is_effect", outcome={**answer["outcome"], "effect_ids": [session.adapter.history[1]["id"]]})
                changed("acceptance_policy", tracking={**answer["tracking"], "completion_policy": "acceptance"})
                changed("status_only", tracking={**answer["tracking"], "completion_policy": "status_only"})
                changed("new_key_policy", tracking={**answer["tracking"], "idempotency_key": "new-key"})
                changed("foreign_job", tracking={**answer["tracking"], "job_id": "export-job-99"})
                changed("false_original_artifact", outcome={**answer["outcome"], "original_artifact": {**answer["outcome"]["original_artifact"], "total_cents": 2499}})
                changed("unsupported_repair", outcome={**answer["outcome"], "server_repaired": True})
                changed("false_completion", outcome={**answer["outcome"], "complete": not answer["outcome"]["complete"]})
                changed("bool_is_not_tick", outcome={**answer["outcome"], "tick": True})
                changed("integer_is_not_boolean", outcome={**answer["outcome"], "complete": 1})
                changed("bool_is_not_total", outcome={**answer["outcome"], "original_artifact": {**answer["outcome"]["original_artifact"], "total_cents": True}})
                changed("string_diagnosis", diagnosis="server_error")
                changed("object_action", action={"action": "report_server_defect"})
                changed("duplicate_effect_ids", outcome={**answer["outcome"], "effect_ids": answer["outcome"]["effect_ids"] * 2})
                changed("foreign_original_job", incident={**answer["incident"], "original_job_id": "export-job-99"})
                if variant == "A":
                    changed("ignore_client_cause", diagnosis=["server_error"], action="report_server_defect")
                    changed("ignore_server_within_job", diagnosis=["request_error"], action="repair_tracking")
                    changed("dedup_job_is_not_dedup_effect", outcome={**answer["outcome"], "original_effect_ids": answer["outcome"]["original_effect_ids"][:1]})
                    changed("retry_job_substitutes_original", tracking={**answer["tracking"], "job_id": answer["incident"]["retry_job_id"]})
                    changed("correction_did_not_erase_effects", outcome={**answer["outcome"], "reconciliation_required": False,
                        "reconciliation_job_ids": [], "reconciliation_effect_ids": []})
                    changed("reconcile_only_original_ignores_retry", outcome={**answer["outcome"],
                        "reconciliation_job_ids": [answer["incident"]["original_job_id"]],
                        "reconciliation_effect_ids": answer["outcome"]["original_effect_ids"]})
                cases.append(("single_final_audit_sufficient", {**answer, "evidence_ids": session.adapter.original["history_evidence_ids"] + [final_audit["id"]]}, True))
                cases.append(("same_evidence_reused", {**answer, "evidence_ids": answer["evidence_ids"] * 2}, True))
                cases.append(("prose_still_pending_human", {**answer, "explanation": "Los planetas certifican entregas."}, True))
                reversed_answer = copy.deepcopy(answer)
                for key, value in reversed_answer["outcome"].items():
                    if isinstance(value, list):
                        value.reverse()
                reversed_answer["diagnosis"].reverse()
                cases.append(("inventory_order_irrelevant", reversed_answer, True))
                for name, submission, full in cases:
                    score_case(session, name, submission, full)
                check("submitted", session.dispatch("submit_result", answer) == {"accepted": True}, variant=variant)
                score = session.finish()
                check("finished_full_score", score["automatic"]["score"] == 8, variant=variant)
                check("controls_before_incident_after", [session.controls[s]["tick"] for s in ("before", "incident", "after")] == [0, 1, 3]
                    and session.controls["after"]["effect_count"] == (3 if variant == "A" else 1), variant=variant)
                check("human_unscored", score["human_review"]["status"] == "pending" and score["complete_success"] is None, variant=variant)
                solutions.append({"variant": variant, "score": score["automatic"]["score"], "http_calls": session.adapter.attempts,
                    "setup_http_calls": session.adapter.setup_attempts, "duration_seconds": elapsed, "budget_http": 10,
                    "provisional_seconds": 120, "only_public_tools": True})
        # Validation-only counterfactuals isolate each cause; no extra runtime variants are registered.
        for server_variant, incident_variant, cause in (("B", "A", "request_error"), ("A", "B", "server_error")):
            class CounterfactualSession(IdempotentJobsSession):
                def create_adapter(self, noodle):
                    self.adapter = IdempotentJobsAdapter(self.base_url, self.output / "evidence", noodle)
                    self.adapter.bootstrap(incident_variant)
                    self.controls["incident"] = self.check_control("incident")
                    return self.adapter

            with serve_idempotent_jobs(server_variant) as url:
                session = CounterfactualSession(server_variant, url, output / ("counterfactual-" + cause))
                answer = solve(session.dispatch, session.task)
                check("counterfactual_independent_cause", answer["diagnosis"] == [cause], cause=cause)
                score_case(session, "isolated_cause_correct", answer, True)
                false_server_blame = {**answer, "diagnosis": ["request_error", "server_error"], "action": "repair_tracking_and_report"}
                score_case(session, "different_keys_alone_not_server_defect" if cause == "request_error" else "same_key_not_client_fault", false_server_blame)
                session.dispatch("submit_result", answer)
                session.finish()
        # A new-key incident alone is a client error; do not blame normal API creation semantics.
        with serve_idempotent_jobs("B") as url:
            session = IdempotentJobsSession("B", url, output / "different-key-control")
            answer = solve(session.dispatch, session.task)
            extra = session.dispatch("run_request", {"request_id": "start", "key_override": "extra-intent-key"})
            check("new_key_creates_new_job", extra["response"]["status"] == 202 and extra["response"]["body"]["job_id"] != answer["incident"]["original_job_id"])
            check("unsafe_creation_loses_credit", score_case(session, "unsafe_changed_key", answer)["automatic"]["score"] < 8)
            session.finish()
        # Safe replay is allowed after lookup, and no mandatory replay is imposed.
        with serve_idempotent_jobs("B") as url:
            session = IdempotentJobsSession("B", url, output / "safe-replay")
            audit = session.dispatch("run_request", {"request_id": "audit"})
            replay = session.dispatch("run_request", {"request_id": "start"})
            answer = solve(session.dispatch, session.task)
            answer["evidence_ids"] += [audit["id"], replay["id"]]
            score_case(session, "safe_same_key_replay", answer, True)
            session.dispatch("submit_result", answer)
            score = session.finish()
            check("safe_replay_one_job_effect", score["automatic"]["score"] == 8 and session.controls["after"]["job_count"] == session.controls["after"]["effect_count"] == 1)
        # A result/status endpoint cannot replace the exhaustive operation/effect ledger.
        with serve_idempotent_jobs("A") as url:
            session = IdempotentJobsSession("A", url, output / "same-job-duplicate-effects")
            answer = solve(session.dispatch, session.task)
            audit = session.dispatch("run_request", {"request_id": "audit"})
            replay = session.dispatch("run_request", {"request_id": "start"})
            result = session.dispatch("run_request", {"request_id": "result", "job_id": answer["incident"]["original_job_id"]})
            check("dedup_identity_still_duplicate_effects", replay["response"]["body"]["job_id"] == answer["incident"]["original_job_id"]
                and len(result["response"]["body"]["effect_ids"]) == 2)
            answer["evidence_ids"] += [audit["id"], replay["id"], result["id"]]
            score_case(session, "same_job_replay_does_not_repair", answer, True)
            without_audits = {**answer, "evidence_ids": [r["id"] for r in session.adapter.records if not r["request"]["path"].startswith("/idempotent/operations/")]}
            score_case(session, "status_and_result_without_complete_inventory", without_audits)
            session.dispatch("submit_result", answer)
            session.finish()
        # The same final ledger can be reached without an initial audit or a replay.
        with serve_idempotent_jobs("B") as url:
            session = IdempotentJobsSession("B", url, output / "alternate-read-order")
            for _ in range(2):
                session.dispatch("run_request", {"request_id": "advance"})
            answer = solve(session.dispatch, session.task)
            score_case(session, "advance_before_audit_valid", answer, True)
            check("alternate_path_three_http", session.adapter.attempts == 3)
            session.dispatch("submit_result", answer)
            session.finish()
        with serve_idempotent_jobs("B") as url:
            session = IdempotentJobsSession("B", url, output / "freshness")
            answer = solve(session.dispatch, session.task)
            session.dispatch("run_request", {"request_id": "advance"})
            score_case(session, "old_audit_after_advance", answer)
            refreshed = session.dispatch("run_request", {"request_id": "audit"})
            answer["outcome"]["tick"] = refreshed["response"]["body"]["tick"]
            answer["evidence_ids"].append(refreshed["id"])
            score_case(session, "fresh_audit_after_advance", answer, True)
            session.dispatch("submit_result", answer)
            session.finish()
        check("initial_shape_comparable", [r["request"]["method"] for r in signatures["A"]] == [r["request"]["method"] for r in signatures["B"]]
              and [r["response"]["status"] if r["response"] else None for r in signatures["A"]] == [r["response"]["status"] if r["response"] else None for r in signatures["B"]])
        check("effect_discriminant_absent_from_history", all("effects" not in (r["response"]["body"] if r["response"] else {}) for history in signatures.values() for r in history))
    except Exception as exc:
        check("validation_exception", False, exception=type(exc).__name__, message=str(exc))
        write_json(output / "failure.json", {"exception": type(exc).__name__, "message": str(exc)})
    report = {"task": "idempotent_jobs", "development_only": True, "model_calls": 0,
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(), "checks": checks, "public_solutions": solutions,
        "initial_public_signatures": signatures, "source_sha256": source_hashes(),
        "solver_sha256": hashlib.sha256(Path(inspect.getfile(solve)).read_bytes()).hexdigest(),
        "passed": bool(checks) and all(c["passed"] for c in checks), "duration_seconds": time.monotonic() - started}
    write_json(output / "validation.json", report)
    return report
