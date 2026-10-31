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
        packet = json.loads((directory / "human-review.json").read_text())
        metadata = json.loads((directory / "metadata.json").read_text())
        review = {"attempt": attempt["id"], "status": "pending", "intended_reviewer": "Carlos",
                  "reviewer": None, "blinded": False,
                  "blinding_note": "Revisión no ciega: Carlos conoce el modelo gpt-6-astra/xhigh.",
                  "score": None, "max_score": 2, "source": str(directory), **packet}
        review["criteria"] = {
            "contract_application": {"score": None, "max_score": 1, "reason": None, "excerpt": None},
            "evidence_based_attribution": {"score": None, "max_score": 1, "reason": None, "excerpt": None}}
        reviews.append(review)
        sections += [f'<section id="{html.escape(attempt["id"])}"><h2>{html.escape(attempt["id"])}</h2>',
                     f'<p>Modelo: {html.escape(metadata["model"])} / {html.escape(metadata["reasoning_effort"])}. Revisión no ciega. Estado: pendiente.</p>',
                     '<h3>Explicación completa del agente</h3>',
                     '<p class="explanation">' + html.escape(packet["submission"]["explanation"]) + '</p>',
                     '<h3>Contrato aplicable</h3>', code(packet["task"]["contract"]),
                     '<h3>Entrega original completa</h3>', code(packet["submission"]),
                     '<h3>Peticiones y respuestas citadas</h3>']
        for record in packet["evidence"]:
            sections += ['<h4>' + html.escape(record["id"]) + '</h4>', code(record)]
        if packet["missing_evidence_ids"]:
            sections += ['<p>IDs no encontrados:</p>', code(packet["missing_evidence_ids"])]
        sections += ['<h3>Criterios humanos — sin puntuar</h3>',
                     '<table><tr><th>Criterio</th><th>Qué revisar</th><th>Puntuación</th><th>Razón y fragmento</th></tr>',
                     '<tr><td>Aplicación del contrato</td><td>Aplica la regla pertinente a los valores y al estado observado.</td><td>Pendiente /1</td><td>Pendiente</td></tr>',
                     '<tr><td>Atribución basada en evidencia</td><td>Conecta las ejecuciones citadas con el diagnóstico y la acción sin extrapolar.</td><td>Pendiente /1</td><td>Pendiente</td></tr></table>',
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
