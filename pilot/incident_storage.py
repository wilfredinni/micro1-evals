"""Resettable metadata-read fault adaptation; never a real MinIO cluster."""
import copy
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import re
import threading

from .api import strict_json

DATASETS = {
    'base': {'object_a_id': 'obj-cobalt', 'object_b_id': 'obj-cedar', 'missing_id': 'obj-absent', 'new_id': 'obj-new',
             'initial_a': 'counter:41', 'initial_b': 'revision:7', 'replacement_a': 'counter:0', 'replacement_b': 'revision:2',
             'new_value': 'created:11', 'etag_a': '"cobalt-r4"', 'etag_b': '"cedar-r8"', 'unmatched_etag': '"unassigned-q9"'},
    'remapped': {'object_a_id': 'obj-marble', 'object_b_id': 'obj-olive', 'missing_id': 'obj-missing', 'new_id': 'obj-fresh',
                 'initial_a': 'counter:83', 'initial_b': 'revision:19', 'replacement_a': 'counter:3', 'replacement_b': 'revision:5',
                 'new_value': 'created:29', 'etag_a': '"marble-r12"', 'etag_b': '"olive-r23"', 'unmatched_etag': '"unassigned-k6"'},
}
IMPLEMENTATIONS = ('correct', 'read_error_bypass')
CASES = [(f'{implementation}-{dataset}', implementation, dataset) for implementation in IMPLEMENTATIONS for dataset in DATASETS]
EXPLORATION_IMPLEMENTATION = 'read_error_bypass'


def response(state, obj=None, code=None):
    return {'object': copy.deepcopy(obj), 'error': {'code': code}, 'read_available': state['read_available']}


def dispatch(state, method, path, body, headers):
    if method == 'GET' and path == '/_health':
        return 200, {'ok': True}
    if method == 'GET' and path == '/fixture':
        return 200, copy.deepcopy(state['fixture'])
    if method == 'GET' and path == '/storage':
        return 200, {'read_available': state['read_available']}
    if method == 'POST' and path == '/storage/read-availability':
        if not isinstance(body, dict) or set(body) != {'available'} or type(body['available']) is not bool:
            return 422, response(state, code='invalid_availability')
        state['read_available'] = body['available']
        return 200, {'read_available': state['read_available']}
    match = re.fullmatch(r'/objects/(obj-[a-z]+)', path)
    allowed = {state['fixture'][key] for key in ('object_a_id', 'object_b_id', 'missing_id', 'new_id')}
    if not match or match[1] not in allowed or method not in ('GET', 'PUT'):
        return 404, response(state, code='unknown_resource')
    object_id = match[1]
    obj = state['objects'].get(object_id)
    if method == 'GET':
        if not state['read_available']:
            return 503, response(state, code='read_unavailable')
        return (200, response(state, obj)) if obj else (404, response(state, code='object_not_found'))
    if (not isinstance(body, dict) or set(body) != {'value'} or not isinstance(body['value'], str)
            or not 1 <= len(body['value']) <= 120 or set(headers) not in ({'If-Match'}, {'If-None-Match'})
            or ('If-None-Match' in headers and headers['If-None-Match'] != '*')
            or ('If-Match' in headers and not re.fullmatch(r'"[A-Za-z0-9_-]{1,64}"', headers['If-Match']))):
        return 422, response(state, code='invalid_write')
    if not state['read_available'] and state['implementation'] == 'correct':
        return 503, response(state, code='read_unavailable')
    # The adaptation keeps writes available while metadata reads fail, exposing a lost precondition.
    if state['read_available']:
        if 'If-Match' in headers and obj is None:
            return 404, response(state, code='object_not_found')
        if ('If-None-Match' in headers and obj is not None
                or 'If-Match' in headers and obj['etag'] != headers['If-Match']):
            return 412, response(state, code='precondition_failed')
    state['generation'] += 1
    updated = {'id': object_id, 'value': body['value'], 'etag': f'"{object_id}-write-{state["generation"]}"'}
    state['objects'][object_id] = updated
    return (200 if obj else 201), response(state, updated)


