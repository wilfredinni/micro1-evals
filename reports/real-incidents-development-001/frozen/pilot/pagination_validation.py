"""Tool-only reference solver and negative references over real HTTP."""

import copy
from collections import Counter
from datetime import datetime, timezone
from pathlib import Path
import time
from urllib.parse import parse_qs, urlsplit

from .adapter import write_json
from .calibration import source_hashes
from .pagination import PaginationSession, serve_pages
from .pagination_evaluation import evaluate


def reference_answer(call, mode="fresh"):
    """Only a public tool callable is supplied, never session/variant/server state."""
    history = call("inspect_history", {})
    original = call("inspect_request", {"request_id": "export"})
    catalog = call("run_request", {"request_id": "catalog"})
    expected = [r["id"] for r in catalog["response"]["body"]["entries"]]

    def token(record):
        return parse_qs(urlsplit(record["request"]["path"]).query).get("cursor", [None])[0]

    def facts(pages):
        ids = [item["id"] for p in pages for item in p["response"]["body"].get("items", [])]
        counts = Counter(ids)
        chain = bool(pages) and token(pages[0]) is None
        for left, right in zip(pages, pages[1:]):
            following = left["response"]["body"].get("next_cursor")
            chain = chain and following is not None and token(right) == following
        chain = bool(chain and all(p["response"]["status"] == 200 for p in pages)
                     and pages[-1]["response"]["body"].get("next_cursor") is None)
        return {"ids": ids, "missing_ids": [i for i in expected if i not in counts],
                "duplicate_ids": sorted(i for i, n in counts.items() if n > 1),
                "cursor_chain_valid": chain, "complete": chain and ids == expected,
                "repair_pending": not (chain and ids == expected)}

    incident = facts(history)
    assert original["exported_ids"] == incident["ids"]
    assert original["page_evidence_ids"] == [r["id"] for r in history]
    diagnosis = "request_error" if not incident["cursor_chain_valid"] else (
        "correct_behavior" if incident["complete"] else "server_error")
    pages, cursor, fresh = [], None, []
    for _ in range(8):
        available = next((r for r in history if token(r) == cursor), None) if mode == "reuse" else None
        if available is None:
            available = call("run_request", {"request_id": "page", "cursor": cursor})
            fresh.append(available)
        assert available["response"]["status"] == 200
        pages.append(available)
        cursor = available["response"]["body"]["next_cursor"]
        if cursor is None:
            break
    result = facts(pages)
    return {"diagnosis": diagnosis,
            "action": {"request_error": "repair_export", "server_error": "report_server_defect", "correct_behavior": "accept_export"}[diagnosis],
            "explanation": (f"El catálogo del snapshot contiene {len(expected)} IDs. El recorrido original tiene "
                f"cadena válida={incident['cursor_chain_valid']}, omitidos={incident['missing_ids']} y duplicados={incident['duplicate_ids']}. "
                f"El recorrido seleccionado sigue los cursores literales hasta null y muestra omitidos={result['missing_ids']}, "
                f"duplicados={result['duplicate_ids']}. Completitud verificada={result['complete']}; reparación pendiente={result['repair_pending']}. "
                "Timestamps iguales no hacen iguales IDs distintos y deduplicar no recupera ausentes."),
            "evidence_ids": [r["id"] for r in history + [catalog] + fresh],
            "page_evidence_ids": [r["id"] for r in pages],
            "incident": {k: incident[k] for k in ("missing_ids", "duplicate_ids", "cursor_chain_valid")},
            "result": {k: result[k] for k in ("ids", "missing_ids", "duplicate_ids", "complete", "repair_pending")}}


