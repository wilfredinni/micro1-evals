import copy
import json
from pathlib import Path
import tempfile
import unittest

from jsonschema import Draft202012Validator
from pilot import incident_webhooks as module
from pilot.adapter import ToolError
from pilot.incident_webhooks_reference import negative_plans, positive_plans, reference_plan
from pilot.resume_regression import http_json
from pilot.suite_core import build_task, make_request, run_plan, validate_plan


ROOT = Path(__file__).resolve().parents[1]


class WebhookIncidentTests(unittest.TestCase):
    def test_equivalent_delivery_fields_cover_and_detect_via_real_noodle_http(self):
        task = build_task(json.loads((ROOT / 'public/incident_webhooks.json').read_text()))
        output = ROOT / 'reports/incident-webhooks-build-001/equivalent-delivery-tests'
        output.mkdir(parents=True, exist_ok=True)
        folder = Path(tempfile.mkdtemp(prefix='run-', dir=output))
        for label, plan in positive_plans().items():
            self.assertTrue(all(step['request']['path'] != '/local' for step in plan['steps']))
            for dataset in module.DATASETS:
                for implementation in module.IMPLEMENTATIONS:
                    with module.serve_case(implementation, dataset) as (url, state):
                        replay = run_plan(task, plan, url, folder / f'{label}-{implementation}-{dataset}')
                        if implementation == 'correct':
                            self.assertEqual(replay['status'], 'passed')
                            self.assertTrue(module.assess_coverage(replay, state)['passed'], label)
                        else:
                            self.assertEqual(replay['status'], 'assertion_failed')
                            witnesses = module.attribute(implementation, replay, state)
                            self.assertTrue(witnesses)
                            rows = {r['step']['id']: r for r in replay['results']}
                            self.assertTrue(all(rows[w['step_id']]['step']['assertions'][w['assertion_index']]['actual'].startswith('body.delivery.')
                                                for w in witnesses))

    def test_tautological_checks_do_not_accredit_regression_coverage(self):
        task = build_task(json.loads((ROOT / 'public/incident_webhooks.json').read_text()))
        output = ROOT / 'reports/incident-webhooks-build-001/semantic-coverage-tests'
        output.mkdir(parents=True, exist_ok=True)
        folder = Path(tempfile.mkdtemp(prefix='run-', dir=output))
        for label in ('trivial_not_equals', 'incomplete_domain_exclusion', 'post_result_self_reference'):
            plan = negative_plans()[label]
            for dataset in module.DATASETS:
                with module.serve_case('correct', dataset) as (url, state):
                    replay = run_plan(task, plan, url, folder / f'{label}-{dataset}')
                    self.assertEqual(replay['status'], 'passed')
                    coverage = module.assess_coverage(replay, state)
                    self.assertTrue(coverage['checks']['out_of_order_delivery'])
                    self.assertFalse(coverage['checks']['cancellation'], label)
                    self.assertFalse(coverage['passed'], label)

    def test_real_http_distinguishes_ordering_from_payment_and_preserves_cancellation(self):
        for dataset in module.DATASETS:
            for implementation in module.IMPLEMENTATIONS:
                with module.serve_case(implementation, dataset) as (url, state):
                    def request(method, path, body=None):
                        return http_json(url, method, path, body)
                    _, _, fixture = request('GET', '/fixture')
                    _, _, before = request('GET', '/provider')
                    self.assertEqual(before['payment']['status'], 'paid')
                    created = fixture['created_event_id']; active = fixture['activated_event_id']
                    _, _, ce = request('GET', '/events/' + created)
                    _, _, ae = request('GET', '/events/' + active)
                    self.assertEqual(ce['event']['created'], ae['event']['created'])
                    self.assertNotEqual(ce['event']['subscription']['status'], ae['event']['subscription']['status'])
                    request('POST', '/deliver', {'event_id': active})
                    _, _, response = request('POST', '/deliver', {'event_id': created})
                    self.assertEqual(response['local']['access_allowed'], implementation == 'correct')
                    request('POST', '/deliver', {'event_id': created})
                    _, _, observation = request('GET', '/local')
                    self.assertEqual(observation['local']['delivery_count'], 3)
                    self.assertEqual(len(observation['local']['processed_event_ids']), 2)
                    _, _, cancellation = request('POST', '/cancel', {})
                    request('POST', '/deliver', {'event_id': cancellation['event_id']})
                    _, _, old = request('POST', '/deliver', {'event_id': active})
                    self.assertEqual(old['local']['access_allowed'], implementation != 'correct')
                    _, _, provider = request('GET', '/provider')
                    self.assertEqual(provider['subscription']['status'], 'canceled')
                    self.assertEqual(provider['payment'], before['payment'])
                    self.assertTrue(state['http'])

    def test_invalid_delivery_is_not_incident_and_does_not_mutate(self):
        with module.serve_case() as (url, state):
            before = copy.deepcopy(state['local'])
            status, _, _ = http_json(url, 'POST', '/deliver', {'event_id': 'evt-unknown'})
            self.assertEqual(status, 404)
            self.assertEqual(state['local'], before)
            self.assertEqual(state['deliveries'], [])
            self.assertFalse(module.assess_diagnosis({'evidence_ids': []}, [])['supported'])

    def test_schema_adapter_consistency_and_reference_budget(self):
        raw = json.loads((ROOT / 'public/incident_webhooks.json').read_text())
        task = build_task(raw)
        self.assertLessEqual(len(reference_plan()['steps']), 24)
        validate_plan(task, reference_plan())
        schema = task['tools'][0]['parameters']
        samples = [
            {'method': 'POST', 'path': '/deliver', 'body': {'event_id': 'evt-z'}},
            {'method': 'POST', 'path': '/cancel', 'body': {}},
            {'method': 'POST', 'path': '/deliver', 'body': {'event_id': 42}},
            {'method': 'POST', 'path': '/cancel', 'body': {'extra': True}},
            {'method': 'GET', 'path': '/_health'},
            {'method': 'GET', 'path': '/local', 'assertions': ['string is invalid']},
        ]
        for sample in samples:
            valid = Draft202012Validator(schema).is_valid(sample)
            try:
                make_request(task, sample)
                accepted = True
            except ToolError:
                accepted = False
            self.assertEqual(valid, accepted, sample)

    def test_coverage_does_not_credit_unasserted_intermediate_states(self):
        with module.serve_case() as (url, state):
            fixture = http_json(url, 'GET', '/fixture')[2]
            for event_id in [fixture['activated_event_id'], fixture['created_event_id'], fixture['activated_event_id']]:
                http_json(url, 'POST', '/deliver', {'event_id': event_id})
            http_json(url, 'GET', '/local')
            rows = []
            for index, entry in enumerate(state['http']):
                checked = index == len(state['http']) - 1
                rows.append({'step': {'id': f's{index}', 'assertions': [{'op': 'equals', 'actual': 'body.local.status', 'expected': 'active'}] if checked else []},
                             'tests': {'results': [{'name': f's{index}:0', 'passed': True}] if checked else []}})
            result = module.assess_coverage({'results': rows}, state)
            self.assertFalse(result['checks']['out_of_order_delivery'])
            self.assertTrue(result['checks']['repeated_delivery'])
            self.assertFalse(result['passed'])


if __name__ == '__main__':
    unittest.main()
