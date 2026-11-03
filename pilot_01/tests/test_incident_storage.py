"""Real HTTP and Noodle checks for the conditional-write incident adaptation."""
import copy
import importlib
import json
from pathlib import Path
import tempfile
import time
import unittest
from unittest.mock import patch
import urllib.error
import urllib.request

from jsonschema import Draft202012Validator
from pilot.adapter import ToolError, write_json
from pilot.incident_storage import CASES, assess_coverage, assess_diagnosis, attribute, serve_case
from pilot.incident_storage_reference import equivalent_field_plan, negative_plans, reference_plan
from pilot.suite_core import build_task, evaluate_suite, make_request, run_plan, validate_plan
from pilot.suite_session import SuiteAdapter
from pilot.suite_validation import resolve, value_at


def output(prefix):
    directory = Path('reports/incident-storage-build-001/tests')
    directory.mkdir(parents=True, exist_ok=True)
    return Path(tempfile.mkdtemp(prefix=prefix, dir=directory))


def task():
    return build_task(json.loads(Path('public/incident_storage.json').read_text()))


def http(url, method, path, body=None, headers=None):
    request = urllib.request.Request(url + path, None if body is None else json.dumps(body).encode(), headers or {}, method=method)
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))
    try:
        response = opener.open(request, timeout=5)
    except urllib.error.HTTPError as exc:
        response = exc
    with response:
        return response.status, json.load(response)


def with_coverage(result, folder):
    # This base worktree's shared engine predates incident coverage; compose its saved real HTTP.
    coverage = {}
    for case, replay in result.get('implementations', {}).items():
        if replay['implementation'] == 'correct':
            saved = json.loads((folder / case / 'http.json').read_text())
            coverage[case] = assess_coverage(replay, {'http': saved['public_http']})
    result = {**result, 'core_full_success': result['full_success'], 'coverage': coverage,
              'contract_coverage_passed': bool(coverage) and all(c['passed'] for c in coverage.values())}
    result['full_success'] &= result['contract_coverage_passed']
    write_json(folder / 'coverage-evaluation.json', {k: v for k, v in result.items() if k != 'implementations'})
    return result