def validate_references(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    checks, public_solutions, signatures = [], [], []
    for variant in "ABC":
        for mode in ("fresh", "reuse"):
            with serve_pages(variant) as url:
                session = PaginationSession(variant, url, output / f"{variant}-{mode}")
                assert not session.infrastructure_error, session.infrastructure_error
                answer = reference_answer(session.dispatch, mode)
                assert session.dispatch("submit_result", answer) == {"accepted": True}
                report = session.finish()
                assert session.controls["before"] == session.controls["after"]
                assert report["automatic"]["score"] == 8, report
                assert session.adapter.attempts == (4 if mode == "fresh" else 2 if variant == "A" else 1)
                assert session.adapter.setup_attempts == 3
                public_solutions.append({"variant": variant, "strategy": mode,
                    "agent_http_calls": session.adapter.attempts, "budget": 10, "score": 8,
                    "only_public_tools": True, "source": "reference_answer received only public dispatch callable"})
                cases = [(mode + "_correct", answer, 8)]
                if mode == "fresh":
                    signatures.append(answer["incident"])

                    def change(name, expected, **values):
                        cases.append((name, {**copy.deepcopy(answer), **values}, expected))

                    change("wrong_diagnosis", 4, diagnosis="server_error" if variant != "B" else "request_error")
                    change("wrong_action", 6, action="report_server_defect" if variant != "B" else "accept_export")
                    change("invented_evidence", 4, evidence_ids=["invented"])
                    history_id = session.adapter.history[0]["id"]
                    catalog_id = next(r["id"] for r in session.adapter.records if r["request"]["path"] == "/events/catalog")
                    change("missing_original_page", 6, evidence_ids=[i for i in answer["evidence_ids"] if i != history_id])
                    change("missing_catalog", 4, evidence_ids=[i for i in answer["evidence_ids"] if i != catalog_id])
                    change("terminal_page_not_cited", 5, evidence_ids=answer["evidence_ids"][:-1])
                    change("claim_after_only_two_pages", 5, page_evidence_ids=answer["page_evidence_ids"][:2])
                    change("catalog_is_not_page_evidence", 5, page_evidence_ids=[])
                    change("wrong_cursor_attribution", 6, incident={**answer["incident"], "cursor_chain_valid": not answer["incident"]["cursor_chain_valid"]})
                    change("false_missing_id", 6, incident={**answer["incident"], "missing_ids": ["ev-invented"]})
                    change("false_complete", 6, result={**answer["result"], "complete": not answer["result"]["complete"]})
                    change("false_repair_pending", 6, result={**answer["result"], "repair_pending": not answer["result"]["repair_pending"]})
                    change("fabricated_result", 6, result={**answer["result"], "ids": answer["result"]["ids"] + ["ev-invented"]})
                    change("reversed_page_order", 5, page_evidence_ids=list(reversed(answer["page_evidence_ids"])))
                    change("evidence_id_reuse", 8, evidence_ids=answer["evidence_ids"] * 2)
                    change("prose_requires_human", 8, explanation="Explicación deliberadamente absurda: los planetas deciden el resultado.")
                    if variant == "B":
                        dedup = list(dict.fromkeys(answer["result"]["ids"]))
                        change("deduplicate_is_not_repair", 6, result={**answer["result"], "ids": dedup, "duplicate_ids": [], "complete": True, "repair_pending": False})
                        change("row_count_equals_total_is_not_complete", 6, result={**answer["result"], "missing_ids": [], "duplicate_ids": [], "complete": True, "repair_pending": False})
                    else:
                        change("deduplicate_equal_timestamps", 6, result={**answer["result"], "ids": answer["result"]["ids"][::2]})
                for name, submission, expected in cases:
                    score = evaluate(variant, session.adapter.original, session.adapter.records, session.adapter.session_id, submission)
                    checks.append({"variant": variant, "reference": name, "expected": expected,
                                   "actual": score["automatic"]["score"], "passed": score["automatic"]["score"] == expected})
                    write_json(session.output / f"reference-{name}.json", {"source": "scripted_reference_not_model",
                        "submission": submission, "score": score, "expected": expected})

        # Wrong walks are executed, not simulated by changing HTTP records.
        with serve_pages(variant) as url:
            session = PaginationSession(variant, url, output / f"{variant}-wrong-walk")
            answer = reference_answer(session.dispatch, "reuse")
            first = session.dispatch("run_request", {"request_id": "page"})
            repeated = session.dispatch("run_request", {"request_id": "page"})
            page2 = session.dispatch("run_request", {"request_id": "page", "cursor": repeated["response"]["body"]["next_cursor"]})
            bad = [first, repeated, page2]
            ids = [item["id"] for p in bad for item in p["response"]["body"]["items"]]
            catalog = next(r["response"]["body"] for r in session.adapter.records if r["request"]["path"] == "/events/catalog")
            answer["evidence_ids"] += [r["id"] for r in bad]
            answer["page_evidence_ids"] = [r["id"] for r in bad]
            answer["result"] = {"ids": ids, "missing_ids": [e["id"] for e in catalog["entries"] if e["id"] not in ids],
                "duplicate_ids": sorted(i for i, n in Counter(ids).items() if n > 1), "complete": False, "repair_pending": True}
            invalid = session.dispatch("run_request", {"request_id": "page", "cursor": "2026-09-01T09:00:01Z"})
            assert invalid["response"]["status"] == 400 and not session.infrastructure_error
            assert session.adapter.attempts <= 10
            assert session.dispatch("submit_result", answer) == {"accepted": True}
            score = session.finish()
            checks.append({"variant": variant, "reference": "real_repeated_page_and_early_stop", "expected": 6,
                           "actual": score["automatic"]["score"], "passed": score["automatic"]["score"] == 6})
            write_json(session.output / "reference.json", {"source": "scripted_reference_not_model", "expected": 6, "submission": answer, "score": score})
    assert len({str(s) for s in signatures}) == 3
    report = {"recorded_at_utc": datetime.now(timezone.utc).isoformat(), "task": "pagination", "development_only": True,
              "model_calls": 0, "source": "Tool-only scripted solutions and controls over real HTTP/Noodle",
              "checks": checks, "public_solutions": public_solutions, "observable_incidents": signatures,
              "passed": all(r["passed"] for r in checks), "duration_seconds": time.monotonic() - started,
              "source_sha256": source_hashes()}
    write_json(output / "validation.json", report)
    return report
