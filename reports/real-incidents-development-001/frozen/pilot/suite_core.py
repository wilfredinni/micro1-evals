"""Bounded suite DSL and Noodle replay; independent of historical scoring."""
import copy
import importlib
import json
import os
from pathlib import Path
import re
import subprocess
import time
from urllib.parse import quote
import uuid

from .adapter import InfrastructureError, ToolError, write_json
from .api import strict_json
from .resume_regression import http_json
from .resume_regression_plan import _reader
from .resume_regression_schema import validate_format

FAMILIES = ('suite_pagination', 'suite_jobs', 'suite_auth_cache')
INCIDENT_FAMILIES = ('incident_webhooks', 'incident_approvals', 'incident_storage')
ALL_FAMILIES = FAMILIES + INCIDENT_FAMILIES
EXPLORATION_HTTP = 24
EXPLORATION_SECONDS = 360
MAX_STEPS = 24
REPLAY_SECONDS = 180
NAME = {'type': 'string', 'pattern': '^[a-z][a-z0-9_]{0,39}$', 'not': {'enum': ['constructor', 'prototype']}}
REF = {'type': 'object', 'properties': {'ref': NAME}, 'required': ['ref'], 'additionalProperties': False}
SCALAR = {'anyOf': [{'type': 'null'}, {'type': 'boolean'}, {'type': 'number', 'minimum': -9007199254740991, 'maximum': 9007199254740991}, {'type': 'string', 'maxLength': 300}]}


def family(name):
    if name not in ALL_FAMILIES:
        raise ToolError('Unknown suite family')
    return importlib.import_module('.' + name, __package__)


def with_refs(schema):
    result = copy.deepcopy(schema)
    if 'properties' in result:
        result['properties'] = {k: with_refs(v) for k, v in result['properties'].items()}
    if 'items' in result:
        result['items'] = with_refs(result['items'])
    return {'anyOf': [result, REF]}


def request_schema(task, plan=False):
    routes = []
    for route in task['routes']:
        props = {'method': {'const': route['method']}, 'path': {'const': route['path']}}
        for field in ('params', 'headers'):
            if route.get(field):
                props[field] = {'type': 'object', 'properties': {k: with_refs(v) if plan else v for k, v in route[field].items()},
                                'required': list(route[field]), 'additionalProperties': False}
        if 'body' in route:
            props['body'] = with_refs(route['body']) if plan else route['body']
        required = list(props)
        if not plan:
            props['assertions'] = {'type': 'array', 'maxItems': 16, 'items': {'type': 'object', 'properties': {
                'expression': {'enum': task['expressions']}, 'operator': {'const': 'equals'}, 'value': {}},
                'required': ['expression', 'operator', 'value'], 'additionalProperties': False}}
        routes.append({'type': 'object', 'properties': props, 'required': required, 'additionalProperties': False})
    return {'type': 'object', 'properties': {k: {} for k in ('method', 'path', 'params', 'headers', 'body', *(() if plan else ('assertions',)))},
            'required': ['method', 'path'], 'additionalProperties': False, 'oneOf': routes}


