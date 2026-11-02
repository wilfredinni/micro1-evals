"""Private resettable HTTP fixtures for authorization/cache suite generation."""
import copy
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
from urllib.parse import urlsplit

from .api import strict_json

DATASETS = {
    'base': {'owner_token': 'ctx-owner-f4', 'other_token': 'ctx-other-n7', 'owner_id': 'person-ember', 'other_id': 'person-cobalt',
             'document_a_id': 'doc-river', 'document_b_id': 'doc-cedar', 'document_a_value': 'River draft 14',
             'document_b_value': 'Cedar note 67', 'replacement_value': 'River approved 29', 'max_age_ticks': 2,
             'version_a': 3, 'version_b': 8},
    'remapped': {'owner_token': 'ctx-owner-q9', 'other_token': 'ctx-other-s2', 'owner_id': 'person-olive', 'other_id': 'person-silver',
                 'document_a_id': 'doc-marble', 'document_b_id': 'doc-birch', 'document_a_value': 'Marble schedule 58',
                 'document_b_value': 'Birch plan 23', 'replacement_value': 'Marble signed 91', 'max_age_ticks': 3,
                 'version_a': 6, 'version_b': 11},
}
IMPLEMENTATIONS = ('correct', 'principal_partition', 'resource_partition', 'expiry_boundary')
CASES = [(f'{implementation}-{dataset}', implementation, dataset)
         for implementation in IMPLEMENTATIONS for dataset in DATASETS]


def error(code):
    return {'error': {'code': code}}


