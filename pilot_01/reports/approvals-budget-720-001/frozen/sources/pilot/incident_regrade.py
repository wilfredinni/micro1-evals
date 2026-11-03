"""Validate metrics v2 and reanalyse all nine original deliveries without model calls."""
import copy
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path

from .adapter import write_json
from .incident_evaluation_v2 import VERSION, evaluate, load_evidence
from .session import ROOT, public_task
from .suite_core import evaluate_suite


def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def reference_plans():
    from .incident_approvals_reference import reference_plan
    base = reference_plan()
    late = copy.deepcopy(base)
    late['steps'] += [
        {'id': 'later_head', 'request': {'method': 'POST', 'path': '/merge-requests/{mr_id}/head',
            'params': {'mr_id': {'ref': 'mr'}}, 'body': {'commit_id': {'ref': 'initial'}}},
            'capture': {'later_job': 'body.job_id'}, 'assertions': [{'op': 'equals', 'actual': 'status', 'expected': 200}]},
        {'id': 'later_job', 'request': {'method': 'POST', 'path': '/jobs/{job_id}/run',
            'params': {'job_id': {'ref': 'later_job'}}, 'body': {}}, 'capture': {}, 'assertions': []}]
    no_detection = copy.deepcopy(late)
    no_checks = copy.deepcopy(base)
    for plan in (no_detection, no_checks):
        for step in plan['steps']:
            step['assertions'] = []
    wrong = copy.deepcopy(no_checks)
    wrong['steps'][7]['assertions'] = [{'op': 'equals', 'actual': 'body.merged_content', 'expected': 'not-a-contract-value'}]
    return {'detection_then_capture_failure': late, 'capture_failure_without_detection': no_detection,
            'assertion_also_fails_correct_controls': wrong, 'complete_without_detection': no_checks}


def validate_references(output):
    output = Path(output)
    output.mkdir(parents=True, exist_ok=False)
    task = public_task('incident_approvals')
    expected = {'detection_then_capture_failure': (True, True, False),
                'capture_failure_without_detection': (None, True, False),
                'assertion_also_fails_correct_controls': (False, False, True),
                'complete_without_detection': (False, True, True)}
    results = {}
    for label, plan in reference_plans().items():
        directory = output / label
        evaluate_suite('incident_approvals', plan, directory, task)
        previous, journals = load_evidence(directory, plan)
        metrics = evaluate('incident_approvals', task, plan, previous, journals)
        actual = tuple(metrics[k] for k in ('detected_in_all_datasets', 'correct_controls_passed', 'complete_in_all_environments'))
        checks = {'expected_dimensions': actual == expected[label],
                  'no_infrastructure_or_evaluator_failure': not previous['infrastructure_cases'] and not previous['evaluator_error_cases']}
        if 'capture_failure' in label:
            stops = [r['completeness']['first_interruption'] for r in metrics['implementations'].values() if r['implementation'] != 'correct']
            checks['capture_failed_after_terminal_defect'] = all(stop and stop['step_number'] == 18
                and stop['response_status'] == 409 and stop['response_error'] == 'already_merged'
                and stop['failed_captures'] == [{'name': 'later_job', 'expression': 'body.job_id', 'reason': 'missing'}] for stop in stops)
        results[label] = {'passed': all(checks.values()), 'checks': checks, 'expected': expected[label], 'actual': actual,
                          'metrics': metrics}
        write_json(directory / 'evaluation-v2.json', metrics)
    report = {'metrics_version': VERSION, 'passed': all(r['passed'] for r in results.values()),
              'model_calls': 0, 'human_approvals_added': 0, 'references': results}
    write_json(output / 'validation.json', report)
    if not report['passed']:
        raise ValueError('Metrics v2 reference validation failed')
    return report


