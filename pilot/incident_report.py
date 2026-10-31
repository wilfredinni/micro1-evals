"""Pending human packets and per-task reports for the incident batch."""
import json
from pathlib import Path

from .adapter import write_json
from .suite_core import INCIDENT_FAMILIES
from .suite_report import render


def render_incidents(batch, output):
    batch, output = Path(batch), Path(output)
    summary = render(batch, output, capability='incident_regression', defect_count=1)
    results = json.loads((batch / 'results.json').read_text())
    rows = results['attempts']
    summary['full_automatic_success'] = sum(r.get('full_automatic_success') is True for r in rows)
    summary['diagnostic_evidence_supported'] = sum(r.get('diagnostic_evidence', {}).get('supported') is True for r in rows)
    summary['not_started'] = results['not_started']
    summary['stop_reason'] = results['stop_reason']
    summary['false_positive_cases'] = sum(len(r['metrics'].get('false_positive_cases') or []) for r in rows)
    summary['budget_exhaustions'] = sum(r['termination']['status'] == 'budget_exhausted' for r in rows)
    summary['infrastructure_attempts'] = sum(r['termination']['status'] == 'infrastructure_error' or bool(r['metrics'].get('infrastructure_cases')) for r in rows)
    write_json(output / 'summary.json', summary)
    header = '| Intento | Entrega | Soporte de evidencia | Regresión completa | Correctas aprobadas | FP | Detectado en ambos datos | HTTP agente / replay | Segundos | Terminación |'
    separator = '|---|---|---|---|---:|---:|---|---:|---:|---|'
    rendered = {}
    for row in rows:
        metrics = row['metrics']; duration = row.get('duration_seconds')
        duration_text = '—' if duration is None else f'{duration:.3f}'
        evaluated = metrics.get('status') == 'evaluated'
        correct = sum(c.get('implementation') == 'correct' and c.get('status') == 'passed' for c in metrics.get('implementations', {}).values())
        control_text = f'{correct}/2' if evaluated else 'no evaluado'
        fp = str(len(metrics.get('false_positive_cases') or [])) if evaluated else '—'
        detected = ', '.join(metrics.get('defects_detected') or []) if evaluated else 'no evaluado'
        if evaluated and not detected:
            detected = 'no' if metrics.get('defects_missed') else 'no evaluado'
        rendered[row['id']] = f"| [{row['id']}]({row['id']}.md) | {row['delivery_status']} | {row.get('diagnostic_evidence', {}).get('supported')} | {metrics.get('full_success')} | {control_text} | {fp} | {detected} | {row['http_calls']} / {metrics.get('http_calls', 0)} | {duration_text} | {row['termination']['status']} |"
    labels = dict(zip(INCIDENT_FAMILIES, ('Suscripciones y webhooks desordenados', 'Aprobaciones y cambios de commit', 'Escrituras condicionales y fallos de lectura')))
    for task in INCIDENT_FAMILIES:
        task_rows = [r for r in rows if r['task'] == task]
        if not task_rows:
            continue
        text = '# ' + labels[task] + '\n\nAdaptación local de un incidente real; no se ejecutó el producto original. Tres intentos independientes previstos, sin reintentos ni ajustes tras observar resultados.\n\n'
        text += '\n'.join([header, separator, *[rendered[r['id']] for r in task_rows]]) + '\n\n'
        text += 'Las revisiones humanas permanecen **pendientes**. El soporte automático comprueba citas y testigos; no califica la semántica del diagnóstico. La regresión completa exige aprobar correctas, detectar el incumplimiento mediante una assertion pertinente y satisfacer la cobertura pública. No usa la escala histórica /8 ni /2.\n\n'
        text += '\n'.join(f"- [{r['id']}: entrega completa, assertions fallidas y resultados]({r['id']}.md) · [evidencia íntegra]({r['id']}.json)." for r in task_rows) + '\n'
        (output / (task + '-REPORT.md')).write_text(text)
    consolidated = '# Tanda de adaptaciones de incidentes reales\n\n' + '\n'.join([header, separator, *[rendered[r['id']] for r in rows]])
    consolidated += '\n\nExploración del agente y replay posterior están separados. Todas las respuestas, rechazos y terminaciones se conservan. Ninguna revisión humana se completa automáticamente. Los resultados no se suman a las escalas históricas.\n\n'
    consolidated += '\n'.join(f'- [{labels[t]}]({t}-REPORT.md).' for t in INCIDENT_FAMILIES if any(r['task'] == t for r in rows))
    consolidated += '\n\nLímites: adaptaciones sintéticas y pequeñas; un solo modelo mediante suscripción, sin costo monetario por intento informado ni versión fechada del proveedor. Tres intentos por tarea de desarrollo, no un conjunto final reservado ni una estimación estadística de dificultad.\n'
    (output / 'INCIDENT-RESULTS.md').write_text(consolidated)
    return summary