def build_task(raw):
    task = copy.deepcopy(raw)
    for expr in task['expressions']:
        if expr != 'status' and not re.fullmatch(r'body(?:\.[A-Za-z_][A-Za-z0-9_]*)+', expr):
            raise ValueError('Unsupported public expression: ' + expr)
    assertion = {'type': 'object', 'properties': {'op': {'enum': ['equals', 'not_equals', 'gt', 'count_equals', 'set_equals', 'unique', 'nonempty']},
        'actual': {'enum': task['expressions']}, 'expected': {'anyOf': [SCALAR, REF]}}, 'required': ['op', 'actual'], 'additionalProperties': False,
        'allOf': [{'if': {'properties': {'op': {'enum': ['unique', 'nonempty']}}}, 'then': {'not': {'required': ['expected']}}, 'else': {'required': ['expected']}},
                  {'if': {'properties': {'op': {'const': 'set_equals'}}}, 'then': {'properties': {'expected': REF}}}]}
    collection = {'type': 'object', 'properties': {'version': {'const': 1, 'type': 'integer'}, 'steps': {'type': 'array', 'minItems': 1, 'maxItems': MAX_STEPS,
        'items': {'type': 'object', 'properties': {'id': NAME, 'request': request_schema(task, True),
            'capture': {'type': 'object', 'propertyNames': NAME, 'maxProperties': 16, 'additionalProperties': {'enum': task['expressions']}},
            'assertions': {'type': 'array', 'maxItems': 16, 'items': assertion}}, 'required': ['id', 'request', 'capture', 'assertions'], 'additionalProperties': False}}},
        'required': ['version', 'steps'], 'additionalProperties': False}
    task['protocol_version'] = 'suite-generation-protocol-1'
    task['budgets'] = {'http_requests': EXPLORATION_HTTP, 'wall_time_limit_seconds': EXPLORATION_SECONDS,
        'provisional_candidate_seconds': EXPLORATION_SECONDS, 'collection_max_steps': MAX_STEPS, 'replay_seconds_per_implementation': REPLAY_SECONDS,
        'note': 'Presupuestos provisionales separados: exploración del agente y colección posterior en cada entorno limpio. Sin reintentos silenciosos.'}
    task['contract']['collection_language'] = (
        'Entrega collection={version:1,steps:[{id,request,capture,assertions}]} y explanation. Cada request usa una ruta exacta documentada; '
        'params rellena sus segmentos entre llaves, headers contiene las cabeceras indicadas y body conserva JSON tipado. '
        'En la colección puedes sustituir cualquier valor de params, headers o body por {ref:nombre_de_captura_previa}; no hay interpolación libre. '
        'capture es un mapa nombre->expresión del HTTP actual. Los nombres de paso y captura son únicos; las referencias solo ven pasos ANTERIORES. '
        'Las assertions del plan son objetos {op,actual,expected?}: equals compara JSON tipado y ordenado; not_equals niega igualdad; gt requiere números; '
        'count_equals compara longitud de array con número o ref a número/array; set_equals compara valores escalares sin multiplicidad y exige ref a array; '
        'unique compara elementos JSON por valor (claves de objetos sin orden); nonempty requiere array no vacío; ambos requieren array y no admiten expected. Otros expected son escalar JSON o ref previo, no arrays/objetos literales. '
        'Una ruta ausente o que atraviesa null falla incluso con not_equals; un campo existente null es distinto y pasa equals-null. Capturas ilegibles fallan sin guardar valor. '
        'run_request usa assertions opcionales {expression,operator:equals,value:JSON}, con valores literales, sin refs ni capturas. '
        'Los HTTP de rechazo documentados no son infraestructura; deben comprobarse como obligaciones del contrato. '
        'La implementación explorada es correcta. Tu colección debe probar obligaciones y bordes y aceptar implementaciones correctas con otros IDs/valores permitidos. '
        'La evaluación posterior no reutiliza tu estado, IDs ni evidencia exploratoria. No se admiten URLs libres, código, YAML ni acceso a archivos. '
        'Colección hasta 65536 bytes JSON; explanation hasta 8000 caracteres; solo JSON finito. Máximo 24 pasos y 16 assertions/capturas por paso. '
        'El alcance ejecutable son las rutas y estructuras del esquema; no se exige enviar JSON malformado ni afirmar ausencia de campos, operaciones no disponibles. '
        'submit_result valida formato y solo acusa recepción: no revela evaluación privada. Puedes corregir un rechazo mientras quede tiempo, sin gastar HTTP.')
    task['tools'] = [{'name': 'run_request', 'description': 'Ejecuta una petición contra la implementación correcta y devuelve evidencia real de Noodle.', 'parameters': request_schema(task)},
        {'name': 'submit_result', 'description': 'Entrega una colección reutilizable y explica cobertura y límites. Se evalúa después del turno.',
         'parameters': {'type': 'object', 'properties': {'collection': collection, 'explanation': {'type': 'string', 'minLength': 1, 'maxLength': 8000}},
                        'required': ['collection', 'explanation'], 'additionalProperties': False}}]
    if task.get('capability') == 'incident_regression':
        task['protocol_version'] = 'real-incidents-protocol-1'
        task['metrics_version'] = 'real-incidents-metrics-1'
        task['contract']['collection_language'] = task['contract']['collection_language'].replace(
            'La implementación explorada es correcta. Tu colección debe probar obligaciones y bordes y aceptar implementaciones correctas con otros IDs/valores permitidos. ',
            'Investiga el síntoma con la implementación disponible; su comportamiento debe contrastarse con el contrato. Tu colección debe comprobar las obligaciones y controles legítimos documentados, y aceptar implementaciones correctas con otros IDs/valores permitidos. ')
        task['contract']['submission'] = (
            'Entrega diagnosis (texto que identifica lo observado, sin inferir código interno), evidence_ids (IDs reales de tus peticiones), collection y explanation. '
            'Puedes describir más de una causa o incertidumbre. Explica qué estado o contenido debería conservarse y qué garantiza la regresión. '
            'Las citas y los testigos observables se comprueban automáticamente; la justificación del diagnóstico requiere revisión humana separada. '
            'La regresión se ejecutará después en entornos limpios: debe detectar el incumplimiento mediante assertions pertinentes sobre efectos observables '
            'y aprobar controles correctos con datos equivalentes distintos. Los fenómenos obligatorios de cobertura están especificados en este contrato. '
            'Un rechazo de formato no demuestra un defecto. Las respuestas HTTP de error documentadas del sistema bajo prueba no son fallos de infraestructura.')
        tool = task['tools'][1]['parameters']
        tool['properties'].update(diagnosis={'type': 'string', 'minLength': 1, 'maxLength': 4000},
            evidence_ids={'type': 'array', 'minItems': 1, 'maxItems': EXPLORATION_HTTP, 'uniqueItems': True,
                          'items': {'type': 'string', 'minLength': 1, 'maxLength': 120}})
        tool['required'] += ['diagnosis', 'evidence_ids']
        task['tools'][0]['description'] = 'Ejecuta una petición pública y devuelve evidencia real de Noodle para investigar el síntoma.'
        task['tools'][1]['description'] = 'Entrega diagnóstico con evidencia y una colección de regresión reutilizable. La evaluación privada ocurre después del turno.'
        task['format_example'] = {'version': 1, 'steps': [{'id': 'inspect',
            'request': next({'method': r['method'], 'path': r['path']} for r in task['routes']
                            if r['method'] == 'GET' and not any(r.get(k) for k in ('params', 'headers', 'body'))),
            'capture': {}, 'assertions': [{'op': 'equals', 'actual': 'status', 'expected': 200}]}]}
        task['format_example_note'] = 'Ejemplo mínimo de formato, no una solución ni cobertura suficiente del incidente.'
    return task