@contextmanager
def serve_case(implementation='correct', dataset='base'):
    if implementation not in IMPLEMENTATIONS or dataset not in DATASETS:
        raise ValueError('Unknown private fixture')
    fixture = copy.deepcopy(DATASETS[dataset])
    documents = {fixture[f'document_{key}_id']: {'id': fixture[f'document_{key}_id'], 'owner_id': fixture['owner_id'],
                 'value': fixture[f'document_{key}_value'], 'version': fixture[f'version_{key}']} for key in ('a', 'b')}
    identities = {fixture['owner_token']: fixture['owner_id'], fixture['other_token']: fixture['other_id']}
    state = {'tick': 0, 'documents': documents, 'cache': {}, 'http': [], 'fixture': fixture}
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def route(self, body):
            path = urlsplit(self.path).path
            if urlsplit(self.path).query or urlsplit(self.path).fragment:
                return 400, error('invalid_query')
            if self.command == 'GET' and path == '/_health':
                return 200, {'ok': True}
            if self.command == 'GET' and path == '/fixture':
                return 200, copy.deepcopy(fixture)
            if self.command == 'GET' and path == '/clock':
                return 200, {'tick': state['tick']}
            if self.command == 'POST' and path == '/clock':
                if not isinstance(body, dict) or set(body) != {'ticks'}:
                    return 422, error('invalid_ticks')
                ticks = body['ticks']
                if type(ticks) not in (int, float) or not 1 <= ticks <= 10 or ticks != int(ticks):
                    return 422, error('invalid_ticks')
                state['tick'] += int(ticks)
                return 200, {'tick': state['tick']}
            prefix = next((p for p in ('/origin/', '/cache/') if path.startswith(p)), None)
            document_id = path[len(prefix):] if prefix else None
            if prefix is None or document_id not in documents or self.command not in ('GET', 'PUT') or prefix == '/cache/' and self.command != 'GET':
                return 404, error('not_found')
            who = identities.get(self.headers.get('X-Principal'))
            if who is None:
                return 401, error('unauthenticated')
            document = documents[document_id]
            key = (who, document_id)
            if implementation == 'principal_partition':
                key = (document_id,)
            elif implementation == 'resource_partition':
                key = (who,)
            cached = state['cache'].get(key)
            age = state['tick'] - cached['cached_at'] if cached else None
            fresh = cached is not None and (age <= fixture['max_age_ticks'] if implementation == 'expiry_boundary' else age < fixture['max_age_ticks'])
            # A missing principal dimension is exploitable only when lookup precedes authorization.
            leaked_hit = implementation == 'principal_partition' and prefix == '/cache/' and fresh
            if who != document['owner_id'] and not leaked_hit:
                return 403, error('forbidden')
            if prefix == '/origin/':
                if self.command == 'PUT':
                    if not isinstance(body, dict) or set(body) != {'value'} or not isinstance(body['value'], str) or not 1 <= len(body['value']) <= 120:
                        return 422, error('invalid_value')
                    document['value'] = body['value']
                    document['version'] += 1
                return 200, {'document': copy.deepcopy(document), 'tick': state['tick']}
            cache_status = 'hit'
            if not fresh:
                cached = {'document': copy.deepcopy(document), 'cached_at': state['tick']}
                state['cache'][key] = cached
                cache_status = 'miss'
            return 200, {**copy.deepcopy(cached), 'tick': state['tick'], 'age_ticks': state['tick'] - cached['cached_at'],
                         'max_age_ticks': fixture['max_age_ticks'], 'cache_status': cache_status}

        def respond(self, body=None):
            with lock:
                path = urlsplit(self.path).path
                document_id = path.rsplit('/', 1)[-1]
                before = {'tick': state['tick'], 'requested_document': copy.deepcopy(documents.get(document_id))}
                status, response = self.route(body)
                record = {'request': {'method': self.command, 'path': self.path, 'headers': {'X-Principal': self.headers.get('X-Principal')}, 'body': body},
                          'response': {'status': status, 'body': copy.deepcopy(response)}, 'before': before}
                state['http'].append(record)
                encoded = json.dumps(response, allow_nan=False).encode()
            self.send_response(status)
            self.send_header('Content-Type', 'application/json')
            self.send_header('Content-Length', str(len(encoded)))
            self.end_headers()
            try:
                self.wfile.write(encoded)
            except (BrokenPipeError, ConnectionResetError):
                pass

        def do_GET(self):
            self.respond()

        def mutate(self):
            try:
                size = int(self.headers.get('Content-Length', 0))
                if not 0 < size <= 8192:
                    raise ValueError('Invalid body length')
                body = strict_json(self.rfile.read(size))
            except (ValueError, UnicodeError):
                body = None
            self.respond(body)

        do_POST = mutate
        do_PUT = mutate

    server = ThreadingHTTPServer(('127.0.0.1', 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    try:
        yield f'http://127.0.0.1:{server.server_port}', state
    finally:
        server.shutdown()
        server.server_close()
        thread.join()


def attribute(implementation, replay, state):
    """Require a real policy violation and a failed assertion on its affected field."""
    candidates = []
    journal = [r for r in state['http'] if r['request']['path'] != '/_health']
    rows = replay.get('results', [])
    if len(journal) != len(rows):
        return []
    fixture = state['fixture']
    for row, event in zip(rows, journal):
        req, response = event['request'], event['response']
        if req['method'] != 'GET' or not req['path'].startswith('/cache/'):
            continue
        body, expected = response['body'], event['before']['requested_document']
        if expected is None:
            continue
        fields, obligation, reason = set(), None, None
        if implementation == 'principal_partition' and req['headers'].get('X-Principal') == fixture['other_token'] and response['status'] == 200:
            fields = {'status', 'body.error.code'}
            obligation = 'authorization_each_read'
            reason = 'A known non-owner received the cached document with HTTP 200; the public rule requires 403 forbidden on every read.'
        elif implementation == 'resource_partition' and response['status'] == 200 and body.get('document', {}).get('id') != expected['id']:
            fields = {'body.document', 'body.cache_status', 'body.cached_at', 'body.age_ticks'} | {f'body.document.{key}' for key in expected if body.get('document', {}).get(key) != expected[key]}
            obligation = 'resource_identity'
            reason = 'The cache response contains a different document from the requested resource; identity and values are public response fields.'
        elif implementation == 'expiry_boundary' and response['status'] == 200 and body.get('cache_status') == 'hit' and body.get('age_ticks', -1) >= fixture['max_age_ticks']:
            fields = {'body.cache_status', 'body.cached_at', 'body.age_ticks'}
            if body.get('document') != expected:
                fields.add('body.document')
                fields |= {f'body.document.{key}' for key in expected if body.get('document', {}).get(key) != expected[key]}
            obligation = 'ttl_exclusive_boundary'
            reason = 'A hit with age_ticks >= max_age_ticks violates the public exclusive TTL; an expired read must refresh at the current tick.'
        if not fields:
            continue
        failed = {t['name'] for t in row.get('tests', {}).get('results', []) if not t['passed']}
        for index, assertion in enumerate(row['step']['assertions']):
            if assertion['actual'] in fields and f"{row['step']['id']}:{index}" in failed:
                candidates.append({'step_id': row['step']['id'], 'assertion_index': index, 'obligation': obligation, 'reason': reason})
    return candidates
