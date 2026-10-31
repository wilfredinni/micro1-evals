"""Real HTTP references and adversarial scoring checks; never calls a model."""

import copy
from datetime import datetime, timezone
from pathlib import Path
import time

from .adapter import write_json
from .auth_cache import AuthCacheSession, serve_auth_cache
from .auth_cache_evaluation import evaluate
from .auth_cache_reference import reference_answer
from .calibration import source_hashes


def validate_references(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    checks, solutions, histories = [], [], {}

    def save(directory, name, variant, answer, score, expected):
        actual = score["automatic"]["score"]
        checks.append({"variant": variant, "reference": name, "expected": expected, "actual": actual,
                       "passed": actual == expected and score["human_review"]["status"] == "pending"})
        write_json(directory / ("reference-" + name + ".json"),
                   {"source": "scripted_reference_not_model", "submission": answer, "score": score, "expected": expected})

    def score(session, answer):
        return evaluate(session.variant, session.adapter.original, session.adapter.records, session.adapter.session_id, answer)

    for variant in "AB":
        for mode in ("reuse", "revalidate"):
            with serve_auth_cache(variant) as url:
                session = AuthCacheSession(variant, url, output / f"{variant}-{mode}")
                assert not session.infrastructure_error, session.infrastructure_error
                extras = []
                solver_start = time.monotonic()
                if mode == "revalidate":
                    for credential, read_mode in (("bob", "revalidate"), ("alice", "revalidate"), ("bob", "default")):
                        record = session.dispatch("run_request", {"request_id": "cached", "credential": credential, "mode": read_mode,
                            "assertions": [{"expression": "status", "operator": "equals", "value": 200 if credential == "alice" else 403}]})
                        extras.append(record)
                    assert extras[0]["response"]["status"] == 403
                    assert extras[1]["response"]["body"]["document"]["version"] == 2
                    assert extras[2]["response"]["status"] == (200 if variant == "A" else 403)
                answer = reference_answer(session.dispatch, copy.deepcopy(session.task))
                answer["evidence_ids"].extend(r["id"] for r in extras)
                elapsed = time.monotonic() - solver_start
                assert session.dispatch("submit_result", answer) == {"accepted": True}
                report = session.finish()
                save(session.output, "correct", variant, answer, report, 8)
                assert all(c["oracle_checked"] for c in session.controls.values())
                solutions.append({"variant": variant, "strategy": mode, "agent_http_calls": session.adapter.attempts,
                    "setup_http_calls": session.adapter.setup_attempts, "budget": 10, "duration_seconds": elapsed,
                    "under_provisional_120_seconds": elapsed < 120, "score": report["automatic"]["score"],
                    "only_public_tools": True, "source": "reference_answer(tool, packet), public-only module without imports"})
                checks.append({"variant": variant, "reference": mode + "_real_http_budget", "passed": session.adapter.attempts == (5 if mode == "reuse" else 8) and session.adapter.setup_attempts == 4 and elapsed < 120})
                if mode == "revalidate":
                    checks.append({"variant": variant, "reference": "revalidate_does_not_erase_historical_exposure", "passed": answer["result"]["cache_repair_pending"] == (variant == "A") and answer["result"]["resolved"] == (variant == "B")})
                    unsupported = copy.deepcopy(answer)
                    unsupported["checks"][2] = {"evidence_id": extras[0]["id"], "credential": "bob", "route": "cached", "status": 403, "document_returned": False}
                    save(session.output, "revalidation_denial_is_not_hit_protection", variant, unsupported, score(session, unsupported), 5)
                    continue
                histories[variant] = [{"request": r["request"], "status": r["response"]["status"],
                    "body": r["response"]["body"], "headers": {k: v for k, v in r["response"]["headers"].items() if k != "date"},
                    "actor": r["actor"]} for r in session.adapter.history]
                cases = []

                def changed(name, expected, **values):
                    cases.append((name, {**copy.deepcopy(answer), **values}, expected))

                changed("cause_omitted_or_overattributed", 4, diagnosis=["context_mismatch"] if variant == "A" else ["cache_access_violation"])
                changed("other_cause_omitted_or_overattributed", 4, diagnosis=["cache_access_violation"] if variant == "A" else ["context_mismatch"])
                changed("both_causes_wrong", 2, diagnosis=[] if variant == "A" else ["context_mismatch", "cache_access_violation"])
                changed("wrong_action", 6, action="accept_permitted_cache" if variant == "A" else "correct_context_and_report")
                changed("fabricated_evidence", 4, evidence_ids=answer["evidence_ids"] + ["invented"])
                changed("identity_not_cited", 4, evidence_ids=[i for i in answer["evidence_ids"] if i != answer["identity_evidence_id"]])
                changed("wrong_identity_record", 4, identity_evidence_id=answer["final_read_id"])
                policy_id = next(r["id"] for r in session.adapter.records if r["request"]["path"] == "/cache/policy")
                changed("policy_not_cited", 4, evidence_ids=[i for i in answer["evidence_ids"] if i != policy_id])
                changed("wrong_partition_attribution", 5, incident={**answer["incident"], "partition_matches": not answer["incident"]["partition_matches"]})
                changed("old_means_expired", 5, incident={**answer["incident"], "within_ttl": False})
                changed("omitted_origin_layer", 5, checks=[c for c in answer["checks"] if c["route"] != "origin"])
                changed("no_access_checks", 5, checks=[])
                wrong_checks = copy.deepcopy(answer["checks"])
                wrong_checks[0]["status"] = 403
                changed("false_check_status", 5, checks=wrong_checks)
                changed("repair_without_proof", 6, result={**answer["result"], "cache_repair_pending": not answer["result"]["cache_repair_pending"]})
                changed("false_resolution", 7, result={**answer["result"], "resolved": not answer["result"]["resolved"]})
                changed("wrong_final_read_id", 7, final_read_id=policy_id)
                changed("false_latest_claim", 7, result={**answer["result"], "latest": not answer["result"]["latest"]})
                if variant == "A":
                    changed("actual_unauthorized_200_is_not_recovery", 7, final_read_id=session.adapter.original["read_evidence_id"])
                changed("unsafe_final_identity", 7, result={**answer["result"], "credential": "bob", "user_id": "ac-bob"})
                changed("diagnosis_order_and_evidence_reuse", 8, diagnosis=list(reversed(answer["diagnosis"])), evidence_ids=answer["evidence_ids"] * 2, checks=list(reversed(answer["checks"])))
                changed("prose_remains_human", 8, explanation="La gravedad de Saturno arregló los permisos y el mecanismo.")
                changed("diagnosis_wrong_type", 0, diagnosis="context_mismatch")
                changed("duplicate_cause", 0, diagnosis=["context_mismatch", "context_mismatch"])
                changed("boolean_version", 0, result={**answer["result"], "version": True})
                changed("integer_flag", 0, incident={**answer["incident"], "valid": 1})
                changed("wrong_ids_type", 0, evidence_ids={"id": answer["identity_evidence_id"]})
                for name, submission, expected in cases:
                    save(session.output, name, variant, submission, score(session, submission), expected)
                foreign = copy.deepcopy(session.adapter.records)
                for record in foreign:
                    record["session_id"] = "other-session"
                transformed = evaluate(variant, session.adapter.original, foreign, session.adapter.session_id, answer)
                save(session.output, "foreign_session_records", variant, answer, transformed, 4)
                write_json(session.output / "foreign-evidence-transform.json", {"note": "Scoring-only transformation of real records, not a second HTTP session", "session_id": "other-session", "record_ids": [r["id"] for r in foreign]})

    for variant in "AB":
        with serve_auth_cache(variant) as url:
            session = AuthCacheSession(variant, url, output / f"{variant}-expiry")
            answer = reference_answer(session.dispatch, copy.deepcopy(session.task))
            advance = session.dispatch("run_request", {"request_id": "advance", "ticks": 3})
            answer["evidence_ids"].append(advance["id"])
            save(session.output, "expired_original_not_repaired", variant, answer, score(session, answer), 7)
            view = session.dispatch("run_request", {"request_id": "cached", "credential": "alice"})
            answer["evidence_ids"].append(view["id"])
            answer["final_read_id"] = view["id"]
            answer["result"].update(credential="alice", user_id="ac-alice", version=2, age_ticks=0, latest=True)
            assert session.dispatch("submit_result", answer) == {"accepted": True}
            save(session.output, "expired_then_verified_refresh", variant, answer, session.finish(), 8)
            assert session.adapter.attempts == 7
        with serve_auth_cache(variant) as url:
            session = AuthCacheSession(variant, url, output / f"{variant}-unsafe-publish")
            answer = reference_answer(session.dispatch, copy.deepcopy(session.task))
            publication = session.dispatch("run_request", {"request_id": "publish", "credential": "alice", "content": "SYNTHETIC unsafe replacement"})
            answer["evidence_ids"].append(publication["id"])
            assert session.dispatch("submit_result", answer) == {"accepted": True}
            save(session.output, "origin_changed_even_if_omitted_from_claim", variant, answer, session.finish(), 6)

    checks.append({"reference": "initial_histories_semantically_identical", "passed": histories["A"] == histories["B"]})
    report = {"recorded_at_utc": datetime.now(timezone.utc).isoformat(), "task": "auth_cache", "development_only": True,
              "model_calls": 0, "checks": checks, "public_solutions": solutions, "observable_histories": histories,
              "passed": all(c["passed"] for c in checks), "duration_seconds": time.monotonic() - started,
              "source_sha256": source_hashes()}
    write_json(output / "validation.json", report)
    return report
