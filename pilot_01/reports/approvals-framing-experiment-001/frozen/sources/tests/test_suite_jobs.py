"""Real HTTP/Noodle contract controls; no model calls or human scoring."""
import copy
import json
from pathlib import Path
import tempfile
import unittest

from pilot.suite_core import build_task, evaluate_suite
from pilot.suite_jobs_reference import attribution_plans, negative_plans, reference_plan, replay_observation_plans


class SuiteJobsTests(unittest.TestCase):
    def test_reference_and_negative_collections(self):
        task = build_task(json.loads(Path('public/suite_jobs.json').read_text()))
        root = Path('reports/build-suite-jobs-001/tests')
        root.mkdir(parents=True, exist_ok=True)
        output = Path(tempfile.mkdtemp(prefix='run-', dir=root))
        good = evaluate_suite('suite_jobs', reference_plan(), output / 'reference', task=task)
        self.assertTrue(good['full_success'])
        self.assertEqual(good['defects_detected'], ['conflict_mutation', 'duplicate_delivery', 'replay_identity'])
        self.assertEqual(good['false_positive_cases'], [])
        self.assertEqual(good['http_calls'], 8 * 15)
        for name, plan in negative_plans().items():
            with self.subTest(collection=name):
                result = evaluate_suite('suite_jobs', plan, output / name, task=task)
                self.assertFalse(result['full_success'])
                self.assertEqual(result['infrastructure_cases'], [])
                expected = ['duplicate_delivery'] if name == 'count_only' else []
                self.assertEqual(result['defects_detected'], expected)
                if name in ('always_fail', 'irrelevant_failure'):
                    self.assertEqual(len(result['false_positive_cases']), 2)
        bad = copy.deepcopy(reference_plan())
        bad['steps'][0]['assertions'][0] = json.dumps(bad['steps'][0]['assertions'][0])
        rejected = evaluate_suite('suite_jobs', bad, output / 'invalid-format', task=task)
        self.assertEqual(rejected['status'], 'invalid_collection')
        self.assertEqual(rejected['http_calls'], 0)


    def test_complete_structures_and_irrelevant_checks(self):
        task = build_task(json.loads(Path('public/suite_jobs.json').read_text()))
        root = Path('reports/build-suite-jobs-001/attribution-fix')
        root.mkdir(parents=True, exist_ok=True)
        output = Path(tempfile.mkdtemp(prefix='run-', dir=root))
        expected = {'ledger_effects_count': ['duplicate_delivery'], 'whole_artifact_conflict': ['conflict_mutation'],
                    'ledger_unrelated_count': [], 'artifact_unrelated_field': []}
        for name, plan in attribution_plans().items():
            with self.subTest(collection=name):
                result = evaluate_suite('suite_jobs', plan, output / name, task=task)
                self.assertTrue(result['execution_valid'])
                self.assertEqual(result['infrastructure_cases'], [])
                self.assertEqual(result['defects_detected'], expected[name])
                self.assertEqual(len(result['false_positive_cases']), 0 if expected[name] else 2)
                for case in result['implementations'].values():
                    if expected[name] and case['implementation'] == expected[name][0]:
                        self.assertTrue(case['attributed_detections'])
                    else:
                        self.assertEqual(case['attributed_detections'], [])


    def test_replay_observations_without_identity_assertion(self):
        task = build_task(json.loads(Path('public/suite_jobs.json').read_text()))
        root = Path('reports/build-suite-jobs-001/replay-attribution-fix')
        root.mkdir(parents=True, exist_ok=True)
        output = Path(tempfile.mkdtemp(prefix='run-', dir=root))
        for name, plan in replay_observation_plans().items():
            with self.subTest(collection=name):
                self.assertFalse(any(a['actual'] == 'body.job_id' for step in plan['steps'] for a in step['assertions']))
                result = evaluate_suite('suite_jobs', plan, output / name, task=task)
                self.assertTrue(result['execution_valid'])
                self.assertEqual(result['infrastructure_cases'], [])
                expected = [] if name == 'replay_unrelated_key' else ['duplicate_delivery', 'replay_identity']
                self.assertEqual(result['defects_detected'], expected)
                self.assertEqual(len(result['false_positive_cases']), 2 if not expected else 0)
                for dataset in ('base', 'remapped'):
                    detected = result['implementations']['replay_identity-' + dataset]['attributed_detections']
                    observed = {(item['step_id'], item['assertion_index']) for item in detected}
                    if name == 'replay_ledger_effects':
                        self.assertEqual(observed, {('ledger', 0), ('ledger', 1), ('ledger', 2)})
                    elif name == 'replay_progress':
                        self.assertEqual(observed, {('repeat', 0), ('repeat', 1), ('after', 0), ('after', 1), ('after', 2)})
                    else:
                        self.assertEqual(observed, set())


if __name__ == '__main__':
    unittest.main()