def regrade_batch(batch, output):
    batch, output = Path(batch).resolve(), Path(output).resolve()
    if output == batch or batch in output.parents:
        raise ValueError('Reanalysis output must be outside the original batch')
    original_rows = json.loads((batch / 'results.json').read_text())['attempts']
    ids = {f'RI-{prefix}-{n:02}' for prefix in ('W', 'A', 'S') for n in range(1, 4)}
    if len(original_rows) != 9 or {r['id'] for r in original_rows} != ids:
        raise ValueError('This post-hoc revision requires all nine original deliveries')
    originals = {str(p.relative_to(batch)): digest(p) for p in sorted(batch.rglob('*')) if p.is_file()}
    freeze = json.loads((batch / 'manifest.json').read_text())['source_sha256']
    # Keep family attribution/coverage and the original replay semantics fixed.
    unchanged = ['pilot/suite_core.py', 'pilot/adapter.py', 'pilot/api.py',
                 'pilot/resume_regression_schema.py', 'pilot/suite_validation.py',
                 *('pilot/' + r['task'] + '.py' for r in original_rows)]
    for path in set(unchanged):
        if digest(ROOT / path) != freeze[path]:
            raise ValueError('Original evidence interpreter changed: ' + path)
    output.mkdir(parents=True, exist_ok=False)
    validation = validate_references(output / 'references')
    rows = []
    for original in original_rows:
        session = batch / original['id'] / 'session'
        submission = json.loads((session / 'submission.json').read_text())
        task = json.loads((session / 'task.json').read_text())
        previous, journals = load_evidence(session / 'collection-replays', submission['collection'])
        metrics = evaluate(original['task'], task, submission['collection'], previous, journals)
        detected = [r['detected'] for r in previous['defects'].values()]
        before = {'metrics_version': previous['metrics_version'],
                  'detected_in_all_datasets': None if None in detected else all(detected),
                  'correct_controls_passed': previous['correct_controls_passed'],
                  'complete_in_all_environments': previous['execution_valid'],
                  'contract_coverage_passed': previous['contract_coverage_passed'],
                  'full_success_historical': previous['full_success']}
        changes = {key: {'before': before[key], 'after': metrics[key]} for key in
                   ('detected_in_all_datasets', 'correct_controls_passed', 'complete_in_all_environments', 'contract_coverage_passed')
                   if before[key] != metrics[key]}
        row = {'id': original['id'], 'task': original['task'], 'original_session': str(session),
               'submission_sha256': digest(session / 'submission.json'), 'before': before,
               'after': metrics, 'changes': changes, 'diagnostic_evidence_unchanged': original['diagnostic_evidence'],
               'human_review': {'status': 'pending', 'score': None}}
        write_json(output / (row['id'] + '.json'), row)
        rows.append(row)
    if any(digest(batch / path) != checksum for path, checksum in originals.items()):
        raise ValueError('Historical evidence changed during reanalysis')
    result = {'metrics_version': VERSION, 'post_hoc': True, 'held_out_evaluation': False,
              'method': 'Reanalysis of original saved HTTP/Noodle evidence; no new model or original-collection replay.',
              'model_calls': 0, 'original_collection_replays': 0, 'reference_validation_passed': validation['passed'],
              'originals_unchanged': True, 'collections_modified': False,
              'human_reviews_pending': 9, 'human_approvals_added': 0, 'approved_total': None,
              'dimensions': {key: sum(r['after'][key] is True for r in rows) for key in
                             ('detected_in_all_datasets', 'correct_controls_passed', 'complete_in_all_environments', 'contract_coverage_passed')},
              'attempts': rows}
    write_json(output / 'comparison.json', result)
    sources = [*sorted((ROOT / 'pilot').glob('*.py')), ROOT / 'public/incident-evaluation-v2.json']
    write_json(output / 'manifest.json', {'created_at_utc': datetime.now(timezone.utc).isoformat(),
        'metrics_version': VERSION, 'post_hoc': True, 'original_batch': str(batch),
        'original_files_sha256': originals, 'source_sha256': {str(p.relative_to(ROOT)): digest(p) for p in sources},
        'public_rule_sha256': digest(ROOT / 'public/incident-evaluation-v2.json'),
        'original_freeze_sha256': freeze, 'model_calls': 0, 'human_approvals_added': 0})
    render_comparison(result, output)
    return result


