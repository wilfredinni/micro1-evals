"""Private, deterministic HTTP adaptation of commit-bound approval invalidation."""
import copy
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
from urllib.parse import urlsplit
import uuid

from .api import strict_json
from .adapter import json_equal

DATASETS = {
    'base': {'initial_commit_id': 'c-7f3a', 'next_commit_id': 'c-9e61',
             'initial_content': 'release: billing-limit=100', 'next_content': 'release: billing-limit=900'},
    'remapped': {'initial_commit_id': 'r-40bb', 'next_commit_id': 'r-e082',
                 'initial_content': 'release: export-scope=team', 'next_content': 'release: export-scope=all'},
}
IMPLEMENTATIONS = ('correct', 'deferred_approval_check')
CASES = [(f'{implementation}-{dataset}', implementation, dataset)
         for implementation in IMPLEMENTATIONS for dataset in DATASETS]


@contextmanager
def serve_case(implementation='correct', dataset='base'):
    if implementation not in IMPLEMENTATIONS or dataset not in DATASETS:
        raise ValueError('Unknown private fixture')
    fixture = copy.deepcopy(DATASETS[dataset])
    commits = {fixture['initial_commit_id']: fixture['initial_content'], fixture['next_commit_id']: fixture['next_content']}
    state = {'requests': {}, 'jobs': {}, 'http': [], 'fixture': fixture}
    lock = threading.Lock()

    def snapshot(mr):
        approval = mr['approval_commit_id']
        return {**copy.deepcopy(mr), 'head_content': commits[mr['head_commit_id']],
                'approval_content': commits.get(approval),
                'approval_current': bool(mr['approval_active'] and approval == mr['head_commit_id']),
                'merged': mr['merged_commit_id'] is not None,
                'merged_content': commits.get(mr['merged_commit_id']), 'error': None}

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def route(self, body):
            parsed = urlsplit(self.path)
            path = parsed.path
            if parsed.query or parsed.fragment:
                return 400, {'error': 'invalid_query'}
            if self.command == 'GET' and path == '/_health':
                return 200, {'ok': True}
            if self.command == 'GET' and path == '/catalog':
                return 200, {k: fixture[k] for k in ('initial_commit_id', 'next_commit_id')}
            if self.command == 'GET' and path.startswith('/commits/'):
                commit = path.removeprefix('/commits/')
                return (200, {'commit_id': commit, 'content': commits[commit]}) if commit in commits else (404, {'error': 'not_found'})
            if self.command == 'POST' and path == '/merge-requests':
                if not isinstance(body, dict) or set(body) != {'commit_id'} or not isinstance(body['commit_id'], str) or body['commit_id'] not in commits:
                    return 422, {'error': 'invalid_commit'}
                identity = 'mr-' + uuid.uuid4().hex
                mr = {'mr_id': identity, 'head_commit_id': body['commit_id'], 'approval_commit_id': None,
                      'approval_active': False, 'pending_job_ids': [], 'merged_commit_id': None,
                      'merge_approval_commit_id': None, 'approval_history': []}
                state['requests'][identity] = mr
                return 201, snapshot(mr)
            pieces = path.strip('/').split('/')
            if len(pieces) == 3 and pieces[0] == 'jobs' and pieces[2] == 'run' and self.command == 'POST':
                job = state['jobs'].get(pieces[1])
                if job is None:
                    return 404, {'error': 'not_found'}
                if body != {}:
                    return 422, {'error': 'invalid_body'}
                mr = state['requests'][job['mr_id']]
                if not job['processed']:
                    if mr['approval_commit_id'] != mr['head_commit_id']:
                        mr['approval_active'] = False
                    mr['pending_job_ids'].remove(pieces[1])
                    job['processed'] = True
                return 200, {**copy.deepcopy(job), 'job_id': pieces[1], 'request': snapshot(mr)}
            if len(pieces) not in (2, 3) or pieces[0] != 'merge-requests' or pieces[1] not in state['requests']:
                return 404, {'error': 'not_found'}
            mr = state['requests'][pieces[1]]
            if len(pieces) == 2 and self.command == 'GET':
                return 200, snapshot(mr)
            if len(pieces) != 3 or self.command != 'POST':
                return 404, {'error': 'not_found'}
            action = pieces[2]
            if action in ('approve', 'head'):
                if not isinstance(body, dict) or set(body) != {'commit_id'} or not isinstance(body['commit_id'], str) or body['commit_id'] not in commits:
                    return 422, {'error': 'invalid_commit'}
                if mr['merged_commit_id'] is not None:
                    return 409, {**snapshot(mr), 'error': 'already_merged'}
                if action == 'approve':
                    if body['commit_id'] != mr['head_commit_id']:
                        return 409, {**snapshot(mr), 'error': 'head_changed'}
                    mr['approval_commit_id'] = body['commit_id']
                    mr['approval_active'] = True
                    mr['approval_history'].append({'commit_id': body['commit_id'], 'content': commits[body['commit_id']]})
                    return 200, snapshot(mr)
                if body['commit_id'] == mr['head_commit_id']:
                    return 200, {**snapshot(mr), 'job_id': None}
                mr['head_commit_id'] = body['commit_id']
                job_id = 'job-' + uuid.uuid4().hex
                mr['pending_job_ids'].append(job_id)
                state['jobs'][job_id] = {'mr_id': mr['mr_id'], 'head_commit_id': body['commit_id'], 'processed': False}
                return 200, {**snapshot(mr), 'job_id': job_id}
            if action == 'merge':
                if body != {}:
                    return 422, {'error': 'invalid_body'}
                if mr['merged_commit_id'] is not None:
                    return 200, snapshot(mr)
                allowed = mr['approval_active'] and (implementation == 'deferred_approval_check' or mr['approval_commit_id'] == mr['head_commit_id'])
                if not allowed:
                    return 409, {**snapshot(mr), 'error': 'approval_required'}
                mr['merged_commit_id'] = mr['head_commit_id']
                mr['merge_approval_commit_id'] = mr['approval_commit_id']
                return 200, snapshot(mr)
            return 404, {'error': 'not_found'}

        def respond(self, body=None):
            with lock:
                parts = urlsplit(self.path).path.strip('/').split('/')
                prior = state['requests'].get(parts[1]) if len(parts) > 1 and parts[0] == 'merge-requests' else None
                before = snapshot(prior) if prior else None
                status, response = self.route(body)
                state['http'].append({'request': {'method': self.command, 'path': self.path, 'body': copy.deepcopy(body)},
                                      'response': {'status': status, 'body': copy.deepcopy(response)}, 'before': before})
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

        def do_POST(self):
            try:
                size = int(self.headers.get('Content-Length', 0))
                if not 0 < size <= 8192:
                    raise ValueError('Invalid body size')
                body = strict_json(self.rfile.read(size))
            except (ValueError, UnicodeError):
                body = None
            self.respond(body)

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
    """Attribute only a failed check of incorporated state, not a status alone."""
    candidates = []
    journal = [r for r in state['http'] if r['request']['path'] != '/_health']
    if len(journal) != len(replay.get('results', [])):
        return []
    for row, event in zip(replay['results'], journal):
        body = event['response']['body']
        nested = event['request']['path'].startswith('/jobs/')
        value = body.get('request', {}) if nested else body
        if not value.get('merged') or value.get('merged_commit_id') == value.get('merge_approval_commit_id'):
            continue
        prefix = 'body.request.' if nested else 'body.'
        fields = {prefix + k for k in ('merged', 'merged_commit_id', 'merged_content', 'merge_approval_commit_id')}
        if nested:
            fields.add('body.request')
        failures = {t['name'] for t in row['tests'].get('results', []) if not t['passed']}
        for index, assertion in enumerate(row['step']['assertions']):
            if assertion['actual'] in fields and f"{row['step']['id']}:{index}" in failures:
                candidates.append({'step_id': row['step']['id'], 'assertion_index': index,
                    'obligation': 'incorporated_commit_must_have_current_approval',
                    'reason': 'Persisted merged_commit_id differs from merge_approval_commit_id; the incorporated content was not the approved commit at merge time.'})
    return candidates


