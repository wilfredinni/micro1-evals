"""HTTP/Noodle checks for the deterministic approval incident; no model calls."""
import copy
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch

from pilot import incident_approvals as fixture
from pilot.adapter import write_json
from pilot.incident_approvals_reference import equivalent_plan, negative_plans, reference_answer, reference_plan
from pilot.resume_regression import http_json
from pilot.suite_core import build_task, evaluate_suite, run_plan
from pilot.suite_session import SuiteAdapter
from pilot.suite_validation import resolve, value_at


def output(prefix):
    directory = Path('reports/incident-approvals-build-001')
    directory.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=prefix, dir=directory))


def task():
    return build_task(json.loads(Path('public/incident_approvals.json').read_text()))


class IncidentApprovalsTests(unittest.TestCase):
    def test_reference_controls_negatives_and_coverage(self):
        directory = output('validation-')
        public = task()
        plan = reference_plan()
        with patch('pilot.suite_core.family', return_value=fixture):
            good = evaluate_suite('incident_approvals', plan, directory / 'reference', public)
            self.assertTrue(good['full_success'])
            self.assertEqual(good['defects_detected'], ['deferred_approval_check'])
            self.assertEqual(good['false_positive_cases'], [])
            self.assertEqual(good['http_calls'], 4 * 17)
            negative_results = {}
            for name, bad in negative_plans().items():
                if name.startswith('coverage_'):
                    continue
                result = evaluate_suite('incident_approvals', bad, directory / name, public)
                self.assertFalse(result['full_success'], name)
                self.assertEqual(result['defects_detected'], [], name)
                self.assertEqual(result['infrastructure_cases'], [], name)
                negative_results[name] = {k: v for k, v in result.items() if k != 'implementations'}
            invalid = copy.deepcopy(plan)
            invalid['steps'][0]['assertions'] = ['status=200']
            rejected = evaluate_suite('incident_approvals', invalid, directory / 'format-invalid', public)
            self.assertEqual(rejected['status'], 'invalid_collection')
            self.assertEqual(rejected['http_calls'], 0)
        coverage = {}
        for dataset in fixture.DATASETS:
            with fixture.serve_case('correct', dataset) as (url, state):
                replay = run_plan(public, plan, url, directory / ('coverage-' + dataset))
                coverage[dataset] = fixture.assess_coverage(replay, state)
                self.assertTrue(coverage[dataset]['passed'])
            with fixture.serve_case('correct', dataset) as (url, state):
                replay = run_plan(public, negative_plans()['status_only'], url, directory / ('coverage-status-only-' + dataset))
                self.assertFalse(fixture.assess_coverage(replay, state)['passed'])
        write_json(directory / 'validation.json', {'passed': True, 'model_calls': 0, 'reference_steps': 17,
            'reference': {k: v for k, v in good.items() if k != 'implementations'}, 'coverage': coverage,
            'negative_results': negative_results, 'format_rejected_before_http': True, 'human_review': 'pending'})

    def test_public_adapter_reproduction_and_diagnosis(self):
        directory = output('public-exploration-')
        started = time.monotonic()
        public = task()
        with fixture.serve_case('deferred_approval_check', 'base') as (url, state):
            adapter = SuiteAdapter(public, url, {}, directory / 'evidence')
            captures = {}
            for step in reference_plan()['steps']:
                record = adapter.run_request(**resolve(step['request'], captures))
                captures.update({name: value_at(record, expression) for name, expression in step['capture'].items()})
            actual = adapter.records[7]['response']['body']
            self.assertTrue(actual['merged'])
            self.assertNotEqual(actual['merged_commit_id'], actual['merge_approval_commit_id'])
            self.assertNotEqual(actual['merged_content'], actual['approval_content'])
            self.assertEqual(adapter.records[6]['response']['status'], 200)
            diagnosis = fixture.assess_diagnosis({'evidence_ids': [adapter.records[7]['id']]}, adapter.records)
            self.assertTrue(diagnosis['supported'])
            self.assertFalse(fixture.assess_diagnosis({'evidence_ids': [adapter.records[0]['id']]}, adapter.records)['supported'])
            self.assertFalse(fixture.assess_diagnosis({'evidence_ids': ['invented', adapter.records[7]['id']]}, adapter.records)['supported'])
            self.assertLessEqual(adapter.attempts, 24)
            self.assertLess(time.monotonic() - started, 360)
            answer = reference_answer(adapter.records)
            self.assertTrue(fixture.assess_diagnosis(answer, adapter.records)['supported'])
            write_json(directory / 'reference-answer.json', answer)
            write_json(directory / 'feasibility.json', {'passed': True, 'model_calls': 0, 'http_calls': adapter.attempts,
                'duration_seconds': time.monotonic() - started, 'public_tools_only': True, 'diagnosis': diagnosis,
                'symptom_reproduced_over_http': actual, 'human_review': 'pending'})

    def test_processor_order_and_legitimate_controls_over_http(self):
        directory = output('http-controls-')
        evidence = []
        for dataset in fixture.DATASETS:
            with fixture.serve_case('correct', dataset) as (url, state):
                def call(method, path, body=None):
                    status, _, result = http_json(url, method, path, body)
                    evidence.append({'dataset': dataset, 'request': {'method': method, 'path': path, 'body': body},
                                     'response': {'status': status, 'body': result}})
                    return status, result
                _, cat = call('GET', '/catalog')
                _, mr = call('POST', '/merge-requests', {'commit_id': cat['initial_commit_id']})
                path = '/merge-requests/' + mr['mr_id']
                self.assertEqual(call('POST', path + '/merge', {})[0], 409)
                self.assertEqual(call('POST', path + '/approve', {'commit_id': cat['next_commit_id']})[0], 409)
                call('POST', path + '/approve', {'commit_id': cat['initial_commit_id']})
                _, advanced = call('POST', path + '/head', {'commit_id': cat['next_commit_id']})
                self.assertFalse(advanced['approval_current'])
                self.assertTrue(advanced['approval_active'])
                self.assertEqual(call('POST', path + '/merge', {})[0], 409)
                call('POST', path + '/approve', {'commit_id': cat['next_commit_id']})
                _, processed = call('POST', '/jobs/' + advanced['job_id'] + '/run', {})
                self.assertTrue(processed['request']['approval_current'])
                _, repeated = call('POST', '/jobs/' + advanced['job_id'] + '/run', {})
                self.assertEqual(processed, repeated)
                status, merged = call('POST', path + '/merge', {})
                self.assertEqual(status, 200)
                self.assertEqual(merged['merged_commit_id'], cat['next_commit_id'])
                self.assertEqual(merged['merge_approval_commit_id'], cat['next_commit_id'])
                self.assertEqual(call('POST', path + '/head', {'commit_id': cat['initial_commit_id']})[0], 409)
                self.assertEqual(call('GET', path)[1], merged)
                self.assertEqual(call('POST', '/merge-requests', {'commit_id': {}})[0], 422)
                self.assertEqual(call('POST', '/jobs/unknown/run', {})[0], 404)
        write_json(directory / 'http-controls.json', {'passed': True, 'http': evidence, 'model_calls': 0})

    def test_nonvacuous_coverage_and_equivalent_public_checks_over_http(self):
        directory = output('coverage-correction-')
        public = task()
        checks = {}
        plans = {'reference': reference_plan(), 'equivalent': equivalent_plan(),
                 **{k: v for k, v in negative_plans().items() if k.startswith('coverage_')}}
        for name, plan in plans.items():
            checks[name] = {}
            for dataset in fixture.DATASETS:
                with fixture.serve_case('correct', dataset) as (url, state):
                    replay = run_plan(public, plan, url, directory / f'{name}-{dataset}')
                    self.assertEqual(replay['status'], 'passed', name)
                    coverage = fixture.assess_coverage(replay, state)
                    self.assertEqual(coverage['passed'], name in ('reference', 'equivalent'), (name, dataset, coverage))
                    checks[name][dataset] = coverage
                    write_json(directory / f'{name}-{dataset}' / 'http.json', state['http'])
                    write_json(directory / f'{name}-{dataset}' / 'coverage.json', coverage)
        with patch('pilot.suite_core.family', return_value=fixture):
            equivalent = evaluate_suite('incident_approvals', equivalent_plan(), directory / 'equivalent-replays', public)
            self.assertTrue(equivalent['full_success'])
            self.assertEqual(equivalent['defects_detected'], ['deferred_approval_check'])
        write_json(directory / 'coverage-correction.json', {'passed': True, 'checks': checks,
            'equivalent_reference_detects_both_defective_cases': True, 'model_calls': 0,
            'method': 'All collections executed over real HTTP/Noodle; coverage sensitivity uses saved response values and propagates captures.',
            'human_review': 'pending'})


if __name__ == '__main__':
    unittest.main()
