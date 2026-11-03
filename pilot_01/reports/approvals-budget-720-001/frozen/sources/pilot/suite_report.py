"""Read-only evidence rendering for the separate suite-generation capability."""
from datetime import datetime, timezone
import hashlib
import html
import json
from pathlib import Path

from .adapter import write_json


def read(path):
    return json.loads(path.read_text())


def render(batch, output, *, capability='suite_generation', defect_count=3):
    batch, output = Path(batch), Path(output)
    output.mkdir(parents=True, exist_ok=False)
    rows = read(batch / 'results.json')['attempts']
    table = ['| Intento | Entrega | Ejecución | Correctas | FP | Detectados / omitidos / no evaluados | HTTP agente / replays | Segundos agente | Terminación |',
             '|---|---|---|---:|---:|---|---:|---:|---|']
    packets, details = [], []
    immutable = {}
    for row in rows:
        folder = batch / row['id']
        for file in folder.rglob('*'):
            if file.is_file() and not any(p.startswith('.bun-') for p in file.parts) and 'tmp' not in file.parts:
                immutable[str(file.relative_to(batch))] = hashlib.sha256(file.read_bytes()).hexdigest()
        session = folder / 'session'
        submission = read(session / 'submission.json') if (session / 'submission.json').exists() else None
        evaluation = read(session / 'collection-evaluation.json') if (session / 'collection-evaluation.json').exists() else row['metrics']
        transcript = [json.loads(line) for line in (session / 'transcript.jsonl').read_text().splitlines()] if (session / 'transcript.jsonl').exists() else []
        task = read(session / 'task.json') if (session / 'task.json').exists() else None
        outcomes = evaluation.get('implementations', {})
        correct = sum(case['implementation'] == 'correct' and case['status'] == 'passed' for case in outcomes.values())
        detected = len(evaluation.get('defects_detected') or [])
        fp = len(evaluation.get('false_positive_cases') or [])
        duration = row.get('duration_seconds')
        evaluated = evaluation.get('status') == 'evaluated'
        controls_evaluated = sum(case['implementation'] == 'correct' and case['status'] in ('passed', 'assertion_failed') for case in outcomes.values())
        control_text = f'{correct}/2 ({controls_evaluated} evaluadas)' if evaluated else '—'
        fp_text = str(fp) if controls_evaluated else '—'
        defect_text = f"{detected} / {len(evaluation.get('defects_missed') or [])} / {len(evaluation.get('defects_not_evaluated') or [])}" if evaluated else f'— / — / {defect_count}'
        duration_text = f'{duration:.3f}' if duration is not None else '—'
        table.append(f"| {row['id']} | {row['delivery_status']} | {evaluation.get('execution_valid')} | {control_text} | {fp_text} | {defect_text} | {row['http_calls']} / {evaluation.get('http_calls', 0)} | {duration_text} | {row['termination']['status']} |")

        failed, cases = [], []
        for name, case in outcomes.items():
            case_row = {'case': name, 'status': case['status'], 'detected': case['detected'], 'attributed_detections': case['attributed_detections']}
            cases.append(case_row)
            for result in case.get('results', []):
                for check in result['tests'].get('results', []):
                    if check['passed']:
                        continue
                    index = int(check['name'].rsplit(':', 1)[1])
                    failed.append({'case': name, 'test': check, 'assertion': result['step']['assertions'][index],
                                   'response': {'status': result['status'], 'body': result['body']},
                                   'attributed': [w for w in case['attributed_detections'] if w['step_id'] == result['step']['id'] and w['assertion_index'] == index]})
        packet = {'id': row['id'], 'task': task, 'submission': submission, 'exploration_transcript': transcript,
                  'evaluation': evaluation, 'failed_assertions': failed, 'human_review': {'status': 'pending', 'score': None},
                  'note': 'Evidence packet only; no human approval inferred and no historical /2 rubric assigned.'}
        if capability == 'incident_regression':
            packet['diagnostic_evidence'] = row.get('diagnostic_evidence')
            packet['human_review'].update(reviewer=None, blinded=False, blinding_note='El paquete identifica gpt-6-astra/xhigh; revisión no ciega pendiente, sin decisión registrada.')
            packet['human_review']['criteria'] = {key: {'decision': None, 'reason': None, 'excerpt': None} for key in ('contract_application', 'evidence_based_attribution', 'regression_guarantees_and_limits')}
        packets.append(packet)
        write_json(output / (row['id'] + '.json'), packet)
        lines = ['## ' + row['id'], '', 'Revisión humana: **pendiente**, sin puntuación asignada.', '',
                 '### Entrega original completa', '', '```json', json.dumps(submission, ensure_ascii=False, indent=2), '```', '',
                 '### Resultados por implementación', '', '| Implementación y datos | Resultado | Detección atribuida |', '|---|---|---|']
        lines += [f"| {r['case']} | {r['status']} | {r['detected']} |" for r in cases]
        lines += ['', '### Fallos de assertions y respuestas', '', 'Cada fallo conserva la comprobación exacta, la respuesta y el testigo pertinente. Si attributed está vacío, ese fallo no recibió crédito por detectar un defecto.', '',
                  '```json', json.dumps(failed, ensure_ascii=False, indent=2), '```', '',
                  '### Explicación de omisiones', '',
                  'Los defectos marcados missed no tuvieron una assertion fallida atribuible en ambos conjuntos. Esto no demuestra ausencia del defecto: la colección no lo detectó según los testigos congelados. Los casos not_evaluated no se cuentan como omisiones demostradas.', '',
                  '```json', json.dumps(evaluation.get('defects', {}), ensure_ascii=False, indent=2), '```', '',
                  'La evidencia íntegra (contrato, llamadas del agente, respuestas, capturas, tests y replays) está en [' + row['id'] + '.json](' + row['id'] + '.json).', '']
        if capability == 'incident_regression':
            lines += ['', '### Soporte diagnóstico y cobertura pública', '', 'La semántica de la explicación requiere revisión humana; el soporte automático solo verifica citas y testigos reales.', '', '```json', json.dumps({'diagnostic_evidence': row.get('diagnostic_evidence'), 'coverage': {name: case.get('contract_coverage') for name, case in outcomes.items() if case.get('implementation') == 'correct'}}, ensure_ascii=False, indent=2), '```', '']
        (output / (row['id'] + '.md')).write_text('\n'.join(lines))
        details.append('<details><summary>' + html.escape(row['id']) + ' · revisión pendiente</summary><pre>' + html.escape(json.dumps(packet, ensure_ascii=False, indent=2)) + '</pre></details>')
    summary = {'capability': capability, 'attempts': len(rows), 'full_success': sum(r['metrics'].get('full_success') is True for r in rows),
               'human_reviews_pending': len(rows), 'human_approvals_added': 0, 'metrics': [r for r in rows],
               'created_at_utc': datetime.now(timezone.utc).isoformat(), 'original_artifact_sha256': immutable}
    write_json(output / 'review-pending.json', summary)
    (output / 'RESULTS.md').write_text('# Colecciones generadas — resultados\n\nCapacidad separada, sin escala /8. Todos los intentos y revisiones humanas pendientes se conservan.\n\n' + '\n'.join(table) + '\n\n' + '\n'.join(f"- [{r['id']}: colección completa y fallos]({r['id']}.md)" for r in rows) + '\n')
    (output / 'index.html').write_text('<!doctype html><html lang="es"><meta charset="utf-8"><title>Revisión de colecciones</title><style>body{font:16px system-ui;max-width:1100px;margin:2rem auto;padding:1rem}pre{white-space:pre-wrap;overflow-wrap:anywhere;font-size:13px}summary{cursor:pointer;padding:1rem;background:#eee;margin-top:1rem}</style><h1>Revisión humana pendiente</h1><p>Generación de colecciones: contratos, entregas completas, exploración y replays separados. Este informe no registra aprobaciones.</p>' + ''.join(details) + '</html>')
    return summary