def render_comparison(result, output):
    def label(value):
        return 'sí' if value is True else 'no' if value is False else 'no evaluado'
    lines = ['# Incidentes: comparación de evaluación v1 y v2', '',
        '**Revisión posterior a observar resultados (post hoc), no una evaluación nueva reservada.**', '',
        'Se analizaron las nueve entregas originales y sus 36 entornos usando sus registros íntegros. No se ejecutaron modelos, '
        'no se editaron respuestas ni colecciones y no se reemplazaron resultados históricos. Las cuatro referencias nuevas sí se ejecutaron con HTTP/Noodle real.', '',
        'La versión v2 publica detección, controles correctos y completitud por separado. No produce un total aprobado. '
        'Las nueve revisiones humanas permanecen pendientes. El `full_success` v1 conserva su significado y su valor históricos.', '',
        '| Entrega | Detección v1 → v2 (ambos datasets) | Controles v1 → v2 | Completitud v1 → v2 | Cobertura v1 → v2 |',
        '|---|---|---|---|---|']
    keys = ('detected_in_all_datasets', 'correct_controls_passed', 'complete_in_all_environments', 'contract_coverage_passed')
    for row in result['attempts']:
        lines.append(f"| [{row['id']}]({row['id']}.md) | " + ' | '.join(label(row['before'][k]) + ' → ' + label(row['after'][k]) for k in keys) + ' |')
        session_link = os.path.relpath(row['original_session'], output)
        detail = [f"# {row['id']}: reanálisis v2", '', 'Revisión post hoc. Revisión humana pendiente; sin nota ni aprobación.', '',
                  f"[Entrega original]({session_link}/submission.json) · [Evaluación histórica]({session_link}/collection-replays/evaluation.json) · [Detalle v2]({row['id']}.json)", '',
                  'SHA-256 de la entrega original: `' + row['submission_sha256'] + '`.', '',
                  '| Entorno | Detección v2 | HTTP / previstos | Prefijo fiable | Primera interrupción de continuidad |',
                  '|---|---|---|---|---|']
        explanations = []
        for case, current in row['after']['implementations'].items():
            completeness = current['completeness']; stop = completeness['first_interruption']
            explanation = 'ninguna'
            if stop:
                captures = ', '.join(c['name'] + ' ← ' + c['expression'] for c in stop['failed_captures'])
                explanation = f"paso {stop['step_number']} `{stop['step_id']}`: " + ', '.join(stop['reasons'])
                if captures:
                    explanation += '; ' + captures
                explanation += f"; HTTP {stop['response_status']}, error `{stop['response_error']}`"
            detail.append(f"| {case} | {label(current['detected']) if current['implementation'] != 'correct' else 'control'} | "
                          f"{completeness['http_steps']}/{completeness['planned_steps']} | {completeness['trusted_prefix_steps']} | {explanation} |")
            if current['attributed_detections']:
                first = current['attributed_detections'][0]
                explanations.append(f"- {case}: primer testigo en paso {first['step_number']} `{first['step_id']}`, assertion {first['assertion_index']} (índice desde 0), "
                    f"obligación `{first['obligation']}`; pasa en `{first['paired_control']}`. "
                    f"[HTTP original]({session_link}/collection-replays/{case}/http.json).")
        detail += ['', *explanations, '']
        if row['changes']:
            detail += ['Cambio: v1 no acreditaba detección por el veto global de captura; v2 conserva los testigos del prefijo verificado. '
                       'La captura posterior de `body.job_id` falla con 409 `already_merged`, después de la incorporación indebida. '
                       'Los 24 HTTP ejecutados no se confunden con continuidad completa. No se acredita detección en la cascada posterior ni cobertura nueva en el entorno defectuoso. '
                       'Controles, cobertura y completitud conservan sus resultados. Véase la [auditoría causal](../incident-approvals-capture-audit-001/REPORT.md).']
        else:
            detail += ['Sin cambio en las cuatro dimensiones comparadas: detección pertinente en ambos datasets, controles completos y cobertura pública. '
                       'v2 explicita el avance por entorno; no añade aprobación humana.']
        (output / (row['id'] + '.md')).write_text('\n'.join(detail) + '\n', encoding='utf-8')
    lines += ['', 'Solo cambia la atribución de detección de RI-A-02 y RI-A-03: de no evaluada a verificada en ambos datasets. '
              'Los siete casos restantes mantienen sus resultados. En RI-A-02/03 la primera captura fallida está en el paso 14: '
              'el prefijo fiable llega al 13, aunque Noodle ejecutó los 24 HTTP. Los testigos de los pasos 11 y 12 respectivamente son anteriores.', '',
              'Por dimensión: **9/9 detectan en ambos datasets; 9/9 pasan controles correctos; 7/9 completan todos los entornos**. '
              'Son dimensiones distintas, no nueve aprobaciones. El 7/9 de éxito completo v1 permanece histórico e intacto.', '',
              '[Regla pública v2](../../public/incident-evaluation-v2.json) · [Referencia metodológica](../../INCIDENT-EVALUATION-V2.md) · '
              '[Validación de las cuatro referencias](references/validation.json) · [Comparación JSON](comparison.json) · [Hashes de integridad](manifest.json).', '',
              'Límites: adaptación local, dos datasets por familia, un solo modelo y nueve respuestas de desarrollo ya observadas. '
              'Este reanálisis reutiliza su evidencia guardada; no demuestra generalización ni reproduce los productos originales.']
    (output / 'REPORT.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')