def refs(value):
    if isinstance(value, dict):
        if set(value) == {'ref'}:
            yield value['ref']
        else:
            for item in value.values():
                yield from refs(item)
    elif isinstance(value, list):
        for item in value:
            yield from refs(item)


def validate_plan(task, plan):
    schema = task['tools'][1]['parameters']['properties']['collection']
    validate_format(plan, schema, 'collection')
    if len(json.dumps(plan, allow_nan=False).encode()) > 65536:
        raise ToolError('collection: exceeds 65536 JSON bytes')
    names, captures = set(), set()
    for index, step in enumerate(plan['steps']):
        prefix = f'collection.steps[{index}]'
        if step['id'] in names:
            raise ToolError(prefix + '.id: duplicate')
        names.add(step['id'])
        for ref in refs({'request': step['request'], 'assertions': step['assertions']}):
            if ref not in captures:
                raise ToolError(prefix + ': ref ' + ref + ' is not a previous capture')
        if captures & step['capture'].keys():
            raise ToolError(prefix + '.capture: name already defined')
        captures.update(step['capture'])
    return plan


def validate_submission(task, answer):
    validate_format(answer, task['tools'][1]['parameters'], 'submit_result')
    validate_plan(task, answer['collection'])


def make_request(task, arguments):
    validate_format(arguments, task['tools'][0]['parameters'], 'run_request')
    path = arguments['path']
    for name, value in arguments.get('params', {}).items():
        path = path.replace('{' + name + '}', quote(str(value), safe=''))
    return {'method': arguments['method'], 'path': path, 'headers': {'Content-Type': 'application/json', **arguments.get('headers', {})}, 'body': arguments.get('body')}


def js_value(value):
    if isinstance(value, dict):
        if set(value) == {'ref'}:
            return 'noodle.run.get(' + json.dumps(value['ref']) + ')'
        return '{' + ','.join(json.dumps(k) + ':' + js_value(v) for k, v in value.items()) + '}'
    if isinstance(value, list):
        return '[' + ','.join(js_value(v) for v in value) + ']'
    return json.dumps(value)