@contextmanager
def serve_case(implementation='correct', dataset='base'):
    if implementation not in IMPLEMENTATIONS or dataset not in DATASETS:
        raise ValueError('Unknown private implementation or dataset')
    fixture = copy.deepcopy(DATASETS[dataset])
    objects = {fixture[f'object_{key}_id']: {'id': fixture[f'object_{key}_id'], 'value': fixture[f'initial_{key}'],
               'etag': fixture[f'etag_{key}']} for key in ('a', 'b')}
    state = {'implementation': implementation, 'fixture': fixture, 'objects': objects, 'read_available': True, 'generation': 0, 'http': []}
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def handle_request(self):
            body, malformed = None, False
            if self.command in ('PUT', 'POST'):
                try:
                    size = int(self.headers.get('Content-Length', '0'))
                    if not 0 < size <= 8192:
                        raise ValueError('Invalid body size')
                    self.connection.settimeout(5)
                    body = strict_json(self.rfile.read(size))
                except (ValueError, UnicodeError, OSError):
                    malformed = True
            headers = {key: self.headers[key] for key in ('If-Match', 'If-None-Match') if self.headers.get(key) is not None}
            with lock:
                before = {'read_available': state['read_available'], 'objects': copy.deepcopy(state['objects'])}
                status, result = (400, response(state, code='invalid_json')) if malformed else dispatch(state, self.command, self.path, body, headers)
                after = {'read_available': state['read_available'], 'objects': copy.deepcopy(state['objects'])}
                state['http'].append({'request': {'method': self.command, 'path': self.path, 'headers': headers, 'body': copy.deepcopy(body)},
                                      'response': {'status': status, 'body': copy.deepcopy(result)}, 'before': before, 'after': after})
            encoded = json.dumps(result, ensure_ascii=False, allow_nan=False).encode()
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(encoded)))
            if result.get('object') is not None:
                self.send_header('ETag', result['object']['etag'])
            self.end_headers()
            try:
                self.wfile.write(encoded)
            except (BrokenPipeError, ConnectionResetError):
                pass

        do_GET = handle_request
        do_POST = handle_request
        do_PUT = handle_request

    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f'http://127.0.0.1:{server.server_port}', state
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def _at(body, expression):
    value = body
    for field in expression.split('.')[1:]:
        value = value[field]
    return value


def _observations(replay, state):
    journal = [event for event in state['http'] if event['request']['path'] != '/_health']
    if len(journal) != len(replay.get('results', [])):
        return []
    observations, captures = [], {}
    for observation_index, (row, event) in enumerate(zip(replay['results'], journal)):
        passed = {item['name'] for item in row.get('tests', {}).get('results', []) if item['passed']}
        equalities = []
        for i, assertion in enumerate(row['step']['assertions']):
            if assertion['op'] == 'equals' and f"{row['step']['id']}:{i}" in passed:
                expected = assertion['expected']
                expected, source_index = captures.get(expected['ref'], (None, None)) if isinstance(expected, dict) else (expected, -1)
                equalities.append((assertion['actual'], expected, source_index))
        observations.append((row, event, equalities))
        for name, expression in row['step']['capture'].items():
            try:
                value = row['status'] if expression == 'status' else _at(row['body'], expression)
                # Fixture inputs are immutable; later reads cannot launder a mutable object baseline.
                source_index = -1 if event['request']['path'] == '/fixture' else observation_index
                captures[name] = (value, source_index)
            except (KeyError, TypeError):
                pass
    return observations


def _confirms_object(equalities, obj, latest_source):
    eligible = [(actual, expected) for actual, expected, source_index in equalities
                if source_index is not None and source_index <= latest_source]
    return ('body.object', obj) in eligible or all((f'body.object.{key}', value) in eligible for key, value in obj.items())


def _later_read(observations, start, object_id, expected, *, preserving=False):
    for row, event, equalities in observations[start + 1:]:
        request, result = event['request'], event['response']
        if request['path'] != '/objects/' + object_id:
            continue
        if request['method'] == 'PUT' and result['status'] in (200, 201):
            return False
        if (request['method'] == 'GET' and result['status'] == 200 and result['body']['object'] == expected
                and _confirms_object(equalities, expected, start - 1 if preserving else start)):
            return True
    return False


def assess_coverage(replay, state):
    """Coverage requires passed public checks of rejection and persisted state."""
    observations = _observations(replay, state)
    checks = dict.fromkeys(('missing_read', 'missing_if_match', 'legitimate_create', 'incompatible_version_preserved',
                           'unverifiable_existing_read', 'unverifiable_missing_read', 'unverifiable_if_none_match_preserved',
                           'unverifiable_if_match_preserved', 'legitimate_update'), False)
    for index, (row, event, equalities) in enumerate(observations):
        request, result, before = event['request'], event['response'], event['before']
        object_id = request['path'].removeprefix('/objects/')
        obj = before['objects'].get(object_id)
        checked_values = [(actual, expected) for actual, expected, source_index in equalities]
        status_checked = ('status', result['status']) in checked_values
        code = result['body'].get('error', {}).get('code')
        error_checked = ('body.error.code', code) in checked_values and code is not None
        if request['method'] == 'GET' and request['path'].startswith('/objects/'):
            if obj is None and result['status'] == 404 and (status_checked or error_checked):
                checks['missing_read'] = True
            if not before['read_available'] and result['status'] == 503 and (status_checked or error_checked):
                checks['unverifiable_existing_read' if obj else 'unverifiable_missing_read'] = True
        if request['method'] != 'PUT' or not request['path'].startswith('/objects/'):
            continue
        headers = request['headers']
        if obj is None and 'If-Match' in headers and result['status'] == 404 and (status_checked or error_checked):
            checks['missing_if_match'] = True
        if 'If-None-Match' in headers and obj is None and result['status'] == 201:
            checks['legitimate_create'] |= _later_read(observations, index, object_id, result['body']['object'])
        if (obj and before['read_available'] and 'If-Match' in headers and headers['If-Match'] != obj['etag']
                and result['status'] == 412 and (status_checked or error_checked)):
            checks['incompatible_version_preserved'] |= _later_read(observations, index, object_id, obj, preserving=True)
        if obj and not before['read_available'] and result['status'] == 503 and (status_checked or error_checked):
            key = 'unverifiable_if_none_match_preserved' if 'If-None-Match' in headers else 'unverifiable_if_match_preserved'
            checks[key] |= _later_read(observations, index, object_id, obj, preserving=True)
        if (obj and before['read_available'] and headers.get('If-Match') == obj['etag'] and result['status'] == 200
                and result['body']['object']['value'] == request['body']['value']):
            checks['legitimate_update'] |= _later_read(observations, index, object_id, result['body']['object'])
    return {'passed': all(checks.values()), 'checks': checks, 'scope': 'Passed contract assertions plus persisted-object checks anchored before the rejected write, or to immutable public fixture inputs; no model or private answer text.'}


