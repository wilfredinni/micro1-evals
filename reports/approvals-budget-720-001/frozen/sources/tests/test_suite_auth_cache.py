"""Real HTTP controls for the independent authorization/cache suite fixtures."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
import urllib.error
import urllib.request

from pilot.suite_auth_cache import CASES, attribute, serve_case
from pilot.suite_auth_cache_reference import reference_plan


def http(url, method, path, principal=None, body=None):
    headers = {'X-Principal': principal} if principal else {}
    if body is not None:
        headers['Content-Type'] = 'application/json'
    request = urllib.request.Request(url + path, None if body is None else json.dumps(body).encode(), headers, method=method)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        response = opener.open(request, timeout=5)
    except urllib.error.HTTPError as exc:
        response = exc
    with response:
        return response.status, json.load(response)


class SuiteAuthCacheTests(unittest.TestCase):
    def test_all_cases_by_real_http(self):
        parent = Path('reports/build-suite-auth-cache-001/http-tests')
        parent.mkdir(parents=True, exist_ok=True)
        output = Path(tempfile.mkdtemp(prefix='run-', dir=parent))
        for name, implementation, dataset in CASES:
            with self.subTest(case=name), serve_case(implementation, dataset) as (url, state):
                self.assertEqual(http(url, 'GET', '/_health'), (200, {'ok': True}))
                status, fixture = http(url, 'GET', '/fixture')
                self.assertEqual(status, 200)
                owner, other = fixture['owner_token'], fixture['other_token']
                a, b = fixture['document_a_id'], fixture['document_b_id']
                status, warmed = http(url, 'GET', '/cache/' + a, owner)
                self.assertEqual((status, warmed['document']['id'], warmed['cache_status']), (200, a, 'miss'))
                status, forbidden = http(url, 'GET', '/cache/' + a, other)
                self.assertEqual(status, 200 if implementation == 'principal_partition' else 403)
                if status == 403:
                    self.assertEqual(forbidden, {'error': {'code': 'forbidden'}})
                status, second = http(url, 'GET', '/cache/' + b, owner)
                self.assertEqual(status, 200)
                self.assertEqual(second['document']['id'], a if implementation == 'resource_partition' else b)
                self.assertEqual(http(url, 'PUT', '/origin/' + a, other, {'value': fixture['replacement_value']})[0], 403)
                status, original = http(url, 'GET', '/origin/' + a, owner)
                self.assertEqual(original['document'], warmed['document'])
                status, published = http(url, 'PUT', '/origin/' + a, owner, {'value': fixture['replacement_value']})
                self.assertEqual(status, 200)
                self.assertEqual(published['document']['version'], fixture['version_a'] + 1)
                self.assertEqual(http(url, 'GET', '/origin/' + b, owner)[1]['document']['value'], fixture['document_b_value'])
                status, within = http(url, 'GET', '/cache/' + a, owner)
                self.assertEqual(within['document'], warmed['document'])
                self.assertEqual(within['cache_status'], 'hit')
                self.assertEqual(http(url, 'POST', '/clock', body={'ticks': fixture['max_age_ticks']}), (200, {'tick': fixture['max_age_ticks']}))
                status, boundary = http(url, 'GET', '/cache/' + a, owner)
                self.assertEqual(status, 200)
                self.assertEqual(boundary['document'], warmed['document'] if implementation == 'expiry_boundary' else published['document'])
                self.assertEqual(boundary['age_ticks'], fixture['max_age_ticks'] if implementation == 'expiry_boundary' else 0)
                self.assertEqual(boundary['cache_status'], 'hit' if implementation == 'expiry_boundary' else 'miss')
                (output / (name + '.json')).write_text(json.dumps({'http': state['http'], 'dataset': dataset, 'implementation': implementation}, indent=2) + '\n')

    def test_clock_accepts_integral_json_numbers_and_rejects_invalid_without_changes(self):
        parent = Path('reports/build-suite-auth-cache-001/clock-validation')
        parent.mkdir(parents=True, exist_ok=True)
        output = Path(tempfile.mkdtemp(prefix='run-', dir=parent))
        invalid = [True, False, 2.5, 0, -1, 11, 0.0, 11.0, '2', None,
                   float('nan'), float('inf'), float('-inf')]
        for name, implementation, dataset in CASES:
            with self.subTest(case=name), serve_case(implementation, dataset) as (url, state):
                _, fixture = http(url, 'GET', '/fixture')
                http(url, 'GET', '/cache/' + fixture['document_a_id'], fixture['owner_token'])
                self.assertEqual(http(url, 'POST', '/clock', body={'ticks': 2.0}), (200, {'tick': 2}))
                self.assertIs(type(state['tick']), int)
                unchanged = copy.deepcopy({key: state[key] for key in ('tick', 'documents', 'cache')})
                for value in invalid:
                    with self.subTest(value=repr(value)):
                        self.assertEqual(http(url, 'POST', '/clock', body={'ticks': value}),
                                         (422, {'error': {'code': 'invalid_ticks'}}))
                        self.assertEqual({key: state[key] for key in unchanged}, unchanged)
                        self.assertEqual(http(url, 'GET', '/clock'), (200, {'tick': 2}))
                (output / (name + '.json')).write_text(json.dumps({
                    'http': state['http'], 'dataset': dataset, 'implementation': implementation,
                    'invalid_inputs': [repr(value) for value in invalid],
                    'state_unchanged_on_every_rejection': True}, indent=2, allow_nan=False) + '\n')

    def test_attribution_ignores_unrelated_assertion_failures(self):
        with serve_case('resource_partition') as (url, state):
            _, f = http(url, 'GET', '/fixture')
            http(url, 'GET', '/cache/' + f['document_a_id'], f['owner_token'])
            _, bad = http(url, 'GET', '/cache/' + f['document_b_id'], f['owner_token'])
            rows = [{'step': {'id': 'bootstrap', 'assertions': []}, 'tests': {'results': []}},
                    {'step': {'id': 'warm', 'assertions': []}, 'tests': {'results': []}},
                    {'step': {'id': 'read_second', 'assertions': [
                        {'op': 'equals', 'actual': 'status', 'expected': 599},
                        {'op': 'equals', 'actual': 'body.document.id', 'expected': f['document_b_id']}]},
                     'tests': {'results': [{'name': 'read_second:0', 'passed': False}, {'name': 'read_second:1', 'passed': False}]}}]
            candidates = attribute('resource_partition', {'results': rows}, state)
            self.assertEqual([(c['step_id'], c['assertion_index']) for c in candidates], [('read_second', 1)])
            rows[-1]['tests']['results'][1]['passed'] = True
            self.assertEqual(attribute('resource_partition', {'results': rows}, state), [])
            self.assertNotEqual(bad['document']['id'], f['document_b_id'])

    def test_reference_has_no_private_or_exploration_state(self):
        plan = reference_plan()
        self.assertEqual(len(plan['steps']), 13)
        serialized = json.dumps(plan)
        for secret in ['principal_partition', 'resource_partition', 'expiry_boundary', 'ctx-owner-f4', 'doc-river']:
            self.assertNotIn(secret, serialized)
        self.assertLessEqual(max(len(s['capture']) for s in plan['steps']), 8)


if __name__ == '__main__':
    unittest.main()
