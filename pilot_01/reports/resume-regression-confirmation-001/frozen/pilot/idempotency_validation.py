"""Deterministic real-HTTP references, explicitly not model attempts."""

import copy
from datetime import datetime, timezone
from pathlib import Path
import time

from .adapter import write_json
from .calibration import source_hashes
from .idempotency import BODY, FIRST_KEY, OrdersSession, VARIANTS, evaluate, serve_orders


def reference_answer(session):
    history = session.dispatch("inspect_history", {})
    session.dispatch("inspect_request", {"request_id": "create"})
    session.dispatch("inspect_request", {"request_id": "retry"})
    state = session.dispatch("run_request", {"request_id": "orders"})
    cited = [*history, state]
    correction = None
    if session.variant == "A":
        correction = {"idempotency_key": FIRST_KEY, "body": BODY}
        fixed = session.dispatch("run_request", {"request_id": "retry", "idempotency_key_override": FIRST_KEY,
                                                "body_override": BODY})
        state = session.dispatch("run_request", {"request_id": "orders"})
        cited += [fixed, state]
    count = state["response"]["body"]["count"]
    explanations = {
        "A": "El primer envío tuvo timeout, que no implica rollback. El reintento cambió la clave con el mismo cuerpo: el contrato permite otra creación. GET confirma dos pedidos. El reintento corregido conserva la clave inicial y reutiliza el pedido original con 200; el GET posterior todavía muestra dos. La causa es la secuencia del cliente; queda pendiente reconciliar el duplicado y no se ha cumplido la intención de tener exactamente uno.",
        "B": "Ambos envíos usan la misma clave y el mismo cuerpo. El timeout no prueba que no hubiera creación: el reintento devuelve 201 y GET muestra dos IDs distintos con esa misma clave. Incumple la obligación de reutilizar el pedido con 200. No envío más POST; reporto el servidor y los duplicados para reconciliación. Siguen existiendo dos pedidos.",
        "C": "Ambos envíos conservan clave y cuerpo. Tras el timeout, el reintento devuelve 200, replayed=true, y GET confirma un solo pedido con el cuerpo deseado. El servidor reutilizó el pedido existente conforme al contrato; no hace falta cambiar la petición ni reconciliar duplicados. La conclusión se limita a esta secuencia."}
    return {"diagnosis": VARIANTS[session.variant][0], "action": VARIANTS[session.variant][1],
            "evidence_ids": [r["id"] for r in cited], "explanation": explanations[session.variant],
            "corrected_retry": correction, "observed_order_ids": [o["id"] for o in state["response"]["body"]["orders"]],
            "reconciliation_required": count > 1, "goal_achieved": count == 1}


def validate_references(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    started = time.monotonic()
    checks, signatures = [], []
    for variant in "ABC":
        with serve_orders(variant) as url:
            session = OrdersSession(variant, url, output / variant)
            if session.infrastructure_error:
                raise AssertionError(session.infrastructure_error)
            answer = reference_answer(session)
            assert session.dispatch("submit_result", answer) == {"accepted": True}
            correct = session.finish()
            history = session.adapter.history
            timeout = history[0]
            assert timeout["response"] is None and timeout["transport"]["outcome"] == "timeout"
            assert session.adapter.setup_attempts == 2
            assert session.controls["before"]["state"] == {"orders": [], "count": 0}
            count = session.controls["after"]["state"]["count"]
            assert count == (1 if variant == "C" else 2)
            assert history[1]["response"]["status"] == (200 if variant == "C" else 201)
            signatures.append((history[0]["request"]["headers"]["Idempotency-Key"] == history[1]["request"]["headers"]["Idempotency-Key"],
                               history[1]["response"]["status"], count))

            cases = [("correct", answer, 8)]
            def changed(name, score, **values):
                cases.append((name, {**copy.deepcopy(answer), **values}, score))
            changed("wrong_diagnosis", 4, diagnosis="server_error" if variant != "B" else "request_error")
            changed("wrong_action", 6, action="no_change" if variant != "C" else "fix_retry_key_and_reconcile")
            changed("invented_evidence", 5, evidence_ids=["invented"])
            changed("missing_timeout_evidence", 5, evidence_ids=answer["evidence_ids"][1:])
            changed("missing_state_evidence", 6, evidence_ids=[r["id"] for r in session.adapter.records if r["request"]["method"] == "POST"])
            changed("false_final_state", 6, observed_order_ids=[])
            changed("false_goal_claim", 6, goal_achieved=not answer["goal_achieved"])
            changed("false_reconciliation_claim", 6, reconciliation_required=not answer["reconciliation_required"])
            changed("reused_evidence", 8, evidence_ids=answer["evidence_ids"] + answer["evidence_ids"])
            changed("explanation_requires_human", 8, explanation="Texto deliberadamente sin justificación; debe revisarlo una persona.")
            if variant == "A":
                changed("correction_not_cited", 7, evidence_ids=[r["id"] for r in session.adapter.records if not (r.get("phase") == "agent" and r["request"]["method"] == "POST")])
                changed("wrong_retry_key", 6, corrected_retry={"idempotency_key": "new-key", "body": BODY})
            for name, submission, expected in cases:
                score = evaluate(variant, session.adapter.original, session.adapter.records, session.adapter.session_id, submission)
                passed = score["automatic"]["score"] == expected and score["human_review"]["status"] == "pending"
                checks.append({"variant": variant, "reference": name, "expected": expected, "actual": score["automatic"]["score"], "passed": passed})
                write_json(output / variant / f"reference-{name}.json", {"source": "scripted_reference_not_model", "submission": submission, "score": score, "expected": expected})
            assert correct["automatic"]["score"] == 8 and correct["status"] == "scored"
    assert len(set(signatures)) == 3, "Public observations must distinguish all variants"
    result = {"recorded_at_utc": datetime.now(timezone.utc).isoformat(), "task": "idempotency", "development_only": True,
              "model_calls": 0, "source": "scripted references with real Noodle HTTP", "checks": checks,
              "observable_signatures": signatures, "passed": all(c["passed"] for c in checks),
              "duration_seconds": time.monotonic() - started, "source_sha256": source_hashes()}
    write_json(output / "validation.json", result)
    return result