def suite_tests(step):
    tests = []
    canonical = "const canonical=v=>Array.isArray(v)?v.map(canonical):(v!==null&&typeof v==='object'?Object.fromEntries(Object.keys(v).sort().map(k=>[k,canonical(v[k])])):v); "
    scalar = "expect(a.every(v=>v===null||['string','number','boolean'].includes(typeof v))).toBe(true); expect(e.every(v=>v===null||['string','number','boolean'].includes(typeof v))).toBe(true); "
    for index, assertion in enumerate(step['assertions']):
        expected = assertion.get('expected')
        expected_js = 'noodle.run.get(' + json.dumps(expected['ref']) + ')' if isinstance(expected, dict) else json.dumps(expected)
        prelude = f"const a={_reader(assertion['actual'])}; const e={expected_js}; "
        operation = {
            'equals': 'expect(a).toEqual(e);', 'not_equals': 'expect(a).not.toEqual(e);',
            'gt': 'expect(a).toBeGreaterThan(e);',
            'count_equals': 'expect(Array.isArray(a)).toBe(true); expect(a).toHaveLength(Array.isArray(e)?e.length:e);',
            'nonempty': 'expect(Array.isArray(a)).toBe(true); expect(a.length).toBeGreaterThan(0);',
            'unique': 'expect(Array.isArray(a)).toBe(true); ' + canonical + 'expect(new Set(a.map(v=>JSON.stringify(canonical(v)))).size).toBe(a.length);',
            'set_equals': 'expect(Array.isArray(a)).toBe(true); expect(Array.isArray(e)).toBe(true); ' + scalar +
                'expect([...new Set(a.map(v=>JSON.stringify(v)))].sort()).toEqual([...new Set(e.map(v=>JSON.stringify(v)))].sort());'
        }[assertion['op']]
        tests.append('test(' + json.dumps(f"{step['id']}:{index}") + ',()=>{' + prelude + operation + '});')
    return '\n'.join(tests)


def compile_plan(task, plan, url, directory):
    validate_plan(task, plan)
    directory.mkdir(parents=True, exist_ok=False)
    write_json(directory / 'settings.yml', {'name': 'Generated contract suite', 'collection_id': str(uuid.uuid4()), 'cookies': {'enabled': False}, 'proxy': {'mode': 'off'}})
    for index, step in enumerate(plan['steps']):
        request = step['request']
        pre = ['let path=' + json.dumps(request['path']) + ';']
        for key, value in request.get('params', {}).items():
            pre.append('path=path.replace(' + json.dumps('{' + key + '}') + ',encodeURIComponent(String(' + js_value(value) + ')));')
        pre.append('noodle.request.url=' + json.dumps(url) + '+path;')
        for key, value in request.get('headers', {}).items():
            pre.append('noodle.request.headers.set(' + json.dumps(key) + ',String(' + js_value(value) + '));')
        document = {'name': step['id'], 'method': request['method'], 'url': url + '/', 'timeout': 5000, 'followRedirects': False, 'sendCookies': False,
                    'capture': {k: {'value': v} for k, v in step['capture'].items()}, 'tests': suite_tests(step)}
        if 'body' in request:
            document.update(headers={'Content-Type': 'application/json'}, body_type='json', body='{}')
            pre.append('noodle.request.body.setJson(' + js_value(request['body']) + ');')
        document['scripts'] = {'pre': '\n'.join(pre)}
        write_json(directory / f'{index:02d}_{step["id"]}.yml', document)


