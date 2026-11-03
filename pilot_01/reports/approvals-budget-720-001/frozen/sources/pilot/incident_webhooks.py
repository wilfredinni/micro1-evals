"""Private deterministic adaptation of a subscription webhook ordering incident."""
import copy
from contextlib import contextmanager
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import threading
from urllib.parse import unquote, urlsplit

from .api import strict_json

DATASETS = {
    'base': {'customer_id': 'cus-elm', 'subscription_id': 'sub-river', 'payment_id': 'pay-fern',
             'created_event_id': 'evt-m7', 'activated_event_id': 'evt-b2', 'cancelled_event_id': 'evt-k9',
             'amount_cents': 1900, 'event_created': 1800000100},
    'remapped': {'customer_id': 'cus-ash', 'subscription_id': 'sub-stone', 'payment_id': 'pay-moss',
                 'created_event_id': 'evt-z4', 'activated_event_id': 'evt-h8', 'cancelled_event_id': 'evt-a3',
                 'amount_cents': 2700, 'event_created': 1800000300},
}
IMPLEMENTATIONS = ('correct', 'arrival_snapshot')
CASES = [(f'{implementation}-{dataset}', implementation, dataset)
         for implementation in IMPLEMENTATIONS for dataset in DATASETS]


def error(code):
    return {'error': {'code': code}}


def update_local(local, status, event_id):
    access = status == 'active'
    if access != local['access_allowed']:
        local['grant_count' if access else 'revoke_count'] += 1
    local['status'] = status
    local['access_allowed'] = access
    local['delivery_count'] += 1
    if event_id not in local['processed_event_ids']:
        local['processed_event_ids'].append(event_id)