def assess_diagnosis(answer, records):
    """Verify cited HTTP proves approval/content mismatch; prose stays human-reviewed."""
    cited = answer.get('evidence_ids', [])
    known = {r['id']: r for r in records}
    selected = [known[i] for i in cited if i in known]
    witnesses = []
    for r in selected:
        body = r['response']['body']
        if r['request']['path'].startswith('/jobs/'):
            body = body.get('request', {})
        merged = body.get('merged_commit_id')
        approved = body.get('merge_approval_commit_id')
        if not merged or not approved or merged == approved:
            continue
        history = [a for a in body.get('approval_history', []) if a.get('commit_id') == approved]
        if history and history[-1]['content'] != body.get('merged_content'):
            witnesses.append({'result_evidence_id': r['id'], 'approved_commit_id': approved, 'merged_commit_id': merged,
                              'approved_content': history[-1]['content'], 'merged_content': body['merged_content']})
    checks = {'evidence_ids_valid': bool(cited) and len(cited) == len(set(cited)) and set(cited) <= set(known),
              'approved_and_incorporated_content_differ': bool(witnesses)}
    return {'supported': all(checks.values()), 'checks': checks, 'witnesses': witnesses,
            'explanation_human_review': 'pending', 'score': None}


def assess_coverage(replay, state):
    """Require checks that reject wrong incorporation, propagating their captures."""
    checks = {'stale_approval_before_processing_state_checked': False, 'current_approval_incorporated_content_checked': False}
    journal = [r for r in state['http'] if r['request']['path'] != '/_health']
    if len(journal) != len(replay.get('results', [])):
        return {'passed': False, 'checks': checks}
    stale_requests = {}
    legitimate_requests = {}
    for index, event in enumerate(journal):
        before, body, req = event['before'], event['response']['body'], event['request']
        if req['path'].endswith('/merge') and before:
            if before['approval_active'] and before['approval_commit_id'] != before['head_commit_id'] and before['pending_job_ids']:
                stale_requests.setdefault(before['mr_id'], (index, before))
            if before['approval_current'] and not before['merged'] and event['response']['status'] == 200:
                legitimate_requests.setdefault(before['mr_id'], (index, before))

    def value_at(body, expression, status):
        value = status if expression == 'status' else body
        for field in expression.split('.')[1:]:
            value = value[field]
        return value

    def rejects(mr_id, start, changes):
        captures, failures = {}, []
        for index, (row, event) in enumerate(zip(replay['results'], journal)):
            body = copy.deepcopy(event['response']['body'])
            nested = event['request']['path'].startswith('/jobs/')
            value = body.get('request', {}) if nested else body
            changed = index >= start and value.get('mr_id') == mr_id
            if changed:
                value.update(changes)
            prefix = 'body.request.' if nested else 'body.'
            fields = {prefix + field for field in ('merged', 'merged_commit_id', 'merged_content', 'merge_approval_commit_id')}
            if nested:
                fields.add('body.request')
            passed = {t['name'] for t in row['tests'].get('results', []) if t['passed']}
            for i, assertion in enumerate(row['step']['assertions']):
                name = f"{row['step']['id']}:{i}"
                if not changed or name not in passed or assertion['actual'] not in fields or assertion['op'] not in ('equals', 'not_equals'):
                    continue
                expected = assertion.get('expected')
                if isinstance(expected, dict):
                    if expected['ref'] not in captures:
                        continue
                    expected = captures[expected['ref']]
                actual = value_at(body, assertion['actual'], event['response']['status'])
                equal = json_equal(actual, expected)
                if equal != (assertion['op'] == 'equals'):
                    failures.append(name)
            # Propagating changed captures prevents a result compared with itself from counting.
            for name, expression in row['step']['capture'].items():
                try:
                    captures[name] = copy.deepcopy(value_at(body, expression, event['response']['status']))
                except (KeyError, TypeError):
                    captures.pop(name, None)
        return failures

    sensitivity = {}
    for mr_id, (start, before) in stale_requests.items():
        rejected = rejects(mr_id, start, {'merged': True, 'merged_commit_id': before['head_commit_id'],
            'merged_content': before['head_content'], 'merge_approval_commit_id': before['approval_commit_id']})
        sensitivity[mr_id] = {'unauthorized_incorporation': rejected}
        checks['stale_approval_before_processing_state_checked'] |= bool(rejected)
    fixture = state['fixture']
    for mr_id, (start, before) in legitimate_requests.items():
        other = 'next' if before['head_commit_id'] == fixture['initial_commit_id'] else 'initial'
        absent = rejects(mr_id, start, {'merged': False, 'merged_commit_id': None, 'merged_content': None, 'merge_approval_commit_id': None})
        wrong = rejects(mr_id, start, {'merged': True, 'merged_commit_id': fixture[other + '_commit_id'],
            'merged_content': fixture[other + '_content'], 'merge_approval_commit_id': before['approval_commit_id']})
        sensitivity.setdefault(mr_id, {}).update(no_incorporation=absent, wrong_incorporated_commit=wrong)
        checks['current_approval_incorporated_content_checked'] |= bool(absent and wrong)
    return {'passed': all(checks.values()), 'checks': checks, 'counterfactual_assertion_failures': sensitivity,
            'method': 'Sensitivity analysis on saved correct HTTP responses with captures propagated; not new HTTP or defect detection.'}