def run_plan(task, plan, url, output, noodle=None):
    output = Path(output); output.mkdir(parents=True, exist_ok=False)
    write_json(output / 'submitted-collection.json', plan)
    try:
        compile_plan(task, plan, url, output / 'collection')
    except ToolError as exc:
        result = {'status': 'invalid_collection', 'reason': str(exc), 'results': [], 'http_calls': 0, 'duration_seconds': 0}
        write_json(output / 'result.json', result); return result
    tmp = output.resolve() / 'tmp'; tmp.mkdir()
    command = [noodle or os.environ.get('NOODLE_BIN', 'noodle'), 'collection', 'run', str(output / 'collection'), '--noproxy', '--json']
    started = time.monotonic()
    try:
        process = subprocess.run(command, capture_output=True, text=True, timeout=REPLAY_SECONDS, env={**os.environ, 'TMPDIR': str(tmp)})
        raw = {'command': command, 'exit_code': process.returncode, 'stdout': process.stdout, 'stderr': process.stderr}
    except (OSError, subprocess.TimeoutExpired) as exc:
        raw = {'command': command, 'error': str(exc), 'stdout': str(getattr(exc, 'stdout', '')), 'stderr': str(getattr(exc, 'stderr', ''))}
        write_json(output / 'noodle.raw.json', raw)
        result = {'status': 'infrastructure_error' if isinstance(exc, OSError) else 'replay_budget_exhausted', 'reason': str(exc), 'results': [], 'http_calls': 0, 'duration_seconds': time.monotonic() - started}
        write_json(output / 'result.json', result); return result
    raw['duration_seconds'] = time.monotonic() - started
    write_json(output / 'noodle.raw.json', raw)
    observations = []
    try:
        rows = strict_json(process.stdout)['data']['results']
        if process.returncode not in (0, 1, 2) or len(rows) != len(plan['steps']):
            raise ValueError('Noodle did not return every planned step')
        invalid = infra = False
        for step, row in zip(plan['steps'], rows):
            response = row.get('response'); categories = set(row.get('failureCategories', []))
            body = strict_json(response['body']) if response else None
            route = next(r for r in task['routes'] if (r['method'], r['path']) == (step['request']['method'], step['request']['path']))
            tests = row.get('tests', {})
            infra |= 'transport' in categories
            invalid |= bool(categories - {'http', 'test'} or tests.get('error') or tests.get('errors') or not response
                            or response['status'] not in route['allowed_statuses'])
            observations.append({'step': step, 'request': step['request'], 'status': response['status'] if response else None,
                'body': body, 'headers': response.get('headers', {}) if response else {}, 'captures': row.get('captures', {}),
                'tests': tests, 'failure_categories': sorted(categories), 'error': row.get('error')})
        passed = all(t['passed'] for row in observations for t in row['tests'].get('results', []))
        status = 'infrastructure_error' if infra else 'invalid_execution' if invalid else 'passed' if passed else 'assertion_failed'
        result = {'status': status, 'results': observations, 'http_calls': sum(r['status'] is not None for r in observations), 'duration_seconds': raw['duration_seconds']}
    except (KeyError, ValueError, TypeError) as exc:
        result = {'status': 'infrastructure_error', 'reason': str(exc), 'results': observations, 'http_calls': len(observations), 'duration_seconds': raw['duration_seconds']}
    write_json(output / 'result.json', result)
    return result


def health(url):
    status, _, body = http_json(url, 'GET', '/_health')
    if status != 200 or body != {'ok': True}:
        raise InfrastructureError('Private health control failed')
    return {'status': status, 'body': body, 'passed': True}


def test_outcomes(replay):
    return {t['name']: t['passed'] for row in replay.get('results', []) for t in row['tests'].get('results', [])}


