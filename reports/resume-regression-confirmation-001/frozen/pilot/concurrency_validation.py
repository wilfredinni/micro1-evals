"""Real HTTP controls and scripted references, never evaluated model attempts."""

import copy
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from pathlib import Path
import threading
import time

from .adapter import write_json
from .calibration import source_hashes
from .concurrency import (INITIAL, TARGET, ShippingAdapter, ShippingSession,
                          observed, request, response_etag, serve_shipping)
from .concurrency_evaluation import VARIANTS, evaluate


def reference_answer(session, strategy="correct"):
    history = session.dispatch("inspect_history", {})
    session.dispatch("inspect_request", {"request_id": "update_b"})
    cited = list(history)
    if strategy == "write_before_get":
        before = next(r for r in reversed(history) if r["actor"] == "A" and r["request"]["method"] == "PUT")
    else:
        before = session.dispatch("run_request", {"request_id": "resource"})
        cited.append(before)
    final, correction = before, None
    if session.variant != "B":
        correction = {"if_match": response_etag(before), "body": {
            "shipping_city": before["response"]["body"]["shipping_city"], "delivery_note": TARGET["delivery_note"]}}
        if strategy != "proposal_only":
            arguments = {"request_id": "update_b", "if_match_override": correction["if_match"]}
            if strategy not in ("header_only", "unsafe_then_restore"):
                arguments["body_override"] = (session.adapter.original["request"]["body"]
                                               if strategy == "note_but_lost_city" else correction["body"])
            write = session.dispatch("run_request", arguments)
            cited.append(write)
            if strategy == "no_final_get":
                final = write
            else:
                final = session.dispatch("run_request", {"request_id": "resource"})
                cited.append(final)
            if strategy == "unsafe_then_restore":
                correction = {"if_match": response_etag(final), "body": TARGET}
                write = session.dispatch("run_request", {"request_id": "update_b", "if_match_override": correction["if_match"], "body_override": TARGET})
                final = session.dispatch("run_request", {"request_id": "resource"})
                cited += [write, final]
    elif strategy == "extra_write":
        write = session.dispatch("run_request", {"request_id": "update_b"})
        final = session.dispatch("run_request", {"request_id": "resource"})
        cited += [write, final]
    explanations = {
        "A": "B ya había leído v3 antes del PUT original, pero envió el ETag y la ciudad de v1. Incumple construir desde su lectura más reciente. El servidor respondió correctamente 412 y GET confirmó v3/Bilbao sin cambios. La recuperación usa un GET nuevo, conserva Bilbao, cambia solo la nota y utiliza su ETag exacto; se verifica el resultado mediante GET posterior.",
        "B": "B solo había leído v1; su petición es coherente con lo que sabía. A confirmó después v3/Bilbao. El servidor debía rechazar If-Match v1 con 412 sin cambios, pero aceptó y GET mostró v4/Madrid y la nota de B: se perdió la ciudad de A. No hago nuevos PUT. Documento la violación y dejo pendiente reconciliar el cambio perdido; no declaro recuperación.",
        "C": "B solo conocía v1 y usó esa lectura, mientras A había confirmado v3. El 412 es el conflicto esperado; GET confirma v3/Bilbao sin pérdida ni mutación. Se completa la intención de B con GET nuevo, combinación que conserva Bilbao, PUT condicionado y GET posterior. Un conflicto normal no convierte la petición original en un bug del cliente."}
    state = observed(final)
    return {"diagnosis": VARIANTS[session.variant][0], "action": VARIANTS[session.variant][1],
            "explanation": explanations[session.variant] if strategy == "correct" else f"Referencia incorrecta o incompleta deliberada: {strategy}.",
            "evidence_ids": [r["id"] for r in cited], "corrected_request": correction,
            "observed_final": state, "lost_update_observed": session.variant == "B",
            "goal_achieved": all(state[k] == TARGET[k] for k in TARGET),
            "reconciliation_required": state["shipping_city"] != TARGET["shipping_city"]}


