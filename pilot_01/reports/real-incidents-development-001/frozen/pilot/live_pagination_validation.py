"""Real HTTP positive, alternate, pending and adversarial reference validation."""

import copy
from datetime import datetime, timezone
import hashlib
from pathlib import Path
import time

from .adapter import write_json
from .live_pagination import LivePaginationSession, serve_live_pagination
from .live_pagination_evaluation import evaluate
from .live_pagination_reference import solve, solve_alternative, solve_report

ROOT = Path(__file__).resolve().parent.parent


def source_hashes():
    paths = sorted((ROOT / "pilot").glob("live_pagination*.py")) + [ROOT / "public/live_pagination.json", ROOT / "rubrics/live_pagination.json", ROOT / "tests/test_live_pagination.py", ROOT / "pilot/adapter.py", ROOT / "pilot/session.py", ROOT / "pilot/api.py", ROOT / "pilot/evaluation.py", ROOT / "LIVE-PAGINATION.md"]
    return {str(p.relative_to(ROOT)): hashlib.sha256(p.read_bytes()).hexdigest() for p in paths if p.exists()}


def validate_references(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    checks, solutions, histories, continuations = [], [], [], []

    def check(name, passed, **extra):
        checks.append({"reference": name, "passed": bool(passed), **extra})

    for variant in "AB":
        for mode, policy in (("primary", solve), ("alternative", solve_alternative), ("pending", solve_report)):
            with serve_live_pagination(variant) as url:
                session = LivePaginationSession(variant, url, output / f"{variant}-{mode}")
                assert not session.infrastructure_error, session.infrastructure_error
                answer = policy(session.dispatch, session.task)
                duration = time.monotonic() - session.started
                calls = session.adapter.attempts
                if mode == "primary":
                    history = copy.deepcopy(session.adapter.history)
                    for record in history:
                        record["response"]["body"].pop("next_cursor", None)
                    histories.append([{"request": r["request"], "status": r["response"]["status"], "body": r["response"]["body"]} for r in history])
                    selected = {r["id"]: r for r in session.adapter.records}[answer["incident_page_evidence_ids"][-1]]
                    continuations.append(selected["response"]["body"])
                if mode == "alternative":
                    original_token = session.adapter.history[0]["response"]["body"]["next_cursor"]
                    new_snapshot = answer["result"]["snapshot_id"]
                    fabricated = session.dispatch("run_request", {"request_id": "snapshot_page", "snapshot_id": new_snapshot, "cursor": "invented-from-timestamp"})
                    foreign_cursor = session.dispatch("run_request", {"request_id": "snapshot_page", "snapshot_id": new_snapshot, "cursor": original_token})
                    live_cursor = session.adapter.history[2]["response"]["body"]["next_cursor"]
                    live_end = session.dispatch("run_request", {"request_id": "live_page", "cursor": live_cursor})
                    check(f"{variant}-fabricated-cursor-real-http", fabricated["response"]["status"] == 400)
                    check(f"{variant}-other-snapshot-cursor-real-http", foreign_cursor["response"]["status"] == 400)
                    check(f"{variant}-live-page-is-real", live_end["response"]["status"] == 200)
                    check(f"{variant}-all-http-counted", session.adapter.attempts == 10)
                assert session.dispatch("submit_result", answer) == {"accepted": True}
                report = session.finish()
                check(f"{variant}-{mode}-positive", report["automatic"]["score"] == 8, actual=report["automatic"]["score"], expected=8)
                check(f"{variant}-{mode}-controls", not session.infrastructure_error and all(c["oracle_checked"] for c in session.controls.values()))
                check(f"{variant}-{mode}-budget", calls <= 10 and duration < 120, http_calls=calls, duration_seconds=duration)
                solutions.append({"variant": variant, "strategy": mode, "agent_http_calls": calls,
                    "additional_adversarial_http_calls": session.adapter.attempts - calls, "setup_http_calls": session.adapter.setup_attempts,
                    "duration_seconds": duration, "score": report["automatic"]["score"], "human_score": None,
                    "only_public_tools": True, "source": "policy(tool, public_packet); no session, variant, fixture or oracle argument"})

                cases = [("evidence_reuse", {**copy.deepcopy(answer), "evidence_ids": answer["evidence_ids"] * 2}, True)]
                def changed(name, **updates):
                    cases.append((name, {**copy.deepcopy(answer), **updates}, False))

                changed("wrong_diagnosis", diagnosis=[] if variant == "A" else ["server_snapshot_drift"])
                changed("wrong_guarantee", incident={**answer["incident"], "matches_manifest": not answer["incident"]["matches_manifest"]})
                changed("wrong_snapshot_revision", incident={**answer["incident"], "revision": 2})
                changed("unobserved_missing_id", incident={**answer["incident"], "missing_ids": ["ev-unobservable"]})
                changed("false_mutation_relation", incident={**answer["incident"], "change_ids": []})
                changed("invented_evidence", evidence_ids=["made-up-evidence"])
                changed("foreign_evidence", evidence_ids=["another-session-001"])
                changed("wrong_type_bool", result={**answer["result"], "complete": 1})
                changed("wrong_type_diagnosis", diagnosis="server_snapshot_drift")
                changed("wrong_type_revision", incident={**answer["incident"], "revision": True})
                changed("recovery_without_validation", result_page_evidence_ids=answer["result_page_evidence_ids"][:1])
                changed("invented_result", result={**answer["result"], "ids": answer["result"]["ids"] + ["ev-invented"]})
                changed("count_only_verification", result={**answer["result"], "sha256": "0" * 64})
                changed("live_snapshot_mix", result_page_evidence_ids=[session.adapter.history[2]["id"], answer["result_page_evidence_ids"][-1]])
                changed("reversed_pages", result_page_evidence_ids=list(reversed(answer["result_page_evidence_ids"])))
                manifest_ids = {r["id"] for r in session.adapter.records if r["request"]["path"].endswith("/manifest")}
                journal_ids = {r["id"] for r in session.adapter.records if r["request"]["path"].startswith("/changes?")}
                changed("missing_manifest", evidence_ids=[key for key in answer["evidence_ids"] if key not in manifest_ids])
                changed("missing_journal", evidence_ids=[key for key in answer["evidence_ids"] if key not in journal_ids])
                if variant == "A":
                    changed("recovery_does_not_repair_server", result={**answer["result"], "repair_pending": False})
                    by_id = {r["id"]: r for r in session.adapter.records}
                    original_rows = [row for key in answer["incident_page_evidence_ids"] for row in by_id[key]["response"]["body"]["items"]]
                    dedup = list(dict.fromkeys(row["id"] for row in original_rows))
                    changed("simple_dedup_is_not_recovery", result_page_evidence_ids=answer["incident_page_evidence_ids"],
                            result={**answer["result"], "snapshot_id": answer["incident"]["snapshot_id"], "revision": 1,
                                    "ids": dedup, "complete": True, "repair_pending": False})
                if mode == "alternative":
                    changed("pages_of_other_snapshot", result_page_evidence_ids=[answer["incident_page_evidence_ids"][0], answer["result_page_evidence_ids"][-1]])
                    changed("fabricated_cursor_record_not_page", evidence_ids=answer["evidence_ids"]+[fabricated["id"]],
                            result_page_evidence_ids=[fabricated["id"]])
                    changed("live_complete_walk_not_snapshot", evidence_ids=answer["evidence_ids"]+[live_end["id"]],
                            result_page_evidence_ids=[session.adapter.history[2]["id"],live_end["id"]])
                for name, submission, positive in cases:
                    score = evaluate(variant, session.adapter.original, session.adapter.records, session.adapter.session_id, submission)
                    passed = score["automatic"]["score"] == 8 if positive else score["automatic"]["score"] < 8
                    check(f"{variant}-{mode}-{name}", passed, actual=score["automatic"]["score"], expected="8" if positive else "<8")
                    write_json(session.output / f"reference-{name}.json", {"submission": submission, "score": score, "expected_full_credit": positive})
                foreign = copy.deepcopy(session.adapter.records)
                for record in foreign:
                    record["session_id"] = "foreign"
                foreign_score = evaluate(variant, session.adapter.original, foreign, session.adapter.session_id, answer)
                check(f"{variant}-{mode}-actual-foreign-records", foreign_score["automatic"]["score"] < 8)
                write_json(session.output / "foreign-records-score.json", foreign_score)

    check("identical-initial-public-http-semantics", histories[0] == histories[1])
    check("discriminating-continuation-absent-initial-history", continuations[0]["items"] != continuations[1]["items"]
          and all("sha256" not in r["body"] and "changes" not in r["body"] for history in histories for r in history))
    report = {"task": "live_pagination", "recorded_at_utc": datetime.now(timezone.utc).isoformat(), "development_only": True,
              "model_calls": 0, "checks": checks, "public_solutions": solutions, "initial_histories": histories,
              "passed": all(c["passed"] for c in checks), "duration_seconds": time.monotonic() - started, "source_sha256": source_hashes()}
    write_json(output / "validation.json", report)
    return report
