"""Private stable-catalog fixtures for collection generation, separate from regression v1/v2/v3."""
import copy
from contextlib import contextmanager
import re
import uuid

from .resume_regression import _server, http_json

DATASETS = {
    'base': tuple({'id': key, 'created_at': f'2026-09-10T09:00:0{second}Z', 'value_cents': value}
                  for key, second, value in [('entry-a0', 0, 125), ('entry-b9', 1, 230), ('entry-f2', 1, 70),
                                             ('entry-h4', 2, 550), ('entry-j7', 3, 890), ('entry-v1', 3, 45)]),
    'remapped': tuple({'id': key, 'created_at': f'2026-10-21T15:00:0{second}Z', 'value_cents': value}
                      for key, second, value in [('item-d2', 4, 780), ('item-f7', 5, 41), ('item-h1', 5, 320),
                                                 ('item-j4', 6, 975), ('item-n8', 6, 60), ('item-x3', 7, 215)]),
}
IMPLEMENTATIONS = ('correct', 'boundary_identity', 'resume_restart', 'completed_reapply')
CASES = [(f'{implementation}-{dataset}', implementation, dataset)
         for implementation in IMPLEMENTATIONS for dataset in DATASETS]


@contextmanager
def serve_case(implementation='correct', dataset='base'):
    if implementation not in IMPLEMENTATIONS or dataset not in DATASETS:
        raise ValueError('Unknown suite fixture')
    rows = sorted(copy.deepcopy(DATASETS[dataset]), key=lambda row: (row['created_at'], row['id']))
    catalogs = {'main': rows, 'empty': []}
    tokens = {(scope, offset): uuid.uuid4().hex for scope, items in catalogs.items()
              for offset in range(0, max(len(items), 1), 2)}
    continuations = {token: pair for pair, token in tokens.items()}
    state = {'catalogs': catalogs, 'tokens': continuations, 'jobs': {}, 'quota': None,
             'http': [], 'upstream_http': []}

    def source(method, path, payload):
        status, headers = 200, {}
        if method != 'GET' or payload is not None:
            status, body = 400, {'error': {'code': 'invalid_request'}}
        elif path.startswith('/catalog/') and path.split('/')[-1] in catalogs:
            scope = path.split('/')[-1]
            body = {'scope': scope, 'ids': [row['id'] for row in catalogs[scope]],
                    'total_count': len(catalogs[scope]), 'first_cursor': tokens[(scope, 0)], 'page_size': 2}
        elif re.fullmatch(r'/pages/[a-f0-9]{32}', path):
            token = path.split('/')[-1]
            if token not in continuations:
                status, body = 400, {'error': {'code': 'invalid_cursor'}}
            elif state['quota'] == 0:
                status, body = 429, {'error': {'code': 'quota_exhausted'}}
            else:
                if state['quota'] is not None:
                    state['quota'] -= 1
                scope, offset = continuations[token]
                items = copy.deepcopy(catalogs[scope][offset:offset + 2])
                if (implementation == 'boundary_identity' and offset and items
                        and catalogs[scope][offset - 1]['created_at'] == items[0]['created_at']):
                    # Inclusive timestamp boundary repeats the previous identity while advancing the offset.
                    items[0] = copy.deepcopy(catalogs[scope][offset - 1])
                next_cursor = tokens.get((scope, offset + 2))
                body = {'ids': [item['id'] for item in items], 'items': items,
                        'next_cursor': next_cursor, 'has_more': next_cursor is not None}
        else:
            status, body = 404, {'error': {'code': 'not_found'}}
        return status, headers, body

    with _server(source) as source_url:
        def fetch(path, job_id=None):
            status, headers, body = http_json(source_url, 'GET', path)
            state['upstream_http'].append({'sequence': len(state['upstream_http']) + 1, 'job_id': job_id,
                                         'method': 'GET', 'path': path, 'status': status,
                                         'response': copy.deepcopy(body)})
            return status, headers, body

        def view(job):
            return {key: copy.deepcopy(job[key]) for key in ('id', 'scope', 'state', 'ids', 'error', 'requests')} | {'imported_count': len(job['ids'])}

        def importer(method, path, payload):
            status, headers = 200, {}
            if method == 'GET' and path == '/_health':
                body = {'ok': True}
            elif method == 'GET' and (path.startswith('/catalog/') or path.startswith('/pages/')) and payload is None:
                status, headers, body = fetch(path)
            elif method == 'POST' and path == '/quota' and isinstance(payload, dict) and set(payload) == {'successful_pages'}:
                limit = payload['successful_pages']
                if limit is not None and (type(limit) not in (int, float) or not 0 <= limit <= 20 or limit != int(limit)):
                    status, body = 400, {'error': {'code': 'invalid_quota'}}
                else:
                    state['quota'] = None if limit is None else int(limit)
                    body = {'successful_pages': state['quota']}
            elif method == 'POST' and path == '/imports' and isinstance(payload, dict) and set(payload) == {'scope'} and isinstance(payload['scope'], str) and payload['scope'] in catalogs:
                key = 'job-' + uuid.uuid4().hex
                job = {'id': key, 'scope': payload['scope'], 'state': 'ready', 'ids': [], 'error': None,
                       'next_cursor': tokens[(payload['scope'], 0)], 'requests': [], 'last_page': []}
                state['jobs'][key] = job
                status, body = 201, view(job)
            elif re.fullmatch(r'/imports/job-[a-f0-9]{32}(?:/run)?', path):
                job = state['jobs'].get(path.split('/')[2])
                if job is None:
                    status, body = 404, {'error': {'code': 'unknown_import'}}
                elif method == 'GET' and not path.endswith('/run') and payload is None:
                    body = view(job)
                elif method == 'POST' and path.endswith('/run') and payload == {}:
                    if job['state'] == 'completed':
                        if implementation == 'completed_reapply':
                            job['ids'].extend(job['last_page'])
                    else:
                        if implementation == 'resume_restart' and job['state'] == 'paused' and job['ids']:
                            job['next_cursor'] = tokens[(job['scope'], 0)]
                        job['error'] = None
                        for _ in range(8):
                            cursor = job['next_cursor']
                            if cursor is None:
                                job['state'] = 'completed'
                                break
                            page_status, _, page = fetch('/pages/' + cursor, job['id'])
                            job['requests'].append({'method': 'GET', 'path': '/pages/' + cursor,
                                                    'status': page_status, 'accepted_ids': page.get('ids', []),
                                                    'next_cursor': page.get('next_cursor')})
                            if page_status != 200:
                                job['state'] = 'paused' if page_status == 429 else 'failed'
                                job['error'] = {'upstream_status': page_status, 'code': page['error']['code']}
                                break
                            job['last_page'] = list(page['ids'])
                            job['ids'].extend(page['ids'])
                            job['next_cursor'] = page['next_cursor']
                        else:
                            raise RuntimeError('Bounded source traversal exceeded')
                    body = view(job)
                else:
                    status, body = 400, {'error': {'code': 'invalid_request'}}
            else:
                status, body = 400, {'error': {'code': 'invalid_request'}}
            state['http'].append({'sequence': len(state['http']) + 1, 'method': method, 'path': path,
                                  'body': copy.deepcopy(payload), 'status': status, 'response': copy.deepcopy(body)})
            return status, headers, body

        with _server(importer) as url:
            yield url, state