@contextmanager
def serve_case(implementation='correct', dataset='base'):
    if implementation not in IMPLEMENTATIONS or dataset not in DATASETS:
        raise ValueError('Unknown private fixture')
    fixture = copy.deepcopy(DATASETS[dataset])
    subscription = {'id': fixture['subscription_id'], 'customer_id': fixture['customer_id'], 'status': 'active'}
    payment = {'id': fixture['payment_id'], 'customer_id': fixture['customer_id'], 'status': 'paid', 'amount_cents': fixture['amount_cents']}
    local = {'id': subscription['id'], 'customer_id': subscription['customer_id'], 'status': 'incomplete',
             'access_allowed': False, 'grant_count': 0, 'revoke_count': 0, 'delivery_count': 0, 'processed_event_ids': []}
    events = {}

    def event(key, kind, status):
        result = {'id': fixture[key], 'type': kind, 'created': fixture['event_created'],
                  'subscription': {**subscription, 'status': status}}
        events[result['id']] = result
        return result

    event('created_event_id', 'customer.subscription.created', 'incomplete')
    event('activated_event_id', 'customer.subscription.updated', 'active')
    state = {'fixture': fixture, 'subscription': subscription, 'payment': payment, 'local': local,
             'expected_local': copy.deepcopy(local), 'events': events, 'deliveries': [], 'http': []}
    lock = threading.Lock()

    class Handler(BaseHTTPRequestHandler):
        def log_message(self, *args):
            pass

        def route(self, body):
            parsed = urlsplit(self.path)
            path = unquote(parsed.path)
            if parsed.query or parsed.fragment:
                return 400, error('invalid_query')
            if self.command == 'GET':
                if path == '/_health':
                    return 200, {'ok': True}
                if path == '/fixture':
                    return 200, {k: fixture[k] for k in ('customer_id', 'subscription_id', 'payment_id', 'created_event_id', 'activated_event_id')}
                if path == '/provider':
                    return 200, {'subscription': copy.deepcopy(subscription), 'payment': copy.deepcopy(payment)}
                if path == '/local':
                    return 200, {'local': copy.deepcopy(local)}
                if path == '/deliveries':
                    return 200, {'deliveries': copy.deepcopy(state['deliveries'])}
                if path.startswith('/events/'):
                    found = events.get(path[len('/events/'):])
                    return (200, {'event': copy.deepcopy(found)}) if found else (404, error('not_found'))
            if self.command == 'POST' and path == '/cancel':
                if body != {}:
                    return 422, error('invalid_body')
                subscription['status'] = 'canceled'
                cancelled = event('cancelled_event_id', 'customer.subscription.deleted', 'canceled')
                return 200, {'event_id': cancelled['id'], 'subscription': copy.deepcopy(subscription)}
            if self.command == 'POST' and path == '/deliver':
                if not isinstance(body, dict) or set(body) != {'event_id'} or not isinstance(body['event_id'], str):
                    return 422, error('invalid_body')
                found = events.get(body['event_id'])
                if found is None:
                    return 404, error('not_found')
                status = subscription['status'] if implementation == 'correct' else found['subscription']['status']
                update_local(local, status, found['id'])
                update_local(state['expected_local'], subscription['status'], found['id'])
                delivery = {'sequence': len(state['deliveries']) + 1, 'event_id': found['id'], 'event_type': found['type'],
                            'event_created': found['created'], 'payload_status': found['subscription']['status'],
                            'local_status': local['status'], 'access_allowed': local['access_allowed']}
                state['deliveries'].append(delivery)
                return 200, {'delivery': copy.deepcopy(delivery), 'local': copy.deepcopy(local)}
            return 404, error('not_found')

        def respond(self, body=None):
            with lock:
                before = {'provider': copy.deepcopy(subscription), 'local': copy.deepcopy(local),
                          'expected_local': copy.deepcopy(state['expected_local']), 'deliveries': copy.deepcopy(state['deliveries'])}
                status, response = self.route(body)
                state['http'].append({'request': {'method': self.command, 'path': self.path, 'body': body},
                    'response': {'status': status, 'body': copy.deepcopy(response)}, 'before': before,
                    'after': {'provider': copy.deepcopy(subscription), 'expected_local': copy.deepcopy(state['expected_local'])}})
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
                    raise ValueError('Invalid length')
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
    """Only failures on divergent resulting access/state can detect this incident."""
    if implementation == 'correct':
        return []
    journal = [e for e in state['http'] if e['request']['path'] != '/_health']
    if len(journal) != len(replay.get('results', [])):
        return []
    witnesses = []
    for row, event in zip(replay['results'], journal):
        actual = event['response']['body'].get('local')
        expected = event['after']['expected_local']
        if not actual or actual == expected:
            continue
        fields = {'body.local'} | {f'body.local.{k}' for k in ('status', 'access_allowed', 'grant_count', 'revoke_count') if actual[k] != expected[k]}
        if 'delivery' in event['response']['body']:
            delivery_fields = {f'body.delivery.{alias}' for key, alias in (('status', 'local_status'), ('access_allowed', 'access_allowed'))
                               if actual[key] != expected[key]}
            if delivery_fields:
                fields |= delivery_fields | {'body.delivery'}
        failed = {t['name'] for t in row.get('tests', {}).get('results', []) if not t['passed']}
        for i, assertion in enumerate(row['step']['assertions']):
            if assertion['actual'] in fields and f"{row['step']['id']}:{i}" in failed:
                witnesses.append({'step_id': row['step']['id'], 'assertion_index': i, 'obligation': 'current_subscription_projection',
                    'reason': 'The recorded local subscription/access or transition count differs from the current provider state after a legitimate delivery.',
                    'actual_local': actual, 'expected_local': expected})
    return witnesses


def assess_diagnosis(answer, records):
    """Check observable support, leaving the free-text explanation to human review."""
    cited = answer.get('evidence_ids', [])
    by_id = {r['id']: r for r in records}
    selected = [by_id[e] for e in cited if e in by_id]
    checks = {'cited_evidence_exists': bool(cited) and all(e in by_id for e in cited),
              'paid_provider_observed': False, 'resulting_violation_observed': False, 'legitimate_delivery_observed': False}
    providers = [r for r in selected if r['request']['path'] == '/provider' and r['response']['status'] == 200]
    for provider in providers:
        body = provider['response']['body']
        if body.get('payment', {}).get('status') != 'paid':
            continue
        checks['paid_provider_observed'] = True
        expected = body['subscription']['status']
        for result in selected:
            local = result['response']['body'].get('local', {})
            if local.get('id') != body['subscription']['id'] or local.get('delivery_count', 0) < 1:
                continue
            pi, ri = records.index(provider), records.index(result)
            if any(r['request']['path'] == '/cancel' for r in records[min(pi, ri):max(pi, ri) + 1]):
                continue
            if local.get('status') != expected or local.get('access_allowed') != (expected == 'active'):
                checks['resulting_violation_observed'] = True
    checks['legitimate_delivery_observed'] = any(r['request']['path'] == '/deliver' and r['response']['status'] == 200 for r in selected)
    return {'supported': all(checks.values()), 'checks': checks, 'explanation_review': 'pending'}


