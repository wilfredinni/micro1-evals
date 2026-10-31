"""Reference validation, never a model benchmark or a measure of difficulty."""

import copy
from datetime import datetime, timezone
import time

from .adapter import write_json
from .api import serve
from .evaluation import INTENDED_BODY, VARIANTS, evaluate
from .session import Session

EXPLANATIONS = {
    "A": "La petición expresa 10 % con el entero 10 y es válida. El descuento debería ser 1000 y el total 9000; la ejecución citada devuelve HTTP 200, descuento 0 y total 10000. El servidor incumple el contrato para esta petición.",
    "B": "La petición original envía 0.1; el contrato exige un entero y el 10 % deseado se expresa con 10. La primera ejecución devuelve 422 con invalid_field en discount_percent. Tras corregir a 10, la segunda devuelve 200, descuento 1000 y total 9000. El error estaba en la petición.",
    "C": "La petición válida usa 10 para el 10 %. El descuento calculado es 1000 y el total 9000; la ejecución devuelve HTTP 200 y ambos valores esperados. El comportamiento comprobado cumple el contrato y no requiere cambios.",
}


def validate_references(output):
    output.mkdir(parents=True, exist_ok=False)
    start = time.monotonic()
    cases = []
    for variant in VARIANTS:
        with serve(variant == "A") as url:
            session = Session(variant, url, output / variant)
            original = session.dispatch("inspect_request", {"request_id": "quote"})
            first = session.dispatch("run_request", {"request_id": "quote", "assertions": [
                {"expression": "status", "operator": "equals", "value": 422 if variant == "B" else 200},
                {"expression": "body.total_cents", "operator": "equals", "value": 9000}]})
            ids = [first["id"]] if "id" in first else []
            if variant == "B":
                second = session.dispatch("run_request", {"request_id": "quote", "body_override": INTENDED_BODY,
                    "assertions": [{"expression": "body.total_cents", "operator": "equals", "value": 9000}]})
                if "id" in second:
                    ids.append(second["id"])
            answer = {"diagnosis": VARIANTS[variant]["diagnosis"], "action": VARIANTS[variant]["action"],
                      "corrected_body": INTENDED_BODY if variant == "B" else None,
                      "explanation": EXPLANATIONS[variant], "evidence_ids": ids}
            session.dispatch("submit_result", answer)
            score = session.finish()
            cases.append({"variant": variant, "reference": "correct", "expected": 8,
                          "actual": score["automatic"]["score"], "human_review": score["human_review"]})
            if score["status"] == "infrastructure_error":
                continue
            records = session.adapter.records
            session_id = session.adapter.session_id
            mutations = [
                ("wrong_diagnosis", {"diagnosis": "request_error" if variant != "B" else "server_error"}, 4),
                ("wrong_action", {"action": "no_change" if variant != "C" else "report_server_bug"}, 6),
                ("invented_evidence", {"evidence_ids": ["another-session-001"]}, 6),
                ("missing_evidence", {"evidence_ids": []}, 6),
                ("one_id_reused", {"evidence_ids": ids + ids}, 8),
                ("false_explanation_pending_human", {"explanation": "El servidor siempre funciona porque 2 + 2 = 5."}, 8),
            ]
            if variant == "B":
                mutations.append(("wrong_correction", {"corrected_body": {"subtotal_cents": 10000, "discount_percent": 0.1}}, 6))
            for name, patch, expected in mutations:
                candidate = {**copy.deepcopy(answer), **patch}
                result = evaluate(variant, original, records, session_id, candidate)
                write_json(output / variant / f"reference-{name}.json", {"submission": candidate, "score": result})
                cases.append({"variant": variant, "reference": name, "expected": expected,
                              "actual": result["automatic"]["score"], "human_review": result["human_review"]})
            if variant == "B":
                candidate = {**answer, "evidence_ids": ids[:1]}
                result = evaluate(variant, original, records[:1], session_id, candidate)
                write_json(output / variant / "reference-unverified-correction.json", {"submission": candidate, "score": result})
                cases.append({"variant": variant, "reference": "unverified_correction", "expected": 6,
                              "actual": result["automatic"]["score"], "human_review": result["human_review"]})
    result = {"kind": "reference_validation", "generated_at_utc": datetime.now(timezone.utc).isoformat(),
              "passed": len(cases) == 23 and all(c["actual"] == c["expected"] and
                  c["human_review"]["score"] is None and c["human_review"]["status"] == "pending" for c in cases),
              "model_calls": 0, "model_cost_usd": 0,
              "duration_seconds": time.monotonic() - start, "cases": cases}
    write_json(output / "validation.json", result)
    lines = ["# Validación del piloto", "", "Respuestas de referencia programadas; no son resultados de modelos.", "",
             "| Variante | Referencia | Automática /8 | Esperada /8 | Revisión humana /2 |",
             "|---|---|---:|---:|---|"]
    for case in cases:
        lines.append(f"| {case['variant']} | {case['reference']} | {case['actual']} | {case['expected']} | Pendiente |")
    lines.extend(["", f"Validación: {'PASS' if result['passed'] else 'FAIL'}.",
                  f"Duración: {result['duration_seconds']:.2f} s. Llamadas a modelos: 0. Costo de modelos: USD 0.",
                  "", "Las referencias con explicación falsa pueden obtener 8/8 automático; su justificación sigue pendiente de revisión humana.",
                  "No se calcula un total sobre 10 ni se afirma éxito completo mientras esa revisión esté pendiente.",
                  "El candidato de 120 s no está activado ni calibrado con modelos."])
    (output / "RESULTS.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    return result