def reference_plan():
    from .suite_pagination_reference import reference_plan as build
    return build()


def attribute(implementation, replay, state):
    """Require an observable identity violation at the matching lifecycle boundary."""
    if implementation == 'correct':
        return []
    proposals, paused_progress, completed_ids = [], {}, {}
    for row in replay.get('results', []):
        body = row.get('body', {})
        if not isinstance(body, dict) or body.get('id') not in state['jobs']:
            continue
        job_id = body['id']
        if body.get('state') == 'paused' and body.get('ids'):
            paused_progress.setdefault(job_id, list(body.get('requests', [])))
        earlier_completed = completed_ids.get(job_id)
        if body.get('state') == 'completed' and job_id not in completed_ids:
            completed_ids[job_id] = list(body.get('ids', []))
        eligible_states = ('paused', 'completed') if implementation in ('boundary_identity', 'resume_restart') else ('completed',)
        if row.get('status') != 200 or body.get('state') not in eligible_states or body.get('scope') != 'main':
            continue
        actual = body.get('ids', [])
        duplicates = len(actual) != len(set(actual))
        boundary_repeated = False
        seen = set()
        catalog = state['catalogs']['main']
        for request in body.get('requests', []):
            if request.get('status') != 200:
                continue
            accepted = request.get('accepted_ids', [])
            scope, offset = state['tokens'].get(request.get('path', '').removeprefix('/pages/'), (None, 0))
            if (scope == 'main' and 0 < offset < len(catalog) and accepted
                    and catalog[offset - 1]['created_at'] == catalog[offset]['created_at']
                    and accepted[0] == catalog[offset - 1]['id'] and accepted[0] in seen):
                boundary_repeated = True
            seen.update(accepted)
        paused = paused_progress.get(job_id, [])
        previous_pages = {request['path'] for request in paused if request.get('status') == 200}
        resumed_repeat = any(request.get('status') == 200 and request.get('path') in previous_pages
                             for request in body.get('requests', [])[len(paused):])
        witness = ((implementation == 'boundary_identity' and boundary_repeated and duplicates)
                   or (implementation == 'resume_restart' and bool(paused) and resumed_repeat)
                   or (implementation == 'completed_reapply' and earlier_completed is not None
                       and actual != earlier_completed and duplicates))
        if not witness:
            continue
        tests = {test['name']: test for test in row.get('tests', {}).get('results', [])}
        for index, assertion in enumerate(row['step']['assertions']):
            test = tests.get(f"{row['step']['id']}:{index}")
            if not test or test['passed']:
                continue
            relevant = (assertion['actual'] in ('body.ids', 'body.imported_count', 'body.requests', 'body.state', 'body.error')
                        or assertion['actual'].startswith('body.error.'))
            if relevant:
                proposals.append({'step_id': row['step']['id'], 'assertion_index': index,
                                  'obligation': {'boundary_identity': 'pagination_identity', 'resume_restart': 'resume_exactly_once', 'completed_reapply': 'completed_idempotency'}[implementation],
                                  'reason': {'boundary_identity': 'A successful page at a tied timestamp repeats an identity accepted on a preceding page.',
                                             'resume_restart': 'A cursor successfully accepted before a pause was read successfully again after resumption.',
                                             'completed_reapply': 'The IDs of an observed completed job changed and contain duplicates on a subsequent response.'}[implementation]})
    return proposals
