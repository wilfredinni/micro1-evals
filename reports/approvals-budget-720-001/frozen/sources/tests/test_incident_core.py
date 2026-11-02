"""Shared incident boundaries: fixed cohorts, format and coverage gates; no models."""
from contextlib import contextmanager
import copy
import json
from pathlib import Path
import tempfile
from types import SimpleNamespace
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator
from pilot.adapter import ToolError
from pilot.codex_runner import instructions_for, start_parameters
from pilot.incident_batch import incident_batch
from pilot.suite_core import build_task, evaluate_suite, validate_submission, INCIDENT_FAMILIES
from pilot.suite_session import unevaluated


def public_example():
    return build_task({'spec_version': 'incident-test-1', 'capability': 'incident_regression',
        'prompt': 'Investiga el síntoma y entrega una regresión.', 'contract': {},
        'routes': [{'method': 'GET', 'path': '/record', 'allowed_statuses': [200]}],
        'expressions': ['status', 'body.value']})


def answer():
    return {'diagnosis': 'El valor observado incumple la garantía.', 'evidence_ids': ['record-1'],
        'explanation': 'Se compara el efecto persistido con el valor esperado.',
        'collection': {'version': 1, 'steps': [{'id': 'observe', 'request': {'method': 'GET', 'path': '/record'},
            'capture': {}, 'assertions': [{'op': 'equals', 'actual': 'body.value', 'expected': 1}]}]}}


class IncidentCoreTests(unittest.TestCase):
    def test_public_interface_does_not_announce_fixture_and_format_matches_validator(self):
        task = public_example()
        self.assertNotIn('La implementación explorada es correcta', task['contract']['collection_language'])
        self.assertNotIn('implementación correcta', instructions_for(task))
        self.assertEqual(task['protocol_version'], 'real-incidents-protocol-1')
        self.assertEqual([t['name'] for t in start_parameters('/tmp', task)['dynamicTools']], ['run_request', 'submit_result'])
        good = answer()
        invalid = []
        strings = copy.deepcopy(good); strings['collection']['steps'][0]['assertions'] = ['JSON as string']; invalid.append(strings)
        missing = copy.deepcopy(good); del missing['diagnosis']; invalid.append(missing)
        extras = copy.deepcopy(good); extras['solution'] = 'private'; invalid.append(extras)
        for item, expected in [(good, True), *[(i, False) for i in invalid]]:
            self.assertEqual(Draft202012Validator(task['tools'][1]['parameters']).is_valid(item), expected)
            if expected:
                validate_submission(task, item)
            else:
                with self.assertRaises(ToolError):
                    validate_submission(task, item)

    def test_detection_without_public_required_coverage_is_not_full_success(self):
        task = public_example(); plan = answer()['collection']; current = {}
        @contextmanager
        def serve(implementation, dataset):
            current['implementation'] = implementation; current['state'] = {'http': []}
            yield 'mock', current['state']
        def replay(task, plan, url, directory):
            directory.mkdir()
            current['state']['http'].append({'request': {}})
            correct = current['implementation'] == 'correct'
            return {'status': 'passed' if correct else 'assertion_failed', 'http_calls': 1,
                'results': [{'tests': {'results': [{'name': 'observe:0', 'passed': correct}]}}]}
        module = SimpleNamespace(CASES=[('correct-base', 'correct', 'base'), ('defect-base', 'defect', 'base')], serve_case=serve,
            attribute=lambda *args: [{'step_id': 'observe', 'assertion_index': 0, 'obligation': 'stored_value'}],
            assess_coverage=lambda *args: {'passed': False, 'checks': {'legitimate_control': False}})
        with tempfile.TemporaryDirectory() as temp, patch('pilot.suite_core.family', return_value=module), patch('pilot.suite_core.health', return_value={'passed': True}), patch('pilot.suite_core.run_plan', side_effect=replay):
            result = evaluate_suite('incident_storage', plan, Path(temp) / 'replay', task)
        self.assertEqual(result['defects_detected'], ['defect'])
        self.assertTrue(result['correct_controls_passed'])
        self.assertFalse(result['contract_coverage_passed'])
        self.assertFalse(result['full_success'])

    def test_fixed_nine_sessions_retain_budget_failure_and_do_not_approve(self):
        calls = []
        def run(variant, directory, time_limit, task_name):
            calls.append((variant, directory.name, time_limit, task_name))
            directory.mkdir()
            session = directory / 'session'; session.mkdir()
            (session / 'metadata.json').write_text(json.dumps({'http_calls': 2}))
            report = {'termination': {'status': 'budget_exhausted' if len(calls) == 2 else 'no_submission'}, 'metrics': unevaluated('Synthetic control without model')}
            (directory / 'attempt-result.json').write_text(json.dumps({'metadata': {'agent_duration_seconds': 1, 'attempt_duration_seconds': 2}}))
            return report
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp); freeze = root / 'freeze.json'
            freeze.write_text(json.dumps({'status': 'frozen', 'validated_tasks': list(INCIDENT_FAMILIES), 'source_sha256': {'test': 'hash'}}))
            with patch('pilot.incident_batch.frozen_hashes', return_value={'test': 'hash'}), patch('pilot.codex_runner.run_codex', side_effect=run):
                self.assertEqual(incident_batch(root / 'batch', freeze), 0)
            result = json.loads((root / 'batch/results.json').read_text())
            self.assertEqual(len(result['attempts']), 9)
            self.assertEqual(result['not_started'], [])
            self.assertEqual(result['attempts'][1]['termination']['status'], 'budget_exhausted')
            self.assertTrue(all(r['human_review'] == {'status': 'pending', 'score': None} for r in result['attempts']))
            from pilot.incident_report import render_incidents
            reviewed = render_incidents(root / 'batch', root / 'human-review')
            self.assertEqual(reviewed['human_reviews_pending'], 9)
            self.assertEqual(reviewed['human_approvals_added'], 0)
            self.assertEqual(reviewed['full_automatic_success'], 0)
            self.assertEqual(reviewed['capability'], 'incident_regression')
            self.assertTrue(all((root / 'human-review' / (name + '-REPORT.md')).exists() for name in INCIDENT_FAMILIES))
            with patch('pilot.incident_batch.frozen_hashes', return_value={'test': 'changed'}), patch('pilot.codex_runner.run_codex') as model:
                with self.assertRaisesRegex(ValueError, 'changed before'):
                    incident_batch(root / 'blocked', freeze)
                model.assert_not_called()
        self.assertEqual(calls, [('A', f'{prefix}-{i:02}', 360, name) for i in range(1, 4)
            for prefix, name in zip(('RI-W', 'RI-A', 'RI-S'), INCIDENT_FAMILIES)])


if __name__ == '__main__':
    unittest.main()
