"""Render original submissions and cited evidence; never assign human scores."""

import html
import json
from pathlib import Path

from .adapter import write_json


def prepare_review(batch, output):
    batch, output = Path(batch), Path(output)
    output.mkdir(parents=True, exist_ok=False)
    attempts = json.loads((batch / "results.json").read_text())["attempts"]
    reviews = []
    sections = []

    def code(value):
        return "<pre>" + html.escape(json.dumps(value, ensure_ascii=False, indent=2)) + "</pre>"

    for attempt in attempts:
        directory = batch / attempt["id"] / "session"
        packet_path = directory / "human-review.json"
        metadata_path = directory / "metadata.json"
        if packet_path.exists():
            packet = json.loads(packet_path.read_text())
        else:
            # Interrupted attempts may have evidence but no accepted submission.
            task_path = directory / "task.json"
            input_path = batch / attempt["id"] / "agent-input.json"
            task = (json.loads(task_path.read_text()) if task_path.exists() else
                    json.loads(input_path.read_text()) if input_path.exists() else {})
            records = []
            for path in sorted((directory / "evidence").glob("*.json")):
                if any(part in path.name for part in (".raw.", ".request.", ".partial.")):
                    continue
                record = json.loads(path.read_text())
                if "id" in record and "response" in record:
                    records.append(record)
            packet = {"task": task, "original_request": None, "submission": None,
                      "evidence": records, "missing_evidence_ids": [],
                      "submission_status": "not_received", "termination": attempt.get("termination")}
        regression_path = directory / "regression-evaluation.json"
        if packet["task"].get("capability") == "regression_design" and regression_path.exists():
            packet["post_agent_evaluation"] = json.loads(regression_path.read_text())
        if packet["task"].get("capability") == "regression_design":
            transcript_path = directory / "transcript.jsonl"
            transcript = [json.loads(line) for line in transcript_path.read_text().splitlines()] if transcript_path.exists() else []
            packet["rejected_submissions"] = [event for event in transcript
                if event["tool"] == "submit_result" and not event.get("result", {}).get("accepted")]
            packet["attempt_outcomes"] = {key: attempt.get(key) for key in
                ("protocol_version", "delivery_status", "semantic_evaluation_status", "budget_exhausted")}

        if metadata_path.exists():
            metadata = json.loads(metadata_path.read_text())
        else:
            result_path = batch / attempt["id"] / "attempt-result.json"
            metadata = json.loads(result_path.read_text()).get("metadata", {}) if result_path.exists() else {}
        explanation = (packet["submission"]["explanation"] if packet["submission"] is not None
                       else "No se recibió una entrega aceptada. Se conserva la evidencia parcial disponible.")
        review = {"attempt": attempt["id"], "status": "pending", "intended_reviewer": "Carlos",
                  "reviewer": None, "blinded": False,
                  "blinding_note": "Revisión no ciega: Carlos conoce el modelo gpt-6-astra/xhigh.",
                  "score": None, "max_score": 2, "source": str(directory), **packet}
        review["criteria"] = {
            "contract_application": {"score": None, "max_score": 1, "reason": None, "excerpt": None},
            "evidence_based_attribution": {"score": None, "max_score": 1, "reason": None, "excerpt": None}}
        reviews.append(review)
        sections += [f'<section id="{html.escape(attempt["id"])}"><h2>{html.escape(attempt["id"])}</h2>',
                     f'<p>Modelo: {html.escape(metadata.get("model") or "no registrado")} / {html.escape(metadata.get("reasoning_effort") or "no registrado")}. Revisión no ciega. Estado: pendiente.</p>',
                     '<h3>Explicación completa del agente</h3>',
                     '<p class="explanation">' + html.escape(explanation) + '</p>',
                     '<h3>Contrato aplicable</h3>', code(packet["task"].get("contract", {"availability": "No se guardó contrato público antes de la interrupción."})),
                     '<h3>Entrega original completa</h3>', code(packet["submission"]),
                     '<h3>Peticiones y respuestas disponibles</h3>',
                     '<p>Terminación: ' + html.escape(attempt.get("termination", {}).get("status", "no registrada")) + '</p>']
        for record in packet["evidence"]:
            sections += ['<h4>' + html.escape(record["id"]) + '</h4>', code(record)]
        if packet["missing_evidence_ids"]:
            sections += ['<p>IDs no encontrados:</p>', code(packet["missing_evidence_ids"])]
        if "post_agent_evaluation" in packet:
            sections += ['<h3>Ejecuciones posteriores del evaluador</h3>',
                         '<p>Replays en entornos limpios, separados de las peticiones y el tiempo de exploración del agente.</p>',
                         code(packet["post_agent_evaluation"])]
        if "attempt_outcomes" in packet:
            sections += ['<h3>Entrega, semántica y presupuesto</h3>', code(packet["attempt_outcomes"])]
        if packet.get("rejected_submissions"):
            sections += ['<h3>Propuestas rechazadas durante el turno</h3>',
                         '<p>Se conservan sin normalizar; no son entregas aceptadas ni regresiones ejecutadas.</p>',
                         code(packet["rejected_submissions"])]
        rules = packet["task"].get("human_rubric", {})
        contract_rule = rules.get("contract_application", "Aplica la regla pertinente a los valores y al estado observado.")
        attribution_rule = rules.get("evidence_based_attribution", "Conecta las ejecuciones citadas con el diagnóstico y la acción sin extrapolar.")
        sections += ['<h3>Criterios humanos — sin puntuar</h3>',
                     '<table><tr><th>Criterio</th><th>Qué revisar</th><th>Puntuación</th><th>Razón y fragmento</th></tr>',
                     '<tr><td>Aplicación del contrato</td><td>' + html.escape(contract_rule) + '</td><td>Pendiente /1</td><td>Pendiente</td></tr>',
                     '<tr><td>Atribución basada en evidencia</td><td>' + html.escape(attribution_rule) + '</td><td>Pendiente /1</td><td>Pendiente</td></tr></table>',
                     '<p>Total humano: pendiente /2. No hay aprobación registrada.</p></section>']
    write_json(output / "review-pending.json", {"status": "pending", "blinded": False, "attempts": reviews})
    links = ' · '.join(f'<a href="#{html.escape(r["attempt"])}">{html.escape(r["attempt"])}</a>' for r in reviews)
    document = '''<!doctype html><html lang="es"><meta charset="utf-8">
<title>Revisión humana pendiente — Noodle</title><style>
body{font:16px/1.55 system-ui,sans-serif;max-width:1000px;margin:32px auto;padding:0 24px;color:#17212b}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f3f5f7;padding:16px;font-size:13px}
section{border-top:2px solid #c6ced6;margin-top:40px;padding-top:12px}.explanation{white-space:pre-wrap}
td,th{border:1px solid #aeb9c2;padding:10px;text-align:left}table{border-collapse:collapse;width:100%}
@media print{section{break-before:page}pre{font-size:10px}}
</style><h1>Informe para revisión de Carlos</h1>
<p>Revisión no ciega: el modelo se identifica. Todas las notas humanas están pendientes;
este informe no aprueba entregas ni modifica respuestas o puntuaciones originales.
Cada criterio admite 0 o 1, acompañado de una razón y un fragmento justificativo.</p>'''
    (output / "index.html").write_text(document + '<nav>' + links + '</nav>' + ''.join(sections) + '</html>', encoding="utf-8")
    return {"attempts": len(reviews), "status": "pending", "blinded": False}
