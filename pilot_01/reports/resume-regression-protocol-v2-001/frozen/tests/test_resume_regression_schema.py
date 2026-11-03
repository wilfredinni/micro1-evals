"""Schema/adapter conformance and field-level errors without model calls."""
import copy
import io
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from jsonschema import Draft202012Validator

from pilot.adapter import ToolError
from pilot.codex_runner import Client
from pilot.resume_regression import ResumeRegressionAdapter, _serve_case
from pilot.resume_regression_evaluation import validate_submission
from pilot.resume_regression_plan import validate_plan
from pilot.resume_regression_schema import tool_schema, validate_tool
from pilot.session import public_task


def answer():
    return {'diagnosis': 'correct_behavior', 'evidence_ids': [], 'explanation': 'Check format only.',
            'incident': {'job_id': '', 'expected_ids': [], 'actual_ids': [], 'missing_ids': [], 'duplicate_ids': []},
            'regression': copy.deepcopy(public_task('resume_regression')['format_example']['regression'])}


class SchemaConformanceTests(unittest.TestCase):
    def test_schemas_and_example_are_valid(self):
        task = public_task('resume_regression')
        for tool in task['tools']:
            Draft202012Validator.check_schema(tool['parameters'])
        validate_tool('run_request', task['format_example']['run_request'])
        validate_plan(task['format_example']['regression'])
        validate_submission(answer())
        self.assertEqual(task['budgets']['wall_time_limit_seconds'], 240)
        self.assertEqual(task['protocol_version'], 'resume-regression-protocol-2')

    def test_submission_structure_matrix_agrees_with_public_schema(self):
        mutations = [
            lambda a: None,
            lambda a: a['regression']['steps'][0]['assertions'].clear(),
            lambda a: a['regression'].update(version=1.0),
            lambda a: a['regression']['steps'][0]['assertions'].__setitem__(0, json.dumps(a['regression']['steps'][0]['assertions'][0])),
            lambda a: a['regression']['steps'][0]['assertions'].__setitem__(0, []),
            lambda a: a['regression']['steps'][0]['assertions'][0].update(op='invented'),
            lambda a: a['regression']['steps'][0]['assertions'][0].update(actual='body.private'),
            lambda a: a['regression']['steps'][0]['assertions'][0].pop('expected'),
            lambda a: a['regression']['steps'][0]['assertions'][0].update(op='unique'),
            lambda a: a['regression']['steps'][0]['assertions'][0].update(expected=[]),
            lambda a: a['regression']['steps'][0]['assertions'][0].update(expected={'ref': 7}),
            lambda a: a['regression']['steps'][0]['assertions'][0].update(expected={'ref': 'a', 'extra': 1}),
            lambda a: a['regression']['steps'][0]['assertions'][0].update(expected=1e30),
            lambda a: a['regression']['steps'][0]['assertions'][0].update(extra=True),
            lambda a: a['regression']['steps'][0].update(request='GET /source/manifest'),
            lambda a: a['regression']['steps'][0]['request'].update(body={}),
            lambda a: a['regression']['steps'][0]['request'].update(method='POST'),
            lambda a: a['regression']['steps'][0]['request'].update(path='https://outside.invalid'),
            lambda a: a['regression']['steps'][0]['request'].update(job_id={'ref': 'job'}),
            lambda a: a['regression']['steps'][0]['request'].update(cursor={'ref': 'cursor'}),
            lambda a: a['regression']['steps'][0].update(capture=[]),
            lambda a: a['regression']['steps'][0]['capture'].update(bad='body.private'),
            lambda a: a['regression']['steps'][0]['capture'].update({'bad\n': 'body.id'}),
            lambda a: a['regression']['steps'][0].update(id='constructor'),
            lambda a: a['regression']['steps'][0].update(extra=True),
            lambda a: a['regression'].update(version=True),
            lambda a: a.update(extra=True),
            lambda a: a['incident'].update(missing_ids=['same', 'same']),
            lambda a: a['incident'].update(actual_ids=['same', 'same']),
            lambda a: a.update(evidence_ids=[''] * 31),
            lambda a: a.update(explanation=''),
        ]
        schema = Draft202012Validator(tool_schema('submit_result'))
        for n, mutation in enumerate(mutations):
            data = answer(); mutation(data)
            with self.subTest(case=n):
                expected = schema.is_valid(data)
                try:
                    validate_submission(data); actual = True
                except ToolError as exc:
                    actual = False; self.assertIn('submit_result', str(exc))
                self.assertEqual(actual, expected)

    def test_reference_dependencies_are_distinct_from_structure(self):
        data = answer(); step = data['regression']['steps'][0]
        step['assertions'][0]['expected'] = {'ref': 'not_defined'}
        self.assertTrue(Draft202012Validator(tool_schema('submit_result')).is_valid(data))
        with self.assertRaisesRegex(ToolError, r'regression.steps\[0\].assertions\[0\].expected.ref:'):
            validate_submission(data)
        step['assertions'] = []
        data['regression']['steps'].append(copy.deepcopy(step))
        with self.assertRaisesRegex(ToolError, r'regression.steps\[1\].id: duplicate'):
            validate_submission(data)

    def test_rejection_names_wrong_field_and_type(self):
        data = answer(); step = data['regression']['steps'][0]
        step['assertions'][0] = json.dumps(step['assertions'][0])
        with self.assertRaisesRegex(ToolError, r'submit_result.regression.steps\[0\].assertions\[0\]: expected object, received string'):
            validate_submission(data)
        data = answer(); del data['regression']['steps'][0]['assertions'][0]['expected']
        with self.assertRaisesRegex(ToolError, r'assertions\[0\].expected:'):
            validate_submission(data)

    def test_all_request_routes_and_invalid_shapes_match_schema(self):
        requests = [
            {'method': 'GET', 'path': '/source/manifest'},
            {'method': 'GET', 'path': '/source/records'},
            {'method': 'GET', 'path': '/source/records', 'cursor': 'a' * 32},
        ]
        requests += [{'method': 'POST', 'path': '/quota', 'body': {'successful_pages': value}}
                     for value in (None, 0, 2, 2.0, 20, True, -1, 21, 0.5, '2')]
        requests += [{'method': 'POST', 'path': '/imports', 'body': {}}]
        requests += [{'method': method, 'path': route, 'job_id': 'job-' + 'a' * 32,
                      **({'body': {}} if method == 'POST' else {})}
                     for method, route in [('GET', '/imports/{job_id}'), ('GET', '/imports/{job_id}/requests'), ('POST', '/imports/{job_id}/run')]]
        requests += [{'method': 'GET', 'path': '/source/manifest', 'body': None},
                     {'method': 'GET', 'path': '/source/manifest', 'cursor': None},
                     {'method': 'POST', 'path': '/imports'},
                     {'method': 'GET', 'path': '/imports/{job_id}', 'job_id': {'ref': 'job'}},
                     {'method': 'GET', 'path': '/source/records', 'cursor': 'bad'},
                     {'method': 'GET', 'path': '/source/manifest', 'assertions': ['encoded']},
                     {'method': 'GET', 'path': '/source/manifest', 'assertions': [{'op': 'equals', 'actual': 'status', 'expected': 200}]},
                     public_task('resume_regression')['format_example']['run_request']]
        adapter = object.__new__(ResumeRegressionAdapter)
        schema = Draft202012Validator(tool_schema('run_request'))
        for n, data in enumerate(requests):
            with self.subTest(case=n), patch.object(adapter, 'execute', return_value={'stub': True}) as execute:
                expected = schema.is_valid(data)
                try:
                    adapter.run_request(**data); actual = True
                except ToolError as exc:
                    actual = False; self.assertIn('run_request', str(exc))
                self.assertEqual(actual, expected)
                self.assertEqual(execute.call_count, int(expected))

    def test_integral_json_quota_reaches_http_as_same_value(self):
        with tempfile.TemporaryDirectory() as directory:
            with _serve_case() as (url, state):
                adapter = ResumeRegressionAdapter(url, {}, Path(directory) / 'evidence')
                result = adapter.run_request(method='POST', path='/quota', body={'successful_pages': 2.0})
                self.assertEqual(result['response']['status'], 200)
                self.assertEqual(state['quota'], 2)
                self.assertEqual(adapter.attempts, 1)

    def test_rpc_log_has_local_clock_for_remaining_time_audit(self):
        client = object.__new__(Client); client.log = io.StringIO()
        client._record('to_codex', {'id': 1, 'result': {'success': False}})
        saved = json.loads(client.log.getvalue())
        self.assertIsInstance(saved['monotonic_seconds'], float)
        self.assertIn('+00:00', saved['recorded_at_utc'])
        self.assertEqual(saved['direction'], 'to_codex')


if __name__ == '__main__':
    unittest.main()