def attribute(implementation, replay, state):
    """Attribute only persisted corruption following an unverifiable conditional write."""
    if implementation != 'read_error_bypass':
        return []
    observations = _observations(replay, state)
    corrupted, found = {}, []
    for row, event, equalities in observations:
        request, result, before = event['request'], event['response'], event['before']
        object_id = request['path'].removeprefix('/objects/')
        obj = before['objects'].get(object_id)
        if request['method'] == 'PUT' and request['path'].startswith('/objects/'):
            if not before['read_available'] and obj and result['status'] in (200, 201):
                corrupted.setdefault(object_id, obj)
            elif result['status'] in (200, 201):
                corrupted.pop(object_id, None)
        expected = corrupted.get(object_id)
        if (not expected or request['method'] != 'GET' or result['status'] != 200
                or not before['read_available'] or result['body']['object'] == expected):
            continue
        body = result['body']['object']
        fields = {'body.object'} | {f'body.object.{key}' for key in expected if expected[key] != body[key]}
        failed = {t['name'] for t in row['tests'].get('results', []) if not t['passed']}
        for index, assertion in enumerate(row['step']['assertions']):
            if assertion['actual'] in fields and f"{row['step']['id']}:{index}" in failed:
                found.append({'step_id': row['step']['id'], 'assertion_index': index,
                              'obligation': 'unverifiable_conditional_write_preserves_object',
                              'reason': 'After metadata reads were restored, GET returned a different persisted object following a conditional write made while its precondition could not be verified.',
                              'object_id': object_id, 'before': expected, 'after': body})
    return found


def assess_diagnosis(answer, records):
    """Check cited HTTP witnesses; prose interpretation remains a human decision."""
    cited = answer.get('evidence_ids', [])
    by_id = {record.get('id'): record for record in records}
    valid = bool(cited) and len(cited) == len(set(cited)) and all(key in by_id for key in cited)
    chosen = [r for r in records if r.get('id') in cited]
    witnesses = []
    for i, previous in enumerate(chosen):
        req, result = previous.get('request', {}), previous.get('response') or {}
        if req.get('method') != 'GET' or not req.get('path', '').startswith('/objects/') or result.get('status') != 200:
            continue
        original = result.get('body', {}).get('object')
        if not original:
            continue
        write = None
        for observed in chosen[i + 1:]:
            current, response_body = observed.get('request', {}), observed.get('response') or {}
            if (current.get('method') == 'PUT' and current.get('path') == req['path']
                    and response_body.get('status') in (200, 201) and response_body.get('body', {}).get('read_available') is False
                    and set(current.get('headers', {})) & {'If-Match', 'If-None-Match'}):
                write = observed
            elif (write and current.get('method') == 'GET' and current.get('path') == req['path']
                    and response_body.get('status') == 200 and response_body.get('body', {}).get('read_available') is True
                    and response_body.get('body', {}).get('object') != original
                    and response_body.get('body', {}).get('object') == write['response']['body'].get('object')
                    and response_body.get('body', {}).get('object', {}).get('value') == write['request']['body']['value']):
                witnesses.append({'evidence_ids': [previous['id'], write['id'], observed['id']],
                                  'object_id': original['id'], 'before': original, 'after': response_body['body']['object'],
                                  'conditional_headers': write['request']['headers'], 'expected_write_status': 503,
                                  'observed_write_status': write['response']['status']})
                break
    checks = {'all_citations_exist_and_are_unique': valid, 'cited_unverifiable_write_and_persisted_change': bool(witnesses)}
    return {'supported': all(checks.values()), 'checks': checks, 'witnesses': witnesses,
            'explanation_semantics': 'pending_human_review'}