def assess_coverage(replay, state):
    """Required regression phenomena, derived from HTTP order and passing assertions."""
    journal = [e for e in state['http'] if e['request']['path'] != '/_health']
    rows = replay.get('results', [])
    coverage = dict.fromkeys(('legitimate_activation', 'out_of_order_delivery', 'repeated_delivery', 'cancellation', 'old_event_after_cancellation'), False)
    if len(journal) != len(rows):
        return {'passed': False, 'checks': coverage}
    delivered = []
    delivered_provider = {}
    cancelled = False
    pending = set()
    projection = {'body.local.status': 'status', 'body.delivery.local_status': 'status',
                  'body.local.access_allowed': 'access_allowed', 'body.delivery.access_allowed': 'access_allowed'}
    object_fields = {'body.local': {'status': 'status', 'access_allowed': 'access_allowed'},
                     'body.delivery': {'status': 'local_status', 'access_allowed': 'access_allowed'}}
    domains = {'status': ['incomplete', 'active', 'canceled'], 'access_allowed': [False, True]}
    possible = copy.deepcopy(domains)
    captures = {}
    witnesses = []

    def same(a, b):
        return type(a) is type(b) and a == b

    for row, event in zip(rows, journal):
        request, body = event['request'], event['response']['body']
        if request['path'] == '/cancel' and event['response']['status'] == 200:
            cancelled = True
        if request['path'] == '/deliver' and event['response']['status'] == 200:
            pending.clear()
            possible = copy.deepcopy(domains)
            event_id = request['body']['event_id']
            payload = state['events'][event_id]
            if not cancelled:
                pending.add('legitimate_activation')
            if event_id == state['fixture']['created_event_id'] and state['fixture']['activated_event_id'] in delivered and not cancelled:
                pending.add('out_of_order_delivery')
            current_provider = event['before']['provider']['status']
            if delivered_provider.get(event_id) == current_provider:
                pending.add('repeated_delivery')
            if cancelled:
                pending.add('cancellation')
            if cancelled and payload['subscription']['status'] in ('active', 'incomplete'):
                pending.add('old_event_after_cancellation')
            delivered.append(event_id)
            delivered_provider[event_id] = current_provider
        local = body.get('local')
        passed = {t['name'] for t in row.get('tests', {}).get('results', []) if t['passed']}
        for index, assertion in enumerate(row['step']['assertions']):
            if f"{row['step']['id']}:{index}" not in passed or assertion['op'] not in ('equals', 'not_equals'):
                continue
            expected = assertion.get('expected')
            info = captures.get(expected.get('ref'), {}) if isinstance(expected, dict) else {'value': expected, 'independent': True}
            field = projection.get(assertion['actual'])
            if field and info.get('independent'):
                possible[field] = [v for v in possible[field] if same(v, info['value']) == (assertion['op'] == 'equals')]
            elif assertion['actual'] in object_fields and assertion['op'] == 'equals' and isinstance(info.get('value'), dict):
                for key, member in object_fields[assertion['actual']].items():
                    if member in info['value'] and (info.get('independent') or member in info.get('trusted_members', [])):
                        possible[key] = [v for v in possible[key] if same(v, info['value'][member])]
        proven = {key for key, values in possible.items() if local is not None and len(values) == 1
                  and same(values[0], local[key]) and same(values[0], event['after']['expected_local'][key])}
        if proven and local == event['after']['expected_local']:
            for key in pending:
                coverage[key] = True
            if pending:
                witnesses.append({'step_id': row['step']['id'], 'phenomena': sorted(pending), 'proven_fields': sorted(proven),
                                  'remaining_public_domain': copy.deepcopy(possible)})
            pending.clear()
        # Result-derived baselines require an independent proof before they can be reused.
        for captured in row.get('captures', {}).get('results', []):
            if not captured.get('success'):
                continue
            expression = captured['expression']
            info = {'value': captured['value'], 'independent': not (expression.startswith('body.local') or expression in object_fields or expression in projection)}
            if expression in projection:
                info['independent'] = projection[expression] in proven
            elif expression in object_fields:
                info['trusted_members'] = [member for key, member in object_fields[expression].items() if key in proven]
            captures[captured['variable']] = info
    return {'passed': all(coverage.values()), 'checks': coverage, 'witnesses': witnesses}