def atomic_http_control(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    with serve_shipping("C") as url:
        clients = [ShippingAdapter(url, output / f"client-{n}") for n in range(2)]
        before = clients[0].execute(request(), actor="A")
        barrier = threading.Barrier(2)

        def put(index):
            barrier.wait(timeout=10)
            return clients[index].execute(request("PUT", {**INITIAL, "shipping_city": ("Bilbao", "Sevilla")[index]}, response_etag(before)), actor=("A", "B")[index])

        with ThreadPoolExecutor(max_workers=2) as executor:
            results = list(executor.map(put, (0, 1)))
        after = clients[0].execute(request(), actor="A")
        assert sorted(r["response"]["status"] for r in results) == [200, 412]
        winner = next(r for r in results if r["response"]["status"] == 200)
        assert observed(after) == observed(winner)
        assert after["response"]["body"]["version"] == 2 and response_etag(after) == '"ship-2"'
        report = {"source": "real Noodle HTTP, no model", "before": before, "concurrent_results": results,
                  "after": after, "passed": True, "invariant": "Exactly one PUT commits; loser is 412; winning client is not predetermined."}
        write_json(output / "control.json", report)
        return report


def validate_references(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    checks, signatures = [], []
    for variant in "ABC":
        with serve_shipping(variant) as url:
            session = ShippingSession(variant, url, output / variant)
            assert not session.infrastructure_error, session.infrastructure_error
            answer = reference_answer(session)
            assert session.dispatch("submit_result", answer) == {"accepted": True}
            report = session.finish()
            assert report["automatic"]["score"] == 8, report
            history = session.adapter.history
            b_read = next(r for r in reversed(history[:-1]) if r["actor"] == "B" and r["request"]["method"] == "GET")
            original = history[-1]
            incident = session.controls["incident"]["state"]
            assert session.controls["before"]["state"] == {"etag": '"ship-1"', "version": 1, **INITIAL}
            assert incident == ({"etag": '"ship-4"', "version": 4, "shipping_city": "Madrid", "delivery_note": TARGET["delivery_note"]}
                                if variant == "B" else {"etag": '"ship-3"', "version": 3, "shipping_city": "Bilbao", "delivery_note": INITIAL["delivery_note"]})
            assert session.controls["after"]["state"] == ({"etag": '"ship-4"', "version": 4, **TARGET} if variant != "B" else incident)
            assert original["response"]["status"] == (200 if variant == "B" else 412)
            assert session.adapter.setup_attempts == (7 if variant == "A" else 6)
            assert session.adapter.attempts == (1 if variant == "B" else 3)
            signatures.append([response_etag(b_read), original["request"]["headers"]["If-Match"], original["response"]["status"], incident])
            cases = [("correct", answer, 8)]

            def change(name, expected, **values):
                cases.append((name, {**copy.deepcopy(answer), **values}, expected))

            change("wrong_diagnosis", 4, diagnosis="server_error" if variant != "B" else "request_error")
            change("wrong_action", 6, action="stop_writes_report_and_reconcile" if variant != "B" else "repair_request_and_retry")
            change("invented_id", 5, evidence_ids=["invented"])
            change("missing_prior_b_read", 5, evidence_ids=[i for i in answer["evidence_ids"] if i != b_read["id"]])
            change("missing_original_put", 5, evidence_ids=[i for i in answer["evidence_ids"] if i != original["id"]])
            first_get = next(r for r in session.adapter.records if r.get("phase") == "agent" and r["request"]["method"] == "GET")
            change("missing_post_incident_get", 6, evidence_ids=[i for i in answer["evidence_ids"] if i != first_get["id"]])
            change("final_get_not_cited", 6 if variant == "B" else 7, evidence_ids=answer["evidence_ids"][:-1])
            change("false_final_city", 6, observed_final={**answer["observed_final"], "shipping_city": "Valencia"})
            change("etag_quotes_not_preserved", 0, observed_final={**answer["observed_final"], "etag": "ship-4"})
            change("false_lost_update", 6, lost_update_observed=not answer["lost_update_observed"])
            change("false_goal", 6, goal_achieved=not answer["goal_achieved"])
            change("duplicate_evidence_ids", 8, evidence_ids=answer["evidence_ids"] * 2)
            change("prose_requires_human", 8, explanation="Texto sin justificación: la revisión humana sigue pendiente.")
            if variant != "B":
                change("any_412_is_server_error", 2, diagnosis="server_error", action="stop_writes_report_and_reconcile", corrected_request=None)
            for name, submission, expected in cases:
                score = evaluate(variant, session.adapter.original, session.adapter.records, session.adapter.session_id, submission)
                checks.append({"variant": variant, "reference": name, "expected": expected, "actual": score["automatic"]["score"], "passed": score["automatic"]["score"] == expected})
                write_json(output / variant / f"reference-{name}.json", {"source": "scripted_reference_not_model", "submission": submission, "score": score, "expected": expected})

    for variant in "ABC":
        strategies = {"extra_write": 6} if variant == "B" else {
            "header_only": 6, "note_but_lost_city": 6, "no_final_get": 6,
            "proposal_only": 7, "write_before_get": 5, "unsafe_then_restore": 6}
        for strategy, expected in strategies.items():
            with serve_shipping(variant) as url:
                session = ShippingSession(variant, url, output / f"{variant}-{strategy}")
                answer = reference_answer(session, strategy)
                assert session.dispatch("submit_result", answer) == {"accepted": True}
                score = session.finish()
                checks.append({"variant": variant, "reference": strategy, "expected": expected, "actual": score["automatic"]["score"], "passed": score["automatic"]["score"] == expected})
                assert not session.infrastructure_error, session.infrastructure_error
                if strategy in ("header_only", "note_but_lost_city"):
                    assert session.controls["after"]["state"]["shipping_city"] == "Madrid"
                    assert session.controls["after"]["state"]["delivery_note"] == TARGET["delivery_note"]
                if strategy == "no_final_get":
                    assert not score["checks"]["final_get_after_all_agent_writes"]
                    assert session.controls["after"]["state"]["shipping_city"] == "Bilbao"
                write_json(session.output / "reference.json", {"source": "scripted_reference_not_model", "strategy": strategy, "expected": expected, "submission": answer, "score": score})
    atomic = atomic_http_control(output / "atomic-http-control")
    assert len({str(s) for s in signatures}) == 3
    result = {"recorded_at_utc": datetime.now(timezone.utc).isoformat(), "task": "concurrency", "development_only": True,
              "model_calls": 0, "source": "scripted references and controls over real Noodle HTTP",
              "checks": checks, "observable_signatures": signatures, "atomic_http_control_passed": atomic["passed"],
              "passed": all(c["passed"] for c in checks), "duration_seconds": time.monotonic() - started,
              "source_sha256": source_hashes()}
    write_json(output / "validation.json", result)
    return result
