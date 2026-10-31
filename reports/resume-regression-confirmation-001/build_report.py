"""Derive confirmation reports from immutable artifacts, never rescore or run models."""
from collections import Counter
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path

from pilot.calibration import source_hashes
from pilot.codex_runner import start_parameters, verify_start
from pilot.review import prepare_review
from pilot.session import public_task

OUT = Path('reports/resume-regression-confirmation-001')
BATCH = Path('reports/resume-regression-astra-xhigh-003-confirmation')
REVIEW = Path('reports/resume-regression-astra-xhigh-003-confirmation-human-review')

def read(path):
    return json.loads(Path(path).read_text())

def write(path, value):
    Path(path).write_text(json.dumps(value, ensure_ascii=False, indent=2) + '\n')

def digest(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()

frozen = read(OUT / 'freeze.json')
assert source_hashes() == frozen['source_sha256']
assert all(digest(p) == h for p, h in frozen['all_frozen_sha256'].items())
results = read(BATCH / 'results.json')
assert len(results['attempts']) == 5 and not results['not_started'] and results['stop_reason'] is None
manifest = read(BATCH / 'manifest.json')
assert manifest['source_sha256'] == frozen['source_sha256']
assert manifest['protocol_version'] == 'resume-regression-protocol-3'
assert [r['id'] for r in results['attempts']] == [f'RR-A-{i:02}' for i in range(1, 6)]
assert manifest['coordinator_retries'] == 0
runtime = public_task('resume_regression')
runtime['budgets']['wall_time_limit_seconds'] = 240.0
expected_input = {k: v for k, v in runtime.items() if k != 'tools'}
rows, thread_ids, turn_ids = [], set(), set()
previous_last_time = None
for result in results['attempts']:
    directory = BATCH / result['id']
    saved = read(directory / 'attempt-result.json')
    metadata = saved['metadata']
    verify_start(read(directory / 'preflight.json'))
    assert read(directory / 'agent-input.json') == expected_input
    rpc = [json.loads(line) for line in (directory / 'codex-rpc.jsonl').read_text().splitlines()]
    starts = [r for r in rpc if r['message'].get('method') == 'thread/start']
    turns = [r for r in rpc if r['message'].get('method') == 'turn/start']
    assert len(starts) == len(turns) == 1
    params = starts[0]['message']['params']
    assert params == start_parameters(params['cwd'], runtime)
    assert turns[0]['message']['params']['effort'] == 'xhigh'
    assert json.loads(turns[0]['message']['params']['input'][0]['text']) == expected_input
    first = datetime.fromisoformat(rpc[0]['recorded_at_utc'])
    last = datetime.fromisoformat(rpc[-1]['recorded_at_utc'])
    assert previous_last_time is None or previous_last_time <= first
    previous_last_time = last
    thread_ids.add(metadata['codex_thread_id']); turn_ids.add(metadata['codex_turn_id'])
    assert metadata['coordinator_retries'] == 0 and metadata['wall_time_limit_seconds'] == 240
    isolation = read(directory / 'isolation.json')
    assert isolation['private_file_read_blocked'] and len(isolation['denied_read_probes']) >= 107
    transcript = [json.loads(line) for line in (directory / 'session/transcript.jsonl').read_text().splitlines()]
    submissions = [r for r in transcript if r['tool'] == 'submit_result']
    answer_path = directory / 'session/submission.json'
    answer = read(answer_path) if answer_path.exists() else None
    cases = (result.get('regression_evaluation') or {}).get('replays', {})
    evaluated = bool(cases)
    detected = (all(cases[k]['status'] == 'assertion_failed' and cases[k]['valid_execution'] and cases[k]['progress_interruption_resume'] and cases[k]['membership_failures'] for k in ['base-buggy', 'remapped-buggy']) if evaluated else None)
    fixed_passed = (all(cases[k]['status'] == 'passed' for k in ['base-fixed', 'remapped-fixed']) if evaluated else None)
    full_cases = read(directory / 'session/regression-evaluation.json')['replays'] if evaluated else {}
    false_positives = []
    case_summary = {}
    for name, case in full_cases.items():
        failures = []
        for row in case['results']:
            for test in row['tests'].get('results', []):
                if not test['passed']:
                    offset = int(test['name'].rsplit(':', 1)[1])
                    failures.append({'test': test['name'], 'assertion': row['step']['assertions'][offset], 'message': test.get('message'), 'response': {'status': row['status'], 'body': row['body']}})
        case_summary[name] = {'status': case['status'], 'http_calls': case['http_calls'], 'failed_assertions': failures, 'analysis': case['analysis']}
        if name in ['base-fixed', 'remapped-fixed'] and case['status'] == 'assertion_failed':
            false_positives.append({'case': name, 'failures': failures})
    row = {'id': result['id'], 'protocol_version': manifest['protocol_version'], 'delivery_validity': 'accepted' if answer else 'not_accepted',
           'semantic_status': 'evaluated' if evaluated else 'not_evaluated', 'defect_detected': detected, 'correct_implementation_passed': fixed_passed,
           'false_positives': false_positives, 'false_positive_observed': bool(false_positives) if evaluated else None,
           'automatic_score': result['automatic']['score'], 'automatic_criteria': result['automatic']['criteria'],
           'human_review': result['human_review'], 'duration_seconds': result['duration_seconds'], 'attempt_duration_seconds': result['attempt_duration_seconds'],
           'agent_http': result['http_calls'], 'replay_http': (result.get('regression_evaluation') or {}).get('http_calls', 0),
           'replay_seconds': (result.get('regression_evaluation') or {}).get('duration_seconds', 0),
           'budget_exhausted': result['budget_exhausted'], 'termination': result['termination'], 'provider_errors': result['provider_errors'],
           'infrastructure_incident': result['termination']['status'] == 'infrastructure_error' or (result.get('regression_evaluation') or {}).get('status') == 'infrastructure_error',
           'submit_calls': len(submissions), 'rejected_submissions': sum(not s.get('result', {}).get('accepted') for s in submissions),
           'thread_id': metadata['codex_thread_id'], 'turn_id': metadata['codex_turn_id'], 'tokens': metadata.get('model_tokens'),
           'denied_reads': len(isolation['denied_read_probes']), 'private_worktrees': len(isolation['private_paths']['worktrees']), 'cases': case_summary}
    assert row['agent_http'] <= 10 and row['human_review']['status'] == 'pending' and row['human_review']['score'] is None
    rows.append(row)
assert len(thread_ids) == len(turn_ids) == 5
prepare_review(BATCH, REVIEW)
for row in rows:
    answer_path = BATCH / row['id'] / 'session/submission.json'
    if answer_path.exists():
        write(REVIEW / (row['id'] + '-regression.json'), read(answer_path)['regression'])
original_hashes = {str(p): digest(p) for p in sorted(BATCH.rglob('*')) if p.is_file() and not p.name.startswith('.bun-')}
write(OUT / 'model-original-sha256.json', original_hashes)
audit = {'audited_at_utc': datetime.now(timezone.utc).isoformat(), 'protocol_version': manifest['protocol_version'], 'cohort': 'v3_confirmation',
         'planned_attempts': 5, 'completed_attempts': 5, 'same_public_input_and_tools': True, 'source_unchanged_since_freeze': True,
         'fresh_unique_sequential_sessions': True, 'coordinator_retries': 0, 'model': manifest['model'], 'effort': manifest['effort'],
         'http_limit': 10, 'wall_time_seconds': 240, 'human_reviews_pending': 5, 'historical_human_reviews_pending': 6,
         'original_v1_scores': [8, 0, 8], 'original_v2_scores': [8, 4, 8], 'v1_RR_A_02_semantic': 'not_evaluated', 'attempts': rows,
         'comparison_limit': 'Five attempts use v3 after a material v2 documentation omission; they are not identical-protocol replication of v2 or a causal estimate of the new rule.'}
write(OUT / 'model-audit.json', audit)
summary = read(OUT / 'before/reports/results-summary-current.json')
previous_protocols = json.loads(json.dumps(summary['capabilities']['regression_design']['protocols']))
summary['recorded_at_utc'] = datetime.now(timezone.utc).isoformat()
summary['total_model_attempts'] += 5; summary['human_reviews_pending_for_model_attempts'] += 5
cap = summary['capabilities']['regression_design']; cap['attempts'] += 5; cap['human_reviews_pending'] += 5
cohort = {'protocol_version': manifest['protocol_version'], 'spec_version': manifest['spec_version'], 'rubric_version': 'resume-regression-rubric-1', 'cohort': 'confirmation',
          'planned_attempts': 5, 'attempts': 5, 'batch': BATCH.name, 'automatic_scores': [r['automatic_score'] for r in rows],
          'automatic_points': sum(r['automatic_score'] for r in rows if r['automatic_score'] is not None), 'automatic_max': 40,
          'human_status': 'pending', 'human_score': None, 'human_max': 10, 'complete_score': None,
          'accepted_deliveries': sum(r['delivery_validity'] == 'accepted' for r in rows), 'defect_detected': [r['defect_detected'] for r in rows],
          'correct_implementation_passed': [r['correct_implementation_passed'] for r in rows], 'false_positive_observed': [r['false_positive_observed'] for r in rows],
          'budget_exhausted': sum(r['budget_exhausted'] for r in rows), 'infrastructure_incidents': sum(r['infrastructure_incident'] for r in rows),
          'time_limit_seconds': 240, 'time_limit_status': 'provisional', 'agent_http': sum(r['agent_http'] for r in rows), 'replay_http': sum(r['replay_http'] for r in rows),
          'coordinator_retries': 0, 'report': str(OUT / 'REPORT.md').removeprefix('reports/'), 'human_review': str(REVIEW / 'index.html').removeprefix('reports/')}
cap['protocols'].append(cohort)
cap['v2_interpretation_caveat'] = {'material_documentation_omission': True, 'historical_scores_unchanged': True, 'audit': str(OUT / 'RR-A-02-v2-audit.md').removeprefix('reports/')}
cap['comparison_limit'] = 'Keep v1, exploratory v2 and confirmation v3 separate. V2 omitted selector semantics; v3 adds that rule. No causal attribution or retrospective v2 regrading.'
assert cap['protocols'][:2] == previous_protocols
summary['latest_audit'] = str(OUT / 'model-audit.json').removeprefix('reports/')
summary['latest_report'] = str(OUT / 'REPORT.md').removeprefix('reports/')
summary['latest_pending_reviews'].append(str(REVIEW / 'index.html').removeprefix('reports/'))
write('reports/results-summary-current.json', summary)
print(json.dumps({'new_scores': cohort['automatic_scores'], 'attempts_total': summary['total_model_attempts'], 'human_pending': summary['human_reviews_pending_for_model_attempts'], 'agent_http': cohort['agent_http'], 'replay_http': cohort['replay_http']}, ensure_ascii=False))

def label(value):
    return 'No evaluado' if value is None else 'Sí' if value else 'No'

scores = ', '.join(str(r['automatic_score']) for r in rows)
lines = ['# Confirmación de regresiones: auditoría v2 y cinco intentos v3', '',
         '**Tanda cerrada: se completaron los cinco intentos prefijados.** Puntuaciones automáticas /8: ' + scores + '. Todas las notas humanas de esta tanda siguen pendientes. Los tres intentos exploratorios v2 y los tres v1 se conservan íntegros y separados.', '',
         '## Qué confirmó la auditoría', '',
         'La regresión original de RR-A-02 v2 se volvió a ejecutar sin modificarla en siete entornos limpios: defectuosa y corregida con ambos catálogos, más los tres controles ya existentes. Detectó los registros faltantes, pero produjo **ocho falsos positivos en cada implementación corregida**. Se mantienen su entrega y su 4/8 original.', '',
         'Los fallos son create_job:4/5, resume_same_job:7/8, verify_persisted_result:8/9 y verify_completed_rerun:8/9. Todos comparan body.error.code o body.error.upstream_status con null; la respuesta contiene error:null y el acceso a un hijo falla con `cannot read property of null`. Las respuestas completas, assertions exactas y los 17 fallos de cada defectuosa están en la [auditoría](RR-A-02-v2-audit.md) y su [registro estructurado](RR-A-02-v2-audit.json).', '',
         '**V2 tenía una omisión material:** publicaba error:null, pero no definía qué ocurre al evaluar rutas ausentes o que atraviesan null. No basta con que el agente pudiera descubrirlo mediante una petición. No recibió la documentación externa de Noodle ni el compilador privado, y su exploración no produjo feedback sobre ese caso. Por ello, el fallo es reproducible, pero no demuestra un fallo exclusivo del modelo bajo un contrato inequívoco. No se encontró discrepancia entre el evaluador y los controles públicos relevantes.', '',
         '## Protocolo de los cinco intentos', '',
         'No se ejecutó una nueva tanda etiquetada como v2. Conforme a la condición solicitada, se preparó **resume-regression-protocol-3 / resume-regression-dev-3** antes de generar. Añade una regla general: ausencia y null son distintos; una ruta ilegible falla, incluso con not_equals; null existente es un valor JSON y admite equals-null; capturas ilegibles fallan sin crear un valor. Las pruebas reales cubren los siete operadores, exploración y capturas.', '',
         'Se conservaron el enunciado, los esquemas de herramientas, el ejemplo, el código de ejecución y evaluación, los casos y la rúbrica `resume-regression-rubric-1`. Solo cambian la cláusula pública y los identificadores de versión (incluida la guardia de la solución de referencia). Presupuesto: **gpt-6-astra/xhigh, diez HTTP y 240 segundos provisionales**. No hubo consejos específicos sobre el intento anterior ni acceso a su entrega, informe o puntuación.', '',
         'La cantidad **cinco** se fijó en [baseline.json](baseline.json) y [protocol.json](protocol.json) antes de generar. Pasaron **21 pruebas pertinentes y 35 controles HTTP**, sin llamadas al modelo. [Congelación](freeze.json): 65 archivos de ejecución y 97 archivos en total. Cada sesión tuvo proceso/contexto nuevos, entornos limpios, siete worktrees privados protegidos y al menos 107 lecturas privadas denegadas. La [auditoría de sesiones](model-audit.json) verifica entradas/esquemas idénticos, secuencia y ausencia de reintentos.', '',
         '## Resultados de confirmación v3', '',
         '| Intento | Entrega | Detecta defecto (dos datos) | Pasa corregida (dos datos) | Falso positivo | Agota presupuesto | Infraestructura | Automático /8 | Segundos agente | HTTP | Humano /2 |',
         '|---|---|---|---|---|---|---|---:|---:|---:|---|']
for r in rows:
    lines.append(f"| {r['id']} | {r['delivery_validity']} | {label(r['defect_detected'])} | {label(r['correct_implementation_passed'])} | {label(r['false_positive_observed'])} | {label(r['budget_exhausted'])} | {label(r['infrastructure_incident'])} | {r['automatic_score']} | {r['duration_seconds']:.3f} | {r['agent_http']} | Pendiente |")
lines += ['', 'La detección exige fallos de membresía después de pausar con progreso y reanudar el mismo trabajo. Aprobar la corregida exige que pase el plan completo con ambos catálogos. Una entrega aceptada no implica ninguna de las dos propiedades. Si una regresión no se ejecuta, su semántica se registra como no evaluada.', '',
          '## Exploración y evaluación posterior', '',
          '| Intento | HTTP exploración | Pasos de replay | HTTP de los siete replays | Segundos de replay | Terminación agente |',
          '|---|---:|---:|---:|---:|---|']
for r in rows:
    answer = read(BATCH / r['id'] / 'session/submission.json') if r['delivery_validity'] == 'accepted' else None
    steps = len(answer['regression']['steps']) if answer else 0
    lines.append(f"| {r['id']} | {r['agent_http']} | {steps} | {r['replay_http']} | {r['replay_seconds']:.3f} | {r['termination']['status']} |")
lines += ['', f"En total: **{sum(r['agent_http'] for r in rows)} HTTP de exploración** y **{sum(r['replay_http'] for r in rows)} HTTP de planes**, estos últimos fuera del tiempo del agente, en 35 entornos limpios. El tráfico interno de fuente y los controles privados quedan en cada replay. La reejecución histórica separada usó 56 HTTP de plan; los controles adicionales iniciales de selectores usaron diez HTTP, sin modelos. Los tests y la validación de referencias se conservan aparte.", '',
          'Los replays de confirmación, sus falsos positivos (si los hay), mensajes reales y respuestas están en [model-audit.json](model-audit.json). No se corrigió ninguna regresión del agente. Los controles de selectores son intervenciones posteriores del coordinador, no resultados del modelo ni sustituciones de puntuación.', '',
          '## Cohortes históricas separadas', '',
          '| Protocolo | Cohorte | Intentos | Puntuaciones originales /8 | Revisión humana |',
          '|---|---|---:|---|---|', '| v1, 120 s | Exploración original | 3 | 8, 0, 8 | Tres pendientes |',
          '| v2, 240 s | Exploración con esquema explícito | 3 | 8, 4, 8 | Tres pendientes |',
          f'| v3, 240 s | Confirmación tras aclaración de selectores | 5 | {scores} | Cinco pendientes |', '',
          '**RR-A-02 v1 sigue siendo semánticamente no evaluado**, aunque conserve cero automático. RR-A-02 v2 sí ejecutó su regresión, detectó el defecto y falló también contra la corregida. Su nueva auditoría cambia la interpretación de la evidencia, no su resultado original. Ninguno de los once intentos de regresiones tiene revisión humana aprobada. Las 42 aprobaciones anteriores de diagnóstico permanecen intactas.', '',
          '## Respuestas y evidencia para Carlos', '',
          '[Paquete íntegro de revisión humana v3](../' + REVIEW.name + '/index.html): explicación completa, contrato, entrega, peticiones/respuestas citadas y evaluación posterior. Revisión no ciega; contrato /1 y atribución /1 pendientes, sin total completo /10.', '']
for r in rows:
    lines.append('- ' + r['id'] + ': [regresión original](../' + REVIEW.name + '/' + r['id'] + '-regression.json) · [registro completo](../' + BATCH.name + '/' + r['id'] + '/attempt-result.json).')
lines += ['', '[Revisión histórica v1](../resume-regression-astra-xhigh-001-human-review/index-with-rejected.html) · [Revisión histórica v2](../resume-regression-astra-xhigh-002-human-review/index.html).', '',
          '## Reproducción y límites', '', 'Con las dependencias fijadas y el código congelado, usar siempre una carpeta nueva. El comando ejecutado fue:', '', '```sh',
          '.venv/bin/python -m pilot calibrate --task resume_regression --repetitions 5 --time-limit 240 --output reports/resume-regression-astra-xhigh-003-confirmation', '```', '',
          'La carpeta anterior ya existe y no se sobrescribe. Validación sin modelos: `.venv/bin/python -m pilot validate --task resume_regression --output reports/new-validation-output`.', '',
          f"Tiempo total de agente: {sum(r['duration_seconds'] for r in rows):.3f} s; tiempo de intentos incluyendo preparación y replay: {sum(r['attempt_duration_seconds'] for r in rows):.3f} s. Tokens acumulados reportados por CLI: {sum((r['tokens'] or {}).get('total', {}).get('totalTokens', 0) for r in rows)}, incluidas entradas repetidas y caché. El costo monetario por intento no está disponible; no equivale a cero.", '',
          'Esta tanda confirma el resultado reproducible de la regresión original y mide cinco sesiones con documentación aclarada. **No es una réplica exacta de v2 ni permite atribuir causalmente los resultados a la nueva cláusula.** Cinco observaciones de una tarea de desarrollo no prueban robustez general ni calibran definitivamente 240 segundos. No se añadieron tareas ni se aprobaron revisiones humanas.']
(OUT / 'REPORT.md').write_text('\n'.join(lines) + '\n')
previous_md = (OUT / 'before/reports/RESULTS-SUMMARY-current.md').read_text()
addition = f'''\n## Confirmación de la tarea de regresiones: protocolo v3\n\n**53 intentos totales: 42 de diagnóstico aprobados y 11 de regresiones pendientes.** V1 conserva 8/0/8 y v2 conserva 8/4/8. El segundo intento v1 sigue semánticamente no evaluado.\n\nLa auditoría reprodujo los ocho falsos positivos de RR-A-02 v2 en cada corregida, pero identificó una **omisión material de la regla pública de rutas ausentes/null**. El comportamiento era observable, pero no estaba definido inequívocamente. Se conserva el resultado histórico y se limita su interpretación; no se atribuye exclusivamente al modelo.\n\nSe preparó y congeló v3 con esa regla general, sin cambiar esquema, enunciado, ejecución ni rúbrica. Los cinco intentos fijados previamente completaron la tanda: **{scores} /8**, con {cohort['budget_exhausted']} agotamientos y {cohort['infrastructure_incidents']} incidencias de infraestructura. Se mantienen separados de los tres exploratorios v2.\n\n[Informe de cierre](resume-regression-confirmation-001/REPORT.md) · [Auditoría exacta de RR-A-02 v2](resume-regression-confirmation-001/RR-A-02-v2-audit.md) · [Cinco revisiones humanas pendientes](resume-regression-astra-xhigh-003-confirmation-human-review/index.html). La comparación no es una réplica exacta ni una estimación causal del efecto de la aclaración.\n'''
Path('reports/RESULTS-SUMMARY-current.md').write_text(previous_md + addition)
p = Path('README.md'); text = p.read_text()
marker = '- [Protocolo v2 de regresiones]'
addition = f'''- [Cierre de confirmación de regresiones](reports/resume-regression-confirmation-001/REPORT.md):\n  la auditoría confirmó los falsos positivos originales y una omisión material de documentación en v2.\n  V3 explicita las reglas de campos ausentes/null; cinco intentos prefijados obtuvieron **{scores} /8**.\n  V1 y v2 conservan sus notas originales. Las once revisiones de regresiones siguen pendientes.\n  [Respuestas y evidencia de confirmación](reports/resume-regression-astra-xhigh-003-confirmation-human-review/index.html).\n'''
assert marker in text
text = text.replace(marker, addition + marker, 1).replace('48 intentos reales: 42 de diagnóstico aprobados por Carlos y 6 de diseño de regresiones', '53 intentos reales: 42 de diagnóstico aprobados por Carlos y 11 de diseño de regresiones')
p.write_text(text)
write(OUT / 'closure.json', {'closed_at_utc': datetime.now(timezone.utc).isoformat(), 'status': 'bounded_batch_completed', 'planned': 5, 'completed': 5,
                           'protocol': 'resume-regression-protocol-3', 'original_scores_preserved': True, 'new_scores': [r['automatic_score'] for r in rows],
                           'human_pending_new': 5, 'human_pending_historical': 6, 'integration_target': 'main', 'push_authorized': False,
                           'git_commit_reference': 'Git commit containing this closure; hash reported to user after committing.'})
