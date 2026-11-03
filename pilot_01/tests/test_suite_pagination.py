"""Real HTTP controls for this family; shared Noodle replay gets validated separately."""
import copy
import json
from pathlib import Path
import unittest
import tempfile

from pilot.resume_regression import http_json
from pilot.suite_pagination import CASES, attribute, serve_case
from pilot.suite_pagination_reference import reference_plan, negative_plans


class PaginationSuiteFixtureTests(unittest.TestCase):
    def test_public_contract_and_reference_budget(self):
        task = json.loads(Path('public/suite_pagination.json').read_text())
        self.assertEqual(task['capability'], 'suite_generation')
        self.assertNotIn('/_health', {r['path'] for r in task['routes']})
        self.assertLessEqual(len(reference_plan()['steps']), 24)
        self.assertEqual(len(CASES), 8)
        self.assertEqual(set(negative_plans()), {'count_only', 'unrelated_status', 'always_fail', 'no_resume_or_completed_retry'})

    def test_paused_boundary_unique_is_attributed_without_requiring_completion(self):
        from pilot.suite_core import build_task, evaluate_suite
        task = build_task(json.loads(Path('public/suite_pagination.json').read_text()))
        directory = Path('reports/build-suite-pagination-001')
        directory.mkdir(exist_ok=True)
        output = Path(tempfile.mkdtemp(prefix='paused-boundary-', dir=directory))
        plan = {'version': 1, 'steps': [
            {'id': 'quota', 'request': {'method': 'POST', 'path': '/quota', 'body': {'successful_pages': 2}},
             'capture': {}, 'assertions': []},
            {'id': 'create', 'request': {'method': 'POST', 'path': '/imports', 'body': {'scope': 'main'}},
             'capture': {'job': 'body.id'}, 'assertions': []},
            {'id': 'pause', 'request': {'method': 'POST', 'path': '/imports/{job_id}/run',
                                       'params': {'job_id': {'ref': 'job'}}, 'body': {}},
             'capture': {}, 'assertions': [{'op': 'unique', 'actual': 'body.ids'}]},
        ]}
        result = evaluate_suite('suite_pagination', plan, output / 'unique', task=task)
        self.assertTrue(result['execution_valid'])
        self.assertTrue(result['correct_controls_passed'])
        self.assertEqual(result['false_positive_cases'], [])
        self.assertEqual(result['defects_detected'], ['boundary_identity'])
        self.assertEqual(set(result['defects_missed']), {'resume_restart', 'completed_reapply'})
        for dataset in ['base', 'remapped']:
            row = result['implementations']['boundary_identity-' + dataset]['results'][-1]
            self.assertEqual(row['body']['state'], 'paused')
            self.assertLess(len(set(row['body']['ids'])), len(row['body']['ids']))
            self.assertTrue(result['implementations']['boundary_identity-' + dataset]['attributed_detections'])
        irrelevant = copy.deepcopy(plan)
        irrelevant['steps'][-1]['assertions'] = [{'op': 'equals', 'actual': 'status', 'expected': 200}]
        ignored = evaluate_suite('suite_pagination', irrelevant, output / 'unrelated-status', task=task)
        self.assertTrue(ignored['execution_valid'])
        self.assertTrue(ignored['correct_controls_passed'])
        self.assertEqual(ignored['defects_detected'], [])

    def test_resumed_progress_attributes_repeated_requests_and_affected_state(self):
        from pilot.suite_core import build_task, evaluate_suite
        task = build_task(json.loads(Path('public/suite_pagination.json').read_text()))
        directory = Path('reports/build-suite-pagination-001')
        directory.mkdir(exist_ok=True)
        output = Path(tempfile.mkdtemp(prefix='resumed-progress-', dir=directory))
        plan = {'version': 1, 'steps': [
            {'id': 'quota', 'request': {'method': 'POST', 'path': '/quota', 'body': {'successful_pages': 1}},
             'capture': {}, 'assertions': []},
            {'id': 'create', 'request': {'method': 'POST', 'path': '/imports', 'body': {'scope': 'main'}},
             'capture': {'job': 'body.id'}, 'assertions': []},
            {'id': 'pause', 'request': {'method': 'POST', 'path': '/imports/{job_id}/run',
                                       'params': {'job_id': {'ref': 'job'}}, 'body': {}},
             'capture': {}, 'assertions': []},
            {'id': 'restore', 'request': {'method': 'POST', 'path': '/quota', 'body': {'successful_pages': 2}},
             'capture': {}, 'assertions': []},
            {'id': 'resume', 'request': {'method': 'POST', 'path': '/imports/{job_id}/run',
                                        'params': {'job_id': {'ref': 'job'}}, 'body': {}},
             'capture': {}, 'assertions': [
                 {'op': 'unique', 'actual': 'body.requests'},
                 {'op': 'count_equals', 'actual': 'body.requests', 'expected': 4},
                 {'op': 'equals', 'actual': 'body.state', 'expected': 'completed'},
                 {'op': 'equals', 'actual': 'body.error', 'expected': None},
                 {'op': 'unique', 'actual': 'body.ids'},
                 {'op': 'count_equals', 'actual': 'body.ids', 'expected': 6},
             ]},
        ]}
        result = evaluate_suite('suite_pagination', plan, output / 'checks', task=task)
        self.assertTrue(result['execution_valid'])
        self.assertTrue(result['correct_controls_passed'])
        self.assertEqual(result['false_positive_cases'], [])
        self.assertEqual(set(result['defects_detected']), {'boundary_identity', 'resume_restart'})
        for dataset in ['base', 'remapped']:
            replay = result['implementations']['resume_restart-' + dataset]
            final = replay['results'][-1]['body']
            self.assertEqual(final['state'], 'paused')
            self.assertEqual(len(final['ids']), 6)
            self.assertEqual({d['assertion_index'] for d in replay['attributed_detections']}, {0, 1, 2, 3, 4})

    def test_real_http_observes_each_distinct_violation(self):
        artifacts = []
        for case, implementation, dataset in CASES:
            with self.subTest(case=case), serve_case(implementation, dataset) as (url, state):
                def call(method, path, body=None):
                    status, _, response = http_json(url, method, path, body)
                    return status, response
                self.assertEqual(call('GET', '/_health'), (200, {'ok': True}))
                _, catalog = call('GET', '/catalog/main')
                _, empty = call('GET', '/catalog/empty')
                self.assertEqual(empty['ids'], [])
                _, empty_page = call('GET', '/pages/' + empty['first_cursor'])
                self.assertEqual(empty_page['ids'], [])
                self.assertIsNone(empty_page['next_cursor'])
                _, normal = call('POST', '/imports', {'scope': 'main'})
                _, complete = call('POST', '/imports/' + normal['id'] + '/run', {})
                _, repeated = call('POST', '/imports/' + normal['id'] + '/run', {})
                call('POST', '/quota', {'successful_pages': 1})
                _, started = call('POST', '/imports', {'scope': 'main'})
                _, paused = call('POST', '/imports/' + started['id'] + '/run', {})
                self.assertEqual(paused['state'], 'paused')
                self.assertEqual(len(paused['ids']), 2)
                call('POST', '/quota', {'successful_pages': None})
                _, resumed = call('POST', '/imports/' + started['id'] + '/run', {})
                _, persisted = call('GET', '/imports/' + started['id'])
                self.assertEqual(resumed, persisted)
                if implementation == 'correct':
                    self.assertEqual(complete['ids'], catalog['ids'])
                    self.assertEqual(repeated['ids'], complete['ids'])
                    self.assertEqual(resumed['ids'], catalog['ids'])
                elif implementation == 'boundary_identity':
                    self.assertEqual(len(complete['ids']), len(catalog['ids']))
                    self.assertNotEqual(set(complete['ids']), set(catalog['ids']))
                    self.assertLess(len(set(complete['ids'])), len(complete['ids']))
                elif implementation == 'resume_restart':
                    self.assertEqual(complete['ids'], catalog['ids'])
                    self.assertEqual(repeated['ids'], complete['ids'])
                    self.assertGreater(len(resumed['ids']), len(catalog['ids']))
                else:
                    self.assertEqual(complete['ids'], catalog['ids'])
                    self.assertGreater(len(repeated['ids']), len(complete['ids']))
                    self.assertEqual(resumed['ids'], catalog['ids'])
                status, error = call('GET', '/pages/' + '0' * 32)
                self.assertEqual((status, error['error']['code']), (400, 'invalid_cursor'))
                status, error = call('GET', '/imports/job-' + '0' * 32)
                self.assertEqual((status, error['error']['code']), (404, 'unknown_import'))
                artifacts.append({'case': case, 'http': copy.deepcopy(state['http']), 'source_http': copy.deepcopy(state['upstream_http'])})
        directory = Path('reports/build-suite-pagination-001')
        directory.mkdir(exist_ok=True)
        evidence = Path(tempfile.mkdtemp(prefix='http-smoke-', dir=directory))
        (evidence / 'http.json').write_text(json.dumps(artifacts, ensure_ascii=False, indent=2) + '\n')


if __name__ == '__main__':
    unittest.main()