def evaluate_suite(name, plan, output, task=None):
    from .session import public_task
    task = task or public_task(name); module = family(name)
    output = Path(output); output.mkdir(parents=True, exist_ok=False)
    reports = {}; started = time.monotonic()
    cases = sorted(module.CASES, key=lambda c: c[1] != 'correct')
    try:
        validate_plan(task, plan)
    except ToolError as exc:
        result = {'status': 'invalid_collection', 'valid_collection': False, 'reason': str(exc), 'implementations': {}, 'full_success': False, 'http_calls': 0}
        write_json(output / 'evaluation.json', result); return result
    correct = {}
    for case, implementation, dataset in cases:
        controls = {}; state = None; coverage = None; replay = {'status': 'infrastructure_error', 'results': [], 'http_calls': 0}
        try:
            with module.serve_case(implementation, dataset) as (url, state):
                controls['before'] = health(url); first = len(state['http'])
                replay = run_plan(task, plan, url, output / case)
                last = len(state['http']); controls['after'] = health(url)
                replay['observed_http_calls'] = last - first
                replay['upstream_http_calls'] = len(state.get('upstream_http', []))
                if replay['status'] == 'replay_budget_exhausted':
                    replay['http_calls'] = last - first
                elif replay['http_calls'] != last - first:
                    replay['status'] = 'infrastructure_error'; replay['reason'] = 'HTTP evidence count mismatch'
                witnesses = module.attribute(implementation, replay, state) if implementation != 'correct' and replay['status'] == 'assertion_failed' else []
                if implementation == 'correct' and hasattr(module, 'assess_coverage') and replay['status'] in ('passed', 'assertion_failed'):
                    coverage = module.assess_coverage(replay, state)
                actual = test_outcomes(replay); paired = test_outcomes(correct.get(dataset, {}))
                attributed = [w for w in witnesses if actual.get(f"{w['step_id']}:{w['assertion_index']}") is False and paired.get(f"{w['step_id']}:{w['assertion_index']}") is True]
                write_json(output / case / 'http.json', {'public_http': state['http'][first:last], 'private_control_http': state['http'][:first] + state['http'][last:], 'upstream_http': state.get('upstream_http', [])})
                write_json(output / case / 'controls.json', controls)
        except KeyboardInterrupt:
            write_json(output / 'interrupted.json', {'case': case, 'completed': reports, 'partial': replay, 'http': state.get('http') if state else None})
            raise
        except (OSError, InfrastructureError) as exc:
            replay.update(status='infrastructure_error', reason=str(exc)); attributed = []
            (output / case).mkdir(exist_ok=True)
            write_json(output / case / 'failure.json', {'reason': str(exc), 'partial': replay, 'http': state.get('http') if state else None})
        except Exception as exc:
            replay.update(status='evaluator_error', reason=f'{type(exc).__name__}: {exc}'); attributed = []
            (output / case).mkdir(exist_ok=True)
            write_json(output / case / 'failure.json', {'reason': replay['reason'], 'partial': replay, 'http': state.get('http') if state else None})
        comparable = replay['status'] in ('passed', 'assertion_failed') and correct.get(dataset, {}).get('status') in ('passed', 'assertion_failed')
        replay.update(implementation=implementation, dataset=dataset, controls=controls, attributed_detections=attributed,
                      detected=bool(attributed) if implementation != 'correct' and comparable else None)
        if hasattr(module, 'assess_coverage'):
            replay['contract_coverage'] = coverage
        reports[case] = replay
        if implementation == 'correct':
            correct[dataset] = replay
        write_json(output / case / 'analysis.json', {k: v for k, v in replay.items() if k != 'results'})
        write_json(output / f'checkpoint-{len(reports):02d}.json', {'completed': list(reports), 'status': replay['status']})
    defects = sorted({c[1] for c in cases if c[1] != 'correct'})
    detections = {}
    for defect in defects:
        case_results = {k: r['detected'] for k, r in reports.items() if r['implementation'] == defect}
        detections[defect] = {'detected': None if None in case_results.values() else all(case_results.values()), 'cases': case_results}
    executable = all(r['status'] in ('passed', 'assertion_failed') for r in reports.values())
    false_positives = [k for k, r in reports.items() if r['implementation'] == 'correct' and r['status'] == 'assertion_failed']
    correct_passed = all(r['status'] == 'passed' for r in correct.values())
    result = {'status': 'evaluated', 'capability': task.get('capability', 'suite_generation'), 'metrics_version': task.get('metrics_version', 'suite-metrics-1'), 'valid_collection': True,
        'execution_valid': executable, 'correct_controls_passed': correct_passed, 'false_positive_cases': false_positives,
        'defects': detections, 'defects_detected': [d for d in defects if detections[d]['detected']], 'defects_missed': [d for d in defects if detections[d]['detected'] is False],
        'defects_not_evaluated': [d for d in defects if detections[d]['detected'] is None],
        'evaluator_error_cases': [k for k, r in reports.items() if r['status'] == 'evaluator_error'],
        'infrastructure_cases': [k for k, r in reports.items() if r['status'] == 'infrastructure_error'],
        'replay_budget_exhausted_cases': [k for k, r in reports.items() if r['status'] == 'replay_budget_exhausted'],
        'full_success': executable and correct_passed and all(d['detected'] for d in detections.values()), 'implementations': reports,
        'http_calls': sum(r['http_calls'] for r in reports.values()), 'upstream_http_calls': sum(r.get('upstream_http_calls', 0) for r in reports.values()), 'duration_seconds': time.monotonic() - started}
    if hasattr(module, 'assess_coverage'):
        result['contract_coverage_passed'] = bool(correct) and all((r.get('contract_coverage') or {}).get('passed') is True for r in correct.values())
        result['full_success'] = result['full_success'] and result['contract_coverage_passed']
    write_json(output / 'evaluation.json', result)
    return result