class IncidentStorageTests(unittest.TestCase):
    def test_reference_and_coverage_by_real_noodle_http(self):
        folder = output('reference-'); public = task(); plan = reference_plan()
        self.assertEqual(len(plan['steps']), 21)
        validate_plan(public, plan)
        results = []
        for case, implementation, dataset in CASES:
            with self.subTest(case=case), serve_case(implementation, dataset) as (url, state):
                self.assertEqual(http(url, 'GET', '/_health'), (200, {'ok': True}))
                replay = run_plan(public, plan, url, folder / case)
                self.assertEqual(replay['status'], 'passed' if implementation == 'correct' else 'assertion_failed')
                self.assertEqual(replay['http_calls'], 21)
                coverage = assess_coverage(replay, state)
                witnesses = attribute(implementation, replay, state)
                self.assertEqual(coverage['passed'], implementation == 'correct', coverage)
                self.assertEqual(bool(witnesses), implementation != 'correct')
                if witnesses:
                    self.assertEqual({w['step_id'] for w in witnesses}, {'persisted_a_after_fault', 'persisted_b_after_fault'})
                self.assertEqual(http(url, 'GET', '/_health'), (200, {'ok': True}))
                write_json(folder / case / 'http-with-state.json', state['http'])
                write_json(folder / case / 'coverage.json', coverage)
                results.append({'case': case, 'status': replay['status'], 'coverage': coverage, 'witnesses': witnesses, 'http_calls': replay['http_calls']})
        write_json(folder / 'validation.json', {'passed': True, 'cases': results, 'model_calls': 0})

    def test_evaluator_accepts_reference_and_rejects_negatives(self):
        folder = output('evaluator-'); public = task(); module = importlib.import_module('pilot.incident_storage')
        results = {}
        with patch('pilot.suite_core.family', return_value=module):
            positive = with_coverage(evaluate_suite('incident_storage', reference_plan(), folder / 'reference', public), folder / 'reference')
            self.assertTrue(positive['full_success'])
            self.assertEqual(positive['false_positive_cases'], [])
            results['reference'] = {k: v for k, v in positive.items() if k != 'implementations'}
            for name, plan in negative_plans().items():
                with self.subTest(negative=name):
                    result = with_coverage(evaluate_suite('incident_storage', plan, folder / name, public), folder / name)
                    self.assertFalse(result['full_success'])
                    self.assertEqual(result['infrastructure_cases'], [])
                    self.assertEqual(result['evaluator_error_cases'], [])
                    results[name] = {k: v for k, v in result.items() if k != 'implementations'}
            invalid = copy.deepcopy(reference_plan()); invalid['steps'][0]['request']['path'] = '/private'
            result = evaluate_suite('incident_storage', invalid, folder / 'invalid', public)
            self.assertEqual(result['status'], 'invalid_collection'); self.assertEqual(result['http_calls'], 0)
            results['invalid'] = result
        write_json(folder / 'validation.json', {'passed': True, 'results': results, 'model_calls': 0})

    def test_public_adapter_feasibility_and_cited_diagnosis(self):
        folder = output('public-exploration-'); public = task(); captures = {}; started = time.monotonic()
        with serve_case('read_error_bypass') as (url, state):
            adapter = SuiteAdapter(public, url, {}, folder / 'evidence')
            adapter.deadline = time.monotonic() + 360
            for step in reference_plan()['steps']:
                record = adapter.run_request(**resolve(step['request'], captures))
                captures.update({name: value_at(record, expression) for name, expression in step['capture'].items()})
            self.assertEqual(adapter.attempts, 21)
            answer = {'diagnosis': 'La escritura condicional cambió el objeto mientras no se podían leer sus metadatos; el GET posterior confirma la sustitución.',
                      'evidence_ids': [r['id'] for r in adapter.records], 'collection': reference_plan(), 'explanation': 'Compara valor y ETag persistidos después de restaurar la lectura.'}
            result = assess_diagnosis(answer, adapter.records)
            self.assertTrue(result['supported'], result)
            minimal = copy.deepcopy(answer); minimal['evidence_ids'] = result['witnesses'][0]['evidence_ids']
            self.assertEqual(len(minimal['evidence_ids']), 3)
            self.assertTrue(assess_diagnosis(minimal, adapter.records)['supported'])
            wrong = copy.deepcopy(answer); wrong['evidence_ids'] = ['made-up']
            self.assertFalse(assess_diagnosis(wrong, adapter.records)['supported'])
            only_status = copy.deepcopy(answer); only_status['evidence_ids'] = [adapter.records[13]['id']]
            self.assertFalse(assess_diagnosis(only_status, adapter.records)['supported'])
            write_json(folder / 'reference-answer.json', answer)
            write_json(folder / 'diagnosis.json', result)
            write_json(folder / 'feasibility.json', {'passed': adapter.attempts <= 24 and time.monotonic() - started < 360,
                'http_calls': adapter.attempts, 'seconds': time.monotonic() - started, 'model_calls': 0, 'tools': ['run_request']})

    def test_temporal_baseline_and_equivalent_fields_via_real_http(self):
        folder = output('temporal-baseline-'); public = task()
        fixture_baseline = reference_plan()
        target = next(step for step in fixture_baseline['steps'] if step['id'] == 'persisted_b_after_fault')
        target['assertions'] = [{'op': 'equals', 'actual': 'body.object.' + field,
                                'expected': {'ref': 'fixture_b_' + field}} for field in ('id', 'value', 'etag')]
        fixture_baseline['steps'].insert(fixture_baseline['steps'].index(target), {
            'id': 'read_immutable_inputs_again', 'request': {'method': 'GET', 'path': '/fixture'},
            'capture': {'fixture_b_id': 'body.object_b_id', 'fixture_b_value': 'body.initial_b', 'fixture_b_etag': 'body.etag_b'},
            'assertions': [{'op': 'equals', 'actual': 'status', 'expected': 200}]})
        plans = {'equivalent_split_fields': equivalent_field_plan(), 'immutable_fixture_after_write': fixture_baseline,
                 'late_capture_cannot_prove_preservation': negative_plans()['late_capture_cannot_prove_preservation']}
        summaries = {}
        for label, plan in plans.items():
            summaries[label] = {}
            validate_plan(public, plan)
            for case, implementation, dataset in CASES:
                with self.subTest(plan=label, case=case), serve_case(implementation, dataset) as (url, state):
                    replay = run_plan(public, plan, url, folder / label / case)
                    self.assertEqual(replay['status'], 'passed' if implementation == 'correct' else 'assertion_failed')
                    coverage = assess_coverage(replay, state)
                    if implementation == 'correct':
                        self.assertEqual(coverage['passed'], label != 'late_capture_cannot_prove_preservation', coverage)
                        self.assertEqual(coverage['checks']['unverifiable_if_match_preserved'], label != 'late_capture_cannot_prove_preservation')
                    else:
                        self.assertTrue(attribute(implementation, replay, state))
                    summaries[label][case] = {'status': replay['status'], 'coverage': coverage, 'http_calls': replay['http_calls'],
                                             'detections': attribute(implementation, replay, state)}
                    write_json(folder / label / case / 'http-with-state.json', state['http'])
                    write_json(folder / label / case / 'coverage.json', coverage)
        write_json(folder / 'validation.json', {'passed': True, 'plans': summaries, 'model_calls': 0})

    def test_input_schema_and_adapter_agree_and_rejections_preserve_state(self):
        public = task()
        first = reference_plan()['steps'][0]['request']
        examples = [first, {**first, 'extra': True}, {**first, 'assertions': ['status=200']},
                    {'method': 'POST', 'path': '/storage/read-availability', 'body': {'available': False}},
                    {'method': 'POST', 'path': '/storage/read-availability', 'body': {'available': 0}},
                    {'method': 'PUT', 'path': '/objects/{object_id}', 'params': {'object_id': 'obj-cobalt'}, 'body': {'value': 'x'}, 'headers': {'If-None-Match': '*'}},
                    {'method': 'PUT', 'path': '/objects/{object_id}', 'params': {'object_id': 'obj-cobalt'}, 'body': {'value': 'x'}, 'headers': {'If-Match': '"opaque"', 'If-None-Match': '*'}}]
        for example in examples:
            valid = Draft202012Validator(public['tools'][0]['parameters']).is_valid(example)
            try:
                make_request(public, example); accepted = True
            except ToolError:
                accepted = False
            self.assertEqual(accepted, valid, example)
        with serve_case() as (url, state):
            before = copy.deepcopy(state['objects'])
            self.assertEqual(http(url, 'POST', '/storage/read-availability', {'available': 0})[0], 422)
            self.assertTrue(state['read_available'])
            self.assertEqual(http(url, 'PUT', '/objects/obj-cobalt', {'value': 'x'}, {'If-Match': '"opaque"', 'If-None-Match': '*'})[0], 422)
            self.assertEqual(state['objects'], before)
            self.assertEqual(http(url, 'GET', '/_health'), (200, {'ok': True}))

    def test_coverage_rejects_passed_status_only_checks(self):
        folder = output('coverage-negative-'); public = task()
        for name in ('status_only', 'without_persisted_state_assertions'):
            with serve_case() as (url, state):
                replay = run_plan(public, negative_plans()[name], url, folder / name)
                self.assertEqual(replay['status'], 'passed')
                self.assertFalse(assess_coverage(replay, state)['passed'])


if __name__ == '__main__':
    unittest.main()
